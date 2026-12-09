"""Black-box gate for MVP01, extending the sole RM09 CLI.

Run after RB11 implements the MVP commands documented by RB06.
The baseline is intentionally incomplete. This is not a gameplay resolver.
"""
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "prototype/runemotion-m01/rm09_cli.py"


class MVP01Acceptance(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="rb06-mvp-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def call(self, db, *args, code=0):
        p = subprocess.run([sys.executable, str(CLI), "--db", str(db), *args],
                           cwd=ROOT, capture_output=True, text=True, timeout=20)
        self.assertEqual(p.returncode, code, p.stderr[-2000:])
        return json.loads(p.stdout) if code == 0 else None

    def rows(self, db):
        with sqlite3.connect(db.resolve().as_uri()+"?mode=ro", uri=True) as conn:
            return (conn.execute("SELECT revision,snapshot_json FROM encounters").fetchall(),
                    conn.execute("SELECT revision,request_json,result_json,snapshot_json "
                                 "FROM events ORDER BY revision").fetchall())

    def verify(self, db, out, revision):
        self.assertEqual(out["status"], "ok", out)
        event = out["event"]
        self.assertIs(event["persisted"], True, out)
        self.assertIs(event["storage_receipt_valid"], True, out)
        self.assertEqual(out["snapshot"]["revision"], revision)
        state, history = self.rows(db)
        self.assertEqual(len(state), 1)
        self.assertEqual(state[0][0], revision)
        self.assertEqual(json.loads(state[0][1]), out["snapshot"])
        self.assertEqual(len(history), revision)
        self.assertEqual(json.loads(history[-1][3]), out["snapshot"])
        self.assertEqual(event["revision"], revision)
        trace = out["trace"]
        self.assertLess(trace.index("commit_ok"), trace.index("readback_ok"))
        if "present_start" in trace:
            self.assertLess(trace.index("readback_ok"), trace.index("present_start"))
        self.assertIs(out["snapshot"]["campaign_write"], False)
        return event

    def reach_c(self, name):
        db = self.root / (name+".db")
        initial = self.call(db, "init", "--fixture", "MVP01")
        self.assertEqual(initial["status"], "ok", initial)
        self.assertEqual(initial["snapshot"]["mode"], "mvp01")
        self.assertEqual(initial["snapshot"]["node"], "E")
        self.assertEqual(initial["snapshot"]["revision"], 0)
        self.assertEqual(initial["snapshot"]["reserve"], 1)
        for revision, node in enumerate(("U", "G", "C"), 1):
            out = self.call(db, "advance", "--event-id", f"move-{revision}",
                            "--revision", str(revision))
            self.verify(db, out, revision)
            self.assertEqual(out["snapshot"]["node"], node)
            self.assertFalse(out["snapshot"].get("route_verified"), out)
            self.assertFalse(out["snapshot"].get("safe_anchor_confirmed"), out)
            before = self.rows(db)
            reopened = self.call(db, "resume")
            self.assertEqual(reopened["snapshot"], out["snapshot"])
            self.assertEqual(self.rows(db), before)
        before = self.rows(db)
        for delay in (0,3600000):
            announce = self.call(db, "announce", "--elapsed-ms", str(delay))
            self.assertEqual(announce["snapshot"]["stage"], "PRE_DECISION")
            self.assertIsNone(announce["event"])
            self.assertEqual(self.rows(db), before)
            self.assertNotIn("resolve_start", announce["trace"])
            self.assertNotIn("present_start", announce["trace"])
        self.assertEqual(set(announce["presentation"]["choices"]), {"A","B","O","G01"})
        return db, announce["snapshot"]

    def submit(self, db, choice, extra=(), code=0):
        return self.call(db, "submit", "--event-id", "pulse-1", "--revision", "4",
                         "--intervention", choice, *extra, code=code)

    def no_effect(self, db, out, before):
        self.assertEqual(self.rows(db), before)
        self.assertNotIn("resolve_start", out["trace"])
        self.assertNotIn("commit_ok", out["trace"])

    def terminal(self, out):
        self.assertIs(out["snapshot"]["finished"], True)
        self.assertEqual(out["presentation"]["boundary"], "TECH_CHECKPOINT")
        self.assertFalse(out["presentation"]["choices"])
        self.assertFalse(out["event"]["safe_anchor_confirmed"])
        self.assertFalse(out["event"]["route_verified"])
        self.assertFalse(out["event"]["counter_confirmed"])
        self.assertNotIn(out["presentation"].get("text_id"), {"checkpoint","retreat","counter"})

    def test_common_state_four_interventions_finish_and_reopen(self):
        outcomes = {}
        common = None
        for choice in ("A","B","O","G01"):
            with self.subTest(choice=choice):
                db, snapshot = self.reach_c(choice)
                # Strip transport identifiers only; no preselected A/B outcomes.
                comparable = {k:v for k,v in snapshot.items()
                              if k not in {"encounter_id","session_id","run_id","last_event_id"}}
                if common is None:
                    common = comparable
                self.assertEqual(comparable, common)
                out = self.submit(db, choice)
                event = self.verify(db, out, 4)
                self.terminal(out)
                self.assertEqual(event["intervention"], choice)
                for field in ("actor_position","enemy_position","condition"):
                    self.assertEqual(out["snapshot"][field], event[field+"_after"])
                before = self.rows(db)
                for action in ("resume","skip"):
                    again = self.call(db, action)
                    self.assertEqual(again["snapshot"], out["snapshot"])
                    self.no_effect(db, again, before)
                replay = self.submit(db, choice)
                self.assertEqual(replay["status"], "replay")
                self.assertEqual(replay["event"], event)
                self.no_effect(db, replay, before)
                rejected = self.submit(db, "B" if choice!="B" else "O")
                self.assertIn(rejected["status"], {"conflict","rejected"})
                self.assertIsNone(rejected["event"])
                self.no_effect(db, rejected, before)
                outcomes[choice] = (event,out["snapshot"])
        a,b,o,g = (outcomes[k][0] for k in ("A","B","O","G01"))
        self.assertEqual(a["resolved_action"], "evade")
        self.assertEqual(b["resolved_action"], "defend")
        self.assertEqual(o["resolved_action"], g["resolved_action"])
        self.assertEqual(o["resolved_action"], "defend")
        self.assertEqual(b["damage_applied"], 3)
        self.assertEqual(g["damage_applied"], 1)
        self.assertIs(g["barrier_applied"], True)
        self.assertIs(g["g01_authorized_at_resolution"], True)
        self.assertIs(g["mitigation_confirmed"], True)
        self.assertEqual(g["cost_applied"], 1)
        for key in ("A","B","O"):
            self.assertEqual(outcomes[key][0]["cost_applied"], 0)
            self.assertEqual(outcomes[key][1]["reserve"], 1)
        self.assertEqual(outcomes["G01"][1]["reserve"], 0)

    def test_g01_atomic_rollback_and_crash_after_commit(self):
        db,_ = self.reach_c("power-crash")
        before = self.rows(db)
        failed = self.submit(db, "G01", ("--fault","before_commit"))
        self.assertEqual(failed["status"], "save_error")
        self.assertIsNone(failed["event"])
        self.assertNotIn("present_start", failed["trace"])
        self.assertEqual(self.rows(db), before)
        self.submit(db, "G01", ("--fault","crash_after_commit"), code=75)
        state, history = self.rows(db)
        self.assertEqual(len(history), 4)
        self.assertEqual(json.loads(state[0][1])["reserve"], 0)
        committed = self.rows(db)
        reopened = self.call(db, "resume")
        self.assertIs(reopened["event"]["storage_receipt_valid"], True)
        self.assertEqual(reopened["event"]["cost_applied"], 1)
        self.terminal(reopened)
        self.no_effect(db, reopened, committed)
        replay = self.submit(db, "G01")
        self.assertEqual(replay["status"], "replay")
        self.no_effect(db, replay, committed)

    def test_legacy_fixture_never_offers_power(self):
        db = self.root / "legacy.db"
        self.call(db, "init", "--fixture", "RM09_A")
        out = self.call(db, "announce")
        self.assertEqual(set(out["presentation"]["choices"]), {"A","B","O"})
        self.assertEqual(self.rows(db)[1], [])


if __name__ == "__main__":
    unittest.main()
