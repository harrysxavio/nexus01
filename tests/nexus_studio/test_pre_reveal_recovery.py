"""Focused regression tests for recovery #346; no live Drive or owner DB writes."""
from copy import deepcopy
from types import SimpleNamespace
import unittest

from app import StudioApplication


class PreRevealGateTests(unittest.TestCase):
    def setUp(self):
        self.meta = {"asset_id": "watch", "master_asset_id": "master",
                     "sha256": "a" * 64, "master_sha256": "b" * 64,
                     "revision": "v001", "master_path": "master.png",
                     "available": True, "visual_lock": "PASS"}
        self.assets = {key: {"id": key, "version": "v001",
                             "sha256": self.meta[hash_key]}
                       for key, hash_key in (("watch", "sha256"), ("master", "master_sha256"))}
        self.events = {"master": [{"artifact_sha256": self.meta["master_sha256"],
                                    "revision": "v001", "scope": "art",
                                    "decision": "approved", "created_at": "2026-12-16T00:20:03Z",
                                    "id": 35}]}
        self.correction_events = {}
        self.master_received = True

    def run_gate(self):
        # Exercise the production method directly; only external I/O is replaced.
        fake = SimpleNamespace(
            asset=lambda asset_id: self.assets.get(asset_id),
            decisions=lambda asset_id, limit: self.events.get(asset_id, []),
            corrections=lambda asset_id, limit: self.correction_events.get(asset_id, []),
            mvp_source_path=lambda asset: self.meta["master_path"] if self.master_received else None,
        )
        meta = deepcopy(self.meta)
        StudioApplication.resolve_pre_reveal_gate(fake, meta)
        return meta

    def test_approved_exact_master_and_verified_watch_export(self):
        result = self.run_gate()
        self.assertTrue(result["owner_art_approved"])
        self.assertEqual(result["presentation_gate"], "eligible")

    def test_missing_watch_export(self):
        self.meta["available"] = False
        self.assertFalse(self.run_gate()["owner_art_approved"])

    def test_missing_master_receipt(self):
        self.master_received = False
        self.assertEqual(self.run_gate()["presentation_gate"], "master_receipt_missing")

    def test_wrong_master_identity(self):
        self.assets["master"]["sha256"] = "c" * 64
        self.assertFalse(self.run_gate()["owner_art_approved"])

    def test_wrong_version(self):
        self.events["master"][0]["revision"] = "v002"
        self.assertFalse(self.run_gate()["owner_art_approved"])

    def test_visual_lock_not_passed(self):
        self.meta["visual_lock"] = "NOT_VERIFIED"
        self.assertFalse(self.run_gate()["owner_art_approved"])

    def test_newer_correction_on_derivative_blocks(self):
        self.correction_events["watch"] = [{"artifact_sha256": self.meta["sha256"],
            "revision": "v001", "created_at": "2026-12-16T01:00:00Z", "id": 36}]
        self.assertFalse(self.run_gate()["owner_art_approved"])

    def test_direct_exact_watch_approval(self):
        self.events = {"watch": [{**self.events["master"][0],
                                  "artifact_sha256": self.meta["sha256"]}]}
        self.master_received = False
        self.assertTrue(self.run_gate()["owner_art_approved"])


if __name__ == "__main__":
    unittest.main()
