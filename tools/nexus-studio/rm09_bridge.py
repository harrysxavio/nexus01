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
FIXTURES = {"RM09_A", "RM09_B"}


class EngineError(RuntimeError):
    """The existing RM09 CLI could not return a valid fixture response."""


class RM09Bridge:
    """Calls rm09_cli.py; all persistence, resolution and projection stay there."""

    def __init__(self, data_dir: Path, *, cli: Path, timeout: float = 8.0):
        self.data_dir = data_dir.resolve()
        self.session_dir = self.data_dir / "simulator" / "sessions"
        self.session_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.cli = cli.resolve(strict=True)
        self.timeout = timeout

    def database_for(self, session_id: str) -> Path:
        if not SESSION_RE.fullmatch(session_id):
            raise ValueError("invalid simulator session id")
        path = (self.session_dir / f"{session_id}.sqlite3").resolve()
        if path.parent != self.session_dir.resolve():
            raise ValueError("invalid simulator database path")
        return path

    def call(self, session_id: str, command: str, *args: str) -> dict[str, Any]:
        if command not in {"init", "announce", "submit", "resume", "skip"}:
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
        if not isinstance(response, dict) or "status" not in response:
            raise EngineError("RM09 CLI response schema is invalid")
        return response

    def start(self, session_id: str, fixture: str) -> dict[str, Any]:
        if fixture not in FIXTURES:
            raise ValueError("fixture must be RM09_A or RM09_B")
        created = self.call(session_id, "init", "--fixture", fixture)
        if created["status"] not in {"ok", "replay"}:
            return created
        return self.call(session_id, "announce", "--elapsed-ms", "0")

    def submit(self, session_id: str, intervention: str) -> dict[str, Any]:
        if intervention not in CHOICES:
            raise ValueError("intervention must be A, B or O")
        current = self.call(session_id, "resume", "--asset-mode", "missing")
        snapshot = current.get("snapshot") or {}
        if not snapshot:
            return current
        revision = int(snapshot.get("revision", 0)) + 1
        event_id = f"studio-{session_id[:20]}"
        return self.call(session_id, "submit", "--event-id", event_id,
                         "--revision", str(revision), "--intervention", intervention,
                         "--asset-mode", "missing")

    def resume(self, session_id: str) -> dict[str, Any]:
        return self.call(session_id, "resume", "--asset-mode", "missing")

    def skip(self, session_id: str) -> dict[str, Any]:
        return self.call(session_id, "skip", "--asset-mode", "missing")
