import sqlite3
import tempfile
import unittest
from pathlib import Path

from engine import (ConflictError, EventStore, initial_sanctuary_snapshot,
                    resolve_sanctuary_action)


class SanctuaryLabTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "rm09.sqlite3"
        self.store = EventStore(self.db)
        self.snapshot, created = self.store.lab_create("sanctuary", initial_sanctuary_snapshot("sanctuary"))
        self.assertTrue(created)

    def tearDown(self):
        self.tmp.cleanup()

    def apply_action(self, action, revision=1, event_id=None):
        request = {"namespace": "sanctuary", "event_id": event_id or f"sanctuary-{revision}",
                   "revision": revision, "action": action}
        return self.store.lab_commit_once(
            "sanctuary", request,
            lambda before, selected: resolve_sanctuary_action(before, selected))

    def test_autonomous_study_is_persisted_before_result_and_survives_restart(self):
        event, status = self.apply_action("autonomous")
        self.assertEqual(status, "ok")
        self.assertEqual(event["result"]["decision"], "study")
        self.assertTrue(event["result"]["persisted"])
        reopened = EventStore(self.db)
        state = reopened.lab_state("sanctuary")
        self.assertEqual(state["activity"], "study")
        self.assertEqual(state["revision"], 1)

    def test_guide_suggestion_does_not_apply_activity(self):
        event, _ = self.apply_action("guide_suggest")
        state = self.store.lab_state("sanctuary")
        self.assertEqual(event["result"]["suggestion"], "study")
        self.assertFalse(event["result"]["applied"])
        self.assertEqual(state["activity"], "idle")

    def test_identical_retry_is_replay_and_payload_collision_conflicts(self):
        first, _ = self.apply_action("rest")
        replay, status = self.apply_action("rest")
        self.assertEqual(status, "replay")
        self.assertEqual(replay["snapshot"], first["snapshot"])
        with self.assertRaises(ConflictError):
            self.apply_action("study")
        self.assertEqual(self.store.lab_state("sanctuary")["revision"], 1)

    def test_no_needs_or_campaign_mutation_on_activities_and_ambient(self):
        self.apply_action("rest")
        second, _ = self.apply_action("ambient_toggle", revision=2)
        self.assertEqual(second["result"]["ambient"], "night")
        state = self.store.lab_state("sanctuary")
        self.assertFalse(state["campaign_write"])
        self.assertNotIn("needs", state)
        self.assertNotIn("penalty", state)

    def test_walk_is_one_cycle_and_marks_anchor_unverified(self):
        event, _ = self.apply_action("walk")
        self.assertEqual(event["result"]["movement_cycle"], 1)
        self.assertEqual(event["result"]["anchor_status"], "candidate_unverified")
        self.assertFalse(event["result"]["campaign_write"])

    def test_sqlite_write_failure_keeps_previous_state(self):
        with self.store._connection() as db:
            db.execute("CREATE TRIGGER fail_lab_write BEFORE INSERT ON lab_events BEGIN SELECT RAISE(ABORT,'injected'); END")
        with self.assertRaises(sqlite3.IntegrityError):
            self.apply_action("study")
        state = self.store.lab_state("sanctuary")
        self.assertEqual(state["revision"], 0)
        self.assertEqual(state["activity"], "idle")


if __name__ == "__main__":
    unittest.main()
