"""RB06 atomic RM09 read and post-commit receipt candidate; no runtime edits.
Run baseline, then --preview-fix in a temporary DB against exact engine source.
"""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile
import types
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[2]
METHOD='''    def lab_read_bundle(self, namespace: str, *, event_id: str | None = None):
        """Validate live state and receipt in one read transaction.

        A selected historical receipt is evidence of that event only, not the
        current snapshot. Callers must keep these two objects distinct.
        """
        if namespace not in {"a01", "a20_battle", "a20_quest"}:
            raise ConflictError("unsupported verified lab bundle")
        with self._connection() as db:
            db.execute("BEGIN")
            live = db.execute("SELECT revision,snapshot_json FROM lab_states WHERE namespace=?", (namespace,)).fetchone()
            if live is None:
                if db.execute("SELECT 1 FROM lab_events WHERE namespace=? LIMIT 1", (namespace,)).fetchone():
                    raise PersistenceError("lab events have no live state")
                return None, None
            try:
                snapshot = self._validate_lab_history(db, namespace, live)
            except (ValueError, TypeError, KeyError) as exc:
                raise PersistenceError("invalid lab history") from exc
            # A zero revision must equal its authored seed, not arbitrary data.
            if snapshot["revision"] == 0:
                try:
                    seed = (initial_a01_snapshot(namespace) if namespace == "a01" else
                            initial_a20_battle_snapshot(namespace, ruleset=snapshot.get("ruleset")) if namespace == "a20_battle" else
                            initial_a20_quest_snapshot(namespace, ruleset=snapshot.get("ruleset")) if namespace == "a20_quest" else None)
                except (ValueError, TypeError) as exc:
                    raise PersistenceError("invalid lab initial ruleset") from exc
                if seed is not None and canonical(seed) != canonical(snapshot):
                    raise PersistenceError("invalid lab initial snapshot")
            if event_id is None:
                row = db.execute("SELECT * FROM lab_events WHERE namespace=? ORDER BY revision DESC LIMIT 1", (namespace,)).fetchone()
            else:
                row = db.execute("SELECT * FROM lab_events WHERE namespace=? AND event_id=?", (namespace, event_id)).fetchone()
            if row is None:
                if snapshot["revision"] != 0 or event_id is not None:
                    raise PersistenceError("requested lab receipt is missing")
                return snapshot, None
            request = self._json(row["request_json"], "lab event request")
            result = self._json(row["result_json"], "lab event result")
            event_snapshot = self._json(row["snapshot_json"], "lab event snapshot")
            result.update(persisted=True, storage_receipt_valid=True)
            db.execute("COMMIT")
            return snapshot, {"request": request, "result": result, "snapshot": event_snapshot,
                              "payload_sha256": row["payload_sha256"]}

'''
OLD='''        snapshot = self.lab_state(namespace)
        event = self.lab_latest_event(namespace)
        if snapshot != after or not event or event["payload_sha256"] != digest:
            raise PersistenceError("lab commit read-back mismatch")
        return event, "ok"'''
NEW='''        # Confirm this exact event even if another legal action committed later.
        if namespace in {"a01", "a20_battle", "a20_quest"}:
            _, event = self.lab_read_bundle(namespace, event_id=request["event_id"])
            if not event or event["snapshot"] != after or event["payload_sha256"] != digest:
                raise PersistenceError("lab commit read-back mismatch")
        else:
            snapshot = self.lab_state(namespace)
            event = self.lab_latest_event(namespace)
            if snapshot != after or not event or event["payload_sha256"] != digest:
                raise PersistenceError("lab commit read-back mismatch")
        return event, "ok"'''

def candidate(source):
    anchor='    def lab_latest_event(self, namespace: str) -> dict[str, Any] | None:'
    if source.count(anchor)!=1 or source.count(OLD)!=1:
        raise ValueError('Engine changed; review the candidate anchors.')
    return source.replace(anchor,METHOD+anchor,1).replace(OLD,NEW,1)

def probe(engine, use_bundle):
    checks={}; evidence=[]
    namespaces=[('a01',engine.initial_a01_snapshot,engine.resolve_a01_action,'ask_private','mediate'),
                ('a20_battle',engine.initial_a20_battle_snapshot,engine.resolve_a20_battle_action,'G01','ATTACK')]
    # Full checkout also tests the quest; excerpts may deliberately omit it.
    if hasattr(engine,'initial_a20_quest_snapshot'):
        namespaces.append(('a20_quest',engine.initial_a20_quest_snapshot,engine.resolve_a20_quest_action,'inspect_thread','enter_gallery'))
    with tempfile.TemporaryDirectory(prefix='rb06-atomic-') as tmp:
        for ns,seed,reducer,first,second in namespaces:
            def make(name):
                store=engine.EventStore(Path(tmp)/(ns+name+'.db'))
                store.lab_create(ns,seed(ns));return store
            def act(store,action,revision):
                return store.lab_commit_once(ns,{'namespace':ns,'event_id':f'qa-{revision}','revision':revision,'action':action},reducer)
            def pair(store):
                return store.lab_read_bundle(ns) if use_bundle else (store.lab_state(ns),store.lab_latest_event(ns))
            store=make('read');act(store,first,1)
            original=engine.EventStore._validate_lab_history
            fired=False
            def interleave(reader,db,namespace,row):
                nonlocal fired
                old=original(reader,db,namespace,row)
                if not fired:
                    fired=True
                    with patch.object(engine.EventStore,'_validate_lab_history',original):
                        act(store,second,2)
                return old
            with patch.object(engine.EventStore,'_validate_lab_history',interleave):
                snap,event=pair(store)
            checks[ns+':read_same_revision']=snap==event['snapshot']
            evidence.append({'namespace':ns,'snapshot_revision':snap['revision'],'event_revision':event['request']['revision'],'live_revision':store.lab_state(ns)['revision']})
            checks[ns+':later_commit_persisted']=store.lab_state(ns)['revision']==2
            store=make('write')
            # Force the second legal writer after the first COMMIT but before its readback.
            method='lab_read_bundle' if use_bundle else 'lab_state'
            original_read=getattr(engine.EventStore,method); fired=False
            def after_commit(reader,*args,**kwargs):
                nonlocal fired
                if not fired:
                    fired=True
                    with patch.object(engine.EventStore,method,original_read):
                        act(store,second,2)
                return original_read(reader,*args,**kwargs)
            with patch.object(engine.EventStore,method,after_commit):
                try:
                    receipt,status=act(store,first,1)
                    checks[ns+':first_receipt_after_concurrent_commit']=status=='ok' and receipt['snapshot']['revision']==1
                except engine.PersistenceError:
                    checks[ns+':first_receipt_after_concurrent_commit']=False
            checks[ns+':both_commits_retained']=store.lab_state(ns)['revision']==2
            # Namespace and DB isolation: a fresh training session cannot change an existing one.
            prior=pair(store); other=make('isolated');act(other,first,1)
            checks[ns+':isolated_session']=pair(store)==prior and other.lab_state(ns)['revision']==1
            # Corrupt a latest result while keeping the request digest intact.
            with closing(sqlite3.connect(other.path)) as db:
                db.execute("UPDATE lab_events SET result_json='{}'");db.commit()
            try:
                pair(other); rejected=False
            except engine.PersistenceError:
                rejected=True
            checks[ns+':corruption_rejected']=rejected
    return checks,evidence

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--preview-fix',action='store_true');p.add_argument('--engine',type=Path,default=ROOT/'prototype/runemotion-m01/engine.py');args=p.parse_args()
    source=args.engine.read_text(encoding='utf-8')
    if args.preview_fix:source=candidate(source)
    mod=types.ModuleType('engine_probe');mod.__file__=str(args.engine.resolve());exec(compile(source,mod.__file__,'exec'),mod.__dict__)
    checks,evidence=probe(mod,args.preview_fix or hasattr(mod.EventStore,'lab_read_bundle'))
    print(json.dumps({'checks':checks,'evidence':evidence,'passed':sum(checks.values()),'total':len(checks)},indent=2))
    raise SystemExit(0 if all(checks.values()) else 1)
if __name__=='__main__':main()
