from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "prototype/runemotion-m01"))

from engine import EventStore  # noqa: E402
from visual_adapter import CliBridge, RM09VisualAdapter  # noqa: E402


class RM09VisualAdapterIntegrationTests(unittest.TestCase):
    def new_adapter(self, folder: str, name: str = "demo.sqlite3") -> tuple[RM09VisualAdapter, Path]:
        db = Path(folder) / name
        return RM09VisualAdapter(CliBridge(db)), db

    def run_result(self, folder: str, fixture: str, intervention: str) -> tuple[dict, Path]:
        adapter, db = self.new_adapter(folder, f"{fixture}-{intervention}.sqlite3")
        announce = adapter.begin(fixture)
        self.assertEqual(announce["status"], "ok")
        self.assertEqual(announce["snapshot"]["stage"], "PRE_DECISION")
        self.assertEqual(announce["presentation"]["choices"], ["A", "B", "O"])
        adapter.select(intervention)
        result = adapter.confirm()
        trace = result["trace"]
        self.assertLess(trace.index("readback_ok"), trace.index("present_start"))
        self.assertTrue(result["presentation"]["fallback"])
        return result, db

    def test_real_cli_replays_a_b_o_are_distinct_and_persisted_first(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            result_a, db_a = self.run_result(folder, "RM09_A", "A")
            result_b, db_b = self.run_result(folder, "RM09_B", "B")
            result_o, db_o = self.run_result(folder, "RM09_A", "O")

            self.assertEqual(result_a["event"]["resolved_action"], "evade")
            self.assertEqual(result_a["event"]["damage_applied"], 0)
            self.assertEqual(result_b["event"]["resolved_action"], "defend")
            self.assertEqual(result_b["event"]["damage_applied"], 3)
            self.assertEqual(result_o["event"]["intervention"], "O")
            self.assertEqual(result_o["event"]["intent_before"], "undecided")
            self.assertEqual(result_o["event"]["resolved_action"], "evade")
            for db in (db_a, db_b, db_o):
                self.assertEqual(EventStore(db).count(), (1, 1))

    def test_new_cli_process_reopens_result_and_skip_goes_to_checkpoint_without_replay(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            result, db = self.run_result(folder, "RM09_B", "B")
            before = EventStore(db).count()
            resumed = RM09VisualAdapter(CliBridge(db)).resume()
            self.assertEqual(resumed["status"], "replay")
            self.assertEqual(resumed["event"]["event_id"], result["event"]["event_id"])
            skipped = RM09VisualAdapter(CliBridge(db)).skip_presentation()
            self.assertEqual(skipped["presentation"]["boundary"], "TECH_CHECKPOINT")
            self.assertEqual(EventStore(db).count(), before)

    def test_failed_save_can_retry_same_visual_request_once(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            adapter, db = self.new_adapter(folder)
            adapter.begin("RM09_A")
            adapter.select("A")
            failed = adapter.confirm(fault="before_commit")
            self.assertEqual(failed["status"], "save_error")
            self.assertEqual(EventStore(db).count(), (1, 0))
            retried = adapter.confirm()
            self.assertEqual(retried["status"], "ok")
            self.assertEqual(EventStore(db).count(), (1, 1))
            self.assertTrue(retried["event"]["persisted"])


if __name__ == "__main__":
    unittest.main()
