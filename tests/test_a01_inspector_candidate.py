"""RB06 #102: temporary real SQLite sessions; no live player data."""
import copy
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile
import sys
import unittest
from unittest.mock import patch
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "prototype/runemotion-m01"))
sys.path.insert(0, str(ROOT / "tools/rb06"))
from engine import EventStore, initial_a01_snapshot, resolve_a01_action
from a01_inspector_candidate import inspect_a01, VOCAB, UNEVALUATED

class InspectorAcceptance(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def create(self, name):
        store = EventStore(self.root / (name + '.sqlite3'))
        store.lab_create('a01', initial_a01_snapshot('a01'))
        return store

    def commit(self, store, action, revision):
        request = {'namespace':'a01', 'event_id':f'qa-{revision}',
                   'revision':revision, 'action':action}
        event, status = store.lab_commit_once('a01', request, resolve_a01_action)
        self.assertEqual(status, 'ok')
        return event, request

    def rows(self, store):
        with closing(sqlite3.connect(store.path.resolve().as_uri()+'?mode=ro', uri=True)) as db:
            return tuple(db.execute('SELECT * FROM '+table+' ORDER BY 1,2').fetchall()
                         for table in ('lab_states','lab_events','encounters','events'))

    def read(self, store, revision):
        before = self.rows(store)
        result = inspect_a01(store.path, expected_revision=revision)
        self.assertEqual(self.rows(store), before)
        return result

    def test_six_routes_every_revision_and_replay(self):
        for first, clue in (('ask_private','letters_maela_testimony'),
                            ('examine_seal','letters_lintel_seen'), ('observe',None)):
            for action, family, memory in (('mediate','letters_consent','table_for_two'),
                                           ('guard_closed','letters_guarded','closed_envelope')):
                with self.subTest(first=first, action=action):
                    store=self.create(first+'-'+action)
                    baseline=self.read(store,0)
                    self.assertEqual(baseline['status'],'verified')
                    self.assertEqual(baseline['summary'],{'knowledge':[],'memory':None,'chronicle':[]})
                    for rev, verb in enumerate((first,action,'close'),1):
                        event, req = self.commit(store,verb,rev)
                        view=self.read(store,rev)
                        self.assertEqual(view['status'],'verified')
                        self.assertEqual(view['revision'],rev)
                        self.assertEqual(len(view['events']),rev)
                        self.assertEqual(view['summary']['knowledge'],[VOCAB[clue]] if clue else [])
                        self.assertEqual(view['summary']['memory'],VOCAB[memory] if rev>=2 else None)
                        self.assertEqual(view['summary']['chronicle'],[VOCAB[family]] if rev==3 else [])
                        self.assertTrue(all(view['dimensions'][k]['evaluation']=='not_evaluated' and view['dimensions'][k]['after'] is None for k in UNEVALUATED))
                        self.assertFalse(view['campaign_write'])
                        self.assertEqual(view['events'][-1]['delta']['facts'],([clue] if clue else []) if rev==1 else [family] if rev==2 else ['A01_seen'])
                        self.assertEqual(view['events'][-1]['actual_raider_action'],action if rev==2 else None)
                        self.assertEqual(view['events'][-1]['after'],view['summary'])
                        # Re-reading never adds anything, even after a duplicate transport.
                        self.assertEqual(self.read(store,rev),view)
                        _, status=store.lab_commit_once('a01',req,resolve_a01_action)
                        self.assertEqual(status,'replay')
                        self.assertEqual(self.read(store,rev),view)

    def test_missing_file_and_namespace(self):
        path=self.root/'absent.sqlite3'
        self.assertEqual(inspect_a01(path)['status'],'unconfirmed')
        self.assertFalse(path.exists())
        store=EventStore(self.root/'empty.sqlite3')
        self.assertEqual(self.read(store,0)['reason'],'session_missing')

    def test_stale_and_invalid_revision(self):
        store=self.create('stale')
        self.commit(store,'observe',1)
        self.assertEqual(self.read(store,0)['reason'],'revision_changed')
        for revision in (True,-1,'1'):
            self.assertEqual(inspect_a01(store.path,expected_revision=revision)['reason'],'invalid_revision')

    def test_corruption_never_claims_partial_progression(self):
        mutations = (
            "DELETE FROM lab_events WHERE revision=1",
            "UPDATE lab_events SET result_json='{}' WHERE revision=1",
            "UPDATE lab_events SET payload_sha256='bad' WHERE revision=2",
            "UPDATE lab_events SET snapshot_json='{}' WHERE revision=2",
            "UPDATE lab_states SET snapshot_json='{}'",
        )
        for i, sql in enumerate(mutations):
            with self.subTest(sql=sql):
                store=self.create(f'corrupt-{i}')
                for rev, verb in enumerate(('ask_private','mediate','close'),1):
                    self.commit(store,verb,rev)
                with closing(sqlite3.connect(store.path)) as db:
                    db.execute(sql)
                    db.commit()
                view=self.read(store,3)
                self.assertEqual(view['status'],'unconfirmed')
                self.assertIsNone(view['summary'])
                self.assertEqual(view['events'],[])

    def test_forged_initial_state_rejected(self):
        store=self.create('forged-zero')
        forged=initial_a01_snapshot('a01'); forged['facts']=['letters_lintel_seen']
        with closing(sqlite3.connect(store.path)) as db:
            db.execute('UPDATE lab_states SET snapshot_json=?',(json.dumps(forged),))
            db.commit()
        self.assertEqual(self.read(store,0)['reason'],'invalid_state')

    def test_concurrent_commit_cannot_mix_revisions(self):
        store=self.create('concurrent')
        self.commit(store,'ask_private',1)
        original=EventStore._validate_lab_history
        # Force a real writer to commit after the reader validates its snapshot.
        # Unpatch inside the callback so the writer uses the original validator.
        def interleave(reader,db,namespace,row):
            old=original(reader,db,namespace,row)
            with patch.object(EventStore,'_validate_lab_history',original):
                self.commit(store,'mediate',2)
            return old
        with patch.object(EventStore,'_validate_lab_history',interleave):
            view=inspect_a01(store.path,expected_revision=1)
        self.assertEqual(view['status'],'verified')
        self.assertEqual(view['revision'],1)
        self.assertEqual(len(view['events']),1)
        self.assertIsNone(view['summary']['memory'])
        self.assertEqual(self.read(store,2)['summary']['memory'],VOCAB['table_for_two'])

    def test_pending_and_fallback_are_not_nominal_persisted_routes(self):
        # Existing authored S02 creates fixed NPC context; altered contexts are
        # reducer-only vectors, not fabricated authenticated persisted events.
        _, s=resolve_a01_action(initial_a01_snapshot('a01'),'observe')
        pending=copy.deepcopy(s)
        pending['consent_context']['maela_custody_decision']='rejected'
        pending['consent_context']['maela_mediation_decision']='rejected'
        r, after=resolve_a01_action(pending,'mediate')
        self.assertTrue(r['pending']); self.assertIsNone(after['memory'])
        fallback=copy.deepcopy(s)
        fallback['consent_context']['maela_mediation_decision']='rejected'
        r, after=resolve_a01_action(fallback,'mediate')
        self.assertEqual(r['consent_evidence']['actual_raider_action'],'guard_closed')
        self.assertEqual(after['memory'],'closed_envelope')

if __name__=='__main__':
    unittest.main()
