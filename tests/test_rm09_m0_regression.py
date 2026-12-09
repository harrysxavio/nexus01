"""RB06 M0 regression gate for the existing RM09 runtime and Studio bridge.

Run from repository root:
    python3 -m unittest discover -s tests -p test_rm09_m0_regression.py -v

These tests intentionally expose defects on the audited baseline. No second
resolver, no production DB, no private assets and no network are involved.
"""
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "prototype/runemotion-m01"
CLI = RUNTIME / "rm09_cli.py"
sys.path.insert(0, str(RUNTIME))
sys.path.insert(0, str(ROOT / "tools/nexus-studio"))
from engine import EventStore, PersistenceError, ConflictError
from rm09_cli import director, fixture_result, initial_snapshot
from rm09_bridge import RM09Bridge


class M0Regression(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="rb06-m0-")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def cli(self, db, *args, code=0):
        # Real separate process, including after a simulated crash.
        run = subprocess.run([sys.executable, str(CLI), "--db", str(db), *args],
                             cwd=ROOT, capture_output=True, text=True, timeout=20)
        self.assertEqual(run.returncode, code, run.stderr[-2000:])
        return json.loads(run.stdout) if code == 0 else None

    def submit(self, db, intervention="A", event_id="e1", revision=1, extra=(), code=0):
        return self.cli(db, "submit", "--event-id", event_id,
                        "--revision", str(revision), "--intervention", intervention,
                        *extra, code=code)

    def rows(self, db):
        # Independent SQLite inspection; never trust the runtime's own trace alone.
        with sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True) as conn:
            return (conn.execute("SELECT * FROM encounters ORDER BY encounter_id").fetchall(),
                    conn.execute("SELECT * FROM events ORDER BY encounter_id,phase_id,event_id").fetchall())

    def committed(self, name="state.db", fixture="RM09_A"):
        db = self.root / name
        self.cli(db, "init", "--fixture", fixture)
        out = self.submit(db, "A" if fixture == "RM09_A" else "B")
        self.assertEqual(out["status"], "ok", out)
        return db, out

    def paused(self, out):
        # On uncertainty do not expose an alleged receipt or new consequences.
        self.assertIn(out["status"], {"save_error", "conflict", "rejected"}, out)
        self.assertIsNone(out["event"], out)
        self.assertEqual(out["presentation"]["boundary"], "TECH_CHECKPOINT", out)
        self.assertFalse(out["presentation"]["choices"], out)
        self.assertFalse(out["presentation"]["played_cues"], out)
        self.assertNotIn("present_start", out["trace"], out)

    def test_F01_replay_resume_skip_verify_both_rows(self):
        for action in (("resume",), ("skip",),
                       ("submit", "--event-id", "e1", "--revision", "1", "--intervention", "A")):
            with self.subTest(action=action[0]):
                db, _ = self.committed(action[0]+".db")
                with sqlite3.connect(db) as conn:
                    # Deliberately corrupt only the isolated test DB.
                    conn.execute("UPDATE encounters SET revision=99")
                before = self.rows(db)
                self.paused(self.cli(db, *action))
                self.assertEqual(self.rows(db), before)

    def test_F01_missing_event_cannot_reopen_decision(self):
        db, _ = self.committed()
        with sqlite3.connect(db) as conn:
            conn.execute("DELETE FROM events")
        before = self.rows(db)
        self.paused(self.cli(db, "resume"))
        self.assertEqual(self.rows(db), before)

    def test_F01_mismatched_result_identity_not_auto_repaired(self):
        db, _ = self.committed()
        with sqlite3.connect(db) as conn:
            raw = conn.execute("SELECT result_json FROM events").fetchone()[0]
            value = json.loads(raw)
            value["event_id"] = "not-e1"
            conn.execute("UPDATE events SET result_json=?", (json.dumps(value),))
        before = self.rows(db)
        self.paused(self.cli(db, "resume"))
        self.assertEqual(self.rows(db), before)

    def test_F02_director_cannot_certify_unverified_facts(self):
        initial = initial_snapshot("RM09_A")
        request = dict(encounter_id=initial["encounter_id"], phase_id=initial["phase_id"],
                       event_id="e1", revision=1, fixture_id="RM09_A", intervention="A")
        facts = fixture_result(initial, request)
        for flag in (False, None):
            with self.subTest(flag=flag):
                outcome = director(dict(facts, persisted=flag, storage_receipt_valid=flag))
                self.assertEqual(outcome["boundary"], "TECH_CHECKPOINT")
                self.assertFalse(outcome["cues"], outcome)
                self.assertIsNone(outcome["text"], outcome)
                self.assertIsNone(outcome["result"], outcome)

    def test_F03_snapshot_matches_committed_facts_after_reopen(self):
        for fixture in ("RM09_A", "RM09_B"):
            with self.subTest(fixture=fixture):
                db, initial = self.committed(fixture+".db", fixture)
                for out in (initial, self.cli(db, "resume")):
                    for field in ("actor_position", "enemy_position", "condition"):
                        self.assertEqual(out["snapshot"][field], out["event"][field+"_after"], out)

    def test_F04_no_new_decision_or_fixture_after_commit(self):
        db, _ = self.committed()
        before = self.rows(db)
        for args in (("announce",), ("init", "--fixture", "RM09_A")):
            out = self.cli(db, *args)
            self.assertFalse(out["presentation"]["choices"], out)
            self.assertNotIn("H02", out["presentation"]["logical_cues"], out)
            self.assertEqual(self.rows(db), before)
        self.paused(self.cli(db, "init", "--fixture", "RM09_B"))
        self.assertEqual(self.rows(db), before)

    def test_F05_invalid_database_is_controlled_error(self):
        db = self.root / "invalid.db"
        db.write_bytes(b"not a SQLite database")
        self.paused(self.cli(db, "resume"))

    def test_F05_invalid_resolver_result_rejected_before_commit(self):
        db = self.root / "bad-result.db"
        store = EventStore(db)
        snapshot, _ = store.create(initial_snapshot("RM09_A"))
        request = dict(encounter_id=snapshot["encounter_id"], phase_id=snapshot["phase_id"],
                       event_id="e1", revision=1, fixture_id="RM09_A", intervention="A")
        before = self.rows(db)
        def invalid():
            return dict(fixture_result(snapshot, request), counter_confirmed=True)
        with self.assertRaises((PersistenceError, ConflictError, ValueError)):
            store.commit_once(request, invalid, snapshot)
        self.assertEqual(self.rows(db), before)

    def test_W03_bridge_exact_retry_is_replay_not_new_revision(self):
        bridge = RM09Bridge(self.root, cli=CLI)
        sid = "a" * 40
        bridge.start(sid, "RM09_A")
        first = bridge.submit(sid, "A")
        self.assertEqual(first["status"], "ok")
        db = bridge.database_for(sid)
        before = self.rows(db)
        repeated = bridge.submit(sid, "A")
        self.assertEqual(repeated["status"], "replay", repeated)
        self.assertEqual(repeated["event"], first["event"])
        self.assertNotIn("resolve_start", repeated["trace"])
        self.assertEqual(self.rows(db), before)
        self.paused(bridge.submit(sid, "B"))
        self.assertEqual(self.rows(db), before)

    def test_W03_bridge_does_not_submit_from_unverified_resume(self):
        bridge = RM09Bridge(self.root, cli=CLI)
        sid = "b" * 40
        response = {"status":"save_error", "snapshot":initial_snapshot("RM09_A"),
                    "event":None, "trace":[],
                    "presentation":{"choices":[], "played_cues":[],
                                    "boundary":"TECH_CHECKPOINT", "fallback":True}}
        with patch.object(bridge, "call", return_value=response) as call:
            out = bridge.submit(sid, "A")
            self.paused(out)
            self.assertFalse(any(c.args[1] == "submit" for c in call.call_args_list),
                             call.call_args_list)


if __name__ == "__main__":
    unittest.main()
