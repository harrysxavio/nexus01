"""RB06 black-box gate for the sole RM09 runtime (RB11).
Run: python -m unittest discover -s tests -p test_rm09_acceptance.py -v
No resolver implementation here. Each invocation is a fresh process and
each test uses an isolated temporary SQLite database.
"""
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "prototype/runemotion-m01/rm09_cli.py"
RM02 = ROOT / "docs/adventures/RB03/RM02_A20_M01.json"
L1 = {"T01", "H01", "H02"}


class RM09Acceptance(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="rm09-gate-")
        self.addCleanup(self.temp.cleanup)
        self.db = Path(self.temp.name) / "fixture.sqlite"
        self.assertTrue(CLI.is_file(), "RB11 CLI absent: runtime gate NOT_VERIFIED")

    def call(self, *args, data=None, code=0):
        # Use a new process for each request, never a shared in-memory store.
        p = subprocess.run(
            [sys.executable, str(CLI), "--db", str(self.db), *args],
            cwd=ROOT, input=None if data is None else json.dumps(data),
            text=True, capture_output=True, timeout=20, check=False,
        )
        self.assertEqual(p.returncode, code, p.stderr[-2000:])
        if code:
            return p
        return json.loads(p.stdout)

    def rows(self):
        # Independent read-only evidence, not an assertion from the runtime.
        with sqlite3.connect(self.db.resolve().as_uri() + "?mode=ro", uri=True) as c:
            states = c.execute(
                "SELECT encounter_id,revision,snapshot_json FROM encounters ORDER BY encounter_id"
            ).fetchall()
            events = c.execute(
                "SELECT encounter_id,phase_id,event_id,revision,request_json,result_json,"
                "snapshot_json,payload_sha256 FROM events ORDER BY encounter_id,phase_id,event_id"
            ).fetchall()
        return states, events

    def init(self, fixture="RM09_A"):
        out = self.call("init", "--fixture", fixture)
        self.assertEqual(out["status"], "ok")
        self.assertEqual(out["snapshot"]["revision"], 0)
        self.assertEqual(out["snapshot"]["fixture_id"], fixture)
        self.assertIsNone(out["event"])
        states, events = self.rows()
        self.assertEqual(len(states), 1)
        self.assertEqual(states[0][1], 0)
        self.assertEqual(events, [])
        return out

    def submit(self, intervention="A", event_id="e-001", revision=1, extra=(), code=0):
        return self.call("submit", "--event-id", event_id, "--revision", str(revision),
                         "--intervention", intervention, *extra, code=code)

    def no_new_effect(self, out, expected_rows):
        self.assertEqual(self.rows(), expected_rows)
        self.assertNotIn("resolve_start", out["trace"])
        self.assertNotIn("commit_ok", out["trace"])

    def check_commit(self, out, expected_action, damage, expected_status="ok"):
        self.assertEqual(out["status"], expected_status)
        e = out["event"]
        self.assertEqual(e["resolved_action"], expected_action)
        self.assertEqual(e["damage_applied"], damage)
        self.assertIs(e["persisted"], True)
        self.assertIs(e["storage_receipt_valid"], True)
        self.assertIs(e["safe_anchor_confirmed"], False)
        self.assertIs(e["route_verified"], False)
        self.assertIs(e["barrier_applied"], False)
        self.assertIs(e["counter_confirmed"], False)
        required = json.loads(RM02.read_text(encoding="utf-8"))["result_contract"]["required"]
        self.assertFalse(set(required) - set(e))
        self.assertEqual(out["presentation"]["boundary"], "TECH_CHECKPOINT")
        self.assertEqual(out["presentation"]["result"],
                         "EVADE_OK" if expected_action == "evade" else "DEFEND_OK_NO_COUNTER")
        self.assertEqual(out["presentation"]["choices"], [])
        self.assertEqual(out["presentation"]["mode"], "technical_fixture")
        self.assertTrue(set(out["presentation"]["played_cues"]) <= L1)
        self.assertNotIn(out["presentation"]["text_id"], {"checkpoint", "retreat", "counter", "barrier"})
        states, events = self.rows()
        self.assertEqual(len(states), 1)
        self.assertEqual(len(events), 1)
        k = events[0]
        self.assertEqual(k[:4], (e["encounter_id"], e["phase_id"], e["event_id"], e["revision"]))
        request, result, snapshot = map(json.loads, k[4:7])
        digest = hashlib.sha256(json.dumps(
            request, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
            allow_nan=False,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(k[7], digest)
        for field in ("encounter_id", "phase_id", "event_id", "revision", "fixture_id", "intervention"):
            self.assertEqual(request[field], e[field])
        for field in ("resolved_action", "damage_applied", "condition_after", "actor_position_after"):
            self.assertEqual(result[field], e[field])
        self.assertEqual(states[0][1], 1)
        self.assertEqual(json.loads(states[0][2]), snapshot)
        self.assertEqual(out["snapshot"], snapshot)
        return e

    def assert_order(self, out, sequence):
        trace = out["trace"]
        positions = [trace.index(x) for x in sequence]
        self.assertEqual(positions, sorted(positions))

    def test_hold_never_resolves_or_mutates(self):
        self.init()
        before = self.rows()
        for ms in ("0", "3600000"):
            out = self.call("announce", "--elapsed-ms", ms)
            self.no_new_effect(out, before)
            self.assertIsNone(out["event"])
            self.assertIsNone(out["presentation"]["boundary"])
            self.assertEqual(out["presentation"]["logical_cues"], ["T01", "H01", "H02"])
            self.assertEqual(out["presentation"]["choices"], ["A", "B", "O"])
            self.assertNotIn("present_start", out["trace"])

    def test_a_commit_before_presentation_missing_asset(self):
        self.init()
        out = self.submit(extra=("--asset-mode", "missing"))
        e = self.check_commit(out, "evade", 0)
        self.assertIs(e["actor_hit_confirmed"], False)
        self.assertIs(e["cover_reached"], True)
        self.assertNotIn("T05", out["presentation"]["logical_cues"])
        self.assert_order(out, ["transaction_begin", "resolve_start", "commit_ok",
                                "readback_ok", "present_start"])
        self.assertIs(out["presentation"]["fallback"], True)
        self.assertEqual(out["presentation"]["played_cues"], [])

    def test_b_different_actual_result(self):
        self.init("RM09_B")
        out = self.submit("B")
        e = self.check_commit(out, "defend", 3)
        self.assertIs(e["actor_hit_confirmed"], True)
        self.assertIs(e["defense_confirmed"], True)
        self.assertIn("T05", out["presentation"]["logical_cues"])
        self.assertNotIn("H04", out["presentation"]["logical_cues"])
        self.assert_order(out, ["commit_ok", "readback_ok", "present_start"])

    def test_observation_dispatches_actual_result(self):
        self.init("RM09_B")
        out = self.submit("O")
        e = self.check_commit(out, "defend", 3)
        self.assertEqual(e["intervention"], "O")
        self.assertIn("T05", out["presentation"]["logical_cues"])

    def test_suggestion_does_not_force_actual_action(self):
        self.init("RM09_B")
        out = self.submit("A")
        self.check_commit(out, "defend", 3)

    def test_dedup_conflicting_payload_revision_and_second_event(self):
        self.init()
        first = self.submit()
        self.check_commit(first, "evade", 0)
        before = self.rows()
        replay = self.submit()
        self.check_commit(replay, "evade", 0, "replay")
        self.assertEqual(first["event"], replay["event"])
        self.no_new_effect(replay, before)
        for args in ({"intervention": "B"}, {"revision": 2}, {"event_id": "e-002"}):
            with self.subTest(args=args):
                out = self.submit(**args)
                self.assertIn(out["status"], {"conflict", "rejected"})
                self.no_new_effect(out, before)
                self.assertEqual(out["presentation"]["played_cues"], [])
                self.assertNotIn("present_start", out["trace"])

    def test_crash_after_commit_then_reopen_and_skip(self):
        self.init("RM09_B")
        self.submit("B", extra=("--fault", "crash_after_commit"), code=75)
        # Inspect on-disk data before the next runtime process starts.
        states, events = self.rows()
        self.assertEqual(len(events), 1)
        self.assertEqual(states[0][1], 1)
        self.assertEqual(json.loads(events[0][5])["damage_applied"], 3)
        before = self.rows()
        resumed = self.call("resume", "--asset-mode", "missing")
        self.check_commit(resumed, "defend", 3, resumed["status"])
        self.assertIn(resumed["status"], {"ok", "replay"})
        self.no_new_effect(resumed, before)
        self.assertIs(resumed["presentation"]["fallback"], True)
        if "present_start" in resumed["trace"]:
            self.assert_order(resumed, ["readback_ok", "present_start"])
        skipped = self.call("skip")
        self.no_new_effect(skipped, before)
        self.assertEqual(skipped["snapshot"], resumed["snapshot"])
        replay = self.submit("B")
        self.no_new_effect(replay, before)
        self.assertEqual(replay["status"], "replay")

    def test_save_failure_rolls_back_then_same_id_retry(self):
        self.init("RM09_B")
        before = self.rows()
        failed = self.submit("B", extra=("--fault", "before_commit"))
        self.assertEqual(failed["status"], "save_error")
        self.assertIsNone(failed["event"])
        self.assertEqual(failed["snapshot"]["revision"], 0)
        self.assertEqual(failed["presentation"]["boundary"], "TECH_CHECKPOINT")
        self.assertEqual(failed["presentation"]["played_cues"], [])
        self.assertNotIn("commit_ok", failed["trace"])
        self.assertNotIn("present_start", failed["trace"])
        self.assertEqual(self.rows(), before)
        self.check_commit(self.submit("B"), "defend", 3)

    def test_q01_q46_reference_projection(self):
        # Reference vectors are not real receipts; do not mix into runtime.
        self.init()
        before = self.rows()
        qa = json.loads(RM02.read_text(encoding="utf-8"))["qa_reference"]
        self.assertEqual([v["id"] for v in qa["tests"]], [f"Q{i:02d}" for i in range(1, 47)])
        for v in qa["tests"]:
            with self.subTest(vector=v["id"]):
                data = {**qa["base"], **v["patch"]}
                actual = self.call("project-reference", data=data)
                for key, expected in v["expected"].items():
                    self.assertIn(key, actual)
                    self.assertEqual(actual[key], expected, f'{v["id"]}: {key}')
                self.assertEqual(self.rows(), before)


if __name__ == "__main__":
    unittest.main()
