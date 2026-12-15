from __future__ import annotations

import sys
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "prototype/runemotion-m01"))
from engine import (ConflictError, PersistenceError, EventStore, initial_a20_quest_snapshot,
                    project_a20_quest, resolve_a20_quest_action,
                    initial_a20_battle_snapshot, resolve_a20_battle_action)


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

    def test_discoveries_report_only_new_facts_and_epilogue_delta(self) -> None:
        # Owner progression contract: a new event is not a new discovery if
        # the same fact already exists. Replay the *verb* with a fresh ID.
        for action, fact in (("inspect_thread", "a20_thread_warning_seen"),
                             ("ask_edris", "a20_exit_reference_known")):
            with self.subTest(action=action):
                first = self.act(action)
                self.assertEqual(first["facts_added"], [fact])
                again = self.act(action)
                self.assertEqual(self.snapshot["facts"].count(fact), 1)
                self.assertEqual(again["facts_added"], [], "repeated discovery announced as new")
        self.act("enter_gallery")
        for action, fact in (("examine_mark", "a20_gallery_reference_seen"),
                             ("respond_fen", "a20_fen_contact")):
            with self.subTest(action=action):
                self.assertEqual(self.act(action)["facts_added"], [fact])
                again = self.act(action)
                self.assertEqual(self.snapshot["facts"].count(fact), 1)
                self.assertEqual(again["facts_added"], [])
        self.act("return_entry")
        self.assertEqual(self.snapshot["scene_id"], "A20.S09D")
        event = self.act("close_epilogue")
        self.assertEqual(event["facts_added"], ["a20_seen"])
        self.assertEqual(self.snapshot["facts"].count("a20_seen"), 1)
        self.assertEqual(self.act("close_epilogue")["facts_added"], [])
        self.assertTrue(self.snapshot["finished"])

    def test_quest_combat_receipt_rollback_and_reopen(self) -> None:
        # A real SQLite fault after snapshot update, before event insert.
        # No fixture reducer or production DB is used.
        self.enter_camera(fen=True)
        self.act("engage")
        before = self.store.lab_state(self.namespace)
        path = Path(self.temp.name) / "quest.sqlite3"
        req = {"namespace": self.namespace, "event_id": "qa-g01",
               "revision": before["revision"] + 1, "action": "G01"}
        with sqlite3.connect(path) as db:
            db.execute("CREATE TRIGGER qa_abort BEFORE INSERT ON lab_events "
                       "WHEN NEW.event_id='qa-g01' BEGIN SELECT RAISE(ABORT,'qa'); END")
            count = db.execute("SELECT count(*) FROM lab_events").fetchone()[0]
        with self.assertRaises((sqlite3.Error, PersistenceError)):
            self.store.lab_commit_once(self.namespace, req, resolve_a20_quest_action)
        self.assertEqual(self.store.lab_state(self.namespace), before)
        with sqlite3.connect(path) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM lab_events").fetchone()[0], count)
            db.execute("DROP TRIGGER qa_abort")
        event, status = self.store.lab_commit_once(self.namespace, req, resolve_a20_quest_action)
        self.assertEqual(status, "ok")
        self.assertEqual(event["snapshot"]["reserve"], before["reserve"] - 1)
        self.assertEqual(event["result"]["cost_applied"], 1)
        reopened = EventStore(path)
        self.assertEqual(reopened.lab_state(self.namespace), event["snapshot"])
        replay, status = reopened.lab_commit_once(self.namespace, req, resolve_a20_quest_action)
        self.assertEqual(status, "replay")
        self.assertEqual(replay, event)
        with sqlite3.connect(path) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM lab_events").fetchone()[0], count + 1)
            # A contradictory nested outcome is not valid just because the
            # request SHA and snapshot still match.
            raw = db.execute("SELECT result_json FROM lab_events WHERE event_id='qa-g01'").fetchone()[0]
            broken = json.loads(raw)
            broken["cost_applied"] = 0
            broken["battle_event"]["cost_applied"] = 0
            db.execute("UPDATE lab_events SET result_json=? WHERE event_id='qa-g01'", (json.dumps(broken),))
        with self.assertRaises(PersistenceError):
            reopened.lab_state(self.namespace)
        with self.assertRaises(PersistenceError):
            reopened.lab_commit_once(self.namespace, req, resolve_a20_quest_action)
        with sqlite3.connect(path) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM lab_events").fetchone()[0], count + 1)

    def test_applied_combat_damage_matches_actual_condition_delta(self) -> None:
        # The earlier G01 path does not overshoot the remaining boss condition.
        # The five-strike path reproduces the real overkill on the final pulse.
        # Both use independent SQLite sessions, not fabricated snapshots.
        for label, actions in (("barrier", ("ATTACK", "ATTACK", "ATTACK", "G01", "ATTACK")),
                               ("overkill", ("ATTACK",) * 5)):
            self.store = EventStore(Path(self.temp.name) / f"damage-{label}.sqlite3")
            self.snapshot, created = self.store.lab_create(
                self.namespace, initial_a20_quest_snapshot(self.namespace))
            self.assertTrue(created)
            self.enter_camera(fen=False)
            self.act("engage")
            for action in actions:
                before = self.store.lab_state(self.namespace)
                event = self.act(action)
                after = self.snapshot
                battle_event = event["battle_event"]
                with self.subTest(route=label, action=action, pulse=battle_event["pulse"]):
                    self.assertEqual(event["damage_to_hilandera"],
                                     before["hilandera_condition"] - after["hilandera_condition"])
                    healed = battle_event["healing_applied"]
                    self.assertEqual(event["damage_to_tovan"],
                                     before["tovan_condition"] + healed - after["tovan_condition"])
                    self.assertEqual(event["cost_applied"], before["reserve"] - after["reserve"])
            self.assertEqual(self.snapshot["hilandera_condition"], 0)

    def test_a20_ruleset_upgrade_preserves_legacy_receipts(self) -> None:
        # Fix result metadata only for new v002 sessions. A v001 receipt must
        # remain reproducible, not be silently rewritten or rejected.
        for namespace, constructor, reducer, prefix, initial_actions in (
                ("a20_quest", initial_a20_quest_snapshot, resolve_a20_quest_action,
                 "A20_QUEST_PROTOTYPE_", ("inspect_thread", "inspect_thread",
                 "enter_gallery", "advance_camera", "engage")),
                ("a20_battle", initial_a20_battle_snapshot, resolve_a20_battle_action,
                 "A20_BATTLE_PROTOTYPE_", ())):
            for version in ("001", "002"):
                with self.subTest(namespace=namespace, version=version):
                    path = Path(self.temp.name) / f"{namespace}-{version}.sqlite3"
                    store = EventStore(path)
                    seed = (constructor(namespace, ruleset=prefix + "001")
                            if version == "001" else constructor(namespace))
                    self.assertEqual(seed["ruleset"], prefix + version)
                    store.lab_create(namespace, seed)
                    for action in (*initial_actions, *("ATTACK",) * 5):
                        before = store.lab_state(namespace)
                        req = {"namespace": namespace, "event_id": f"qa-{before['revision']+1}",
                               "revision": before["revision"]+1, "action": action}
                        receipt, status = store.lab_commit_once(namespace, req, reducer)
                        self.assertEqual(status, "ok")
                        self.assertEqual(receipt["snapshot"]["ruleset"], prefix + version)
                        if namespace == "a20_quest" and action == "inspect_thread":
                            expected = (["a20_thread_warning_seen"] if version == "001" or
                                        before["revision"] == 0 else [])
                            self.assertEqual(receipt["result"]["facts_added"], expected)
                    self.assertEqual(receipt["snapshot"]["hilandera_condition"], 0)
                    self.assertEqual(receipt["result"]["damage_to_hilandera"],
                                     46 if version == "001" else 11)
                    if namespace == "a20_quest":
                        self.assertEqual(receipt["snapshot"]["battle"]["ruleset"],
                                         "A20_BATTLE_PROTOTYPE_" + version)
                    def rows():
                        with sqlite3.connect(path) as db:
                            return (db.execute("SELECT * FROM lab_states").fetchall(),
                                    db.execute("SELECT * FROM lab_events ORDER BY revision").fetchall())
                    saved = rows()
                    reopened = EventStore(path)
                    self.assertEqual(reopened.lab_state(namespace), receipt["snapshot"])
                    self.assertEqual(reopened.lab_commit_once(namespace, req, reducer),
                                     (receipt, "replay"))
                    self.assertEqual(rows(), saved)
                    if namespace == "a20_quest":
                        for action in ("return_entry", "close_epilogue"):
                            before = reopened.lab_state(namespace)
                            next_request = {"namespace": namespace,
                                            "event_id": f"qa-{before['revision']+1}",
                                            "revision": before["revision"]+1, "action": action}
                            next_receipt, status = reopened.lab_commit_once(
                                namespace, next_request, reducer)
                            self.assertEqual(status, "ok")
                            self.assertEqual(next_receipt["snapshot"]["ruleset"], prefix + version)
                        self.assertTrue(next_receipt["snapshot"]["finished"])
                    # An unknown version must not become a different valid replay.
                    with sqlite3.connect(path) as db:
                        raw = db.execute("SELECT snapshot_json FROM lab_states").fetchone()[0]
                        forged = json.loads(raw)
                        forged["ruleset"] = "invalid"
                        db.execute("UPDATE lab_states SET snapshot_json=?", (json.dumps(forged),))
                    with self.assertRaises(PersistenceError):
                        reopened.lab_state(namespace)
    def test_v1_history_replays_without_rewriting_legacy_results(self) -> None:
        path = Path(self.temp.name) / "legacy-v1.sqlite3"
        legacy = EventStore(path)
        namespace = "legacy_a20"
        snapshot, created = legacy.lab_create(
            namespace, initial_a20_quest_snapshot(namespace, ruleset="A20_QUEST_PROTOTYPE_001"))
        self.assertTrue(created)

        def act(action: str) -> dict:
            before = legacy.lab_state(namespace)
            request = {"namespace": namespace, "event_id": f"legacy-{before['revision'] + 1}",
                       "revision": before["revision"] + 1, "action": action}
            event, status = legacy.lab_commit_once(
                namespace, request,
                lambda state, value: resolve_a20_quest_action(state, value))
            self.assertEqual(status, "ok")
            return event["result"]

        self.assertEqual(act("inspect_thread")["facts_added"], ["a20_thread_warning_seen"])
        self.assertEqual(act("inspect_thread")["facts_added"], ["a20_thread_warning_seen"])
        for action in ("enter_gallery", "advance_camera", "engage", *("ATTACK",) * 5):
            last = act(action)
        self.assertEqual(last["damage_to_hilandera"], 46)
        reopened = EventStore(path)
        restored = reopened.lab_state(namespace)
        persisted = reopened.lab_latest_event(namespace)
        self.assertEqual(restored["ruleset"], "A20_QUEST_PROTOTYPE_001")
        self.assertEqual(restored["hilandera_condition"], 0)
        self.assertEqual(persisted["result"]["damage_to_hilandera"], 46)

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
