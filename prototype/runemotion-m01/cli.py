#!/usr/bin/env python3
"""Interactive local RM-09 fixture demonstration."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from engine import ConflictError, EventStore, PersistenceError, announcement, commit_and_present, technical_pause


def show(value: dict) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2))


def run(choice: str, store: EventStore) -> int:
    try:
        presentation = commit_and_present(store, choice)
    except ConflictError as exc:
        show(technical_pause(f"Conflicto de identidad/payload: {exc}"))
        return 2
    except (PersistenceError, OSError) as exc:
        show(technical_pause(f"Persistencia no verificada: {exc}"))
        return 3
    # Only a result re-read with a valid receipt reaches this point.
    show({
        "stored_before_presentation": True,
        "new_event_committed": presentation.newly_committed,
        "animation_used": presentation.animation_used,
        "result": presentation.result,
    })
    print("Final: Checkpoint técnico (demo fixture-only).")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path(__file__).parent / "state" / "demo.sqlite3")
    parser.add_argument("--run", choices=("A", "B", "O"), help="resolve and persist one deterministic fixture")
    parser.add_argument("--resume", metavar="EVENT_ID", help="replay presentation of an already stored event")
    args = parser.parse_args(argv)
    store = EventStore(args.db)

    if args.resume:
        from engine import KEY_FIELDS
        # Fixture-only IDs are namespaced and never read from a campaign database.
        for choice in ("A", "B", "O"):
            payload, _ = __import__("engine").resolve_fixture(choice)
            payload["event_id"] = args.resume
            if payload["encounter_id"].startswith("fixture:"):
                try:
                    event = store.get({field: payload[field] for field in KEY_FIELDS})
                except PersistenceError as exc:
                    show(technical_pause(str(exc)))
                    return 3
                if event:
                    show({"resumed": True, "stored_before_presentation": True,
                          "result": event["result"], "animation_used": False})
                    print("Final: Checkpoint técnico (demo fixture-only).")
                    return 0
        show(technical_pause("No hay resultado persistido con ese ID fixture."))
        return 4

    print("A20.S04 · demostración offline fixture-only")
    show(announcement())
    if args.run:
        return run(args.run, store)
    while True:
        choice = input("Elige A esquiva, B defensa, O observar, o Q salir: ").strip().upper()
        if choice == "Q":
            print("Demo detenida en HOLD; no se guardó una consecuencia.")
            return 0
        if choice in {"A", "B", "O"}:
            return run(choice, store)
        print("Opción inválida. La amenaza permanece en HOLD.")


if __name__ == "__main__":
    sys.exit(main())
