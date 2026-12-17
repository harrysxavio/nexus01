"""Recovery regression: expose safe failure stage without touching a live mirror."""
from argparse import Namespace
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import sync_catalog


class SyncRecoveryTests(unittest.TestCase):
    def test_git_fetch_failure_is_actionable_and_not_a_false_success(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            args = Namespace(data_dir=root / "data", drive_mirror=root / "drive",
                             repo=root / "repo", drive_remote="test:private",
                             catalog=root / "catalog.json", thumbnails=root / "thumb",
                             package_catalog=root / "package.json")
            ok = subprocess.CompletedProcess([], 0, stdout="", stderr="")
            failure = subprocess.CalledProcessError(128, ["git", "fetch"],
                                                    stderr="private path or token")
            with patch.object(sync_catalog.subprocess, "run", side_effect=[ok, failure]), \
                 patch.object(sync_catalog, "build") as build:
                outcome = sync_catalog.run(args)
            self.assertEqual(outcome["state"], "failed")
            self.assertEqual(outcome["stage"], "git_fetch")
            self.assertEqual(outcome["return_code"], 128)
            self.assertNotIn("private path", json.dumps(outcome))
            self.assertEqual(json.loads((args.data_dir / "sync-status.json").read_text()), outcome)
            self.assertFalse((args.data_dir / "state" / "drive-verification.json").exists())
            build.assert_not_called()

    def test_timeout_has_explicit_stage(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            args = Namespace(data_dir=root / "data", drive_mirror=root / "drive",
                             repo=root / "repo", drive_remote="test:private",
                             catalog=root / "catalog.json", thumbnails=root / "thumb",
                             package_catalog=root / "package.json")
            with patch.object(sync_catalog.subprocess, "run",
                              side_effect=subprocess.TimeoutExpired(["git", "status"], 15)):
                outcome = sync_catalog.run(args)
            self.assertEqual(outcome["state"], "failed")
            self.assertEqual(outcome["stage"], "git_status")
            self.assertEqual(outcome["failure_class"], "source_timeout")



    def test_live_stage_and_expired_oauth_are_visible_without_private_stderr(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            args = Namespace(data_dir=root / "data", drive_mirror=root / "drive",
                             repo=root / "repo", drive_remote="test:private",
                             catalog=root / "catalog.json", thumbnails=root / "thumb",
                             package_catalog=root / "package.json")
            seen = []
            def command(argv, **kwargs):
                # Read the actual persisted snapshot while a source command runs.
                status = json.loads((args.data_dir / "sync-status.json").read_text())
                seen.append(status["stage"])
                self.assertEqual(status["state"], "running")
                self.assertIn("progress_updated_at", status)
                if argv[0] == "rclone":
                    raise subprocess.CalledProcessError(1, argv, stderr="invalid_grant confidential-token")
                return subprocess.CompletedProcess(argv, 0, stdout="", stderr="")
            with patch.object(sync_catalog.subprocess, "run", side_effect=command), \
                 patch.object(sync_catalog.subprocess, "check_output", return_value="a" * 40), \
                 patch.object(sync_catalog, "build") as build:
                outcome = sync_catalog.run(args)
            self.assertEqual(seen, ["git_status", "git_fetch", "git_checkout", "drive_inventory"])
            self.assertEqual(outcome["failure_class"], "drive_oauth_reauthorization_required")
            self.assertNotIn("confidential-token", json.dumps(outcome))
            self.assertEqual(outcome["drive_processed"], 0)
            self.assertEqual(json.loads((args.data_dir / "sync-status.json").read_text()), outcome)
            build.assert_not_called()

    def test_progress_counters_persist_before_catalog_build(self):
        import hashlib
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            args = Namespace(data_dir=root / "data", drive_mirror=root / "drive",
                             repo=root / "repo", drive_remote="test:private",
                             catalog=root / "catalog.json", thumbnails=root / "thumb",
                             package_catalog=root / "package.json")
            args.drive_mirror.mkdir()
            raw = b"existing verified file"
            (args.drive_mirror / "a.png").write_bytes(raw)
            remote = [{"Path": "a.png", "Size": len(raw),
                       "Hashes": {"md5": hashlib.md5(raw, usedforsecurity=False).hexdigest()}}]
            def command(argv, **kwargs):
                return subprocess.CompletedProcess(argv, 0,
                    stdout=json.dumps(remote) if argv[0] == "rclone" else "", stderr="")
            def check_build(_):
                status = json.loads((args.data_dir / "sync-status.json").read_text())
                self.assertEqual(status["stage"], "catalog_build")
                self.assertEqual(status["drive_processed"], 1)
                self.assertEqual(status["drive_verified"], 1)
                self.assertEqual(status["drive_copied"], 0)
                return {"generated_at": "2026-12-17T00:00:00Z", "github_commit": "a" * 40,
                        "total_records": 1}
            with patch.object(sync_catalog.subprocess, "run", side_effect=command), \
                 patch.object(sync_catalog.subprocess, "check_output", return_value="a" * 40), \
                 patch.object(sync_catalog, "build", side_effect=check_build):
                outcome = sync_catalog.run(args)
            self.assertEqual(outcome["state"], "complete")
            self.assertEqual(outcome["drive_processed"], 1)
            self.assertTrue((args.data_dir / "state" / "drive-verification.json").exists())

if __name__ == "__main__":
    unittest.main()
