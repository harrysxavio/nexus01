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


if __name__ == "__main__":
    unittest.main()
