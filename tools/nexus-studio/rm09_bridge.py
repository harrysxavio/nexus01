"""Thin process bridge to the one authoritative RM09 CLI."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any


SESSION_RE = re.compile(r"^[A-Za-z0-9_-]{32,64}$")
CHOICES = {"A", "B", "O"}
FIXTURES = {"RM09_A", "RM09_B", "MVP-01", "MVP01"}


class EngineError(RuntimeError):
    """The existing RM09 CLI could not return a valid fixture response."""


class RM09Bridge:
    """Calls rm09_cli.py; all persistence, resolution and projection stay there."""

    def __init__(self, data_dir: Path, *, cli: Path, timeout: float = 8.0,
                 allow_g01: bool = False, g01_gate: Any = None):
        self.data_dir = data_dir.resolve()
        self.session_dir = self.data_dir / "simulator" / "sessions"
        self.session_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.cli = cli.resolve(strict=True)
        self.timeout = timeout
        self.allow_g01 = allow_g01
        self.g01_gate = g01_gate

    def g01_available(self, snapshot: dict[str, Any] | None = None) -> bool:
        enabled = self.g01_gate() if callable(self.g01_gate) else self.allow_g01
        if not enabled:
            return False
        if snapshot is not None:
            return (snapshot.get("mode") == "mvp01" and snapshot.get("fixture_id") == "MVP01"
                    and snapshot.get("node") == "C" and snapshot.get("stage") == "PRE_DECISION"
                    and snapshot.get("finished") is False and type(snapshot.get("reserve")) is int
                    and snapshot.get("reserve") == 1 and snapshot.get("actor_position") == [104, 274])
        return True

    def database_for(self, session_id: str) -> Path:
        if not SESSION_RE.fullmatch(session_id):
            raise ValueError("invalid simulator session id")
        path = (self.session_dir / f"{session_id}.sqlite3").resolve()
        if path.parent != self.session_dir.resolve():
            raise ValueError("invalid simulator database path")
        return path

    def call(self, session_id: str, command: str, *args: str) -> dict[str, Any]:
        if command not in {"init", "advance", "announce", "submit", "resume", "skip",
                           "sanctuary-init", "sanctuary-resume", "sanctuary-act",
                           "a01-init", "a01-resume", "a01-act",
                           "battle-init", "battle-resume", "battle-act",
                           "quest-init", "quest-resume", "quest-act"}:
            raise ValueError("unsupported RM09 command")
        db = self.database_for(session_id)
        env = {"PATH": "/usr/bin:/bin", "PYTHONPATH": str(self.cli.parent),
               "PYTHONIOENCODING": "utf-8", "LC_ALL": "C.UTF-8"}
        argv = [sys.executable, str(self.cli), "--db", str(db), command, *args]
        try:
            result = subprocess.run(argv, cwd=self.cli.parent, env=env,
                                    capture_output=True, text=True,
                                    timeout=self.timeout, check=False)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise EngineError(f"RM09 CLI unavailable ({type(exc).__name__})") from exc
        lines = [line for line in result.stdout.splitlines() if line.strip()]
        try:
            response = json.loads(lines[-1])
        except (IndexError, json.JSONDecodeError) as exc:
            raise EngineError("RM09 CLI returned no valid JSON") from exc
        if result.returncode != 0:
            raise EngineError(f"RM09 CLI exited with status {result.returncode}")
        if result.returncode != 0:
            raise EngineError(f"RM09 CLI exited with status {result.returncode}")
        if (not isinstance(response, dict)
                or response.get("status") not in {"ok", "replay", "conflict", "save_error", "rejected"}
                or not isinstance(response.get("trace"), list)
                or not isinstance(response.get("presentation"), dict)
                or (response.get("snapshot") is not None and not isinstance(response["snapshot"], dict))
                or (response.get("event") is not None and not isinstance(response["event"], dict))):
            raise EngineError("RM09 CLI response schema is invalid")
        presentation = response["presentation"]
        if not isinstance(presentation.get("choices"), list) or not isinstance(presentation.get("played_cues"), list):
            raise EngineError("RM09 CLI presentation schema is invalid")
        return response

    def start(self, session_id: str, fixture: str) -> dict[str, Any]:
        if fixture not in FIXTURES:
            raise ValueError("unsupported RM09 namespace")
        created = self.call(session_id, "init", "--fixture", fixture)
        if fixture == "MVP01":
            snapshot = created.get("snapshot") or {}
            if (created.get("status") not in {"ok", "replay"}
                    or snapshot.get("mode") != "mvp01"
                    or snapshot.get("node") != "E"
                    or snapshot.get("revision") != 0
                    or snapshot.get("finished") is not False
                    or created.get("event") is not None
                    or "readback_ok" not in created.get("trace", [])):
                return {**created, "status": "rejected", "event": None,
                        "presentation": {**created["presentation"], "choices": [],
                                         "boundary": "TECH_CHECKPOINT", "fallback": True}}
            return created
        if created["status"] == "replay":
            # A repeated start must reconcile the same encounter, not announce
            # another pre-decision after its immutable event was committed.
            return self.resume(session_id)
        if created["status"] != "ok":
            return created
        announced = self.call(session_id, "announce", "--elapsed-ms", "0")
        snapshot = announced.get("snapshot") or {}
        if (announced["status"] != "ok" or snapshot.get("stage") != "PRE_DECISION"
                or announced.get("event") is not None
                or not {"A", "B", "O"}.issubset(set(announced["presentation"].get("choices", [])))):
            return {**announced, "status": "rejected", "presentation": {
                **announced["presentation"], "choices": [], "boundary": "TECH_CHECKPOINT",
                "fallback": True, "played_cues": []}}
        return announced

    def advance(self, session_id: str, expected_revision: int | None = None) -> dict[str, Any]:
        current = self.resume(session_id)
        snapshot = current.get("snapshot")
        if (current.get("status") not in {"ok", "replay"} or not isinstance(snapshot, dict)
                or snapshot.get("mode") != "mvp01"
                or snapshot.get("finished") is not False
                or "readback_ok" not in current.get("trace", [])):
            return {**current, "status": "rejected", "event": None,
                    "presentation": {**current.get("presentation", {}), "choices": [],
                                     "boundary": "TECH_CHECKPOINT", "played_cues": []}}
        current_revision = snapshot["revision"]
        expected_revision = current_revision if expected_revision is None else expected_revision
        if expected_revision == current_revision - 1:
            prior = current.get("event") or {}
            if (snapshot.get("last_event_id") == f"move-{current_revision}"
                    and prior.get("revision") == current_revision
                    and prior.get("event_id") == f"move-{current_revision}"):
                return {**current, "status": "replay",
                        "presentation": {**current["presentation"], "played_cues": [],
                                         "logical_cues": [], "choices": []}}
        if expected_revision != current_revision or snapshot.get("stage") != "ROUTE" \
                or snapshot.get("node") not in {"E", "U", "G"}:
            return {**current, "status": "conflict", "event": None,
                    "presentation": {**current.get("presentation", {}), "choices": [],
                                     "logical_cues": [], "played_cues": [],
                                     "boundary": "TECH_CHECKPOINT"}}
        revision = expected_revision + 1
        response = self.call(session_id, "advance", "--event-id", f"move-{revision}",
                             "--revision", str(revision))
        result = response.get("event") or {}
        after = response.get("snapshot") or {}
        if (response.get("status") not in {"ok", "replay"}
                or (response.get("status") == "ok" and "commit_ok" not in response.get("trace", []))
                or "readback_ok" not in response.get("trace", [])
                or result.get("persisted") is not True
                or result.get("storage_receipt_valid") is not True
                or after.get("revision") != revision):
            return {**response, "status": "rejected", "event": None,
                    "presentation": {**response.get("presentation", {}),
                                     "choices": [], "played_cues": []}}
        return response

    def announce(self, session_id: str) -> dict[str, Any]:
        response = self.call(session_id, "announce", "--elapsed-ms", "0")
        snapshot = response.get("snapshot") or {}
        if (response.get("status") != "ok" or snapshot.get("mode") != "mvp01"
                or snapshot.get("node") != "C" or snapshot.get("stage") != "PRE_DECISION"
                or snapshot.get("finished") is not False or response.get("event") is not None
                or "readback_ok" not in response.get("trace", [])):
            return {**response, "status": "rejected", "event": None,
                    "presentation": {**response.get("presentation", {}), "choices": [],
                                     "boundary": "TECH_CHECKPOINT", "played_cues": []}}
        # G01 is exposed only for this namespace and exact verified C state.
        # The gate validates the source hashes, image dimensions, and decode.
        if not self.g01_available(snapshot):
            response["presentation"]["choices"] = [c for c in response["presentation"]["choices"]
                                                       if c != "G01"]
        return response

    def submit(self, session_id: str, intervention: str) -> dict[str, Any]:
        if not isinstance(intervention, str) or (intervention not in CHOICES and intervention != "G01"):
            raise ValueError("intervention must be A, B, O or an eligible G01 binding")
        current = self.call(session_id, "resume", "--asset-mode", "missing")
        snapshot = current.get("snapshot")
        is_mvp = isinstance(snapshot, dict) and snapshot.get("mode") == "mvp01"
        event_id = "pulse-1" if is_mvp else f"studio-{session_id[:20]}"
        revision = 4 if is_mvp else 1
        if current["status"] == "replay":
            event = current.get("event") or {}
            if (event.get("event_id") == event_id and event.get("revision") == revision
                    and event.get("intervention") == intervention
                    and event.get("persisted") is True
                    and event.get("storage_receipt_valid") is True):
                return current
            return {**current, "status": "conflict", "event": None,
                    "trace": [item for item in current.get("trace", []) if item == "readback_ok"],
                    "presentation": {**current["presentation"], "choices": [],
                                     "result": None, "text_id": None, "logical_cues": [],
                                     "boundary": "TECH_CHECKPOINT", "fallback": True,
                                     "played_cues": []}}
        if (current["status"] != "ok" or not isinstance(snapshot, dict)
                or snapshot.get("stage") != "PRE_DECISION"
                or "readback_ok" not in current.get("trace", [])):
            return current
        if is_mvp:
            if snapshot.get("node") != "C" or snapshot.get("finished") is not False:
                return {**current, "status": "rejected", "event": None}
            announced = self.announce(session_id)
            if (announced.get("status") != "ok"
                    or intervention not in announced["presentation"].get("choices", [])):
                return {**announced, "status": "rejected", "event": None}
        elif (current.get("event") is not None
              or intervention not in current["presentation"].get("choices", [])):
            return current
        # This fixture phase has one immutable request. A retry keeps the same
        # ID, payload, and expected revision; Store returns replay without resolve.
        committed = self.call(session_id, "submit", "--event-id", event_id,
                              "--revision", str(revision), "--intervention", intervention,
                              "--asset-mode", "missing")
        event = committed.get("event") or {}
        result = event.get("result") if isinstance(event.get("result"), dict) else event
        if (intervention == "G01" and committed.get("status") == "ok"
                and "commit_ok" in committed.get("trace", [])
                and "readback_ok" in committed.get("trace", [])
                and event.get("persisted") is True and event.get("storage_receipt_valid") is True
                and result.get("g01_authorized_at_resolution") is True
                and result.get("barrier_applied") is True and result.get("mitigation_confirmed") is True
                and self.g01_available(snapshot)):
            committed["presentation"]["played_cues"] = ["VFX_G01"]
        return committed

    def resume(self, session_id: str) -> dict[str, Any]:
        return self.call(session_id, "resume", "--asset-mode", "missing")

    def skip(self, session_id: str) -> dict[str, Any]:
        return self.call(session_id, "skip", "--asset-mode", "missing")

    def sanctuary_start(self, session_id: str) -> dict[str, Any]:
        return self.call(session_id, "sanctuary-init")

    def sanctuary_resume(self, session_id: str) -> dict[str, Any]:
        return self.call(session_id, "sanctuary-resume")

    def sanctuary_action(self, session_id: str, action: str, expected_revision: int) -> dict[str, Any]:
        if action not in {"walk", "study", "rest", "autonomous", "guide_suggest", "ambient_toggle"}:
            raise ValueError("unsupported Sanctuary action")
        if isinstance(expected_revision, bool) or not isinstance(expected_revision, int) or expected_revision < 0:
            raise ValueError("invalid expected revision")
        event_id = f"sanctuary-{expected_revision + 1}"
        return self.call(session_id, "sanctuary-act", "--event-id", event_id,
                         "--revision", str(expected_revision + 1), "--action", action)

    def a01_start(self, session_id: str) -> dict[str, Any]:
        return self.call(session_id, "a01-init")

    def a01_resume(self, session_id: str) -> dict[str, Any]:
        return self.call(session_id, "a01-resume")

    def a01_action(self, session_id: str, action: str, expected_revision: int) -> dict[str, Any]:
        if action not in {"ask_private", "examine_seal", "observe", "mediate", "guard_closed", "close"}:
            raise ValueError("unsupported A01 action")
        if isinstance(expected_revision, bool) or not isinstance(expected_revision, int) or expected_revision < 0:
            raise ValueError("invalid expected revision")
        return self.call(session_id, "a01-act", "--event-id", f"a01-{expected_revision + 1}",
                         "--revision", str(expected_revision + 1), "--action", action)

    def battle_start(self, session_id: str) -> dict[str, Any]:
        response = self.call(session_id, "battle-init")
        if response.get("status") == "replay":
            return self.battle_resume(session_id)
        snapshot = response.get("snapshot") or {}
        if (response.get("status") != "ok" or snapshot.get("experience") != "a20_battle_lab"
                or snapshot.get("revision") != 0 or snapshot.get("pulse") != 1
                or snapshot.get("campaign_write") is not False
                or "readback_ok" not in response.get("trace", [])):
            return {**response, "status": "rejected", "event": None,
                    "presentation": {**response.get("presentation", {}), "choices": [],
                                     "boundary": "TECH_CHECKPOINT", "fallback": True}}
        return response

    def quest_start(self, session_id: str) -> dict[str, Any]:
        response = self.call(session_id, "quest-init")
        snapshot = response.get("snapshot") or {}
        if (response.get("status") not in {"ok", "replay"}
                or snapshot.get("experience") != "a20_full_quest"
                or snapshot.get("scene_id") not in {"A20.S01", "A20.S02", "A20.S03", "A20.S04", "A20.S05", "A20.S06", "A20.S07", "A20.S08", "A20.S09A", "A20.S09B", "A20.S09C", "A20.S09D", "A20.S10", "A20.END"}
                or snapshot.get("campaign_write") is not False
                or "readback_ok" not in response.get("trace", [])):
            return {**response, "status": "rejected", "event": None,
                    "presentation": {**response.get("presentation", {}), "choices": [],
                                     "boundary": "TECH_CHECKPOINT", "fallback": True}}
        return self.quest_resume(session_id) if response.get("status") == "replay" else response

    def quest_resume(self, session_id: str) -> dict[str, Any]:
        response = self.call(session_id, "quest-resume")
        snapshot = response.get("snapshot") or {}
        if (response.get("status") not in {"ok", "replay"}
                or snapshot.get("experience") != "a20_full_quest"
                or snapshot.get("campaign_write") is not False
                or "readback_ok" not in response.get("trace", [])):
            return {**response, "status": "rejected", "event": None,
                    "presentation": {**response.get("presentation", {}), "choices": [],
                                     "boundary": "TECH_CHECKPOINT", "fallback": True}}
        if response.get("event") is not None:
            response["presentation"].update(body_cues=[], effect_cues=[], replay=True)
        return response

    def quest_action(self, session_id: str, action: str, expected_revision: int) -> dict[str, Any]:
        if (action not in {"inspect_thread", "ask_edris", "enter_gallery", "defer_entry",
                           "examine_mark", "respond_fen", "advance_camera", "return_entry",
                           "engage", "ATTACK", "EVADE", "DEFEND", "OBSERVE", "G01", "HEAL",
                           "RETREAT", "continue_checkpoint", "recover_checkpoint", "rescue_fen",
                           "leave_fen", "close_epilogue"}
                or isinstance(expected_revision, bool) or not isinstance(expected_revision, int)
                or expected_revision < 0):
            raise ValueError("invalid A20 quest action")
        current = self.quest_resume(session_id)
        snapshot = current.get("snapshot") or {}
        revision = snapshot.get("revision")
        if expected_revision == revision - 1:
            event = current.get("event") or {}
            if event.get("revision") == revision and event.get("action") == action:
                return {**current, "status": "replay",
                        "presentation": {**current.get("presentation", {}),
                                         "body_cues": [], "effect_cues": [], "replay": True}}
        if expected_revision != revision or action not in current.get("presentation", {}).get("choices", []):
            return {**current, "status": "conflict", "event": None,
                    "presentation": {**current.get("presentation", {}), "choices": [],
                                     "boundary": "TECH_CHECKPOINT"}}
        response = self.call(session_id, "quest-act", "--event-id", f"quest-{expected_revision + 1}",
                             "--revision", str(expected_revision + 1), "--action", action)
        event, after = response.get("event") or {}, response.get("snapshot") or {}
        if (response.get("status") not in {"ok", "replay"}
                or "readback_ok" not in response.get("trace", [])
                or event.get("persisted") is not True
                or event.get("storage_receipt_valid") is not True
                or event.get("campaign_write") is not False
                or after.get("revision") != expected_revision + 1):
            return {**response, "status": "rejected", "event": None,
                    "presentation": {**response.get("presentation", {}), "choices": [],
                                     "boundary": "TECH_CHECKPOINT", "fallback": True}}
        if response["status"] == "replay":
            response["presentation"].update(body_cues=[], effect_cues=[], replay=True)
        return response

    def battle_resume(self, session_id: str) -> dict[str, Any]:
        response = self.call(session_id, "battle-resume")
        snapshot = response.get("snapshot") or {}
        if (response.get("status") not in {"ok", "replay"}
                or snapshot.get("experience") != "a20_battle_lab"
                or snapshot.get("campaign_write") is not False
                or "readback_ok" not in response.get("trace", [])):
            return {**response, "status": "rejected", "event": None,
                    "presentation": {**response.get("presentation", {}), "choices": [],
                                     "boundary": "TECH_CHECKPOINT", "fallback": True}}
        if response.get("event") is not None:
            response["presentation"].update(body_cues=[], effect_cues=[], replay=True)
        return response

    def battle_action(self, session_id: str, action: str, expected_revision: int) -> dict[str, Any]:
        allowed = {"ATTACK", "EVADE", "DEFEND", "OBSERVE", "G01", "HEAL", "RETREAT"}
        if (action not in allowed or isinstance(expected_revision, bool)
                or not isinstance(expected_revision, int) or expected_revision < 0):
            raise ValueError("invalid A20 battle action")
        current = self.battle_resume(session_id)
        snapshot = current.get("snapshot") or {}
        revision = snapshot.get("revision")
        if expected_revision == revision - 1:
            event = current.get("event") or {}
            if (event.get("revision") == revision and event.get("guide_intervention") == action
                    and "readback_ok" in current.get("trace", [])):
                return {**current, "status": "replay",
                        "presentation": {**current.get("presentation", {}), "body_cues": [],
                                         "effect_cues": [], "replay": True}}
        if (expected_revision != revision or snapshot.get("stage") != "PRE_DECISION"
                or snapshot.get("finished") is not False):
            return {**current, "status": "conflict", "event": None,
                    "presentation": {**current.get("presentation", {}), "choices": [],
                                     "body_cues": [], "effect_cues": [],
                                     "boundary": "TECH_CHECKPOINT"}}
        response = self.call(session_id, "battle-act", "--event-id", f"battle-{expected_revision + 1}",
                             "--revision", str(expected_revision + 1), "--action", action)
        event = response.get("event") or {}
        after = response.get("snapshot") or {}
        if (response.get("status") not in {"ok", "replay"}
                or "readback_ok" not in response.get("trace", [])
                or (response.get("status") == "ok" and "commit_ok" not in response.get("trace", []))
                or event.get("persisted") is not True
                or event.get("storage_receipt_valid") is not True
                or event.get("campaign_write") is not False
                or after.get("revision") != expected_revision + 1):
            return {**response, "status": "rejected", "event": None,
                    "presentation": {**response.get("presentation", {}), "choices": [],
                                     "body_cues": [], "effect_cues": [],
                                     "boundary": "TECH_CHECKPOINT", "fallback": True}}
        return response
