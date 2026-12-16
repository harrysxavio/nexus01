"""RB06: exercise actual A01 Store boundaries without editing runtime.

Run against the checked-out engine; --preview-fix tests the candidate in memory.
All writes are confined to fresh temporary SQLite databases.
"""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile
import types

ROOT = Path(__file__).resolve().parents[2]

# Exact, unique anchors against engine blob ad01bcf4. Reject changed sources.
REPLACEMENTS = (
    ('''        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT snapshot_json FROM lab_states WHERE namespace=?", (namespace,)).fetchone()''',
     '''        # A01 starts from the authored baseline, not an arbitrary zero-revision seed.
        if namespace == "a01" and canonical(snapshot) != canonical(initial_a01_snapshot(namespace)):
            raise ConflictError("invalid A01 initial snapshot")
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT snapshot_json FROM lab_states WHERE namespace=?", (namespace,)).fetchone()'''),
    ('''        if revision == 0:
            if events or snapshot.get("last_event_id") is not None:''',
     '''        if revision == 0:
            if namespace == "a01" and canonical(snapshot) != canonical(initial_a01_snapshot(namespace)):
                raise PersistenceError("invalid A01 initial snapshot")
            if events or snapshot.get("last_event_id") is not None:'''),
    ('''    def lab_latest_event(self, namespace: str) -> dict[str, Any] | None:
        with self._connection() as db:
            row = db.execute("SELECT * FROM lab_events WHERE namespace=? ORDER BY revision DESC LIMIT 1", (namespace,)).fetchone()
        if not row:''',
     '''    def lab_latest_event(self, namespace: str) -> dict[str, Any] | None:
        with self._connection() as db:
            # Read and validate the same snapshot that supplies the A01 receipt.
            if namespace == "a01":
                db.execute("BEGIN")
                live = db.execute("SELECT revision,snapshot_json FROM lab_states WHERE namespace=?", (namespace,)).fetchone()
                if live is not None:
                    self._validate_lab_history(db, namespace, live)
            row = db.execute("SELECT * FROM lab_events WHERE namespace=? ORDER BY revision DESC LIMIT 1", (namespace,)).fetchone()
            if namespace == "a01" and live is None and row is not None:
                raise PersistenceError("A01 event has no live state")
        if not row:'''),
)


def candidate(source):
    for old, new in REPLACEMENTS:
        if source.count(old) != 1:
            raise ValueError('Engine changed; review patch anchors before applying.')
        source = source.replace(old, new, 1)
    return source


def probe(engine):
    checks = {}
    def request(action, revision):
        return {'namespace':'a01','event_id':f'qa-{revision}',
                'revision':revision,'action':action}
    def commit(store, action, revision):
        return store.lab_commit_once('a01', request(action, revision), engine.resolve_a01_action)
    def rows(store):
        with closing(sqlite3.connect(store.path)) as db:
            return (db.execute('SELECT * FROM lab_states').fetchall(),
                    db.execute('SELECT * FROM lab_events ORDER BY revision').fetchall())
    def rejected(call):
        try:
            call()
        except (engine.ConflictError, engine.PersistenceError):
            return True
        return False
    with tempfile.TemporaryDirectory(prefix='rb06-boundary-') as tmp:
        def fresh(name, create=True):
            s=engine.EventStore(Path(tmp)/name)
            if create:
                s.lab_create('a01',engine.initial_a01_snapshot('a01'))
            return s
        s=fresh('seed.db',False)
        bad=engine.initial_a01_snapshot('a01');bad['facts']=['letters_lintel_seen']
        checks['reject_forged_seed_before_insert']=rejected(lambda:s.lab_create('a01',bad)) and rows(s)==([],[])
        s=fresh('tampered.db')
        with closing(sqlite3.connect(s.path)) as db:
            db.execute('UPDATE lab_states SET snapshot_json=?',(json.dumps(bad),));db.commit()
        before=rows(s)
        checks['reject_forged_zero_read']=rejected(lambda:s.lab_state('a01'))
        failure=rejected(lambda:commit(s,'ask_private',1))
        checks['no_commit_after_invalid_baseline']=failure and rows(s)==before
        s=fresh('receipt.db');commit(s,'observe',1)
        with closing(sqlite3.connect(s.path)) as db:
            r=json.loads(db.execute('SELECT result_json FROM lab_events').fetchone()[0])
            r['fact']='letters_lintel_seen'
            db.execute('UPDATE lab_events SET result_json=?',(json.dumps(r),));db.commit()
        checks['reject_forged_latest_receipt']=rejected(lambda:s.lab_latest_event('a01'))
        s=fresh('orphan.db');commit(s,'ask_private',1)
        with closing(sqlite3.connect(s.path)) as db:
            db.execute('DELETE FROM lab_states');db.commit()
        checks['reject_orphan_latest_receipt']=rejected(lambda:s.lab_latest_event('a01'))
        s=fresh('good.db')
        checks['empty_receipt_is_none']=s.lab_latest_event('a01') is None
        for revision, action in enumerate(('examine_seal','mediate','close'),1):
            receipt,status=commit(s,action,revision)
            checks[f'valid_receipt_{revision}']=status=='ok' and s.lab_latest_event('a01')==receipt
        before=rows(s)
        receipt,status=commit(s,'close',3)
        checks['replay_unchanged']=status=='replay' and rows(s)==before and receipt['snapshot']['chronicle']==['letters_consent']
    return checks


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview-fix',action='store_true')
    parser.add_argument('--engine',type=Path,default=ROOT/'prototype/runemotion-m01/engine.py')
    args=parser.parse_args()
    source=args.engine.read_text(encoding='utf-8')
    if args.preview_fix:
        source=candidate(source)
    module=types.ModuleType('rb06_engine_probe');module.__file__=str(args.engine.resolve())
    exec(compile(source,module.__file__,'exec'),module.__dict__)
    checks=probe(module)
    print(json.dumps({'preview_fix':args.preview_fix,'checks':checks,'passed':sum(checks.values()),'total':len(checks)},indent=2))
    raise SystemExit(0 if all(checks.values()) else 1)

if __name__=='__main__':
    main()
