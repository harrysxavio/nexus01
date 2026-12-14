from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/nexus-studio"))
from rm09_bridge import RM09Bridge  # noqa: E402


class A20BattleAcceptance(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="a20-battle-")
        self.data = Path(self.tmp.name)
        self.cli = ROOT / "prototype/runemotion-m01/rm09_cli.py"
        self.bridge = RM09Bridge(self.data, cli=self.cli)
        self.session = "a" * 40

    def tearDown(self):
        self.tmp.cleanup()

    def test_five_pulses_powers_attack_and_restart(self):
        started = self.bridge.battle_start(self.session)
        self.assertEqual(started["status"], "ok")
        self.assertEqual(started["snapshot"]["pulse"], 1)
        self.assertEqual(started["snapshot"]["reserve"], 3)
        self.assertFalse(started["snapshot"]["campaign_write"])
        actions = ["G01", "ATTACK", "ATTACK", "ATTACK", "HEAL"]
        cues = []
        for revision, action in enumerate(actions):
            result = self.bridge.battle_action(self.session, action, revision)
            self.assertEqual(result["status"], "ok", result)
            self.assertIn("commit_ok", result["trace"])
            self.assertIn("readback_ok", result["trace"])
            event = result["event"]
            self.assertTrue(event["persisted"])
            self.assertTrue(event["storage_receipt_valid"])
            self.assertFalse(event["campaign_write"])
            cues.extend(event["body_cues"])
        self.assertIn("HILANDERA_ATTACK", cues)
        self.assertIn("TOVAN_ATTACK", cues)
        self.assertEqual(result["snapshot"]["outcome"], "victory_test")
        self.assertEqual(result["snapshot"]["hilandera_condition"], 0)
        self.assertEqual(result["snapshot"]["reserve"], 0)
        self.assertEqual(result["event"]["healing_applied"], 15)

        restarted = RM09Bridge(self.data, cli=self.cli)
        resumed = restarted.battle_resume(self.session)
        self.assertEqual(resumed["snapshot"], result["snapshot"])
        self.assertEqual(resumed["snapshot"]["revision"], 5)
        self.assertEqual(resumed["presentation"]["body_cues"], [])
        self.assertEqual(resumed["presentation"]["effect_cues"], [])

        replay = restarted.battle_action(self.session, "HEAL", 4)
        self.assertEqual(replay["status"], "replay")
        self.assertEqual(replay["presentation"]["body_cues"], [])
        conflict = restarted.battle_action(self.session, "ATTACK", 4)
        self.assertEqual(conflict["status"], "conflict")

    def test_retreat_is_safe_and_campaign_isolation_holds(self):
        self.bridge.battle_start(self.session)
        result = self.bridge.battle_action(self.session, "RETREAT", 0)
        self.assertEqual(result["snapshot"]["outcome"], "retreat_checkpoint")
        self.assertEqual(result["snapshot"]["stage"], "DONE")
        self.assertFalse(result["event"]["campaign_write"])
        self.assertEqual(result["event"]["damage_to_tovan"], 0)
        self.assertEqual(result["event"]["damage_to_hilandera"], 0)

    def test_same_starting_state_has_distinct_evasion_and_defense_consequences(self):
        self.bridge.battle_start(self.session)
        evade = self.bridge.battle_action(self.session, "EVADE", 0)

        defended_session = "b" * 40
        self.bridge.battle_start(defended_session)
        defend = self.bridge.battle_action(defended_session, "DEFEND", 0)

        self.assertEqual(evade["event"]["raider_action"], "evade")
        self.assertIn("TOVAN_EVADE", evade["event"]["body_cues"])
        self.assertEqual(evade["event"]["damage_to_tovan"], 0)
        self.assertEqual(evade["event"]["damage_to_hilandera"], 0)
        self.assertEqual(defend["event"]["raider_action"], "defend")
        self.assertIn("TOVAN_DEFEND", defend["event"]["body_cues"])
        self.assertEqual(defend["event"]["damage_to_tovan"], 11)
        self.assertEqual(defend["event"]["damage_to_hilandera"], 14)
        self.assertNotEqual(evade["snapshot"]["tovan_condition"], defend["snapshot"]["tovan_condition"])
        self.assertFalse(evade["snapshot"]["campaign_write"])
        self.assertFalse(defend["snapshot"]["campaign_write"])


if __name__ == "__main__":
    unittest.main()
