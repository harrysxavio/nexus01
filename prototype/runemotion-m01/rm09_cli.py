#!/usr/bin/env python3
"""Single offline CLI adapter for the RM09 deterministic fixture demo."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from engine import (
    ConflictError, EventStore, PersistenceError, canonical, load_rm02,
    project_reference,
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
    return {
        "encounter_id": f"fixture:A20.S04:{fixture.lower()}",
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
    data = dict(facts, stage="POST_COMMIT", persisted=True, storage_receipt_valid=True)
    return project_reference(data)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True, help="private SQLite fixture database")
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init")
    init.add_argument("--fixture", choices=("RM09_A", "RM09_B"), required=True)
    announce = sub.add_parser("announce")
    announce.add_argument("--elapsed-ms", type=int, default=0)
    submit = sub.add_parser("submit")
    submit.add_argument("--event-id", required=True)
    submit.add_argument("--revision", type=int, required=True)
    submit.add_argument("--intervention", choices=("A", "B", "O"), required=True)
    submit.add_argument("--fault", choices=("before_commit", "crash_after_commit"))
    submit.add_argument("--asset-mode", choices=("missing", "proxy"), default="missing")
    resume = sub.add_parser("resume")
    resume.add_argument("--asset-mode", choices=("missing", "proxy"), default="missing")
    skip = sub.add_parser("skip")
    skip.add_argument("--asset-mode", choices=("missing", "proxy"), default="missing")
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

    store = EventStore(args.db, fail_before_commit=(
        args.command == "submit" and args.fault == "before_commit"))
    if args.command == "init":
        requested = initial_snapshot(args.fixture)
        try:
            snapshot, created = store.create(requested)
            emit(response("ok" if created else "replay", snapshot, None,
                          ["readback_ok"], choices=["A", "B", "O"]))
        except PersistenceError as exc:
            print(str(exc), file=sys.stderr)
            emit(response("save_error", requested, None, []))
        return 0

    if args.command == "announce":
        snapshots = [store.snapshot(initial_snapshot(f)["encounter_id"]) for f in ("RM09_A", "RM09_B")]
        snapshots = [s for s in snapshots if s]
        snapshot = snapshots[0] if len(snapshots) == 1 else None
        if snapshot is None:
            emit(response("rejected", None, None, [], boundary="TECH_CHECKPOINT", fallback=True))
            return 0
        facts = {"ordinary_cover_valid": True, "ordinary_defense_valid": True}
        projection = director(facts, announce=True)
        emit(response("ok", snapshot, None, [], choices=projection["choices"],
                      logical_cues=projection["cues"], text_id=projection["text"]))
        return 0

    if args.command == "submit":
        # The only encounter accepted by the fixture store is read from its
        # verified local snapshot; request facts never choose the resolved action.
        snapshots = []
        for fixture in ("RM09_A", "RM09_B"):
            candidate = store.snapshot(initial_snapshot(fixture)["encounter_id"])
            if candidate:
                snapshots.append(candidate)
        if len(snapshots) != 1:
            emit(response("rejected", snapshots[0] if snapshots else None, None, [],
                          boundary="TECH_CHECKPOINT", fallback=True))
            return 0
        before = snapshots[0]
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
        snapshots = []
        for fixture in ("RM09_A", "RM09_B"):
            candidate = store.snapshot(initial_snapshot(fixture)["encounter_id"])
            if candidate:
                snapshots.append(candidate)
        if len(snapshots) != 1:
            emit(response("rejected", snapshots[0] if snapshots else None, None, [],
                          boundary="TECH_CHECKPOINT", fallback=True))
            return 0
        snapshot = snapshots[0]
        try:
            record = store.latest_event(snapshot["encounter_id"])
            trace = ["readback_ok"] if record else []
            if args.command == "skip":
                event = record["result"] if record else None
                emit(response("ok", snapshot, event, trace,
                              boundary="TECH_CHECKPOINT" if record else None,
                              fallback=bool(record)))
                return 0
            if not record:
                emit(response("ok", snapshot, None, trace, choices=["A", "B", "O"]))
                return 0
            projection = director(record["result"])
            trace.append("present_start")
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
