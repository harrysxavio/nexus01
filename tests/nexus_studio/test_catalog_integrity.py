"""Regression coverage for catalogue identity and incomplete transfer exclusion."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from build_catalog import build


class CatalogIntegrityTests(unittest.TestCase):
    def test_manifest_state_is_bound_to_bytes_and_partial_files_stay_out(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            repo, drive, out = root / "repo", root / "drive", root / "out"
            (repo / "design").mkdir(parents=True)
            (drive / "design").mkdir(parents=True)
            original = b"approved original"
            changed = b"unapproved replacement"
            digest = hashlib.sha256(original).hexdigest()
            paths = {"exact.png": original, "changed.png": changed,
                     "unbound.png": original, "conflict.png": original}
            for name, data in paths.items():
                (drive / "design" / name).write_bytes(data)
            # A killed transfer can leave this file behind; never index it.
            (drive / "design" / (".unfinished.png.rb11-" + "a" * 32 + ".part")).write_bytes(b"partial")
            records = [{"path": "design/" + name,
                        "state": "approved_art_reference_not_animation",
                        **({"sha256": digest} if name != "unbound.png" else {})}
                       for name in paths]
            records.append({"path": "design/conflict.png", "sha256": digest,
                            "state": "QA_BLOCKED_LOCAL_REPAIR_REQUIRED"})
            (repo / "design/manifest.json").write_text(json.dumps(records))
            subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)
            subprocess.run(["git", "-C", str(repo), "add", "design/manifest.json"], check=True)
            subprocess.run(["git", "-C", str(repo), "-c", "user.name=Test", "-c",
                            "user.email=test@example.invalid", "commit", "-qm", "fixture"], check=True)
            args = argparse.Namespace(repo=repo, drive_mirror=drive,
                output=out / "catalog.json", thumbnails=out / "thumbs",
                package_catalog=None, package_root=None, generate_thumbnails=False)
            build(args)
            catalog = json.loads(args.output.read_text())
            rows = {r["name"]: r for r in catalog["assets"] if r["source"] == "drive"}
            self.assertEqual(set(rows), set(paths))
            self.assertEqual(rows["exact.png"]["status"], "Aprobado")
            self.assertEqual(rows["changed.png"]["status"], "Sin clasificación confirmada")
            self.assertEqual(rows["unbound.png"]["status"], "Sin clasificación confirmada")
            self.assertEqual(rows["conflict.png"]["status"], "Bloqueado")
            # The stable ID remains identical after a file is replaced; its
            # approval does not. This also exercises previous catalogue reuse.
            old_id = rows["exact.png"]["id"]
            (drive / "design/exact.png").write_bytes(changed)
            build(args)
            replacement = next(r for r in json.loads(args.output.read_text())["assets"]
                               if r["source"] == "drive" and r["name"] == "exact.png")
            self.assertEqual(replacement["id"], old_id)
            self.assertEqual(replacement["status"], "Sin clasificación confirmada")

    def test_private_package_metadata_does_not_transfer_to_drive_alias(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            repo, drive, package, out = (root / n for n in ("repo", "drive", "package", "out"))
            for folder in (repo, drive, package):
                folder.mkdir()
            raw = b"same exact content, separate resource identity"
            digest = hashlib.sha256(raw).hexdigest()
            (drive / "alias.png").write_bytes(raw)
            (package / "original.png").write_bytes(raw)
            (repo / "README.md").write_text("fixture")
            subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)
            subprocess.run(["git", "-C", str(repo), "add", "README.md"], check=True)
            subprocess.run(["git", "-C", str(repo), "-c", "user.name=Test", "-c",
                            "user.email=test@example.invalid", "commit", "-qm", "fixture"], check=True)
            package_catalog = package / "catalog.json"
            package_catalog.write_text(json.dumps({"assets": [{"file": "original.png",
                "filename": "original.png", "sha256": digest, "status": "Aprobado",
                "label": "Private review", "dimensions": [1, 1], "frames": 1}]}))
            args = argparse.Namespace(repo=repo, drive_mirror=drive,
                output=out / "catalog.json", thumbnails=out / "thumbs",
                package_catalog=package_catalog, package_root=package, generate_thumbnails=False)
            build(args)
            rows = {r["source"]: r for r in json.loads(args.output.read_text())["assets"]}
            self.assertEqual(rows["package"]["status"], "Aprobado")
            self.assertEqual(rows["drive"]["status"], "Sin clasificación confirmada")
            self.assertEqual(rows["drive"]["name"], "alias.png")
            self.assertNotEqual(rows["drive"]["id"], rows["package"]["id"])


if __name__ == "__main__":
    unittest.main()
