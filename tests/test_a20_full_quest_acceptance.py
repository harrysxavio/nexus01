from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "prototype/runemotion-m01"))
from engine import (ConflictError, EventStore, initial_a20_quest_snapshot,
                    project_a20_quest, resolve_a20_quest_action)


class A20FullQuestAcceptance(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="a20-full-quest-")
        self.store = EventStore(Path(self.temp.name) / "quest.sqlite3")
        self.namespace = "a20_quest"
        self.snapshot, created = self.store.lab_create(
            self.namespace, initial_a20_quest_snapshot(self.namespace))
        self.assertTrue(created)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def act(self, action: str, event_id: str | None = None) -> dict:
        before = self.store.lab_state(self.namespace)
        request = {"namespace": self.namespace,
                   "event_id": event_id or f"event-{before['revision'] + 1}",
                   "revision": before["revision"] + 1, "action": action}
        event, status = self.store.lab_commit_once(
            self.namespace, request,
            lambda snapshot, value: resolve_a20_quest_action(snapshot, value))
        self.assertEqual(status, "ok")
        self.assertTrue(event["result"]["campaign_write"] is False)
        self.assertEqual(event["snapshot"]["revision"], request["revision"])
        self.snapshot = event["snapshot"]
        return event["result"]

    def enter_camera(self, *, fen: bool) -> None:
        self.act("inspect_thread")
        self.act("ask_edris")
        self.act("enter_gallery")
        self.act("examine_mark")
        if fen:
            self.act("respond_fen")
        self.act("advance_camera")
        self.assertEqual(self.snapshot["scene_id"], "A20.S03")

    def test_victory_rescue_and_epilogue_are_one_persistent_session(self) -> None:
        self.enter_camera(fen=True)
        self.act("engage")
        expected_health = 100
        for pulse, action in enumerate(("ATTACK", "ATTACK", "ATTACK", "G01", "ATTACK"), 1):
            result = self.act(action)
            battle = self.snapshot["battle"]
            self.assertEqual(battle["pulse"], min(pulse + 1, 5))
            self.assertEqual(self.snapshot["tovan_condition"], battle["tovan_condition"])
            self.assertEqual(self.snapshot["reserve"], battle["reserve"])
            if action == "G01":
                self.assertEqual(result["cost_applied"], 1)
        self.assertEqual(self.snapshot["scene_id"], "A20.S09A")
        self.assertEqual(self.snapshot["stage"], "RESCUE")
        self.assertEqual(self.snapshot["hilandera_condition"], 0)
        self.assertEqual(self.snapshot["fen_status"], "localized")
        self.act("rescue_fen")
        self.assertEqual(self.snapshot["fen_status"], "safe")
        self.act("return_entry")
        self.assertEqual((self.snapshot["scene_id"], self.snapshot["location"]), ("A20.END", "E"))
        self.assertFalse(self.snapshot["finished"])
        self.act("close_epilogue")
        self.assertTrue(self.snapshot["finished"])
        self.assertFalse(self.snapshot["campaign_write"])
        self.assertEqual(project_a20_quest(self.store.lab_state(self.namespace))["choices"], [])
        self.assertEqual(self.store.lab_state(self.namespace), self.snapshot)

    def test_escape_ending_is_available_without_claiming_boss_defeat(self) -> None:
        self.enter_camera(fen=False)
        self.act("engage")
        for action in ("ATTACK", "ATTACK", "ATTACK", "ATTACK"):
            self.act(action)
        self.act("EVADE")
        self.assertEqual(self.snapshot["stage"], "ENDING")
        self.assertEqual(self.snapshot["scene_id"], "A20.S09C")
        self.assertGreater(self.snapshot["hilandera_condition"], 0)
        self.assertEqual(self.snapshot["ending"], "escaped")
        self.act("close_epilogue")
        self.assertEqual(self.snapshot["scene_id"], "A20.END")

    def test_driven_off_ending_does_not_claim_a_defeat(self) -> None:
        self.enter_camera(fen=False)
        self.act("engage")
        for action in ("ATTACK", "ATTACK", "ATTACK", "ATTACK", "OBSERVE"):
            self.act(action)
        self.assertEqual(self.snapshot["scene_id"], "A20.S09B")
        self.assertEqual(self.snapshot["ending"], "driven_off")
        self.assertGreater(self.snapshot["hilandera_condition"], 0)
        self.act("return_entry")
        self.act("close_epilogue")
        self.assertEqual(self.snapshot["scene_id"], "A20.END")

    def test_retreat_reaches_checkpoint_without_resetting_combat_state(self) -> None:
        self.enter_camera(fen=False)
        self.act("engage")
        before = dict(self.snapshot["battle"])
        self.act("RETREAT")
        self.assertEqual(self.snapshot["scene_id"], "A20.S10")
        self.assertEqual(self.snapshot["battle"]["tovan_condition"], before["tovan_condition"])
        self.act("recover_checkpoint")
        self.assertEqual(self.snapshot["scene_id"], "A20.S09D")
        self.act("close_epilogue")
        self.act("close_epilogue")
        self.assertTrue(self.snapshot["finished"])

    def test_defer_at_entry_is_a_complete_noncombat_outcome(self) -> None:
        self.act("defer_entry")
        self.assertEqual(self.snapshot["scene_id"], "A20.S09D")
        self.act("close_epilogue")
        self.assertEqual(self.snapshot["scene_id"], "A20.END")
        self.act("close_epilogue")
        self.assertTrue(self.snapshot["finished"])

    def test_idempotent_replay_and_payload_conflict(self) -> None:
        request = {"namespace": self.namespace, "event_id": "fixed", "revision": 1,
                   "action": "inspect_thread"}
        reducer = lambda snapshot, value: resolve_a20_quest_action(snapshot, value)
        first, status = self.store.lab_commit_once(self.namespace, request, reducer)
        self.assertEqual(status, "ok")
        again, status = self.store.lab_commit_once(self.namespace, request, reducer)
        self.assertEqual(status, "replay")
        self.assertEqual(again["result"], first["result"])
        with self.assertRaises(ConflictError):
            self.store.lab_commit_once(self.namespace, {**request, "action": "ask_edris"}, reducer)


if __name__ == "__main__":
    unittest.main()
