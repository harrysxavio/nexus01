import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine import (
    ConflictError,
    EventStore,
    PersistenceError,
    announcement,
    commit_and_present,
    resolve_fixture,
    technical_pause,
)


class OfflineRM09Tests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = EventStore(Path(self.temp.name) / "state.sqlite3")

    def tearDown(self):
        self.temp.cleanup()

    def test_announcement_is_indefinite_nonmutating_and_hides_g01(self):
        state = announcement()
        self.assertEqual(state["hold"], "indefinite")
        self.assertIsNone(state["timer"])
        self.assertEqual(state["damage_applied"], 0)
        self.assertEqual(state["cost_applied"], 0)
        self.assertFalse(state["G01_visible"])

    def test_A_B_O_fixtures_resolve_only_authoritative_fixture_results(self):
        expected = {"A": "EVADE_OK", "B": "DEFEND_OK_NO_COUNTER", "O": "EVADE_OK"}
        for choice, result_id in expected.items():
            with self.subTest(choice=choice):
                payload, result = resolve_fixture(choice)
                self.assertEqual(result["result_id"], result_id)
                self.assertEqual(payload["intervention"], choice)
                self.assertTrue(payload["fixture_namespace_only"])
                self.assertTrue(result["fixture_only"])
                self.assertFalse(result["campaign_write"])
                self.assertEqual(result["cost_applied"], 0)

    def test_commit_receipt_precedes_fallback_presentation(self):
        shown = commit_and_present(self.store, "A")
        self.assertTrue(shown.newly_committed)
        self.assertFalse(shown.animation_used)
        self.assertIn("fallback", shown.result)
        self.assertEqual(self.store.count(), 1)
        replay = commit_and_present(self.store, "A")
        self.assertFalse(replay.newly_committed)
        self.assertEqual(self.store.count(), 1)

    def test_resume_is_read_only_and_conflicting_payload_is_rejected(self):
        payload, result = resolve_fixture("A")
        saved, inserted = self.store.commit_once(payload, result)
        self.assertTrue(inserted)
        loaded = self.store.get({k: payload[k] for k in ("encounter_id", "phase_id", "event_id")})
        self.assertEqual(loaded["result"], saved)
        changed = dict(payload, revision="different-revision")
        with self.assertRaises(ConflictError):
            self.store.commit_once(changed, result)
        self.assertEqual(self.store.count(), 1)

    def test_failed_storage_has_technical_pause_and_no_event(self):
        failing = EventStore(Path(self.temp.name) / "fail.sqlite3", fail_writes=True)
        with self.assertRaises(PersistenceError):
            commit_and_present(failing, "B")
        self.assertEqual(failing.count(), 0)
        pause = technical_pause("fixture storage failure")
        self.assertEqual(pause["boundary"], "TECH_CHECKPOINT")
        self.assertFalse(pause["present_consequence"])
        self.assertFalse(pause["campaign_write"])

    def test_resume_across_store_reopen_preserves_event_and_receipt(self):
        payload, result = resolve_fixture("O")
        self.store.commit_once(payload, result)
        reopened = EventStore(Path(self.temp.name) / "state.sqlite3")
        item = reopened.get({k: payload[k] for k in ("encounter_id", "phase_id", "event_id")})
        self.assertIsNotNone(item)
        self.assertTrue(item["receipt_sha256"])
        self.assertEqual(reopened.count(), 1)


if __name__ == "__main__":
    unittest.main()
