"""Keep real owner corrections discoverable in Animation Lab without promoting them."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]


class AnimationLabCorrections(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((ROOT / "prototype/animation-lab/manifest-sprite-first-v001.json").read_text())
        cls.by_request = {clip.get("correction_id"): clip for clip in cls.manifest["clips"]
                          if clip.get("correction_id") is not None}

    def test_walk_correction_is_available_for_exact_request_review(self):
        clip = self.by_request[6]
        self.assertEqual(clip["version"], "v015")
        self.assertEqual(clip["sha256"], "7dda4c0c53df1a3cd82ddc531ee9e636d9af0489b69314efe0ecec4606a3d22c")
        self.assertEqual(clip["dimensions"], [410, 502])
        self.assertEqual((clip["frames"], clip["duration_ms"]), (12, 1080))
        self.assertEqual(clip["state"], "art_approved_temporal_qa_pending")
        self.assertEqual(clip["issue"], 100)

    def test_rest_correction_is_available_for_exact_request_review(self):
        clip = self.by_request[7]
        self.assertEqual(clip["version"], "v017")
        self.assertEqual(clip["sha256"], "a9a2ff68772cb85c91060f4bf58f20262fe644bae80b15d85132964febb372e2")
        self.assertEqual(clip["dimensions"], [410, 502])
        self.assertEqual((clip["frames"], clip["duration_ms"]), (4, 2920))
        self.assertEqual(clip["frame_delays_ms"], [1200, 220, 200, 1300])
        self.assertEqual(clip["state"], "art_approved_temporal_qa_pending")
        self.assertEqual(clip["issue"], 101)

    def test_correction_ids_are_unique(self):
        self.assertEqual(set(self.by_request), {6, 7})
