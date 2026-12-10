"""MVP-only G01 presentation gate over the existing RM09 bridge/resolver."""
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/nexus-studio"))
from rm09_bridge import RM09Bridge


class G01VisualBinding(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="rb11-g01-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def bridge(self, gate):
        return RM09Bridge(self.root, cli=ROOT / "prototype/runemotion-m01/rm09_cli.py",
                          g01_gate=gate)

    def route_to_c(self, bridge, session):
        out = bridge.start(session, "MVP01")
        self.assertEqual(out["status"], "ok")
        for node in ("U", "G", "C"):
            out = bridge.advance(session, out["snapshot"]["revision"])
            self.assertEqual(out["snapshot"]["node"], node)
        return out

    def test_g01_requires_current_private_visual_gate(self):
        bridge = self.bridge(lambda: False)
        sid = "c" * 40
        self.route_to_c(bridge, sid)
        announcement = bridge.announce(sid)
        self.assertEqual(announcement["presentation"]["choices"], ["A", "B", "O"])
        denied = bridge.submit(sid, "G01")
        self.assertEqual(denied["status"], "rejected")

    def test_g01_commit_applies_effect_and_emits_cue_once(self):
        bridge = self.bridge(lambda: True)
        sid = "d" * 40
        self.route_to_c(bridge, sid)
        announcement = bridge.announce(sid)
        self.assertIn("G01", announcement["presentation"]["choices"])
        committed = bridge.submit(sid, "G01")
        self.assertEqual(committed["status"], "ok")
        self.assertIn("commit_ok", committed["trace"])
        self.assertIn("readback_ok", committed["trace"])
        self.assertTrue(committed["event"]["persisted"])
        self.assertTrue(committed["event"]["storage_receipt_valid"])
        self.assertTrue(committed["event"]["barrier_applied"])
        self.assertTrue(committed["event"]["mitigation_confirmed"])
        self.assertEqual(committed["event"]["damage_applied"], 1)
        self.assertEqual(committed["event"]["cost_applied"], 1)
        self.assertEqual(committed["snapshot"]["reserve"], 0)
        self.assertEqual(committed["presentation"]["played_cues"], ["VFX_G01"])
        resumed = bridge.resume(sid)
        self.assertEqual(resumed["status"], "replay")
        self.assertEqual(resumed["presentation"]["played_cues"], [])
        self.assertEqual(bridge.submit(sid, "G01")["status"], "replay")

    def test_g01_gate_is_ignored_for_historic_fixture(self):
        bridge = self.bridge(lambda: True)
        sid = "e" * 40
        started = bridge.start(sid, "MVP-01")
        self.assertNotIn("G01", started["presentation"]["choices"])


if __name__ == "__main__":
    unittest.main()
