#!/usr/bin/env python3
"""Single offline CLI adapter for the RM09 deterministic fixture demo."""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path
from typing import Any

from engine import (
    ConflictError, EventStore, PersistenceError, canonical, load_rm02,
    project_reference, resolve_mvp_effect, resolve_mvp_policy,
    SANCTUARY_ACTIONS, initial_sanctuary_snapshot, resolve_sanctuary_action,
    A01_ACTIONS, initial_a01_snapshot, resolve_a01_action,
    A20_BATTLE_ACTIONS, initial_a20_battle_snapshot, project_a20_battle,
    resolve_a20_battle_action,
    A20_QUEST_ACTIONS, initial_a20_quest_snapshot, project_a20_quest,
    resolve_a20_quest_action,
)


def emit(value: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False) + "\n")
    sys.stdout.flush()


def response(status: str, snapshot: dict[str, Any] | None, event: dict[str, Any] | None,
             trace: list[str], *, choices: list[str] | None = None,
             logical_cues: list[str] | None = None, played_cues: list[str] | None = None,
             result: str | None = None, boundary: str | None = None,
             text_id: str | None = None, fallback: bool = False) -> dict[str, Any]:
    return {
        "status": status,
        "snapshot": snapshot,
        "event": event,
        "trace": trace,
        "presentation": {
            "choices": choices or [],
            "result": result,
            "logical_cues": logical_cues or [],
            "played_cues": played_cues or [],
            "fallback": fallback,
            "mode": "technical_fixture",
            "boundary": boundary,
            "text_id": text_id,
        },
    }


def initial_snapshot(fixture: str) -> dict[str, Any]:
    if fixture == "MVP01":
        return {
            "encounter_id": "lab:A20.S04:mvp01", "fixture_id": "MVP01",
            "phase_id": "MVP01.ROUTE", "revision": 0, "stage": "ROUTE",
            "mode": "mvp01", "node": "E", "scene": "E",
            "actor_position": [176, 442], "enemy_position": "not_active",
            "condition": "mvp01:initial", "reserve": 1, "finished": False,
            "campaign_write": False, "route_verified": False,
            "safe_anchor_confirmed": False, "last_event_id": None,
        }
    namespace = "lab" if fixture == "MVP-01" else "fixture"
    return {
        "encounter_id": f"{namespace}:A20.S04:{fixture.lower()}",
        "fixture_id": fixture,
        "phase_id": "A20.S04",
        "revision": 0,
        "stage": "PRE_DECISION",
        "actor_position": "fixture:initial",
        "enemy_position": "fixture:threat",
        "condition": "fixture:unchanged",
        "campaign_write": False,
    }


def fixture_result(snapshot: dict[str, Any], request: dict[str, Any]) -> dict[str, Any]:
    """A/B fixtures are locked examples, not a combat resolver or gameplay rules."""
    if snapshot["fixture_id"] == "MVP01":
        facts = {"base_scores": {"evade": 1, "defend": 2},
                 "viable": {"evade": True, "defend": True},
                 "g01_eligible": True, "reserve": snapshot.get("reserve", 0)}
        policy = resolve_mvp_policy(request["intervention"], facts)
        if policy.get("rejected"):
            raise ConflictError("MVP01 intervention is not eligible in the common lab state")
        action = policy.get("action")
        if action is None:
            raise ConflictError("MVP01 has no viable action")
        base_damage = 0 if action == "evade" else 3
        effect = resolve_mvp_effect(request["intervention"], {
            "g01_eligible": facts["g01_eligible"],
            "g01_authorized_at_resolution": request["intervention"] == "G01",
            "defense_confirmed": action == "defend",
            "actor_hit_confirmed": action == "defend",
            "base_damage": base_damage, "reserve": facts["reserve"],
        })
        if effect.get("rejected"):
            raise ConflictError("MVP01 power is not eligible or has no reserve")
        damaged = bool(effect["damage_applied"])
        result = {
            "fixture_id": "MVP01", "encounter_id": request["encounter_id"],
            "phase_id": request["phase_id"], "event_id": request["event_id"],
            "revision": request["revision"], "intervention": request["intervention"],
            "resolved_action": action, "intent_before": request["intervention"],
            "reason_code": "mvp01_candidate_score_policy", "scores": policy["scores"],
            "actor_position_before": snapshot["actor_position"],
            "actor_position_after": snapshot["actor_position"],
            "enemy_position_before": snapshot["enemy_position"],
            "enemy_position_after": snapshot["enemy_position"],
            "condition_before": snapshot["condition"],
            "condition_after": "mvp01:hit" if damaged else snapshot["condition"],
            "damage_applied": effect["damage_applied"],
            "actor_hit_confirmed": action == "defend",
            "ground_contact": False, "cover_reached": False,
            "defense_confirmed": action == "defend", "defense_failed": False,
            "counter_confirmed": False, "barrier_applied": effect["barrier_applied"],
            "mitigation_confirmed": effect["mitigation_confirmed"],
            "safe_anchor_confirmed": False, "route_verified": False,
            "persisted": False, "threat_executed": action == "defend",
            "evade_success": action == "evade", "evade_failed": False,
            "guard_enter_confirmed": action == "defend", "deflected_confirmed": False,
            "stone_fragments_confirmed": False, "column_between_confirmed": None,
            "actor_recovery_confirmed": True, "enemy_recovery_confirmed": True,
            "safe_anchor_metadata_valid": False, "position_matches_safe_anchor": False,
            "route_metadata_valid": False, "storage_receipt_valid": False,
            "fixture_namespace_only": True, "campaign_write": False,
            "cost_applied": effect["cost_applied"],
            "reserve_after": effect["reserve_after"],
            "g01_authorized_at_resolution": request["intervention"] == "G01",
            "g01_eligible": facts["g01_eligible"],
        }
        required = load_rm02()["result_contract"]["required"]
        missing = sorted(set(required) - result.keys())
        if missing:
            raise ValueError(f"MVP01 result missing RM02 fields: {missing}")
        return result
    if snapshot["fixture_id"] == "MVP-01":
        # Same HOLD state for every run. Suggestions affect only the candidate
        # score; observe has no bonus and the stable tie-break is evade.
        # Scene geometry has no accepted contact/cover anchors, so this lab
        # records the selected action without asserting physical outcomes.
        scores = {"evade": 1, "defend": 1}
        if request["intervention"] == "A":
            scores["evade"] += 2
        elif request["intervention"] == "B":
            scores["defend"] += 2
        actual = "evade" if scores["evade"] >= scores["defend"] else "defend"
        result = {
            "fixture_id": "MVP-01", "encounter_id": request["encounter_id"],
            "phase_id": request["phase_id"], "event_id": request["event_id"],
            "revision": request["revision"], "intervention": request["intervention"],
            "resolved_action": actual,
            "intent_before": {"A": "suggest_evade", "B": "suggest_defend", "O": "undecided"}[request["intervention"]],
            "reason_code": "lab_candidate_score_policy", "scores": scores,
            "actor_position_before": snapshot["actor_position"],
            "actor_position_after": snapshot["actor_position"],
            "enemy_position_before": snapshot["enemy_position"],
            "enemy_position_after": snapshot["enemy_position"],
            "condition_before": snapshot["condition"], "condition_after": snapshot["condition"],
            "damage_applied": 0, "actor_hit_confirmed": False,
            "ground_contact": False, "cover_reached": False,
            "defense_confirmed": False, "counter_confirmed": False,
            "barrier_applied": False, "mitigation_confirmed": False,
            "safe_anchor_confirmed": False, "route_verified": False,
            "persisted": False, "threat_executed": False,
            "evade_success": False, "evade_failed": False, "defense_failed": False,
            "guard_enter_confirmed": False, "deflected_confirmed": False,
            "stone_fragments_confirmed": False, "column_between_confirmed": None,
            "actor_recovery_confirmed": False, "enemy_recovery_confirmed": False,
            "safe_anchor_metadata_valid": False, "position_matches_safe_anchor": False,
            "route_metadata_valid": False, "storage_receipt_valid": False,
            "fixture_namespace_only": True, "campaign_write": False, "cost_applied": 0,
        }
        required = load_rm02()["result_contract"]["required"]
        missing = sorted(set(required) - result.keys())
        if missing:
            raise ValueError(f"MVP result missing RM02 fields: {missing}")
        return result
    is_evade = snapshot["fixture_id"] == "RM09_A"
    actual = "evade" if is_evade else "defend"
    result: dict[str, Any] = {
        "fixture_id": snapshot["fixture_id"],
        "encounter_id": request["encounter_id"],
        "phase_id": request["phase_id"],
        "event_id": request["event_id"],
        "revision": request["revision"],
        "intervention": request["intervention"],
        "resolved_action": actual,
        "intent_before": "evade" if request["intervention"] == "A" else
                         "defend" if request["intervention"] == "B" else "undecided",
        "reason_code": "fixture_confirmed_action",
        "actor_position_before": "fixture:initial",
        "actor_position_after": "fixture:initial" if not is_evade else "fixture:cover",
        "enemy_position_before": "fixture:threat",
        "enemy_position_after": "fixture:threat",
        "condition_before": "fixture:unchanged",
        "condition_after": "fixture:unchanged",
        "damage_applied": 0 if is_evade else 3,
        "actor_hit_confirmed": not is_evade,
        "ground_contact": is_evade,
        "cover_reached": is_evade,
        "defense_confirmed": not is_evade,
        "counter_confirmed": False,
        "barrier_applied": False,
        "mitigation_confirmed": False,
        "safe_anchor_confirmed": False,
        "route_verified": False,
        "persisted": False,
        "threat_executed": True,
        "evade_success": is_evade,
        "evade_failed": False,
        "defense_failed": False,
        "guard_enter_confirmed": not is_evade,
        "deflected_confirmed": False,
        "stone_fragments_confirmed": False,
        "column_between_confirmed": None,
        "actor_recovery_confirmed": True,
        "enemy_recovery_confirmed": True,
        "safe_anchor_metadata_valid": False,
        "position_matches_safe_anchor": False,
        "route_metadata_valid": False,
        "storage_receipt_valid": False,
        "fixture_namespace_only": True,
        "campaign_write": False,
        "cost_applied": 0,
    }
    required = load_rm02()["result_contract"]["required"]
    missing = sorted(set(required) - result.keys())
    if missing:
        raise ValueError(f"fixture result missing RM02 fields: {missing}")
    return result


def director(facts: dict[str, Any], *, announce: bool = False) -> dict[str, Any]:
    rm02 = load_rm02()
    if announce:
        data = dict(facts, stage="PRE_DECISION", persisted=False, storage_receipt_valid=False,
                    enemy_active=True, threat_announced=True)
        return project_reference(data)
    # The presentation director may consume consequences only after the Store
    # read-back has materialized both independently verified receipts.
    if facts.get("persisted") is not True or facts.get("storage_receipt_valid") is not True:
        return {"result": None, "cues": [], "text": None,
                "boundary": "TECH_CHECKPOINT", "boundaryText": None,
                "retreatOffer": False, "supportText": None, "damageKnown": None}
    data = dict(facts, stage="POST_COMMIT")
    return project_reference(data)


def active_state(store: EventStore) -> tuple[dict[str, Any], dict[str, Any] | None] | None:
    """Return the one verified legacy fixture state, if exactly one exists."""
    found = []
    for fixture in ("RM09_A", "RM09_B", "MVP-01", "MVP01"):
        snapshot, event = store.read_state(initial_snapshot(fixture)["encounter_id"])
        if snapshot is not None:
            found.append((snapshot, event))
    return found[0] if len(found) == 1 else None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True, help="private SQLite fixture database")
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init")
    init.add_argument("--fixture", choices=("RM09_A", "RM09_B", "MVP-01", "MVP01"), required=True)
    advance = sub.add_parser("advance")
    advance.add_argument("--event-id", required=True)
    advance.add_argument("--revision", type=int, required=True)
    announce = sub.add_parser("announce")
    announce.add_argument("--elapsed-ms", type=int, default=0)
    submit = sub.add_parser("submit")
    submit.add_argument("--event-id", required=True)
    submit.add_argument("--revision", type=int, required=True)
    submit.add_argument("--intervention", choices=("A", "B", "O", "G01"), required=True)
    submit.add_argument("--fault", choices=("before_commit", "crash_after_commit"))
    submit.add_argument("--asset-mode", choices=("missing", "proxy"), default="missing")
    resume = sub.add_parser("resume")
    resume.add_argument("--asset-mode", choices=("missing", "proxy"), default="missing")
    skip = sub.add_parser("skip")
    skip.add_argument("--asset-mode", choices=("missing", "proxy"), default="missing")
    sub.add_parser("sanctuary-init")
    sub.add_parser("sanctuary-resume")
    sanctuary_action = sub.add_parser("sanctuary-act")
    sanctuary_action.add_argument("--event-id", required=True)
    sanctuary_action.add_argument("--revision", type=int, required=True)
    sanctuary_action.add_argument("--action", choices=sorted(SANCTUARY_ACTIONS), required=True)
    sub.add_parser("a01-init")
    sub.add_parser("a01-resume")
    a01_action = sub.add_parser("a01-act")
    a01_action.add_argument("--event-id", required=True)
    a01_action.add_argument("--revision", type=int, required=True)
    a01_action.add_argument("--action", choices=sorted(A01_ACTIONS), required=True)
    sub.add_parser("battle-init")
    sub.add_parser("battle-resume")
    battle_action = sub.add_parser("battle-act")
    battle_action.add_argument("--event-id", required=True)
    battle_action.add_argument("--revision", type=int, required=True)
    battle_action.add_argument("--action", choices=sorted(A20_BATTLE_ACTIONS), required=True)
    sub.add_parser("quest-init")
    sub.add_parser("quest-resume")
    quest_action = sub.add_parser("quest-act")
    quest_action.add_argument("--event-id", required=True)
    quest_action.add_argument("--revision", type=int, required=True)
    quest_action.add_argument("--action", choices=sorted(A20_QUEST_ACTIONS), required=True)
    sub.add_parser("project-reference")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "project-reference":
        try:
            facts = json.loads(sys.stdin.read(), parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
            emit(project_reference(facts))
            return 0
        except (ValueError, KeyError, TypeError) as exc:
            print(f"project-reference rejected: {exc}", file=sys.stderr)
            emit({"status": "rejected"})
            return 0

    try:
        store = EventStore(args.db, fail_before_commit=(
            args.command == "submit" and args.fault == "before_commit"))
    except (PersistenceError, OSError, sqlite3.Error) as exc:
        print(f"RM09 store open failed: {type(exc).__name__}", file=sys.stderr)
        emit(response("save_error", None, None, [], boundary="TECH_CHECKPOINT", fallback=True))
        return 0
    if args.command.startswith("battle-"):
        namespace = "a20_battle"
        try:
            if args.command == "battle-init":
                snapshot, created = store.lab_create(namespace, initial_a20_battle_snapshot(namespace))
                latest = store.lab_latest_event(namespace)
                state = latest["snapshot"] if latest else snapshot
                event = latest["result"] if latest else None
                status = "ok" if created else "replay"
                projection = project_a20_battle(state)
                emit({"status": status, "snapshot": state, "event": event,
                      "trace": ["readback_ok"], "presentation": {**projection,
                      "body_cues": [], "effect_cues": [], "played_cues": [], "fallback": False}})
                return 0
            if args.command == "battle-resume":
                snapshot = store.lab_state(namespace)
                if snapshot is None:
                    emit({"status": "rejected", "snapshot": None, "event": None,
                          "trace": [], "presentation": {"mode": "a20_battle_lab", "choices": [],
                          "played_cues": [], "boundary": "TECH_CHECKPOINT", "fallback": True}})
                    return 0
                latest = store.lab_latest_event(namespace)
                projection = project_a20_battle(snapshot)
                latest_result = ({**latest["result"], "event_id": latest["request"]["event_id"],
                                  "revision": latest["request"]["revision"]} if latest else None)
                emit({"status": "replay" if latest else "ok", "snapshot": snapshot,
                      "event": latest_result, "trace": ["readback_ok"],
                      "presentation": {**projection,
                      "body_cues": latest["result"].get("body_cues", []) if latest else [],
                      "effect_cues": latest["result"].get("effect_cues", []) if latest else [],
                      "played_cues": [], "fallback": False}})
                return 0
            if store.lab_state(namespace) is None:
                raise ConflictError("A20 battle session is not initialized")
            request = {"namespace": namespace, "event_id": args.event_id,
                       "revision": args.revision, "action": args.action}
            event, status = store.lab_commit_once(
                namespace, request,
                lambda before, action: resolve_a20_battle_action(before, action))
            snapshot, result = event["snapshot"], event["result"]
            result = {**result, "event_id": event["request"]["event_id"],
                      "revision": event["request"]["revision"]}
            projection = project_a20_battle(snapshot)
            trace = (["readback_ok"] if status == "replay" else
                     ["transaction_begin", "resolve_start", "commit_ok", "readback_ok"])
            emit({"status": status, "snapshot": snapshot, "event": result, "trace": trace,
                  "presentation": {**projection, "body_cues": result.get("body_cues", []),
                  "effect_cues": result.get("effect_cues", []), "played_cues": [], "fallback": False}})
        except (ConflictError, PersistenceError, OSError, sqlite3.Error) as exc:
            state = None
            try:
                state = store.lab_state(namespace)
            except (PersistenceError, sqlite3.Error):
                pass
            emit({"status": "conflict" if isinstance(exc, ConflictError) else "save_error",
                  "snapshot": state, "event": None, "trace": ["readback_ok"] if state else [],
                  "presentation": {"mode": "a20_battle_lab", "choices": [],
                  "played_cues": [], "boundary": "TECH_CHECKPOINT", "fallback": True,
                  "error": str(exc)[:180]}})
        return 0
    if args.command.startswith("quest-"):
        namespace = "a20_quest"
        try:
            if args.command == "quest-init":
                snapshot, created = store.lab_create(namespace, initial_a20_quest_snapshot(namespace))
                latest = store.lab_latest_event(namespace)
                state = latest["snapshot"] if latest else snapshot
                emit({"status": "ok" if created else "replay", "snapshot": state,
                      "event": latest["result"] if latest else None, "trace": ["readback_ok"],
                      "presentation": {**project_a20_quest(state), "played_cues": [], "fallback": False}})
                return 0
            if args.command == "quest-resume":
                snapshot = store.lab_state(namespace)
                if snapshot is None:
                    emit({"status": "rejected", "snapshot": None, "event": None, "trace": [],
                          "presentation": {"mode": "a20_full_quest", "choices": [],
                                           "boundary": "TECH_CHECKPOINT", "fallback": True}})
                    return 0
                latest = store.lab_latest_event(namespace)
                emit({"status": "replay" if latest else "ok", "snapshot": snapshot,
                      "event": latest["result"] if latest else None, "trace": ["readback_ok"],
                      "presentation": {**project_a20_quest(snapshot), "played_cues": [], "fallback": False}})
                return 0
            if store.lab_state(namespace) is None:
                raise ConflictError("A20 quest is not initialized")
            request = {"namespace": namespace, "event_id": args.event_id,
                       "revision": args.revision, "action": args.action}
            event, status = store.lab_commit_once(
                namespace, request, lambda before, action: resolve_a20_quest_action(before, action))
            result = {**event["result"], "event_id": event["request"]["event_id"],
                      "revision": event["request"]["revision"], "persisted": True,
                      "storage_receipt_valid": True}
            trace = ["readback_ok"] if status == "replay" else [
                "transaction_begin", "resolve_start", "commit_ok", "readback_ok"]
            emit({"status": status, "snapshot": event["snapshot"], "event": result,
                  "trace": trace, "presentation": {**project_a20_quest(event["snapshot"]),
                  "body_cues": result.get("body_cues", []),
                  "effect_cues": result.get("effect_cues", []), "played_cues": [], "fallback": False}})
        except (ConflictError, PersistenceError, OSError, sqlite3.Error) as exc:
            try:
                state = store.lab_state(namespace)
            except (PersistenceError, sqlite3.Error):
                state = None
            emit({"status": "conflict" if isinstance(exc, ConflictError) else "save_error",
                  "snapshot": state, "event": None, "trace": ["readback_ok"] if state else [],
                  "presentation": {"mode": "a20_full_quest", "choices": [],
                  "boundary": "TECH_CHECKPOINT", "fallback": True, "error": str(exc)[:180]}})
        return 0
    if args.command.startswith("a01-"):
        namespace = "a01"
        try:
            if args.command == "a01-init":
                snapshot, created = store.lab_create(namespace, initial_a01_snapshot(namespace))
                event = store.lab_latest_event(namespace)
                emit({"status": "ok" if created else "replay", "snapshot": snapshot,
                      "event": event["result"] if event else None, "trace": ["readback_ok"],
                      "presentation": {"mode": "a01_lab", "choices": [], "logical_cues": [],
                                       "played_cues": [], "text_id": snapshot.get("text_id"),
                                       "boundary": None, "fallback": False}})
                return 0
            if args.command == "a01-resume":
                snapshot = store.lab_state(namespace)
                if snapshot is None:
                    emit({"status": "rejected", "snapshot": None, "event": None, "trace": [],
                          "presentation": {"mode": "a01_lab", "choices": [], "logical_cues": [],
                                           "played_cues": [], "boundary": "TECH_CHECKPOINT", "fallback": True}})
                    return 0
                event = store.lab_latest_event(namespace)
                if event and event.get("snapshot") != snapshot:
                    raise PersistenceError("A01 snapshot differs from its last committed event")
                emit({"status": "replay" if event else "ok", "snapshot": snapshot,
                      "event": event["result"] if event else None, "trace": ["readback_ok"],
                      "presentation": {"mode": "a01_lab", "choices": [], "logical_cues": [],
                                       "played_cues": [], "text_id": snapshot.get("text_id"),
                                       "boundary": None, "fallback": False}})
                return 0
            current = store.lab_state(namespace)
            if current is None:
                raise ConflictError("A01 session is not initialized")
            request = {"namespace": namespace, "event_id": args.event_id,
                       "revision": args.revision, "action": args.action}
            event, status = store.lab_commit_once(
                namespace, request, lambda before, action: resolve_a01_action(before, action))
            emit({"status": status, "snapshot": event["snapshot"], "event": event["result"],
                  "trace": (["readback_ok"] if status == "replay" else
                            ["transaction_begin", "resolve_start", "commit_ok", "readback_ok"]),
                  "presentation": {"mode": "a01_lab", "choices": [], "logical_cues": [],
                                   "played_cues": [], "text_id": event["snapshot"].get("text_id"),
                                   "boundary": None, "fallback": False}})
        except (ConflictError, PersistenceError, OSError, sqlite3.Error) as exc:
            try:
                current = store.lab_state(namespace)
            except (PersistenceError, sqlite3.Error):
                current = None
            emit({"status": "conflict" if isinstance(exc, ConflictError) else "save_error",
                  "snapshot": current, "event": None, "trace": ["readback_ok"] if current else [],
                  "presentation": {"mode": "a01_lab", "choices": [], "logical_cues": [],
                                   "played_cues": [], "boundary": "TECH_CHECKPOINT", "fallback": True}})
        return 0

    if args.command.startswith("sanctuary-"):
        namespace = "sanctuary"
        try:
            if args.command == "sanctuary-init":
                snapshot, created = store.lab_create(namespace, initial_sanctuary_snapshot(namespace))
                event = store.lab_latest_event(namespace)
                status = "ok" if created else ("replay" if event else "replay")
                emit({"status": status, "snapshot": snapshot,
                      "event": event["result"] if event else None, "trace": ["readback_ok"],
                      "presentation": {"mode": "sanctuary_lab", "choices": [],
                                       "logical_cues": [], "played_cues": [], "result": None,
                                       "boundary": None, "fallback": False}})
                return 0
            if args.command == "sanctuary-resume":
                snapshot = store.lab_state(namespace)
                if snapshot is None:
                    emit({"status": "rejected", "snapshot": None, "event": None,
                          "trace": [], "presentation": {"mode": "sanctuary_lab",
                          "choices": [], "logical_cues": [], "played_cues": [], "result": None,
                          "boundary": "TECH_CHECKPOINT", "fallback": True}})
                    return 0
                event = store.lab_latest_event(namespace)
                emit({"status": "replay" if event else "ok", "snapshot": snapshot,
                      "event": event["result"] if event else None, "trace": ["readback_ok"],
                      "presentation": {"mode": "sanctuary_lab", "choices": [],
                                       "logical_cues": [], "played_cues": [], "result": None,
                                       "boundary": None, "fallback": False}})
                return 0
            current = store.lab_state(namespace)
            if current is None:
                emit({"status": "rejected", "snapshot": None, "event": None,
                      "trace": [], "presentation": {"mode": "sanctuary_lab",
                      "choices": [], "logical_cues": [], "played_cues": [], "result": None,
                      "boundary": "TECH_CHECKPOINT", "fallback": True}})
                return 0
            request = {"namespace": namespace, "event_id": args.event_id,
                       "revision": args.revision, "action": args.action}
            event, status = store.lab_commit_once(
                namespace, request,
                lambda before, action: resolve_sanctuary_action(before, action))
            emit({"status": status, "snapshot": event["snapshot"], "event": event["result"],
                  "trace": ["transaction_begin", "resolve_start", "commit_ok", "readback_ok"],
                  "presentation": {"mode": "sanctuary_lab", "choices": [],
                                   "logical_cues": [], "played_cues": [], "result": None,
                                   "boundary": None, "fallback": False}})
        except (ConflictError, PersistenceError, OSError, sqlite3.Error) as exc:
            state = None
            try:
                state = store.lab_state(namespace)
            except (PersistenceError, sqlite3.Error):
                pass
            emit({"status": "conflict" if isinstance(exc, ConflictError) else "save_error",
                  "snapshot": state, "event": None, "trace": ["readback_ok"] if state else [],
                  "presentation": {"mode": "sanctuary_lab", "choices": [],
                                   "logical_cues": [], "played_cues": [], "result": None,
                                   "boundary": "TECH_CHECKPOINT", "fallback": True}})
        return 0
    if args.command == "init":
        requested = initial_snapshot(args.fixture)
        try:
            snapshot, created = store.create(requested)
            current, event = store.read_state(snapshot["encounter_id"])
            if current is None:
                raise PersistenceError("init read-back did not return an encounter")
            if event:
                projection = director(event["result"])
                emit(response("replay", current, event["result"], ["readback_ok"],
                              result=projection["result"], boundary=projection["boundary"], fallback=True))
            else:
                emit(response("ok" if created else "replay", current, None,
                              ["readback_ok"], choices=[] if args.fixture == "MVP01" else ["A", "B", "O"]))
        except (PersistenceError, ConflictError) as exc:
            print(str(exc), file=sys.stderr)
            status = "conflict" if isinstance(exc, ConflictError) else "save_error"
            emit(response(status, requested, None, [], boundary="TECH_CHECKPOINT", fallback=True))
        return 0

    if args.command == "announce":
        try:
            state = active_state(store)
        except PersistenceError as exc:
            print(str(exc), file=sys.stderr)
            emit(response("save_error", None, None, [], boundary="TECH_CHECKPOINT", fallback=True))
            return 0
        if state is None:
            emit(response("rejected", None, None, [], boundary="TECH_CHECKPOINT", fallback=True))
            return 0
        snapshot, event = state
        if (snapshot.get("fixture_id") == "MVP01" and snapshot.get("node") == "C"
                and snapshot.get("stage") == "PRE_DECISION"
                and snapshot.get("finished") is False):
            projection = director({"ordinary_cover_valid": True,
                                   "ordinary_defense_valid": True}, announce=True)
            emit(response("ok", snapshot, None, ["readback_ok"],
                          choices=["A", "B", "O", "G01"],
                          logical_cues=projection["cues"], text_id=projection["text"]))
            return 0
        if event is not None or snapshot.get("stage") != "PRE_DECISION":
            projection = director(event["result"]) if event else {}
            emit(response("replay", snapshot, event["result"] if event else None,
                          ["readback_ok"], result=projection.get("result"),
                          boundary="TECH_CHECKPOINT", fallback=True))
            return 0
        facts = {"ordinary_cover_valid": True, "ordinary_defense_valid": True}
        projection = director(facts, announce=True)
        emit(response("ok", snapshot, None, ["readback_ok"], choices=projection["choices"],
                      logical_cues=projection["cues"], text_id=projection["text"]))
        return 0

    if args.command == "advance":
        try:
            state = active_state(store)
        except PersistenceError as exc:
            print(str(exc), file=sys.stderr)
            emit(response("save_error", None, None, [], boundary="TECH_CHECKPOINT", fallback=True))
            return 0
        if state is None:
            emit(response("rejected", None, None, [], boundary="TECH_CHECKPOINT", fallback=True))
            return 0
        before, _ = state
        transitions = {"E": ("U", "E", [212, 442], [176, 442]),
                       "U": ("G", "G", [252, 438], [216, 438]),
                       "G": ("C", "C", [104, 274], None)}
        node = before.get("node")
        transition = transitions.get(node)
        if (before.get("mode") != "mvp01" or before.get("stage") != "ROUTE"
                or before.get("finished") is not False or transition is None
                or args.revision != before["revision"] + 1
                or args.event_id != f"move-{args.revision}"):
            emit(response("rejected", before, None, ["readback_ok"],
                          boundary="TECH_CHECKPOINT", fallback=True))
            return 0
        target, scene, actor_after, motion_from = transition
        motion = None if motion_from is None else {
            "start": motion_from, "end": actor_after, "duration_ms": 1080,
            "clip": "TOVAN_WALK_V014", "physical_route_verified": False,
        }
        request = {"encounter_id": before["encounter_id"], "phase_id": "MVP01.ROUTE",
                   "event_id": args.event_id, "revision": args.revision,
                   "fixture_id": "MVP01", "intervention": "ADVANCE"}
        snapshot_patch = {"node": target, "scene": scene, "actor_position": actor_after,
                          "stage": "PRE_DECISION" if target == "C" else "ROUTE",
                          "phase_id": "A20.S04" if target == "C" else "MVP01.ROUTE",
                          "route_verified": False, "safe_anchor_confirmed": False}
        result = {"fixture_id": "MVP01", "encounter_id": before["encounter_id"],
                  "phase_id": "MVP01.ROUTE", "event_id": args.event_id,
                  "revision": args.revision, "intervention": "ADVANCE",
                  "resolved_action": "advance", "node_before": node,
                  "node_after": target, "scene_after": scene,
                  "actor_position_before": before["actor_position"],
                  "actor_position_after": actor_after,
                  "enemy_position_before": before["enemy_position"],
                  "enemy_position_after": before["enemy_position"],
                  "condition_before": before["condition"],
                  "condition_after": before["condition"], "damage_applied": 0,
                  "cost_applied": 0, "route_verified": False,
                  "safe_anchor_confirmed": False, "campaign_write": False,
                  "snapshot_patch": snapshot_patch, "motion": motion}
        try:
            record, status, trace = store.commit_once(request, result, before)
            emit(response(status, record["snapshot"], record["result"], trace,
                          logical_cues=["TOVAN_WALK_V014"] if motion else [],
                          boundary="TECH_CHECKPOINT" if target == "C" else None,
                          fallback=motion is None))
        except ConflictError as exc:
            print(str(exc), file=sys.stderr)
            emit(response("conflict", store.snapshot(before["encounter_id"]), None,
                          ["readback_ok"], boundary="TECH_CHECKPOINT", fallback=True))
        except PersistenceError as exc:
            print(str(exc), file=sys.stderr)
            emit(response("save_error", store.snapshot(before["encounter_id"]) or before,
                          None, [], boundary="TECH_CHECKPOINT", fallback=True))
        return 0

    if args.command == "submit":
        # The only encounter accepted by the fixture store is read from its
        # verified local snapshot; request facts never choose the resolved action.
        try:
            state = active_state(store)
        except PersistenceError as exc:
            print(str(exc), file=sys.stderr)
            emit(response("save_error", None, None, [], boundary="TECH_CHECKPOINT", fallback=True))
            return 0
        if state is None:
            emit(response("rejected", None, None, [],
                          boundary="TECH_CHECKPOINT", fallback=True))
            return 0
        before, current_event = state
        if current_event is None and before.get("stage") != "PRE_DECISION":
            emit(response("rejected", before, None, ["readback_ok"],
                          boundary="TECH_CHECKPOINT", fallback=True))
            return 0
        request = {
            "encounter_id": before["encounter_id"], "phase_id": "A20.S04",
            "event_id": args.event_id, "revision": args.revision,
            "fixture_id": before["fixture_id"], "intervention": args.intervention,
        }
        trace: list[str] = []
        resolved: dict[str, Any] = {}
        def resolve() -> dict[str, Any]:
            resolved.update(fixture_result(before, request))
            return resolved
        try:
            event_record, status, store_trace = store.commit_once(
                request, resolve, before, fault=args.fault, trace=trace)
            trace = store_trace
            if args.fault == "crash_after_commit":
                # Normally exits inside the store after commit, before read-back.
                return 75
            facts = event_record["result"]
            projection = director(facts)
            trace.append("present_start")
            emit(response(status, event_record["snapshot"], facts, trace,
                          logical_cues=projection["cues"], result=projection["result"],
                          boundary=projection["boundary"], text_id=projection["text"],
                          fallback=True))
        except ConflictError as exc:
            print(str(exc), file=sys.stderr)
            snapshot = store.snapshot(before["encounter_id"])
            emit(response("conflict", snapshot, None, trace, boundary="TECH_CHECKPOINT", fallback=True))
        except PersistenceError as exc:
            print(str(exc), file=sys.stderr)
            snapshot = store.snapshot(before["encounter_id"])
            emit(response("save_error", snapshot or before, None, trace,
                          boundary="TECH_CHECKPOINT", fallback=True))
        return 0

    if args.command in ("resume", "skip"):
        try:
            state = active_state(store)
        except PersistenceError as exc:
            print(str(exc), file=sys.stderr)
            emit(response("save_error", None, None, [], boundary="TECH_CHECKPOINT", fallback=True))
            return 0
        if state is None:
            emit(response("rejected", None, None, [],
                          boundary="TECH_CHECKPOINT", fallback=True))
            return 0
        snapshot, record = state
        try:
            # A verified PRE_DECISION snapshot is also a successful coherent
            # read-back; clients must not infer success from HTTP status.
            trace = ["readback_ok"]
            if args.command == "skip":
                event = record["result"] if record else None
                emit(response("ok", snapshot, event, trace,
                              boundary="TECH_CHECKPOINT" if record else None,
                              fallback=bool(record)))
                return 0
            if snapshot.get("mode") == "mvp01" and snapshot.get("finished") is False:
                emit(response("ok", snapshot, record["result"] if record else None, trace,
                              choices=[]))
                return 0
            if not record:
                if snapshot.get("stage") != "PRE_DECISION":
                    emit(response("save_error", snapshot, None, trace,
                                  boundary="TECH_CHECKPOINT", fallback=True))
                    return 0
                emit(response("ok", snapshot, None, trace, choices=["A", "B", "O"]))
                return 0
            projection = director(record["result"])
            emit(response("replay", snapshot, record["result"], trace,
                          logical_cues=projection["cues"], result=projection["result"],
                          boundary=projection["boundary"], text_id=projection["text"], fallback=True))
        except PersistenceError as exc:
            print(str(exc), file=sys.stderr)
            emit(response("save_error", snapshot, None, [], boundary="TECH_CHECKPOINT", fallback=True))
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
