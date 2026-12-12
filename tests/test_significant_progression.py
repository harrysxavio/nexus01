"""RB06 significant progression acceptance over existing RM09.

Run: python3 -m unittest discover -s tests -p test_significant_progression.py -v
Uses only temporary SQLite databases. No new resolver, campaign, network,
or real unlocks. Learning seam tests intentionally require RB11 integration.
"""
import copy
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "prototype/runemotion-m01/rm09_cli.py"
sys.path.insert(0, str(CLI.parent))
sys.path.insert(0, str(ROOT / "tools/nexus-studio"))
import engine
from rm09_bridge import RM09Bridge

# Existing A01 facts are the source of truth, not a second progression ledger.
FAMILIES = {"letters_consent", "letters_guarded"}
PROGRESS_KEYS = ("facts", "memory", "chronicle", "techniques",
                 "gift", "learned_power_ids", "milestone_ids")
FORBIDDEN = {"xp", "experience_points", "level", "moral_score", "morality", "karma"}


class SignificantProgression(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="rb06-progress-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.bridge = RM09Bridge(self.root, cli=CLI)

    def cli(self, sid, *args):
        p = subprocess.run([sys.executable, str(CLI), "--db",
                            str(self.bridge.database_for(sid)), *args],
                           cwd=ROOT, capture_output=True, text=True, timeout=20)
        self.assertEqual(p.returncode, 0, p.stderr)
        return json.loads(p.stdout)

    def rows(self, sid, namespace="a01"):
        path = self.bridge.database_for(sid)
        with sqlite3.connect(path.resolve().as_uri()+"?mode=ro", uri=True) as db:
            return (db.execute("SELECT revision,snapshot_json FROM lab_states "
                               "WHERE namespace=?", (namespace,)).fetchall(),
                    db.execute("SELECT event_id,revision,request_json,result_json,snapshot_json "
                               "FROM lab_events WHERE namespace=? ORDER BY revision",
                               (namespace,)).fetchall())

    def verify(self, sid, out, revision, namespace="a01"):
        self.assertEqual(out["status"], "ok", out)
        event, state = out["event"], out["snapshot"]
        self.assertIs(event["persisted"], True)
        self.assertIs(event["storage_receipt_valid"], True)
        self.assertIn("readback_ok", out["trace"])
        self.assertIs(state["campaign_write"], False)
        self.assertIs(event["campaign_write"], False)
        self.assertEqual(state["revision"], revision)
        states, events = self.rows(sid, namespace)
        self.assertEqual(len(events), revision)
        self.assertEqual(json.loads(states[0][1]), state)
        self.assertEqual(json.loads(events[-1][4]), state)
        self.assertFalse(FORBIDDEN.intersection(state))
        self.assertFalse(FORBIDDEN.intersection(event))
        return event, state

    def enter(self, sid, action):
        self.assertEqual(self.bridge.a01_start(sid)["status"], "ok")
        return self.verify(sid, self.bridge.a01_action(sid, action, 0), 1)[1]

    def paused(self, out):
        self.assertIn(out["status"], {"save_error","conflict","rejected"}, out)
        self.assertIsNone(out["event"])
        self.assertEqual(out["presentation"]["boundary"], "TECH_CHECKPOINT")
        self.assertNotIn(out["presentation"].get("text_id"), {"s03a","s03b","consent","guarded","closing","end"})

    def test_P01_routine_sanctuary_and_observation_do_not_award(self):
        sid = "1"*40
        # Use existing CLI actions; their names are stable in RM09.
        initial = self.cli(sid, "sanctuary-init")["snapshot"]
        for revision, action in enumerate(("study","rest","walk","ambient_toggle","study"), 1):
            out = self.cli(sid, "sanctuary-act", "--event-id", f"routine-{revision}",
                           "--revision", str(revision), "--action", action)
            _, state = self.verify(sid, out, revision, "sanctuary")
            for key in PROGRESS_KEYS:
                self.assertEqual(state.get(key), initial.get(key), key)
        sid = "2"*40
        state = self.enter(sid, "observe")
        self.assertEqual(state["facts"], [])
        self.assertIsNone(state["memory"])
        self.assertEqual(state["chronicle"], [])

    def test_P02_discovery_and_ending_use_actual_facts(self):
        for i, (action, fact) in enumerate((("ask_private","letters_maela_testimony"),
                                          ("examine_seal","letters_lintel_seen"),
                                          ("observe",None)), 3):
            sid = f"{i:040x}"
            state = self.enter(sid, action)
            self.assertEqual(state["facts"], [fact] if fact else [])
            self.assertIsNone(state["memory"])
            for key in ("techniques","gift","learned_power_ids","milestone_ids"):
                self.assertFalse(state.get(key), key)
            out = self.bridge.a01_action(sid, "mediate", 1)
            event, state = self.verify(sid, out, 2)
            self.assertEqual(FAMILIES.intersection(state["facts"]), {"letters_consent"})
            self.assertEqual(state["memory"], "table_for_two")
            self.assertEqual(event["consent_evidence"]["ivar_invitation_decision"], "accepted")
            # Narrative evidence concerns the NPCs; no Raider affinity score or automatic skill.
            self.assertEqual(state["chronicle"], [])
            self.assertFalse(state.get("techniques"))
            self.assertFalse(state.get("learned_power_ids"))
            _, closed = self.verify(sid, self.bridge.a01_action(sid,"close",2),3)
            self.assertEqual(closed["chronicle"], ["letters_consent"])
            self.assertEqual(closed["facts"].count("A01_seen"),1)

    def test_P03_authorized_learning_internal_seam_only(self):
        # Synthetic unit-only milestone: no production ID, scene, or unlock.
        # This calls the SAME helper RB11 must invoke inside the existing
        # reducer/transaction when a real authored milestone is authorized.
        snapshot = {"actor_id":"QA_RAIDER", "techniques":[],
                    "gift":{"instance_id":"QA_GIFT","effect_id":"REVEAL_CLUE"},
                    "learned_power_ids":["QA_GUIDE_EXISTING"]}
        result = {"actor_id":"QA_RAIDER","scene_id":"QA_SCENE",
                  "actual_action":"QA_TRAIN","outcome_id":"QA_CONFIRMED",
                  "milestone_id":"QA_MILESTONE","effect_applied":True}
        rules = {"QA_MILESTONE":{"actor_id":"QA_RAIDER","scene_id":"QA_SCENE",
                                "actual_action":"QA_TRAIN","outcome_id":"QA_CONFIRMED",
                                "owner_kind":"raider_technique","capability_id":"QA_TECHNIQUE",
                                "authorized":True,"compatible":True}}
        before = copy.deepcopy(snapshot)
        # Expected internal signature; no endpoint or client flag.
        after = engine.apply_authorized_learning(snapshot, result, rules)
        self.assertEqual(snapshot, before)
        self.assertEqual(after["techniques"], ["QA_TECHNIQUE"])
        self.assertEqual(after["gift"], before["gift"])
        self.assertEqual(after["learned_power_ids"], before["learned_power_ids"])
        # A different transport ID cannot reacquire the same milestone/technique.
        repeated = engine.apply_authorized_learning(after, {**result,"event_id":"new-transport"}, rules)
        self.assertEqual(repeated, after)
        for bad in ({**result,"effect_applied":False}, {**result,"actual_action":"QA_OTHER"},
                    {**result,"actor_id":"OTHER"}, {**result,"outcome_id":None}):
            with self.subTest(bad=bad):
                self.assertEqual(engine.apply_authorized_learning(snapshot,bad,rules), before)
        for patch in ({"authorized":False},{"compatible":False},{"compatible":None},
                      {"owner_kind":"raider_gift"},{"owner_kind":"guide"}):
            invalid = {"QA_MILESTONE":{**rules["QA_MILESTONE"],**patch}}
            self.assertEqual(engine.apply_authorized_learning(snapshot,result,invalid), before)
        self.assertEqual(engine.apply_authorized_learning(snapshot,result,{}), before)

    def test_P04_D06_not_authorized_and_incompatible_action_does_not_mutate(self):
        sid = "6"*40
        self.enter(sid,"observe")
        before = self.rows(sid)
        # Current authored A01 contract explicitly omits D06; no learned/assigned gift.
        for action in ("D06","G03","learn","accepted"):
            with self.subTest(action=action):
                with self.assertRaises(ValueError):
                    self.bridge.a01_action(sid, action, 1)
                self.assertEqual(self.rows(sid), before)
        self.assertNotIn("letters_lintel_seen", self.bridge.a01_resume(sid)["snapshot"]["facts"])

    def test_P05_replay_new_id_stale_action_and_close_do_not_duplicate(self):
        for sid, action, family in (("7"*40,"mediate","letters_consent"),
                                    ("8"*40,"guard_closed","letters_guarded")):
            self.enter(sid,"examine_seal")
            self.verify(sid,self.bridge.a01_action(sid,action,1),2)
            before = self.rows(sid)
            replay = self.bridge.a01_action(sid,action,1)
            self.assertEqual(replay["status"],"replay")
            self.assertNotIn("resolve_start",replay["trace"])
            self.assertEqual(self.rows(sid), before)
            # A new request ID is not new progression once stage is resolved.
            stale = self.cli(sid,"a01-act","--event-id","different-id","--revision","3",
                             "--action",action)
            self.paused(stale)
            self.assertEqual(self.rows(sid),before)
            _, closed = self.verify(sid,self.bridge.a01_action(sid,"close",2),3)
            before = self.rows(sid)
            self.assertEqual(self.bridge.a01_resume(sid)["snapshot"],closed)
            self.assertEqual(self.bridge.a01_action(sid,"close",2)["status"],"replay")
            self.assertEqual(self.rows(sid),before)
            self.assertEqual(closed["facts"].count(family),1)
            self.assertEqual(closed["chronicle"],[family])

    def test_P06_rollback_and_resume_no_partial_reward(self):
        sid = "9"*40
        state = self.enter(sid,"observe")
        db = self.bridge.database_for(sid)
        before = self.rows(sid)
        with sqlite3.connect(db) as conn:
            conn.execute("CREATE TRIGGER rb06_progress_abort BEFORE INSERT ON lab_events "
                         "WHEN NEW.revision=2 BEGIN SELECT RAISE(ABORT,'qa'); END")
        failed = self.bridge.a01_action(sid,"mediate",1)
        self.paused(failed)
        self.assertEqual(self.rows(sid),before)
        self.assertEqual(self.bridge.a01_resume(sid)["snapshot"],state)
        with sqlite3.connect(db) as conn:
            conn.execute("DROP TRIGGER rb06_progress_abort")
        # Discard first response; new bridge/process reads confirmed state.
        self.assertEqual(self.bridge.a01_action(sid,"mediate",1)["status"],"ok")
        reopened = RM09Bridge(self.root,cli=CLI)
        recovered = reopened.a01_resume(sid)
        self.assertEqual(recovered["snapshot"]["facts"].count("letters_consent"),1)
        self.assertEqual(recovered["snapshot"]["memory"],"table_for_two")
        before = self.rows(sid)
        self.assertEqual(reopened.a01_action(sid,"mediate",1)["status"],"replay")
        self.assertEqual(self.rows(sid),before)

    def test_P07_missing_event_must_not_authorize_progress_or_closure(self):
        # Real CLI + Store in isolated DBs; cover both families and both
        # partial and total loss of history. Independent subtests report every
        # entry point rather than stopping after the first bad resume.
        index = 100
        for action in ("mediate", "guard_closed"):
            for deletion in ("latest", "all"):
                for operation in ("resume", "init", "replay", "close"):
                    index += 1
                    sid = f"{index:040x}"
                    with self.subTest(action=action, deletion=deletion, operation=operation):
                        self.enter(sid, "observe")
                        self.verify(sid, self.bridge.a01_action(sid, action, 1), 2)
                        db = self.bridge.database_for(sid)
                        with sqlite3.connect(db) as conn:
                            if deletion == "latest":
                                conn.execute("DELETE FROM lab_events WHERE namespace='a01' AND revision=2")
                            else:
                                conn.execute("DELETE FROM lab_events WHERE namespace='a01'")
                        before = self.rows(sid)
                        if operation == "resume":
                            out = self.bridge.a01_resume(sid)
                        elif operation == "init":
                            out = self.bridge.a01_start(sid)
                        elif operation == "replay":
                            out = self.bridge.a01_action(sid, action, 1)
                        else:
                            out = self.bridge.a01_action(sid, "close", 2)
                        self.assertEqual(self.rows(sid), before,
                                         "an unverifiable state must not authorize a write")
                        self.paused(out)


if __name__ == "__main__":
    unittest.main()
