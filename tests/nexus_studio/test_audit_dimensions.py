import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools/nexus-studio"))
from audit_dimensions import audit


class ManifestDimensions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.manifest = self.root / "prototype/runemotion-m01/manifest-mvp-a20-v001.json"
        self.manifest.parent.mkdir(parents=True)
        image = self.root / "design/test.png"
        image.parent.mkdir()
        Image.new("RGBA", (12, 4)).save(image)
        raw = image.read_bytes()
        self.spec = dict(path="design/test.png", sha256=hashlib.sha256(raw).hexdigest(),
                         dimensions=[12, 4], bytes=len(raw), approval="approved")
        self.row = dict(source="drive", source_path=self.spec["path"], resource_type="image",
                        sha256=self.spec["sha256"], bytes=len(raw), width_px=12, height_px=4)

    def report(self, **changes):
        self.manifest.write_text(json.dumps({"assets": {"test": self.spec | changes}}))
        catalog = self.root / "catalog.json"
        catalog.write_text(json.dumps({"assets": [self.row]}))
        return audit(catalog, self.root, self.root, self.root)

    def test_exact_binding(self):
        self.assertEqual(self.report()["results"][0]["state"], "PASS")
        for change in (dict(sha256="0"*64), dict(bytes=1), dict(dimensions=[4, 12])):
            self.assertEqual(self.report(**change)["results"][0]["state"], "FAIL")
        self.row["source"] = "github"
        self.assertEqual(self.report()["results"][0]["state"], "NOT_VERIFIED")

    def test_gif_delays_require_exact_sequence(self):
        path = self.root / "design/test.gif"
        Image.new("RGB", (12, 4), "black").save(path, save_all=True,
            append_images=[Image.new("RGB", (12, 4), "white")], duration=[100, 200])
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        self.row.update(source_path="design/test.gif", sha256=digest, bytes=len(raw))
        self.spec.update(path="design/test.gif", sha256=digest, bytes=len(raw), frames=2)
        self.assertEqual(self.report()["results"][0]["state"], "NOT_VERIFIED")
        self.assertEqual(self.report(frame_delays_ms=[100, 200])["results"][0]["state"], "PASS")
        self.assertEqual(self.report(frame_delays_ms=[200, 100])["results"][0]["state"], "FAIL")

    def test_atlas(self):
        self.spec.update(cell=[4, 4], frames=3, pivot=[2, 3])
        self.assertEqual(self.report()["results"][0]["state"], "NOT_VERIFIED")
        self.spec.update(sequence=[0, 1, 2, 1], delays_ms=[20]*4)
        result = self.report()["results"][0]
        self.assertEqual(result["state"], "PASS")
        self.assertEqual(result["atlas"]["cells"], 3)
        self.assertNotIn("approval", result)
        for change in (dict(grid=[2, 1]), dict(pivot=[9, 3]), dict(delays_ms=[20]), dict(duration_ms=99)):
            self.assertEqual(self.report(**change)["results"][0]["state"], "FAIL")

    def test_private_separate(self):
        path = self.root / "mvp-assets/test.png"
        path.parent.mkdir()
        path.write_bytes((self.root / self.spec["path"]).read_bytes())
        report = self.report(path="mvp-assets/test.png")
        self.assertEqual(report["private_mvp"][0]["state"], "PASS")
        self.assertEqual(report["image_count"], 1)
        self.assertEqual(report["counts"]["NOT_VERIFIED"], 1)

    def test_private_path_must_stay_in_asset_directory(self):
        report = self.report(path="mvp-assets/../design/test.png")
        self.assertEqual(report["private_mvp"][0]["state"], "NOT_VERIFIED")
        self.assertIsNone(report["private_mvp"][0]["sha_actual"])

    def test_unindexed_path_is_reported(self):
        report = self.report(path="design/other.png")
        self.assertEqual(report["unindexed"][0]["state"], "NOT_VERIFIED")
        self.assertEqual(report["results"][0]["state"], "NOT_VERIFIED")
