"""Offline, fixture-only RM-09 prototype. No campaign resolver or campaign writes."""

from __future__ import annotations

import hashlib
import json
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
FIXTURES_PATH = ROOT / "fixtures" / "outcomes.json"
KEY_FIELDS = ("encounter_id", "phase_id", "event_id")


class ConflictError(Exception):
    """An event key already exists with a different immutable payload."""


class PersistenceError(Exception):
    """The local fixture store could not verify a durable commit."""


def canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def announcement() -> dict[str, Any]:
    """Return a non-mutating announcement. HOLD has no timer or consequences."""
    return {
        "stage": "PRE_DECISION",
        "display": "La Hilandera anuncia una amenaza. Tovan espera.",
        "cues": ["T01", "H01", "H02"],
        "hold": "indefinite",
        "timer": None,
        "damage_applied": 0,
        "cost_applied": 0,
        "choices": ["A", "B", "O"],
        "G01_visible": False,
        "fixture_only": True,
    }


def load_fixtures() -> dict[str, dict[str, Any]]:
    return json.loads(FIXTURES_PATH.read_text(encoding="utf-8"))["fixtures"]


class EventStore:
    """SQLite event store with immutable identity, payload and verified readback."""

    def __init__(self, path: str | Path, *, fail_writes: bool = False):
        self.path = Path(path)
        self.fail_writes = fail_writes
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.execute("PRAGMA synchronous=FULL")
            db.execute(
                """CREATE TABLE IF NOT EXISTS fixture_events (
                    encounter_id TEXT NOT NULL,
                    phase_id TEXT NOT NULL,
                    event_id TEXT NOT NULL,
                    revision TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    result_json TEXT NOT NULL,
                    receipt_sha256 TEXT NOT NULL,
                    PRIMARY KEY (encounter_id, phase_id, event_id)
                )"""
            )

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path, timeout=3.0)
        db.row_factory = sqlite3.Row
        return db

    def get(self, key: dict[str, Any]) -> dict[str, Any] | None:
        with self._connect() as db:
            row = db.execute(
                "SELECT * FROM fixture_events WHERE encounter_id=? AND phase_id=? AND event_id=?",
                tuple(key[k] for k in KEY_FIELDS),
            ).fetchone()
        if row is None:
            return None
        payload = json.loads(row["payload_json"])
        result = json.loads(row["result_json"])
        expected = receipt_hash(payload, result, row["revision"])
        if expected != row["receipt_sha256"]:
            raise PersistenceError("stored receipt/readback mismatch")
        return {"payload": payload, "result": result, "receipt_sha256": expected}

    def commit_once(self, payload: dict[str, Any], result: dict[str, Any]) -> tuple[dict[str, Any], bool]:
        key = {field: payload[field] for field in KEY_FIELDS}
        payload_json = canonical(payload)
        result_json = canonical(result)
        revision = str(payload["revision"])
        receipt = receipt_hash(payload, result, revision)
        try:
            with self._connect() as db:
                db.execute("BEGIN IMMEDIATE")
                old = db.execute(
                    "SELECT payload_json,result_json,revision,receipt_sha256 FROM fixture_events "
                    "WHERE encounter_id=? AND phase_id=? AND event_id=?",
                    tuple(key[k] for k in KEY_FIELDS),
                ).fetchone()
                if old is not None:
                    if old["payload_json"] != payload_json or old["revision"] != revision:
                        raise ConflictError("event key conflicts with stored payload/revision")
                    if old["receipt_sha256"] != receipt or old["result_json"] != result_json:
                        raise PersistenceError("identical replay does not match stored receipt")
                    db.rollback()
                    stored = self.get(key)
                    if stored is None:
                        raise PersistenceError("identical replay readback missing")
                    return stored["result"], False
                if self.fail_writes:
                    raise OSError("injected SQLite write failure")
                db.execute(
                    "INSERT INTO fixture_events VALUES (?,?,?,?,?,?,?)",
                    (*[key[k] for k in KEY_FIELDS], revision, payload_json, result_json, receipt),
                )
                db.commit()
            stored = self.get(key)
            if stored is None or stored["receipt_sha256"] != receipt:
                raise PersistenceError("commit readback/receipt verification failed")
            return stored["result"], True
        except (ConflictError, PersistenceError):
            raise
        except (sqlite3.Error, OSError) as exc:
            raise PersistenceError(str(exc)) from exc

    def count(self) -> int:
        with self._connect() as db:
            return int(db.execute("SELECT COUNT(*) FROM fixture_events").fetchone()[0])


def receipt_hash(payload: dict[str, Any], result: dict[str, Any], revision: str) -> str:
    receipt = {"payload": payload, "result": result, "revision": revision}
    return hashlib.sha256(canonical(receipt).encode("utf-8")).hexdigest()


def resolve_fixture(choice: str, *, event_id: str | None = None) -> tuple[dict[str, Any], dict[str, Any]]:
    """Build fixture event/result from locked reference data, never from UI flags."""
    fixtures = load_fixtures()
    choice = choice.upper()
    if choice not in fixtures:
        raise ValueError("choice must be A, B, or O")
    fixture = fixtures[choice]
    payload = json.loads(json.dumps(fixture["payload"]))
    if event_id is not None:
        payload["event_id"] = event_id
    result = {
        "result_id": fixture["result_id"],
        "resolved_action": payload["resolved_action"],
        "damage_applied": payload["damage_applied"],
        "actor_hit_confirmed": payload["actor_hit_confirmed"],
        "cues": fixture["cues"],
        "text_id": fixture["text_id"],
        "fallback": "confirmed_fixture_labels; no approved animation resource",
        "boundary": "TECH_CHECKPOINT",
        "fixture_only": True,
        "campaign_write": False,
        "cost_applied": 0,
    }
    return payload, result


@dataclass
class Presentation:
    result: dict[str, Any]
    newly_committed: bool
    animation_used: bool = False


def commit_and_present(store: EventStore, choice: str, *, event_id: str | None = None,
                       available_assets: set[str] | None = None) -> Presentation:
    payload, proposed = resolve_fixture(choice, event_id=event_id)
    saved, newly_committed = store.commit_once(payload, proposed)
    # Asset selection is a read-only presentation decision after receipt verification.
    assets = available_assets or set()
    saved = dict(saved)
    if not all(cue in assets for cue in saved["cues"]):
        saved["fallback"] = "confirmed_fixture_labels; missing resource fallback"
    return Presentation(saved, newly_committed, bool(saved["cues"]) and all(c in assets for c in saved["cues"]))


def technical_pause(reason: str) -> dict[str, Any]:
    return {
        "boundary": "TECH_CHECKPOINT",
        "display": "Checkpoint técnico",
        "reason": reason,
        "present_consequence": False,
        "campaign_write": False,
    }
