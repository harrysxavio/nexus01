"""A01 lab acceptance over the existing RM09 CLI and bridge."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "prototype/runemotion-m01/rm09_cli.py"
sys.path.insert(0, str(ROOT / "tools/nexus-studio"))
from rm09_bridge import RM09Bridge


class A01Lab(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="rb11-a01-")
        self.addCleanup(self.temp.cleanup)
        self.bridge = RM09Bridge(Path(self.temp.name), cli=CLI)
        self.session = "a" * 40

    def test_full_guarded_path_persists_and_resumes_without_campaign(self):
        started = self.bridge.a01_start(self.session)
        self.assertEqual(started["status"], "ok")
        self.assertIn("readback_ok", started["trace"])
        self.assertEqual(started["snapshot"]["campaign_write"], False)
        first = self.bridge.a01_action(self.session, "ask_private", 0)
        self.assertEqual(first["status"], "ok")
        self.assertEqual(first["snapshot"]["facts"], ["letters_maela_testimony"])
        resumed = self.bridge.a01_resume(self.session)
        self.assertEqual(resumed["snapshot"]["stage"], "S02")
        self.assertIn("letters_maela_testimony", resumed["snapshot"]["facts"])
        guarded = self.bridge.a01_action(self.session, "guard_closed", 1)
        self.assertEqual(guarded["snapshot"]["decision"], "letters_guarded")
        self.assertFalse(guarded["event"]["npc_consent_inferred"])
        closed = self.bridge.a01_action(self.session, "close", 2)
        self.assertTrue(closed["snapshot"]["finished"])
        self.assertEqual(closed["snapshot"]["chronicle"], ["letters_guarded"])
        self.assertFalse(closed["snapshot"]["campaign_write"])
        self.assertEqual(self.bridge.a01_resume(self.session)["snapshot"], closed["snapshot"])

    def test_same_event_id_different_payload_is_rejected_across_process_restart(self):
        self.bridge.a01_start(self.session)
        common = [sys.executable, str(CLI), "--db", str(self.bridge.database_for(self.session)), "a01-act",
                  "--event-id", "a01-1", "--revision", "1"]
        first = subprocess.run([*common, "--action", "ask_private"], text=True, capture_output=True, check=True)
        self.assertEqual(json.loads(first.stdout)["status"], "ok")
        conflict = subprocess.run([*common, "--action", "observe"], text=True, capture_output=True, check=True)
        self.assertEqual(json.loads(conflict.stdout)["status"], "conflict")
        resumed = self.bridge.a01_resume(self.session)
        self.assertEqual(resumed["snapshot"]["facts"], ["letters_maela_testimony"])
        self.assertFalse(resumed["snapshot"]["campaign_write"])


if __name__ == "__main__":
    unittest.main()
