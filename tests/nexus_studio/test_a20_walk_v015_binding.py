import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


class A20WalkCorrectionBinding(unittest.TestCase):
    def test_exact_correction_is_pinned_as_candidate_for_a20_route(self):
        runtime = json.loads((ROOT / "prototype/runemotion-m01/manifest-mvp-a20-v001.json").read_text())
        walk = runtime["assets"]["tovanWalk"]
        lab = json.loads((ROOT / "prototype/animation-lab/manifest-sprite-first-v001.json").read_text())
        source = next(item for item in lab["clips"] if item["id"] == "walk-clean-v015-request-6")

        self.assertEqual(walk["correction_id"], 6)
        self.assertEqual(walk["revision"], "v015")
        self.assertEqual(walk["path"], "design/characters/ursak/bambu/tovan/qa/walk-clean-v015/walk-clean-v015-atlas.png")
        self.assertEqual(walk["sha256"], "ea1b2d3a521f6e21c1f0bc41913abd07322993fb50540a3930a735a390472b10")
        self.assertEqual(source["sha256"], "7dda4c0c53df1a3cd82ddc531ee9e636d9af0489b69314efe0ecec4606a3d22c")
        self.assertEqual(source["correction_id"], walk["correction_id"])
        self.assertEqual(source["state"], "art_approved_temporal_qa_pending")
        self.assertEqual(walk["dimensions"], [1152, 112])
        self.assertEqual(walk["cell"], [96, 112])
        self.assertEqual(walk["frames"], 12)
        self.assertEqual(walk["frame_ms"], 90)
        self.assertEqual(walk["pivot"], [48, 108])
        self.assertEqual(walk["scale"], 2)
        self.assertEqual(walk["source_status"], "candidate_temporal_perceptual_review_pending")

    def test_player_view_names_the_candidate_without_claiming_final_approval(self):
        app = (ROOT / "tools/nexus-studio/static/app.js").read_text()
        self.assertIn("Tovan caminando · corrección v015 candidata; revisión temporal pendiente", app)
        self.assertIn("Tovan · caminar v015 candidata", app)


if __name__ == "__main__":
    unittest.main()
