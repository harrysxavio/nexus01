import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine import ConflictError, EventStore, PersistenceError, project_reference
from rm09_cli import fixture_result, initial_snapshot


class RM09StoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db = Path(self.temp.name) / "rm09.sqlite3"
        self.store = EventStore(self.db)
        self.snapshot, created = self.store.create(initial_snapshot("RM09_A"))
        self.assertTrue(created)

    def request(self, **changes):
        req = {"encounter_id": self.snapshot["encounter_id"], "phase_id": "A20.S04",
               "event_id": "evt-1", "revision": 1, "fixture_id": "RM09_A", "intervention": "O"}
        req.update(changes)
        return req

    def test_fixture_resolver_uses_locked_actual_action(self):
        for fixture, expected in (("RM09_A", "evade"), ("RM09_B", "defend")):
            snap = initial_snapshot(fixture)
            request = self.request(fixture_id=fixture, intervention="A")
            value = fixture_result(snap, request)
            self.assertEqual(value["resolved_action"], expected)
            self.assertFalse(value["persisted"])
            self.assertFalse(value["storage_receipt_valid"])
            self.assertFalse(value["campaign_write"])

    def test_commit_readback_and_replay_do_not_resolve_twice(self):
        calls = []
        def resolve():
            calls.append("resolve")
            return fixture_result(self.snapshot, self.request())
        event, status, trace = self.store.commit_once(self.request(), resolve, self.snapshot)
        self.assertEqual(status, "ok")
        self.assertEqual(trace, ["transaction_begin", "resolve_start", "commit_ok", "readback_ok"])
        self.assertTrue(event["result"]["persisted"])
        self.assertTrue(event["result"]["storage_receipt_valid"])
        replay, status, trace = self.store.commit_once(self.request(), resolve, self.snapshot)
        self.assertEqual(status, "replay")
        self.assertNotIn("resolve_start", trace)
        self.assertNotIn("commit_ok", trace)
        self.assertEqual(len(calls), 1)
        self.assertEqual(replay, event)

    def test_changed_payload_is_rejected_without_overwrite(self):
        first = self.request()
        self.store.commit_once(first, lambda: fixture_result(self.snapshot, first), self.snapshot)
        changed = self.request(intervention="B")
        with self.assertRaises(ConflictError):
            self.store.commit_once(changed, lambda: self.fail("resolver must not run"), self.snapshot)
        self.assertEqual(self.store.count(), (1, 1))

    def test_precommit_failure_rolls_back_and_allows_same_request_retry(self):
        failing = EventStore(self.db, fail_before_commit=True)
        req = self.request()
        with self.assertRaises(PersistenceError):
            failing.commit_once(req, lambda: fixture_result(self.snapshot, req), self.snapshot)
        self.assertEqual(self.store.count(), (1, 0))
        result, status, _ = self.store.commit_once(
            req, lambda: fixture_result(self.snapshot, req), self.snapshot)
        self.assertEqual(status, "ok")
        self.assertTrue(result["result"]["storage_receipt_valid"])

    def test_reference_projector_is_read_only_and_fail_closed(self):
        before = self.store.count()
        pre = project_reference({"stage": "PRE_DECISION", "persisted": False,
                                 "enemy_active": True, "threat_announced": True,
                                 "ordinary_cover_valid": True, "ordinary_defense_valid": True})
        self.assertEqual(pre["choices"], ["A", "B", "O"])
        failed = project_reference({"stage": "POST_COMMIT", "persisted": False,
                                    "storage_receipt_valid": True})
        self.assertEqual(failed["boundary"], "TECH_CHECKPOINT")
        self.assertIsNone(failed["result"])
        self.assertEqual(self.store.count(), before)


if __name__ == "__main__":
    unittest.main()
