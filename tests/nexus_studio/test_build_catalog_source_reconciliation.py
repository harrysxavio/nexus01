from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/nexus-studio"))

from build_catalog import build, EXPLICIT_OWNER_REFERENCE_SHA256


class CatalogSourceReconciliationTests(unittest.TestCase):
    def test_unlisted_mirror_copy_stays_visible_but_is_not_misreported_as_drive(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            repo = root / "repo"
            repo.mkdir()
            (repo / "README.md").write_text("fixture repository\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "init", "--quiet"], check=True)
            subprocess.run(["git", "-C", str(repo), "add", "README.md"], check=True)
            subprocess.run(["git", "-C", str(repo), "-c", "user.name=Test", "-c",
                            "user.email=test@example.invalid", "commit", "--quiet", "-m", "fixture"], check=True)

            mirror = root / "drive-mirror"
            (mirror / "design").mkdir(parents=True)
            (mirror / "design/remote.txt").write_text("remote source", encoding="utf-8")
            (mirror / "design/local-only.txt").write_text("retained local source", encoding="utf-8")
            (mirror / "design/ux").mkdir()
            reference_rel = "design/ux/RB_WATCH_DIALOGUE_MAELA_REFERENCE_APPROVED_v001.png"
            (mirror / reference_rel).write_bytes(b"approved composition reference")
            output = root / "catalog/catalog.json"
            thumbnails = root / "catalog/thumbnails"
            args = argparse.Namespace(
                repo=repo,
                drive_mirror=mirror,
                output=output,
                thumbnails=thumbnails,
                package_catalog=None,
                package_root=None,
                generate_thumbnails=False,
                remote_paths={"design/remote.txt"},
            )
            fixture_sha = hashlib.sha256(b"approved composition reference").hexdigest()
            with patch.dict(EXPLICIT_OWNER_REFERENCE_SHA256, {reference_rel: fixture_sha}):
                summary = build(args)

            catalog = json.loads(output.read_text(encoding="utf-8"))
            records = {record["source_path"]: record for record in catalog["assets"]}
            local = records["design/local-only.txt"]
            remote = records["design/remote.txt"]
            self.assertEqual(local["source"], "local")
            self.assertEqual(local["id"], hashlib.sha256(b"drive\0design/local-only.txt").hexdigest())
            self.assertEqual(remote["source"], "drive")
            self.assertEqual(summary["drive_files"], 1)
            self.assertEqual(summary["local_files"], 2)
            reference = records[reference_rel]
            self.assertEqual(reference["status"], "Aprobado")
            self.assertIn("Issue #176", reference["status_note"])
            self.assertIn("no es arte runtime", reference["status_note"])

            delivery = json.loads((output.parent / "delivery-index.json").read_text(encoding="utf-8"))
            local_receipt = next(item for item in delivery["records"]
                                 if item["record_id"] == local["id"])
            self.assertEqual(local_receipt["artifacts"][0]["store"], "server_private")
            reference_receipt = next(item for item in delivery["records"]
                                     if item["record_id"] == reference["id"])
            self.assertEqual(reference_receipt["artifacts"][0]["store"], "server_private")
            self.assertEqual(reference_receipt["approval"], {
                "state": "approved", "scope": "reference", "authority": None, "evidence": []})

            # A replacement at the same path keeps its ID, not the approval.
            (mirror / reference_rel).write_bytes(b"replacement composition")
            with patch.dict(EXPLICIT_OWNER_REFERENCE_SHA256, {reference_rel: fixture_sha}):
                build(args)
            updated = next(r for r in json.loads(output.read_text())["assets"]
                           if r["source_path"] == reference_rel)
            self.assertEqual(updated["id"], reference["id"])
            self.assertNotEqual(updated["status"], "Aprobado")


if __name__ == "__main__":
    unittest.main()
