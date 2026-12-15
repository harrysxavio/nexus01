"""Pure RM02 projection and an isolated SQLite event store for RM09 fixtures."""
from __future__ import annotations

import hashlib
import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
RM02_PATH = REPO / "docs/adventures/RB03/RM02_A20_M01.json"
MATRIX_PATH = REPO / "design/combat/rb07/runemotion-m01/cue-matrix.json"
KEY_FIELDS = ("encounter_id", "phase_id", "event_id")


class ConflictError(Exception):
    """Immutable event identity already belongs to another request."""


class PersistenceError(Exception):
    """The SQLite write or independent read-back could not be verified."""


def canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def load_rm02() -> dict[str, Any]:
    return json.loads(RM02_PATH.read_text(encoding="utf-8"))


def load_cue_matrix() -> dict[str, Any]:
    return json.loads(MATRIX_PATH.read_text(encoding="utf-8"))


def _equal(a: Any, b: Any) -> bool:
    # Strict typed comparison: Python's True == 1 must not satisfy JSON equality.
    if a is None or b is None:
        return a is None and b is None
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return type(a) is type(b) and a == b
    return type(a) is type(b) and a == b


def _validate_confirmed_result(request: dict[str, Any], result: Any,
                               before_snapshot: dict[str, Any]) -> dict[str, Any]:
    """Reject resolver contradictions before a state/event can be committed."""
    if not isinstance(result, dict) or not isinstance(result.get("resolved_action"), str):
        raise PersistenceError("resolver returned an invalid result object")
    for key in ("encounter_id", "phase_id", "event_id", "revision", "fixture_id", "intervention"):
        if key in result and not _equal(result[key], request[key]):
            raise ConflictError(f"resolver result {key} does not match request")
    for key in ("persisted", "storage_receipt_valid", "campaign_write", "barrier_applied",
                "actor_hit_confirmed", "ground_contact", "cover_reached", "defense_confirmed",
                "counter_confirmed", "safe_anchor_confirmed", "route_verified"):
        if key in result and type(result[key]) is not bool:
            raise PersistenceError(f"resolver result {key} must be boolean")
    for key in ("damage_applied", "cost_applied"):
        value = result.get(key, 0)
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise PersistenceError(f"resolver result {key} must be a nonnegative integer")
    for before, after in (("actor_position", "actor_position_after"),
                          ("enemy_position", "enemy_position_after"),
                          ("condition", "condition_after")):
        if before in before_snapshot and after in result and result[after] is None:
            raise PersistenceError(f"resolver result {after} is missing")
    invalid = consistency_error(result)
    if invalid:
        raise ConflictError(f"resolver result violates RM02 consistency: {invalid}")
    return result


def evaluate(expression: dict[str, Any], facts: dict[str, Any]) -> bool:
    """Evaluate only the structural RM02 predicate AST; never evaluate strings."""
    if "eq" in expression:
        key, expected = expression["eq"]
        value = facts.get(key)
        if key == "g01_presentation_binding" and key not in facts:
            value = facts.get("g01_binding_validated")
        return _equal(value, expected)
    if "all" in expression:
        return all(evaluate(child, facts) for child in expression["all"])
    if "any" in expression:
        return any(evaluate(child, facts) for child in expression["any"])
    if "not" in expression:
        return not evaluate(expression["not"], facts)
    if "nonnegative_number" in expression:
        value = facts.get(expression["nonnegative_number"])
        return isinstance(value, (int, float)) and not isinstance(value, bool) and value >= 0
    if "negative_or_invalid_number" in expression:
        value = facts.get(expression["negative_or_invalid_number"])
        return value is not None and (
            not isinstance(value, (int, float)) or isinstance(value, bool) or value < 0
        )
    raise ValueError(f"unsupported RM02 predicate operator: {sorted(expression)}")


def predicate(name: str, facts: dict[str, Any], rm02: dict[str, Any] | None = None) -> bool:
    spec = (rm02 or load_rm02())["predicate_contract"]["definitions"].get(name)
    if spec is None:
        raise ValueError(f"unknown RM02 predicate: {name}")
    return evaluate(spec, facts)


def consistency_error(facts: dict[str, Any], rm02: dict[str, Any] | None = None) -> str | None:
    doc = rm02 or load_rm02()
    for item in doc.get("consistency_checks", []):
        if evaluate(item["when"], facts):
            return item["reason"]
    return None


def resolve_mvp_policy(intervention: str, facts: dict[str, Any]) -> dict[str, Any]:
    """Pure M0 laboratory score policy. Inputs are explicit; no persistence or IO."""
    if intervention not in {"A", "B", "O", "G01"} or not isinstance(facts, dict):
        return {"rejected": True}
    base, viable = facts.get("base_scores"), facts.get("viable")
    if not isinstance(base, dict) or not isinstance(viable, dict):
        return {"rejected": True}
    scores: dict[str, int] = {}
    for action in ("evade", "defend"):
        score, can = base.get(action), viable.get(action)
        if type(can) is not bool or (isinstance(score, bool) or not isinstance(score, int)):
            return {"rejected": True}
        if can:
            scores[action] = score
    if intervention == "A" and "evade" not in scores:
        return {"rejected": True}
    if intervention == "B" and "defend" not in scores:
        return {"rejected": True}
    if intervention == "G01" and (
        facts.get("g01_eligible") is not True
        or isinstance(facts.get("reserve"), bool)
        or not isinstance(facts.get("reserve"), int)
        or facts["reserve"] < 1
    ):
        return {"rejected": True}
    if not scores:
        return {"boundary": "TECH_CHECKPOINT", "action": None, "scores": scores}
    if intervention == "A":
        scores["evade"] += 2
    elif intervention == "B":
        scores["defend"] += 2
    # Stable tie order comes from the RB06 portable contract.
    action = max(("defend", "evade"), key=lambda item: (scores.get(item, -2**31), item == "defend"))
    return {"action": action, "scores": scores, "rejected": False}


def resolve_mvp_effect(intervention: str, facts: dict[str, Any]) -> dict[str, Any]:
    """Pure candidate effect policy, gated by explicit verified inputs."""
    reserve, damage = facts.get("reserve"), facts.get("base_damage")
    result = {"barrier_applied": False, "cost_applied": 0,
              "reserve_after": reserve, "damage_applied": damage,
              "mitigation_confirmed": False}
    if intervention != "G01":
        return result
    if facts.get("g01_eligible") is not True or reserve != 1 or type(reserve) is not int:
        return {**result, "rejected": True}
    # Missing contact/damage facts fail closed and spend nothing.
    if (facts.get("g01_authorized_at_resolution") is not True
            or facts.get("defense_confirmed") is not True
            or facts.get("actor_hit_confirmed") is not True
            or isinstance(damage, bool) or not isinstance(damage, int) or damage < 0):
        return result
    result.update(barrier_applied=True, cost_applied=1, reserve_after=reserve-1,
                  damage_applied=max(damage-2, 0), mitigation_confirmed=True)
    return result


SANCTUARY_ACTIONS = {"walk", "study", "rest", "autonomous", "guide_suggest", "ambient_toggle"}
A01_ACTIONS = {"ask_private", "examine_seal", "observe", "mediate", "guard_closed", "close"}


def initial_sanctuary_snapshot(namespace: str) -> dict[str, Any]:
    return {"namespace": namespace, "experience": "sanctuary", "revision": 0,
            "stage": "active", "activity": "idle", "objective": "study",
            "position_index": 0, "position_status": "candidate_unverified", "presentation_clip": "idle",
            "ambient": "day", "guide_suggestion": None, "finished": False,
            "campaign_write": False, "last_event_id": None}


def resolve_sanctuary_action(snapshot: dict[str, Any], action: str) -> tuple[dict[str, Any], dict[str, Any]]:
    """Deterministic, low-stakes Sanctuary lab transition; no needs or penalties."""
    if action not in SANCTUARY_ACTIONS or snapshot.get("experience") != "sanctuary":
        raise ConflictError("unsupported Sanctuary action")
    after = dict(snapshot)
    result: dict[str, Any] = {"experience": "sanctuary", "action": action,
                              "campaign_write": False, "world_effect": False}
    if action == "walk":
        after["position_index"] = 1 - int(snapshot.get("position_index", 0))
        after["activity"] = "idle"
        after["presentation_clip"] = "walk"
        result.update(clip="TOVAN_WALK_V014", movement_cycle=1,
                      anchor_status="candidate_unverified", world_effect=False)
    elif action == "study":
        after["activity"] = "study"
        after["presentation_clip"] = "study"
        after["guide_suggestion"] = None
        result.update(clip="TOVAN_READ_V016", world_effect=False)
    elif action == "rest":
        after["activity"] = "rest"
        after["presentation_clip"] = "rest"
        after["guide_suggestion"] = None
        result.update(clip="TOVAN_REST_V016", world_effect=False)
    elif action == "autonomous":
        chosen = "study" if snapshot.get("activity") == "idle" and snapshot.get("objective") == "study" else snapshot.get("activity")
        after["activity"] = chosen
        after["presentation_clip"] = "study" if chosen == "study" else "idle"
        after["guide_suggestion"] = None
        result.update(decision=chosen, clip={"study": "TOVAN_READ_V016", "rest": "TOVAN_REST_V016"}.get(chosen),
                      autonomous=True, world_effect=False)
    elif action == "guide_suggest":
        after["guide_suggestion"] = "study" if snapshot.get("activity") == "idle" else snapshot.get("activity")
        after["presentation_clip"] = {"study": "study", "rest": "rest"}.get(snapshot.get("activity"), "idle")
        result.update(suggestion=after["guide_suggestion"], applied=False, autonomous=False)
    elif action == "ambient_toggle":
        after["ambient"] = "night" if snapshot.get("ambient") == "day" else "day"
        after["presentation_clip"] = {"study": "study", "rest": "rest"}.get(snapshot.get("activity"), "idle")
        result.update(ambient=after["ambient"], world_effect=False)
    after["revision"] = int(snapshot["revision"]) + 1
    return result, after


def initial_a01_snapshot(namespace: str) -> dict[str, Any]:
    return {"namespace": namespace, "experience": "a01", "revision": 0,
            "stage": "S01", "scene_id": "A01.S01", "text_id": "intro",
            "facts": [], "memory": None, "chronicle": [], "finished": False,
            "campaign_write": False, "npc_art_approved": False,
            "last_event_id": None}


# Isolated A20 battle prototype. Values are balance candidates authorized for
# this namespace only; they do not mutate the campaign or RM02 S04 fixtures.
A20_BATTLE_PHASES = (
    {"scene": "A20.S04", "enemy_attack": "embestida", "incoming": 22, "strike": 24},
    {"scene": "A20.S05", "enemy_attack": "barrido de hilos", "incoming": 16, "strike": 18},
    {"scene": "A20.S06", "enemy_attack": "zarpazo lateral", "incoming": 20, "strike": 22},
    {"scene": "A20.S07", "enemy_attack": "golpe a la columna", "incoming": 24, "strike": 25},
    {"scene": "A20.S08", "enemy_attack": "embestida final", "incoming": 28, "strike": 36},
)
A20_BATTLE_ACTIONS = {"ATTACK", "EVADE", "DEFEND", "OBSERVE", "G01", "HEAL", "RETREAT"}


def initial_a20_battle_snapshot(namespace: str, *, ruleset: str = "A20_BATTLE_PROTOTYPE_002") -> dict[str, Any]:
    if ruleset not in {"A20_BATTLE_PROTOTYPE_001", "A20_BATTLE_PROTOTYPE_002"}:
        raise ValueError("unsupported A20 battle ruleset")
    return {"namespace": namespace, "experience": "a20_battle_lab",
            "ruleset": ruleset, "revision": 0,
            "stage": "PRE_DECISION", "pulse": 1, "scene_id": "A20.S04",
            "tovan_condition": 100, "hilandera_condition": 100, "reserve": 3,
            "flank_open": False, "boss_staggered": False, "last_event_id": None,
            "finished": False, "outcome": None, "campaign_write": False}


# Full A20 story run. The quest and its combat beats share one RM09 lab event
# chain; battle state is embedded so entering/leaving a scene never resets it.
A20_QUEST_ACTIONS = {
    "inspect_thread", "ask_edris", "enter_gallery", "defer_entry",
    "examine_mark", "respond_fen", "advance_camera", "return_entry",
    "engage", "ATTACK", "EVADE", "DEFEND", "OBSERVE", "G01", "HEAL",
    "RETREAT", "continue_checkpoint", "recover_checkpoint", "rescue_fen",
    "leave_fen", "return_entry", "close_epilogue",
}


def initial_a20_quest_snapshot(namespace: str, *, ruleset: str = "A20_QUEST_PROTOTYPE_002") -> dict[str, Any]:
    if ruleset not in {"A20_QUEST_PROTOTYPE_001", "A20_QUEST_PROTOTYPE_002"}:
        raise ValueError("unsupported A20 quest ruleset")
    return {"namespace": namespace, "experience": "a20_full_quest",
            "ruleset": ruleset, "revision": 0,
            "stage": "STORY", "scene_id": "A20.S01", "location": "E",
            "text_id": "forest", "facts": [], "fen_status": "unknown",
            "tovan_condition": 100, "hilandera_condition": 100, "reserve": 3,
            "battle": None, "ending": None, "finished": False,
            "campaign_write": False, "last_event_id": None}


def _quest_facts(snapshot: dict[str, Any], *facts: str) -> list[str]:
    return list(dict.fromkeys([*snapshot.get("facts", []), *facts]))


def _new_quest_facts(snapshot: dict[str, Any], *facts: str) -> list[str]:
    existing = set(snapshot.get("facts", []))
    return [fact for fact in dict.fromkeys(facts) if fact not in existing]


def _reported_quest_facts(snapshot: dict[str, Any], *facts: str) -> list[str]:
    # v1 events are immutable history: replay their original cumulative result.
    if snapshot.get("ruleset") == "A20_QUEST_PROTOTYPE_001":
        return _quest_facts(snapshot, *facts)
    return _new_quest_facts(snapshot, *facts)


def project_a20_quest(snapshot: dict[str, Any]) -> dict[str, Any]:
    if (snapshot.get("experience") != "a20_full_quest"
            or snapshot.get("ruleset") not in {"A20_QUEST_PROTOTYPE_001", "A20_QUEST_PROTOTYPE_002"}
            or snapshot.get("campaign_write") is not False):
        raise ConflictError("A20 quest snapshot is invalid")
    stage = snapshot.get("stage")
    choices: list[str]
    if stage == "STORY" and snapshot["scene_id"] == "A20.S01":
        choices = ["inspect_thread", "ask_edris", "enter_gallery", "defer_entry"]
    elif stage == "STORY" and snapshot["scene_id"] == "A20.S02":
        choices = ["examine_mark", "respond_fen", "advance_camera", "return_entry"]
    elif stage == "REVEAL":
        choices = ["engage", "RETREAT"]
    elif stage == "COMBAT":
        if snapshot.get("finished"):
            choices = []
        else:
            battle = snapshot["battle"]
            choices = project_a20_battle(battle)["choices"]
    elif stage == "CHECKPOINT":
        choices = ["recover_checkpoint"]
    elif stage == "RESCUE":
        choices = ["rescue_fen", "leave_fen"] if snapshot.get("fen_status") == "localized" else []
    elif stage == "ENDING":
        choices = ["return_entry"] if snapshot.get("scene_id") in {"A20.S09A", "A20.S09B"} else ["close_epilogue"]
    elif stage == "END" and snapshot.get("finished") is not True:
        choices = ["close_epilogue"]
    else:
        choices = []
    return {"mode": "a20_full_quest", "scene_id": snapshot.get("scene_id"),
            "location": snapshot.get("location"), "stage": stage, "choices": choices,
            "ending": snapshot.get("ending"), "campaign_write": False,
            "boundary": "TECH_CHECKPOINT" if stage == "CHECKPOINT" else None}


def resolve_a20_quest_action(snapshot: dict[str, Any], action: str) -> tuple[dict[str, Any], dict[str, Any]]:
    """One persistent, replay-safe A20 run. Provisional combat rules stay in this lab namespace."""
    projection = project_a20_quest(snapshot)
    if snapshot.get("finished") or action not in projection["choices"]:
        raise ConflictError("A20 quest action is not available")
    after = dict(snapshot)
    result: dict[str, Any] = {"experience": "a20_full_quest", "action": action,
                              "scene_before": snapshot["scene_id"], "campaign_write": False,
                              "facts_added": [], "body_cues": [], "effect_cues": [],
                              "battle_event": None, "ending": None}
    if snapshot.get("ruleset") == "A20_QUEST_PROTOTYPE_002":
        result["ruleset"] = "A20_QUEST_PROTOTYPE_002"
    stage, scene = snapshot["stage"], snapshot["scene_id"]
    if stage == "STORY" and scene == "A20.S01":
        if action == "inspect_thread":
            facts = _quest_facts(snapshot, "a20_thread_warning_seen")
            after.update(facts=facts, text_id="thread_examined")
            result.update(facts_added=_reported_quest_facts(snapshot, "a20_thread_warning_seen"),
                          text_id="thread_examined")
        elif action == "ask_edris":
            facts = _quest_facts(snapshot, "a20_exit_reference_known")
            after.update(facts=facts, text_id="forest")
            result.update(facts_added=_reported_quest_facts(snapshot, "a20_exit_reference_known"),
                          text_id="forest")
        elif action == "enter_gallery":
            after.update(scene_id="A20.S02", location="G", text_id="gallery_detail")
        else:
            after.update(stage="ENDING", scene_id="A20.S09D", text_id="end_defer",
                         ending="defer", finished=False)
    elif stage == "STORY" and scene == "A20.S02":
        if action == "examine_mark":
            facts = _quest_facts(snapshot, "a20_gallery_reference_seen")
            after.update(facts=facts, text_id="chalk_examined")
            result.update(facts_added=_reported_quest_facts(snapshot, "a20_gallery_reference_seen"),
                          text_id="chalk_examined")
        elif action == "respond_fen":
            facts = _quest_facts(snapshot, "a20_fen_contact")
            after.update(facts=facts, fen_status="localized", text_id="fen_contact")
            result.update(facts_added=_reported_quest_facts(snapshot, "a20_fen_contact"),
                          text_id="fen_contact")
        elif action == "advance_camera":
            after.update(stage="REVEAL", scene_id="A20.S03", location="C", text_id="reveal")
        else:
            after.update(stage="ENDING", scene_id="A20.S09D", location="E",
                         text_id="end_defer", ending="defer")
    elif stage == "REVEAL":
        if action == "RETREAT":
            after.update(stage="ENDING", scene_id="A20.S09D", location="E",
                         text_id="end_retreat", ending="retreat")
        else:
            battle_ruleset = ("A20_BATTLE_PROTOTYPE_001" if snapshot.get("ruleset") == "A20_QUEST_PROTOTYPE_001"
                              else "A20_BATTLE_PROTOTYPE_002")
            battle = initial_a20_battle_snapshot("a20_quest", ruleset=battle_ruleset)
            # Carry the actual adventure state into the encounter; no reset at
            # the scene boundary. The boss has the existing five-beat condition.
            battle.update(tovan_condition=snapshot["tovan_condition"],
                          hilandera_condition=snapshot["hilandera_condition"],
                          reserve=snapshot["reserve"])
            after.update(stage="COMBAT", scene_id="A20.S04", location="C",
                         text_id="threat", battle=battle)
            result["text_id"] = "threat"
    elif stage == "COMBAT":
        battle_result, battle_after = resolve_a20_battle_action(snapshot["battle"], action)
        after.update(battle=battle_after, scene_id=battle_after.get("scene_id", snapshot["scene_id"]),
                     tovan_condition=battle_after["tovan_condition"],
                     hilandera_condition=battle_after["hilandera_condition"],
                     reserve=battle_after["reserve"])
        result.update(battle_event=battle_result, body_cues=battle_result.get("body_cues", []),
                      effect_cues=battle_result.get("effect_cues", []),
                      raider_action=battle_result.get("raider_action"),
                      damage_to_tovan=battle_result.get("damage_to_tovan", 0),
                      damage_to_hilandera=battle_result.get("damage_to_hilandera", 0),
                      cost_applied=battle_result.get("cost_applied", 0),
                      text_id="battle_result")
        outcome = battle_after.get("outcome")
        if outcome == "victory_test":
            after.update(stage="RESCUE" if snapshot.get("fen_status") == "localized" else "ENDING",
                         scene_id="A20.S09A", text_id="end_victory",
                         ending="boss_defeated", finished=False)
        elif outcome in {"retreat_checkpoint", "withdrawn_checkpoint"}:
            after.update(stage="CHECKPOINT", scene_id="A20.S10", text_id="checkpoint",
                         ending="retreat", finished=False)
        elif outcome == "survived_checkpoint":
            # The five-beat prototype has a bounded escape/drive-off resolution.
            # An actual final strike can defeat the boss; otherwise the Raider
            # reaches the authored safe ending without claiming a kill.
            if action == "EVADE":
                after.update(stage="ENDING", scene_id="A20.S09C", location="E",
                             text_id="end_escape", ending="escaped", finished=False)
            elif battle_after["hilandera_condition"] <= 55:
                after.update(stage="RESCUE" if snapshot.get("fen_status") == "localized" else "ENDING",
                             scene_id="A20.S09B", text_id="end_repel",
                             ending="driven_off", finished=False)
            else:
                after.update(stage="CHECKPOINT", scene_id="A20.S10", text_id="checkpoint",
                             ending="retreat", finished=False)
    elif stage == "CHECKPOINT":
        after.update(stage="ENDING", scene_id="A20.S09D", location="E",
                     text_id="end_retreat", ending="retreat")
        result["text_id"] = "end_retreat"
    elif stage == "RESCUE":
        if action == "rescue_fen":
            after.update(stage="ENDING", location="E", fen_status="safe", text_id="fen_safe")
            result.update(text_id="fen_safe", facts_added=_reported_quest_facts(snapshot, "a20_fen_safe"))
            after["facts"] = _quest_facts(snapshot, "a20_fen_safe")
        else:
            after.update(stage="ENDING", location="C", fen_status="localized", text_id="fen_pending")
            result["text_id"] = "fen_pending"
    elif stage == "ENDING":
        if action == "return_entry":
            after.update(stage="END", scene_id="A20.END", location="E", text_id="epilogue", finished=False)
            result["text_id"] = "epilogue"
            result["facts_added"] = _reported_quest_facts(snapshot, "a20_seen")
            after["facts"] = _quest_facts(snapshot, "a20_seen")
        else:
            after.update(stage="END", scene_id="A20.END", location="E", text_id="epilogue", finished=False)
            result["text_id"] = "epilogue"
            result["facts_added"] = _reported_quest_facts(snapshot, "a20_seen")
            after["facts"] = _quest_facts(snapshot, "a20_seen")
    elif stage == "END":
        after.update(finished=True)
        result.update(text_id="epilogue", finished=True)
    after["revision"] = snapshot["revision"] + 1
    if snapshot.get("ruleset") == "A20_QUEST_PROTOTYPE_002" and result.get("battle_event"):
        # Record applied condition deltas. Battle pulses may overkill; nominal
        # strike power remains in the nested battle result for animation/QA.
        applied_to_hilandera = max(0, snapshot["hilandera_condition"] - after["hilandera_condition"])
        healing = result["battle_event"].get("healing_applied", 0)
        applied_to_tovan = max(0, snapshot["tovan_condition"] + healing - after["tovan_condition"])
        result["damage_to_hilandera"] = applied_to_hilandera
        result["damage_to_tovan"] = applied_to_tovan
    result.update(scene_after=after["scene_id"], stage_after=after["stage"],
                  revision=after["revision"], campaign_write=False)
    return result, after


def project_a20_battle(snapshot: dict[str, Any]) -> dict[str, Any]:
    pulse = snapshot.get("pulse")
    if (snapshot.get("experience") != "a20_battle_lab"
            or snapshot.get("ruleset") not in {"A20_BATTLE_PROTOTYPE_001", "A20_BATTLE_PROTOTYPE_002"}
            or isinstance(pulse, bool) or not isinstance(pulse, int)
            or not 1 <= pulse <= len(A20_BATTLE_PHASES)):
        raise ConflictError("A20 battle snapshot is invalid")
    if snapshot.get("finished") is True:
        return {"mode": "a20_battle_lab", "choices": [], "phase": None,
                "boundary": "TECH_CHECKPOINT", "campaign_write": False}
    phase = A20_BATTLE_PHASES[pulse - 1]
    choices = ["ATTACK", "EVADE", "DEFEND", "OBSERVE"]
    if snapshot.get("reserve", 0) >= 1:
        choices.append("G01")
    if snapshot.get("reserve", 0) >= 2 and snapshot.get("tovan_condition", 100) < 100:
        choices.append("HEAL")
    choices.append("RETREAT")
    return {"mode": "a20_battle_lab", "choices": choices, "phase": phase,
            "boundary": None, "campaign_write": False}


def resolve_a20_battle_action(snapshot: dict[str, Any], action: str) -> tuple[dict[str, Any], dict[str, Any]]:
    """Deterministic multi-pulse combat sandbox; every result stays out of campaign state."""
    projection = project_a20_battle(snapshot)
    if snapshot.get("finished") is True or action not in projection["choices"]:
        raise ConflictError("A20 battle action is not available")
    pulse = snapshot["pulse"]
    phase = A20_BATTLE_PHASES[pulse - 1]
    after = dict(snapshot)
    result: dict[str, Any] = {"ruleset": snapshot["ruleset"], "pulse": pulse,
                              "scene_id": phase["scene"], "guide_intervention": action,
                              "campaign_write": False, "cost_applied": 0,
                              "healing_applied": 0, "barrier_applied": False,
                              "tovan_attack": None, "enemy_attack": None,
                              "damage_to_hilandera": 0, "damage_to_tovan": 0,
                              "effect_cues": [], "body_cues": [], "outcome": None}
    if action == "RETREAT":
        after.update(revision=snapshot["revision"] + 1, stage="DONE", finished=True,
                     outcome="retreat_checkpoint")
        result.update(outcome="retreat_checkpoint", narrative="Tovan rompe contacto y se retira al checkpoint del laboratorio.",
                      boundary="TECH_CHECKPOINT")
        return result, after

    # The Guide suggests one intervention. Tovan independently selects a viable
    # physical action using the same fixed policy on every replay.
    if action == "ATTACK":
        raider_action = "strike" if snapshot["tovan_condition"] > 25 else "defend"
    elif action == "EVADE":
        raider_action = "evade"
    elif action == "DEFEND":
        raider_action = "defend"
    elif action == "OBSERVE":
        raider_action = ("strike" if pulse in {1, 3, 5}
                         and snapshot["tovan_condition"] > 40 else "defend")
    elif action == "G01":
        if snapshot["reserve"] < 1:
            raise ConflictError("G01 reserve is insufficient")
        after["reserve"] -= 1
        result.update(barrier_applied=True, cost_applied=1, effect_cues=["VFX_G01"])
        raider_action = ("strike" if pulse in {3, 5}
                         and snapshot["tovan_condition"] > 40 else "defend")
    else:  # HEAL
        if snapshot["reserve"] < 2 or snapshot["tovan_condition"] >= 100:
            raise ConflictError("HEAL is not eligible")
        after["reserve"] -= 2
        healed = min(15, 100 - snapshot["tovan_condition"])
        after["tovan_condition"] += healed
        result.update(healing_applied=healed, cost_applied=2, effect_cues=["VFX_HEAL"])
        raider_action = "defend" if after["tovan_condition"] <= 45 else "strike"

    boss_damage = 0
    if raider_action == "strike":
        boss_damage = phase["strike"]
        if pulse == 3 and snapshot.get("flank_open"):
            boss_damage += 10
        if pulse == 5 and snapshot.get("boss_staggered"):
            boss_damage += 10
        result["tovan_attack"] = "golpe_desarmado"
        result["body_cues"].append("TOVAN_ATTACK")
        result["effect_cues"].append("VFX_STRIKE")
    elif raider_action == "defend":
        result["tovan_attack"] = "defensa"
        result["body_cues"].append("TOVAN_DEFEND")
        if pulse == 1 or (pulse == 3 and snapshot.get("flank_open")):
            boss_damage = 14 if pulse == 1 else 12
            result["tovan_attack"] = "contraataque"
            result["body_cues"].append("TOVAN_COUNTER")
            result["effect_cues"].append("VFX_STRIKE")
        if pulse == 2:
            after["flank_open"] = True
    else:
        result["tovan_attack"] = "esquiva"
        result["body_cues"].append("TOVAN_EVADE")
    after["hilandera_condition"] = max(0, snapshot["hilandera_condition"] - boss_damage)
    if snapshot.get("ruleset") == "A20_BATTLE_PROTOTYPE_002":
        result["nominal_damage_to_hilandera"] = boss_damage
        result["damage_to_hilandera"] = max(0, snapshot["hilandera_condition"] - after["hilandera_condition"])
    else:
        result["damage_to_hilandera"] = boss_damage

    enemy_still_active = after["hilandera_condition"] > 0
    enemy_damage = phase["incoming"] if enemy_still_active else 0
    if snapshot.get("boss_staggered"):
        enemy_damage = max(0, enemy_damage - 8)
    if raider_action == "evade":
        enemy_damage = 0
    elif raider_action == "defend":
        enemy_damage = (enemy_damage + 1) // 2
    if result["barrier_applied"]:
        enemy_damage = max(0, enemy_damage - 20)
    after["tovan_condition"] = max(0, after["tovan_condition"] - enemy_damage)
    if snapshot.get("ruleset") == "A20_BATTLE_PROTOTYPE_002":
        result["nominal_damage_to_tovan"] = enemy_damage
        result["damage_to_tovan"] = max(0, snapshot["tovan_condition"] + result["healing_applied"] - after["tovan_condition"])
    else:
        result["damage_to_tovan"] = enemy_damage
    if enemy_still_active:
        result["enemy_attack"] = phase["enemy_attack"]
        result["body_cues"].append("HILANDERA_ATTACK")
    if enemy_damage:
        result["effect_cues"].append("VFX_ENEMY_STRIKE")
    if result["damage_to_hilandera"] >= 22 and after["hilandera_condition"] > 0:
        after["boss_staggered"] = True
    elif snapshot.get("boss_staggered"):
        after["boss_staggered"] = False

    result.update(raider_action=raider_action,
                  tovan_condition_after=after["tovan_condition"],
                  hilandera_condition_after=after["hilandera_condition"],
                  reserve_after=after["reserve"],
                  flank_open=after["flank_open"], boss_staggered=after["boss_staggered"])
    if after["hilandera_condition"] == 0:
        after.update(stage="DONE", finished=True, outcome="victory_test")
        result.update(outcome="victory_test", narrative="La Hilandera cae. Victoria de prueba; sin escritura de campaña.",
                      boundary="TECH_CHECKPOINT")
    elif after["tovan_condition"] == 0:
        after.update(stage="DONE", finished=True, outcome="withdrawn_checkpoint")
        result.update(outcome="withdrawn_checkpoint", narrative="Tovan ya no puede sostener el combate y se retira al checkpoint del laboratorio.",
                      boundary="TECH_CHECKPOINT")
    elif pulse == len(A20_BATTLE_PHASES):
        after.update(stage="DONE", finished=True, outcome="survived_checkpoint")
        result.update(outcome="survived_checkpoint", narrative="Tovan supera los cinco pulsos. Encuentro de prueba cerrado en checkpoint.",
                      boundary="TECH_CHECKPOINT")
    else:
        after.update(stage="PRE_DECISION", pulse=pulse + 1,
                     scene_id=A20_BATTLE_PHASES[pulse]["scene"])
        result.update(outcome="continue", narrative=f"Tovan {('ataca' if raider_action == 'strike' else 'se repliega' if raider_action == 'evade' else 'resiste')}; la Hilandera responde con {phase['enemy_attack']}" if enemy_damage else f"Tovan {('ataca' if raider_action == 'strike' else 'se repliega' if raider_action == 'evade' else 'resiste')}; la Hilandera pierde su oportunidad.",
                      boundary=None, next_scene=after["scene_id"])
    after["revision"] = snapshot["revision"] + 1
    return result, after


def _a01_default_consent_context() -> dict[str, Any]:
    # These are facts established by the authored S02 passage, not client input.
    # The resolver still validates every prerequisite before producing either outcome.
    return {
        "maela_present": True, "ivar_present": True,
        "conversation_voluntary": True, "letter_sealed": True,
        "maela_custodian": True, "ivar_handwriting_recognition_confirmed": True,
        "ivar_not_addressee_acknowledged": True, "private_conversation_possible": True,
        "npc_context_valid": True, "mediation_viable": True, "custody_viable": True,
        "maela_mediation_decision": "pending", "maela_private_share_decision": "pending",
        "maela_custody_decision": "accepted", "ivar_invitation_decision": "pending",
    }


def _a01_context_valid(context: Any, keys: tuple[str, ...]) -> bool:
    return isinstance(context, dict) and all(context.get(key) is True for key in keys)


def _a01_decisions_well_formed(context: Any) -> bool:
    """Malformed NPC decision values must never be interpreted as consent."""
    if not isinstance(context, dict):
        return False
    allowed = {"pending", "accepted", "rejected", "withdrawn"}
    return all(isinstance(context.get(key), str) and context[key] in allowed for key in (
        "maela_mediation_decision", "maela_private_share_decision",
        "maela_custody_decision", "ivar_invitation_decision"))


def resolve_a01_action(snapshot: dict[str, Any], action: str) -> tuple[dict[str, Any], dict[str, Any]]:
    """A01 lab reducer. It commits only authored facts and never grants NPC consent."""
    if action not in A01_ACTIONS or snapshot.get("experience") != "a01":
        raise ConflictError("unsupported A01 lab action")
    after = dict(snapshot)
    facts = list(snapshot.get("facts", []))
    result: dict[str, Any] = {"experience": "a01", "action": action,
                              "campaign_write": False, "world_effect": False}
    if snapshot.get("stage") == "S01" and action in {"ask_private", "examine_seal", "observe"}:
        if action == "ask_private":
            facts.append("letters_maela_testimony")
        elif action == "examine_seal":
            facts.append("letters_lintel_seen")
        after.update(stage="S02", scene_id="A01.S02", text_id=action,
                     facts=facts, decision="pending",
                     consent_context=_a01_default_consent_context())
        result.update(scene_id="A01.S02", text_id=action,
                      fact=facts[-1] if action != "observe" else None)
    elif snapshot.get("stage") == "S02" and action in {"mediate", "guard_closed"}:
        context = snapshot.get("consent_context")
        required = ("maela_present", "ivar_present", "conversation_voluntary", "letter_sealed",
                    "maela_custodian", "ivar_handwriting_recognition_confirmed",
                    "ivar_not_addressee_acknowledged", "private_conversation_possible", "npc_context_valid")
        valid = _a01_context_valid(context, required) and _a01_decisions_well_formed(context)
        evidence = {
            "scene_id": "A01.S02",
            **({key: context.get(key) for key in required} if isinstance(context, dict) else {}),
            "actual_raider_action": action,
            "maela_custody_decision": context.get("maela_custody_decision") if isinstance(context, dict) else None,
        }
        family = None
        if action == "mediate":
            consent = (valid and context.get("mediation_viable") is True
                       and context.get("maela_mediation_decision") in {"pending", "accepted"}
                       and context.get("maela_private_share_decision") in {"pending", "accepted"}
                       and context.get("ivar_invitation_decision") in {"pending", "accepted"})
            if consent:
                # Authored A01-CONSENT-001 policy for this exact, validated S02 context.
                evidence.update(maela_mediation_decision="accepted", sealed_turn_confirmed=True,
                                reverse_addressee="Maela", maela_private_share_decision="accepted",
                                maela_invitation_confirmed=True, ivar_invitation_decision="accepted")
                family = "letters_consent"
            elif (valid and context.get("custody_viable") is True
                  and context.get("maela_custody_decision") == "accepted"):
                # A suggestion to mediate is not consent. Maela may independently retain custody.
                evidence.update(maela_mediation_decision=context.get("maela_mediation_decision"),
                                sealed_turn_confirmed=None, reverse_addressee=None,
                                maela_private_share_decision=context.get("maela_private_share_decision"),
                                maela_invitation_confirmed=None,
                                ivar_invitation_decision=context.get("ivar_invitation_decision"))
                evidence["actual_raider_action"] = "guard_closed"
                family = "letters_guarded"
        elif (valid and context.get("custody_viable") is True
              and context.get("maela_custody_decision") == "accepted"):
            family = "letters_guarded"
            evidence.update(sealed_turn_confirmed=None, reverse_addressee=None,
                            maela_mediation_decision=None, maela_private_share_decision=None,
                            maela_invitation_confirmed=None, ivar_invitation_decision=None)
        if family:
            facts.append(family)
            memory = "table_for_two" if family == "letters_consent" else "closed_envelope"
            selector = "s03a" if family == "letters_consent" else "s03b"
            text_id = "consent" if family == "letters_consent" else "guarded"
            after.update(stage="END", scene_id="A01.END", text_id=text_id,
                         facts=facts, decision=family, memory=memory)
            result.update(scene_id="A01.END", text_id=selector, output_selector=selector,
                          fact=family, memory=memory, npc_consent_inferred=False,
                          consent_evidence=evidence, decision=family)
        else:
            # Unknown, withdrawn, or invalid context remains pending with no outcome.
            after.update(decision="pending")
            result.update(scene_id="A01.S02", text_id="pending", npc_consent_inferred=False,
                          consent_evidence=evidence, pending=True)
    elif snapshot.get("stage") == "END" and action == "close":
        families = [fact for fact in facts if fact in {"letters_consent", "letters_guarded"}]
        if len(families) != 1 or snapshot.get("decision") != families[0]:
            raise ConflictError("A01 terminal family is missing or inconsistent")
        family = families[0]
        facts.append("A01_seen")
        after.update(stage="DONE", scene_id="A01.END", text_id="closing",
                     facts=facts, finished=True,
                     chronicle=[*snapshot.get("chronicle", []), family])
        result.update(scene_id="A01.END", text_id="closing", fact="A01_seen",
                      chronicle_entry=family, finished=True, decision=family)
    else:
        raise ConflictError("A01 action is not available in the current scene")
    after["revision"] = int(snapshot["revision"]) + 1
    return result, after


def apply_authorized_learning(snapshot: dict[str, Any], result: dict[str, Any],
                              rules: dict[str, Any]) -> dict[str, Any]:
    """Pure, internal projection for an explicitly authorized Raider technique.

    This helper is deliberately not wired to a player action or exposed over HTTP.
    It requires a persisted-result-shaped input and an exact authored rule; callers
    may invoke it from a reducer only after the Store has confirmed the event.
    """
    import copy
    after = copy.deepcopy(snapshot)
    if not isinstance(snapshot, dict) or not isinstance(result, dict) or not isinstance(rules, dict):
        return after
    milestone = result.get("milestone_id")
    rule = rules.get(milestone) if isinstance(milestone, str) else None
    if not isinstance(rule, dict):
        return after
    required = ("actor_id", "scene_id", "actual_action", "outcome_id")
    if (not all(isinstance(result.get(key), str) and result[key] for key in required)
            or result.get("effect_applied") is not True
            or rule.get("authorized") is not True or rule.get("compatible") is not True
            or rule.get("owner_kind") != "raider_technique"
            or not all(rule.get(key) == result.get(key) for key in required)):
        return after
    capability = rule.get("capability_id")
    if not isinstance(capability, str) or not capability or len(capability) > 160:
        return after
    techniques = after.get("techniques", [])
    milestones = after.get("milestone_ids", [])
    if not isinstance(techniques, list) or not isinstance(milestones, list):
        return copy.deepcopy(snapshot)
    if milestone not in milestones:
        after["milestone_ids"] = [*milestones, milestone]
    if capability not in techniques:
        after["techniques"] = [*techniques, capability]
    return after


def project_reference(facts: dict[str, Any]) -> dict[str, Any]:
    """Pure projection used by Q01–Q46; it never opens a store or changes facts."""
    rm02, matrix = load_rm02(), load_cue_matrix()
    committed = predicate("committed", facts, rm02)
    invalid = consistency_error(facts, rm02)
    predecision = predicate("announce", facts, rm02)
    if facts.get("stage") == "PRE_DECISION":
        choices: list[str] = []
        if predecision:
            if predicate("ordinary_cover_valid", facts, rm02):
                choices.append("A")
            if predicate("ordinary_defense_valid", facts, rm02):
                choices.append("B")
            if predicate("viable_action_exists", facts, rm02):
                choices.append("O")
            if predicate("g01_eligible", facts, rm02):
                choices.append("G01")
        return {
            "cues": ["T01", "H01", "H02"] if predecision else [],
            "text": "threat" if predecision else None,
            "choices": choices,
            "boundary": None if predecision else "TECH_CHECKPOINT",
        }

    result_id = None
    eligible_text = None
    cues: list[str] = []
    if committed and not invalid:
        for candidate in rm02["results"]:
            if all(predicate(name, facts, rm02) for name in candidate["requires"]):
                result_id = candidate["id"]
                for text_id in candidate.get("text_candidates", []):
                    text = rm02["texts"].get(text_id)
                    if text and all(predicate(name, facts, rm02) for name in text["requires"]):
                        eligible_text = text_id
                        break
                break
        # Cue matrix v004 names stage/beat contracts while RM02 holds the
        # authoritative result predicates. Apply each binding to its explicit
        # RM02 facts; never turn a missing condition into truth.
        cue_checks = {
            "SUPPORT": ("committed", "support_confirmed"),
            "RAIDER_EVADE": ("committed", "resolved_action_evade"),
            "RAIDER_DEFEND": ("committed", "resolved_action_defend"),
            "ENEMY_ATTACK": ("committed", "threat_executed"),
            "GROUND_CONTACT": ("committed", "threat_executed", "ground_contact"),
            "ACTOR_CONTACT": ("committed", "threat_executed", "actor_hit_confirmed"),
            "RECOVERY_ACTOR": ("committed", "actor_recovery_confirmed"),
            "RECOVERY_ENEMY": ("committed", "enemy_recovery_confirmed"),
        }
        for beat in matrix.get("beats", []):
            beat_id = beat.get("id") or beat.get("event")
            if beat.get("stage", "postcommit") != "postcommit":
                continue
            checks = cue_checks.get(beat_id)
            if checks is None:
                continue
            if beat_id == "SUPPORT":
                binding = facts.get("g01_presentation_binding", facts.get("g01_binding_validated"))
                if binding is not True:
                    continue
            if all(predicate(name, facts, rm02) for name in checks):
                for cue in beat.get("demands", []):
                    # T02 is the confirmed guard-entry cue, T04 is the defense
                    # attempt cue; RM02 keeps these conditions independent.
                    if cue == "T02" and not predicate("guard_enter_confirmed", facts, rm02):
                        continue
                    if cue not in cues:
                        cues.append(cue)
    support_text = None
    barrier = rm02["texts"].get("barrier")
    if committed and not invalid and barrier and all(
        predicate(name, facts, rm02) for name in barrier["requires"]
    ):
        support_text = "barrier"

    if not committed or invalid:
        boundary = "TECH_CHECKPOINT"
    elif facts.get("retreat_save_failed") is True:
        boundary = "TECH_CHECKPOINT"
    elif predicate("retreat_committed", facts, rm02):
        boundary = "RETREAT_THEN_CHECKPOINT"
    elif predicate("safe_anchor_confirmed", facts, rm02):
        boundary = "CHECKPOINT"
    else:
        boundary = "TECH_CHECKPOINT"

    retreat_offer = committed and predicate("route_verified", facts, rm02)
    boundary_text = ("retreat" if boundary == "RETREAT_THEN_CHECKPOINT" else
                     "checkpoint" if boundary == "CHECKPOINT" else None)
    out: dict[str, Any] = {
        "result": result_id if committed and not invalid else None,
        "cues": cues if committed and not invalid else [],
        "text": eligible_text if committed and not invalid else None,
        "boundary": boundary,
        "boundaryText": boundary_text,
        "retreatOffer": bool(retreat_offer),
        "supportText": support_text,
        "damageKnown": predicate("damage_known", facts, rm02),
    }
    return out


class EventStore:
    """One local fixture store; encounter and immutable event write atomically."""
    def __init__(self, path: str | Path, *, fail_before_commit: bool = False):
        self.path = Path(path)
        self.fail_before_commit = fail_before_commit
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        with self._connection() as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.executescript("""
                CREATE TABLE IF NOT EXISTS encounters(
                    encounter_id TEXT PRIMARY KEY,
                    revision INTEGER NOT NULL,
                    snapshot_json TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS events(
                    encounter_id TEXT NOT NULL,
                    phase_id TEXT NOT NULL,
                    event_id TEXT NOT NULL,
                    revision INTEGER NOT NULL,
                    request_json TEXT NOT NULL,
                    result_json TEXT NOT NULL,
                    snapshot_json TEXT NOT NULL,
                    payload_sha256 TEXT NOT NULL,
                    PRIMARY KEY(encounter_id,phase_id,event_id)
                );
                CREATE TABLE IF NOT EXISTS lab_states(
                    namespace TEXT PRIMARY KEY,
                    revision INTEGER NOT NULL,
                    snapshot_json TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS lab_events(
                    namespace TEXT NOT NULL,
                    event_id TEXT NOT NULL,
                    revision INTEGER NOT NULL,
                    request_json TEXT NOT NULL,
                    result_json TEXT NOT NULL,
                    snapshot_json TEXT NOT NULL,
                    payload_sha256 TEXT NOT NULL,
                    PRIMARY KEY(namespace,event_id),
                    UNIQUE(namespace,revision)
                );
            """)

    def lab_create(self, namespace: str, snapshot: dict[str, Any]) -> tuple[dict[str, Any], bool]:
        """Initialize an extensible RM09 lab namespace in the same SQLite store."""
        if not namespace or len(namespace) > 160 or snapshot.get("namespace") != namespace:
            raise ConflictError("lab namespace is invalid")
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT snapshot_json FROM lab_states WHERE namespace=?", (namespace,)).fetchone()
            if row:
                db.execute("ROLLBACK")
                existing = self.lab_state(namespace)
                if existing is None:
                    raise PersistenceError("existing lab state disappeared during validation")
                return existing, False
            db.execute("INSERT INTO lab_states VALUES(?,?,?)", (namespace, 0, canonical(snapshot)))
            db.execute("COMMIT")
        state = self.lab_state(namespace)
        if state != snapshot:
            raise PersistenceError("lab initialization read-back mismatch")
        return state, True

    def lab_state(self, namespace: str) -> dict[str, Any] | None:
        with self._connection() as db:
            db.execute("BEGIN")
            row = db.execute("SELECT revision,snapshot_json FROM lab_states WHERE namespace=?", (namespace,)).fetchone()
            if not row:
                db.execute("COMMIT")
                return None
            snapshot = self._validate_lab_history(db, namespace, row)
            db.execute("COMMIT")
            return snapshot

    def _validate_lab_history(self, db: sqlite3.Connection, namespace: str,
                              state_row: sqlite3.Row) -> dict[str, Any]:
        """Validate state/event identity and payload chain inside the caller's SQLite snapshot."""
        snapshot = self._json(state_row["snapshot_json"], "lab snapshot")
        revision = state_row["revision"]
        if snapshot.get("namespace") != namespace or snapshot.get("revision") != revision:
            raise PersistenceError("lab snapshot identity/revision mismatch")
        events = db.execute("SELECT event_id,revision,request_json,result_json,snapshot_json,payload_sha256 "
                            "FROM lab_events WHERE namespace=? ORDER BY revision", (namespace,)).fetchall()
        if revision == 0:
            if events or snapshot.get("last_event_id") is not None:
                raise PersistenceError("initial lab state conflicts with event history")
            return snapshot
        if len(events) != revision:
            raise PersistenceError("lab event history is incomplete")
        first_result = self._json(events[0]["result_json"], "first lab event result")
        if namespace == "a01":
            previous = initial_a01_snapshot(namespace)
        elif namespace == "a20_battle":
            battle_ruleset = first_result.get("ruleset", "A20_BATTLE_PROTOTYPE_001")
            previous = initial_a20_battle_snapshot(namespace, ruleset=battle_ruleset)
        elif namespace == "a20_quest":
            quest_ruleset = first_result.get("ruleset", "A20_QUEST_PROTOTYPE_001")
            previous = initial_a20_quest_snapshot(namespace, ruleset=quest_ruleset)
        else:
            previous = None
        for expected, event in enumerate(events, 1):
            request = self._json(event["request_json"], "lab event request")
            result = self._json(event["result_json"], "lab event result")
            event_snapshot = self._json(event["snapshot_json"], "lab event snapshot")
            digest = hashlib.sha256(canonical(request).encode("utf-8")).hexdigest()
            if (event["revision"] != expected or request.get("namespace") != namespace
                    or request.get("revision") != expected or request.get("event_id") != event["event_id"]
                    or event["payload_sha256"] != digest
                    or event_snapshot.get("namespace") != namespace
                    or event_snapshot.get("revision") != expected
                    or event_snapshot.get("last_event_id") != event["event_id"]
                    or not isinstance(result, dict)):
                raise PersistenceError("lab event identity, payload, or revision chain is invalid")
            if previous is not None:
                try:
                    if namespace == "a01":
                        outcome, following = resolve_a01_action(previous, request["action"])
                    elif namespace == "a20_battle":
                        outcome, following = resolve_a20_battle_action(previous, request["action"])
                    else:
                        outcome, following = resolve_a20_quest_action(previous, request["action"])
                except (ConflictError, KeyError, TypeError, ValueError) as exc:
                    raise PersistenceError(f"invalid {namespace} history transition") from exc
                following["last_event_id"] = event["event_id"]
                if canonical(outcome) != canonical(result) or canonical(following) != canonical(event_snapshot):
                    raise PersistenceError(f"{namespace} reducer outcome differs from committed history")
                previous = following
        latest = events[-1]
        if (latest["event_id"] != snapshot.get("last_event_id")
                or self._json(latest["snapshot_json"], "latest lab event snapshot") != snapshot):
            raise PersistenceError("lab snapshot does not match its committed event")
        return snapshot

    def lab_latest_event(self, namespace: str) -> dict[str, Any] | None:
        with self._connection() as db:
            row = db.execute("SELECT * FROM lab_events WHERE namespace=? ORDER BY revision DESC LIMIT 1", (namespace,)).fetchone()
        if not row:
            return None
        request = self._json(row["request_json"], "lab event request")
        result = self._json(row["result_json"], "lab event result")
        snapshot = self._json(row["snapshot_json"], "lab event snapshot")
        digest = hashlib.sha256(canonical(request).encode("utf-8")).hexdigest()
        if digest != row["payload_sha256"] or snapshot.get("revision") != row["revision"]:
            raise PersistenceError("lab event read-back mismatch")
        result.update(persisted=True, storage_receipt_valid=True)
        return {"request": request, "result": result, "snapshot": snapshot, "payload_sha256": digest}

    def lab_commit_once(self, namespace: str, request: dict[str, Any], reducer: Any) -> tuple[dict[str, Any], str]:
        """Commit a deterministic lab action once; replay/conflict is checked before reduction."""
        required = {"namespace", "event_id", "revision", "action"}
        if (not isinstance(request, dict) or set(request) != required
                or request["namespace"] != namespace
                or not isinstance(request["event_id"], str) or not request["event_id"]
                or not isinstance(request["action"], str)
                or isinstance(request["revision"], bool) or not isinstance(request["revision"], int)):
            raise ConflictError("lab request schema is invalid")
        request_json = canonical(request)
        digest = hashlib.sha256(request_json.encode("utf-8")).hexdigest()
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            old = db.execute("SELECT * FROM lab_events WHERE namespace=? AND event_id=?",
                             (namespace, request["event_id"])).fetchone()
            if old:
                if old["request_json"] != request_json:
                    db.execute("ROLLBACK")
                    raise ConflictError("lab event ID has a different payload")
                live = db.execute("SELECT revision,snapshot_json FROM lab_states WHERE namespace=?",
                                  (namespace,)).fetchone()
                if live:
                    try:
                        self._validate_lab_history(db, namespace, live)
                    except PersistenceError:
                        db.execute("ROLLBACK")
                        raise
                committed_snapshot = self._json(old["snapshot_json"], "lab event snapshot")
                if (not live or live["revision"] < old["revision"]
                        or self._json(live["snapshot_json"], "lab snapshot") != committed_snapshot):
                    db.execute("ROLLBACK")
                    raise ConflictError("lab replay current state does not match committed event")
                old_event = {"request": self._json(old["request_json"], "lab event request"),
                             "result": self._json(old["result_json"], "lab event result"),
                             "snapshot": self._json(old["snapshot_json"], "lab event snapshot"),
                             "payload_sha256": old["payload_sha256"]}
                db.execute("ROLLBACK")
                if (old_event["request"] != request
                        or hashlib.sha256(canonical(request).encode("utf-8")).hexdigest() != old_event["payload_sha256"]):
                    raise PersistenceError("lab replay could not be reconciled")
                old_event["result"].update(persisted=True, storage_receipt_valid=True)
                return old_event, "replay"
            live = db.execute("SELECT revision,snapshot_json FROM lab_states WHERE namespace=?", (namespace,)).fetchone()
            if not live or live["revision"] + 1 != request["revision"]:
                db.execute("ROLLBACK")
                raise ConflictError("lab state is missing or stale")
            try:
                self._validate_lab_history(db, namespace, live)
            except PersistenceError:
                db.execute("ROLLBACK")
                raise
            before = self._json(live["snapshot_json"], "lab snapshot")
            prior = db.execute("SELECT event_id,revision,snapshot_json FROM lab_events WHERE namespace=? ORDER BY revision DESC LIMIT 1",
                               (namespace,)).fetchone()
            if ((live["revision"] == 0 and (prior is not None or before.get("last_event_id") is not None))
                    or (live["revision"] > 0 and (prior is None
                        or prior["revision"] != live["revision"]
                        or prior["event_id"] != before.get("last_event_id")
                        or self._json(prior["snapshot_json"], "prior lab event snapshot") != before))):
                db.execute("ROLLBACK")
                raise ConflictError("lab live state differs from the last committed event")
            result, after = reducer(before, request["action"])
            if (not isinstance(result, dict) or not isinstance(after, dict)
                    or after.get("namespace") != namespace
                    or after.get("revision") != request["revision"]):
                db.execute("ROLLBACK")
                raise PersistenceError("lab reducer returned an invalid transition")
            after["last_event_id"] = request["event_id"]
            db.execute("UPDATE lab_states SET revision=?,snapshot_json=? WHERE namespace=?",
                       (request["revision"], canonical(after), namespace))
            db.execute("INSERT INTO lab_events VALUES(?,?,?,?,?,?,?)",
                       (namespace, request["event_id"], request["revision"], request_json,
                        canonical(result), canonical(after), digest))
            db.execute("COMMIT")
        snapshot = self.lab_state(namespace)
        event = self.lab_latest_event(namespace)
        if snapshot != after or not event or event["payload_sha256"] != digest:
            raise PersistenceError("lab commit read-back mismatch")
        return event, "ok"

    def _connect(self) -> sqlite3.Connection:
        try:
            db = sqlite3.connect(self.path, timeout=3.0, isolation_level=None)
            db.row_factory = sqlite3.Row
            # SQLite stores synchronous per connection, so set it for every
            # connection that may participate in a write or read-back.
            db.execute("PRAGMA synchronous=FULL")
            return db
        except sqlite3.Error as exc:
            raise PersistenceError(f"database open/configuration failed: {exc}") from exc

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        db = self._connect()
        try:
            yield db
        finally:
            db.close()

    @staticmethod
    def _json(raw: str, label: str) -> dict[str, Any]:
        try:
            value = json.loads(raw)
        except (json.JSONDecodeError, TypeError) as exc:
            raise PersistenceError(f"stored {label} JSON is invalid") from exc
        if not isinstance(value, dict):
            raise PersistenceError(f"stored {label} JSON is not an object")
        return value

    @staticmethod
    def _validate_request(request: Any) -> dict[str, Any]:
        required = {"encounter_id", "phase_id", "event_id", "revision", "fixture_id", "intervention"}
        if not isinstance(request, dict) or set(request) != required:
            raise ConflictError("request schema is invalid")
        for key in ("encounter_id", "phase_id", "event_id", "fixture_id", "intervention"):
            if not isinstance(request[key], str) or not request[key] or len(request[key]) > 160:
                raise ConflictError(f"request {key} is invalid")
        revision = request["revision"]
        if isinstance(revision, bool) or not isinstance(revision, int) or revision < 1:
            raise ConflictError("request revision is invalid")
        if request["intervention"] not in {"A", "B", "O", "G01", "ADVANCE"}:
            raise ConflictError("request intervention is invalid")
        try:
            canonical(request)
        except (TypeError, ValueError) as exc:
            raise ConflictError("request is not canonical JSON") from exc
        return request

    def create(self, snapshot: dict[str, Any]) -> tuple[dict[str, Any], bool]:
        if not isinstance(snapshot, dict) or not isinstance(snapshot.get("encounter_id"), str):
            raise PersistenceError("initial snapshot schema is invalid")
        db = self._connect()
        try:
            db.execute("BEGIN IMMEDIATE")
            old = db.execute("SELECT snapshot_json FROM encounters WHERE encounter_id=?",
                             (snapshot["encounter_id"],)).fetchone()
            if old:
                db.execute("ROLLBACK")
                current, event = self.read_state(snapshot["encounter_id"])
                if current is None:
                    raise PersistenceError("existing encounter disappeared during read-back")
                return current, False
            occupied = db.execute("SELECT encounter_id FROM encounters LIMIT 1").fetchone()
            if occupied:
                db.execute("ROLLBACK")
                raise ConflictError("database already belongs to a different encounter")
            db.execute("INSERT INTO encounters VALUES(?,?,?)", (
                snapshot["encounter_id"], snapshot["revision"], canonical(snapshot)))
            db.execute("COMMIT")
        except sqlite3.Error as exc:
            if db.in_transaction:
                db.execute("ROLLBACK")
            raise PersistenceError(str(exc)) from exc
        finally:
            db.close()
        readback, event = self.read_state(snapshot["encounter_id"])
        if readback != snapshot:
            raise PersistenceError("initial snapshot read-back mismatch")
        return readback, True

    def read_state(self, encounter_id: str) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
        """Read encounter and latest event from one SQLite snapshot and verify their relation."""
        try:
            with self._connection() as db:
                db.execute("BEGIN")
                encounter = db.execute("SELECT revision,snapshot_json FROM encounters WHERE encounter_id=?",
                                       (encounter_id,)).fetchone()
                latest = db.execute("SELECT * FROM events WHERE encounter_id=? ORDER BY revision DESC LIMIT 1",
                                    (encounter_id,)).fetchone()
                db.execute("COMMIT")
        except sqlite3.Error as exc:
            raise PersistenceError(f"consistent state read failed: {exc}") from exc
        if not encounter:
            if latest:
                raise PersistenceError("event exists without its encounter row")
            return None, None
        snapshot = self._json(encounter["snapshot_json"], "encounter snapshot")
        if snapshot.get("encounter_id") != encounter_id or snapshot.get("revision") != encounter["revision"]:
            raise PersistenceError("encounter row identity/revision mismatch")
        event = self._decode_event(latest) if latest else None
        if snapshot.get("stage") not in {"ROUTE", "PRE_DECISION", "POST_COMMIT"}:
            raise PersistenceError("encounter stage is not recognized")
        if encounter["revision"] == 0:
            if event is not None or snapshot.get("last_event_id") is not None:
                raise PersistenceError("revision zero conflicts with event history")
        else:
            if event is None:
                raise PersistenceError("committed snapshot has no event history")
            if (event["snapshot"] != snapshot
                    or event["request"].get("event_id") != snapshot.get("last_event_id")
                    or event["request"].get("revision") != encounter["revision"]):
                raise PersistenceError("snapshot/event identity mismatch")
        if snapshot.get("stage") == "POST_COMMIT" and snapshot.get("finished") is False:
            raise PersistenceError("terminal snapshot is marked unfinished")
        return snapshot, event

    def snapshot(self, encounter_id: str) -> dict[str, Any] | None:
        return self.read_state(encounter_id)[0]

    def latest_event(self, encounter_id: str) -> dict[str, Any] | None:
        return self.read_state(encounter_id)[1]

    def event(self, identity: tuple[str, str, str]) -> dict[str, Any] | None:
        encounter_id, phase_id, event_id = identity
        with self._connection() as db:
            db.execute("BEGIN")
            row = db.execute("SELECT * FROM events WHERE encounter_id=? AND phase_id=? AND event_id=?",
                             identity).fetchone()
            live = db.execute("SELECT revision,snapshot_json FROM encounters WHERE encounter_id=?",
                              (encounter_id,)).fetchone()
            latest = db.execute("SELECT event_id,revision FROM events WHERE encounter_id=? ORDER BY revision DESC LIMIT 1",
                                (encounter_id,)).fetchone()
            db.execute("COMMIT")
        if not row:
            return None
        event = self._decode_event(row)
        if not live or not latest or latest["event_id"] != event_id or latest["revision"] != event["request"]["revision"]:
            raise PersistenceError("event is not the current encounter revision")
        snapshot = self._json(live["snapshot_json"], "encounter snapshot")
        if (live["revision"] != event["request"]["revision"] or snapshot != event["snapshot"]
                or snapshot.get("last_event_id") != event_id):
            raise PersistenceError("event read-back does not match current encounter snapshot")
        return event

    def _decode_event(self, row: sqlite3.Row) -> dict[str, Any]:
        request = self._json(row["request_json"], "event request")
        result = self._json(row["result_json"], "event result")
        snapshot = self._json(row["snapshot_json"], "event snapshot")
        request = self._validate_request(request)
        if (request["encounter_id"] != row["encounter_id"]
                or request["phase_id"] != row["phase_id"]
                or request["event_id"] != row["event_id"]
                or request["revision"] != row["revision"]):
            raise PersistenceError("stored event identity/revision mismatch")
        for key in ("encounter_id", "phase_id", "event_id", "revision", "fixture_id", "intervention"):
            if key in result and not _equal(result[key], request[key]):
                raise PersistenceError(f"stored event result {key} does not match request identity")
        digest = hashlib.sha256(canonical(request).encode("utf-8")).hexdigest()
        if digest != row["payload_sha256"]:
            raise PersistenceError("stored request hash/readback mismatch")
        expected_stages = {"ROUTE", "PRE_DECISION"} if request["intervention"] == "ADVANCE" else {"POST_COMMIT"}
        if (snapshot.get("revision") != row["revision"]
                or snapshot.get("encounter_id") != row["encounter_id"]
                or snapshot.get("last_event_id") != row["event_id"]
                or snapshot.get("stage") not in expected_stages):
            raise PersistenceError("stored event snapshot/revision mismatch")
        # Only materialize POST_COMMIT flags after independent readback verifies
        # both rows and request identity. They are never trusted from resolver data.
        verified = dict(result)
        verified.update(persisted=True, storage_receipt_valid=True)
        verified.update(encounter_id=request["encounter_id"], phase_id=request["phase_id"],
                        event_id=request["event_id"], revision=request["revision"],
                        fixture_id=request["fixture_id"], intervention=request["intervention"])
        return {"request": request, "result": verified, "snapshot": snapshot,
                "payload_sha256": digest}

    def count(self) -> tuple[int, int]:
        with self._connection() as db:
            e = db.execute("SELECT COUNT(*) FROM encounters").fetchone()[0]
            v = db.execute("SELECT COUNT(*) FROM events").fetchone()[0]
        return int(e), int(v)

    def commit_once(self, request: dict[str, Any], result_factory: Any,
                    before_snapshot: dict[str, Any], *, fault: str | None = None,
                    trace: list[str] | None = None) -> tuple[dict[str, Any], str, list[str]]:
        """Return (verified event, status, trace); detect replay before resolution."""
        request = self._validate_request(request)
        if not isinstance(before_snapshot, dict):
            raise ConflictError("pre-decision snapshot is invalid")
        trace = trace if trace is not None else []
        trace.append("transaction_begin")
        key = tuple(request[k] for k in KEY_FIELDS)
        request_json = canonical(request)
        digest = hashlib.sha256(request_json.encode("utf-8")).hexdigest()
        db = self._connect()
        persistence_failure: Exception | None = None
        try:
            db.execute("BEGIN IMMEDIATE")
            old = db.execute("SELECT * FROM events WHERE encounter_id=? AND phase_id=? AND event_id=?",
                             key).fetchone()
            if old:
                if old["request_json"] != request_json or old["revision"] != request["revision"]:
                    raise ConflictError("event identity has different request/revision")
                db.execute("ROLLBACK")
                event = self.event(key)
                if not event:
                    raise PersistenceError("identical replay readback missing")
                trace.append("readback_ok")
                return event, "replay", trace

            live = db.execute("SELECT revision,snapshot_json FROM encounters WHERE encounter_id=?",
                              (request["encounter_id"],)).fetchone()
            if not live:
                raise ConflictError("encounter not initialized")
            live_snapshot = self._json(live["snapshot_json"], "encounter snapshot")
            is_advance = request["intervention"] == "ADVANCE"
            allowed_stage = "ROUTE" if is_advance else "PRE_DECISION"
            if (live["revision"] != before_snapshot["revision"]
                    or live["revision"] + 1 != request["revision"]
                    or live_snapshot != before_snapshot
                    or live_snapshot.get("stage") != allowed_stage
                    or live_snapshot.get("finished") is True):
                raise ConflictError("stale revision or encounter is not at the required stage")
            trace.append("resolve_start")
            result = result_factory() if callable(result_factory) else result_factory
            if is_advance:
                if not isinstance(result, dict) or result.get("node_before") != before_snapshot.get("node"):
                    raise PersistenceError("advance result does not match current node")
                after = dict(before_snapshot)
                patch = result.get("snapshot_patch")
                if not isinstance(patch, dict):
                    raise PersistenceError("advance result has no snapshot patch")
                after.update(patch)
                if after.get("node") == before_snapshot.get("node"):
                    raise ConflictError("advance did not change the node")
                expected_node = {"E": "U", "U": "G", "G": "C"}.get(before_snapshot.get("node"))
                if after.get("node") != expected_node:
                    raise ConflictError("advance did not follow the next MVP node")
                if not isinstance(after.get("campaign_write"), bool) or after["campaign_write"]:
                    raise PersistenceError("advance cannot write campaign state")
                after.update(revision=request["revision"], last_event_id=request["event_id"])
                after["phase_id"] = "A20.S04" if after["node"] == "C" else "MVP01.ROUTE"
            else:
                result = _validate_confirmed_result(request, result, before_snapshot)
                after = dict(before_snapshot)
                after.update(revision=request["revision"], stage="POST_COMMIT", phase_id="POST_COMMIT",
                             last_event_id=request["event_id"], resolved_action=result["resolved_action"])
                if before_snapshot.get("mode") == "mvp01":
                    after["finished"] = True
                    if "reserve_after" in result:
                        reserve_after = result["reserve_after"]
                        if isinstance(reserve_after, bool) or not isinstance(reserve_after, int) or reserve_after < 0:
                            raise PersistenceError("MVP01 resolver returned an invalid reserve")
                        after["reserve"] = reserve_after
            for source, target in (("actor_position_after", "actor_position"),
                                   ("enemy_position_after", "enemy_position"),
                                   ("condition_after", "condition")):
                if source in result:
                    after[target] = result[source]
            stored_result = dict(result, persisted=False, storage_receipt_valid=False)
            db.execute("UPDATE encounters SET revision=?,snapshot_json=? WHERE encounter_id=?",
                       (request["revision"], canonical(after), request["encounter_id"]))
            db.execute("INSERT INTO events VALUES(?,?,?,?,?,?,?,?)", (
                request["encounter_id"], request["phase_id"], request["event_id"],
                request["revision"], request_json, canonical(stored_result), canonical(after), digest))
            if fault == "before_commit" or self.fail_before_commit:
                raise OSError("injected pre-commit failure")
            db.execute("COMMIT")
            trace.append("commit_ok")
            if fault == "crash_after_commit":
                import os
                os._exit(75)
        except ConflictError:
            if db.in_transaction:
                db.execute("ROLLBACK")
            raise
        except (PersistenceError, sqlite3.Error, OSError, ValueError, TypeError) as exc:
            if db.in_transaction:
                try:
                    db.execute("ROLLBACK")
                except sqlite3.Error:
                    pass
            persistence_failure = exc
        finally:
            db.close()

        if persistence_failure is not None:
            # COMMIT can fail after SQLite has durably completed it. Reconcile
            # by immutable event identity and exact request before allowing retry.
            try:
                event = self.event(key)
                if event and event["request"] == request:
                    trace.append("readback_ok")
                    return event, "replay", trace
            except PersistenceError:
                pass
            raise PersistenceError(f"write/readback not confirmed: {type(persistence_failure).__name__}") from persistence_failure

        snapshot, event = self.read_state(request["encounter_id"])
        if not event or not snapshot or snapshot != after or event["snapshot"] != after:
            raise PersistenceError("commit readback did not match event and encounter rows")
        if event["payload_sha256"] != digest:
            raise PersistenceError("request hash/readback mismatch")
        trace.append("readback_ok")
        return event, "ok", trace
