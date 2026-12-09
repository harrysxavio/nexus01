#!/usr/bin/env python3
"""Small, private NEXUS Studio HTTP application using Python's standard library."""
from __future__ import annotations

import json
import os
import re
import sqlite3
import sys
import threading
import urllib.parse
import uuid
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from rm09_bridge import EngineError, RM09Bridge, SESSION_RE


APP_DIR = Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "static"
REPO_ROOT = APP_DIR.parents[1]
DEFAULT_CLI = REPO_ROOT / "prototype/runemotion-m01/rm09_cli.py"
HEX_RE = re.compile(r"^[0-9a-f]{64}$")
STATUSES = {"Pendiente", "Candidato", "En revisión", "Aprobado", "Rechazado", "Bloqueado", "Obsoleto"}
MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif"}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class StudioApplication:
    def __init__(self, data_dir: Path, *, base_path: str = "/studio",
                 allowed_users: set[str] | None = None, cli: Path | None = None):
        self.data_dir = data_dir.resolve()
        self.package_dir = self.data_dir / "package-ola5"
        self.catalog_path = self.package_dir / "catalog.json"
        self.evidence_path = self.package_dir / "evidence.json"
        self.state_dir = self.data_dir / "state"
        self.state_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.db_path = self.state_dir / "studio.sqlite3"
        self.base_path = "/" + base_path.strip("/") if base_path.strip("/") else ""
        self.allowed_users = {u.strip().lower() for u in (allowed_users or set()) if u.strip()}
        self.bridge = RM09Bridge(self.data_dir, cli=cli or DEFAULT_CLI)
        self.session_locks: dict[str, threading.RLock] = {}
        self.session_locks_guard = threading.Lock()
        self.initialize_database()

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=5.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA synchronous=FULL")
        return conn

    def initialize_database(self) -> None:
        if not self.catalog_path.is_file() or not self.evidence_path.is_file():
            raise RuntimeError("Ola 5 package is not imported; run import_package.py first")
        self.data_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        with self.connect() as conn:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS review_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    asset_id TEXT NOT NULL,
                    kind TEXT NOT NULL CHECK(kind IN ('comment','status')),
                    value TEXT NOT NULL,
                    principal TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS review_asset_idx
                    ON review_events(asset_id, id DESC);
                CREATE TABLE IF NOT EXISTS simulator_sessions (
                    session_id TEXT PRIMARY KEY,
                    fixture_id TEXT NOT NULL CHECK(fixture_id IN ('RM09_A','RM09_B')),
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    last_status TEXT NOT NULL DEFAULT 'created',
                    last_response TEXT NOT NULL DEFAULT '{}'
                );
            """)
        os.chmod(self.db_path, 0o600)

    def assets(self) -> list[dict[str, Any]]:
        return json.loads(self.catalog_path.read_text(encoding="utf-8"))["assets"]

    def asset(self, asset_id: str) -> dict[str, Any] | None:
        if not HEX_RE.fullmatch(asset_id):
            return None
        return next((a for a in self.assets() if a["id"] == asset_id), None)

    def effective_status(self, asset_id: str, initial: str) -> str:
        with self.connect() as conn:
            row = conn.execute("SELECT value FROM review_events WHERE asset_id=? AND kind='status' ORDER BY id DESC LIMIT 1",
                               (asset_id,)).fetchone()
        return row["value"] if row else initial

    def asset_list(self) -> list[dict[str, Any]]:
        result = []
        for asset in self.assets():
            item = dict(asset)
            item["status"] = self.effective_status(item["id"], item["status"])
            item["url"] = f"{self.base_path}/api/v1/assets/{item['id']}/file"
            if item.get("frame_dir"):
                item["frame_urls"] = [
                    f"{self.base_path}/api/v1/assets/{item['id']}/frames/frame-{n:03d}.png"
                    for n in range(1, len(item.get("frame_delays_ms") or []) + 1)
                ]
            else:
                item["frame_urls"] = []
            result.append(item)
        return result

    def review_events(self, asset_id: str | None = None, limit: int = 100) -> list[dict[str, Any]]:
        with self.connect() as conn:
            if asset_id:
                rows = conn.execute("SELECT * FROM review_events WHERE asset_id=? ORDER BY id DESC LIMIT ?",
                                    (asset_id, limit)).fetchall()
            else:
                rows = conn.execute("SELECT * FROM review_events ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(row) for row in rows]

    def session_lock(self, session_id: str) -> threading.RLock:
        with self.session_locks_guard:
            return self.session_locks.setdefault(session_id, threading.RLock())

    def session_row(self, session_id: str) -> dict[str, Any] | None:
        if not SESSION_RE.fullmatch(session_id):
            return None
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM simulator_sessions WHERE session_id=?", (session_id,)).fetchone()
        return dict(row) if row else None

    def update_session_response(self, session_id: str, response: dict[str, Any]) -> None:
        with self.connect() as conn:
            conn.execute("UPDATE simulator_sessions SET updated_at=?, last_status=?, last_response=? WHERE session_id=?",
                         (utc_now(), str(response.get("status", "unknown")),
                          json.dumps(response, ensure_ascii=False), session_id))

    def start_session(self, fixture: str) -> tuple[str, dict[str, Any]]:
        if fixture not in {"RM09_A", "RM09_B"}:
            raise ValueError("fixture must be RM09_A or RM09_B")
        session_id = uuid.uuid4().hex + uuid.uuid4().hex[:8]
        now = utc_now()
        with self.connect() as conn:
            conn.execute("INSERT INTO simulator_sessions(session_id,fixture_id,created_at,updated_at) VALUES(?,?,?,?)",
                         (session_id, fixture, now, now))
        response = self.bridge.start(session_id, fixture)
        self.update_session_response(session_id, response)
        return session_id, response


class StudioRequestHandler(BaseHTTPRequestHandler):
    server_version = "NEXUS-Studio/1"
    sys_version = ""

    @property
    def app(self) -> StudioApplication:
        return self.server.app  # type: ignore[attr-defined]

    def log_message(self, format: str, *args: Any) -> None:
        # Deliberately omit client addresses, identity headers and query strings.
        return

    def route_path(self) -> str | None:
        path = urllib.parse.urlsplit(self.path).path
        prefix = self.app.base_path
        if not prefix or prefix == "/":
            return path
        if path == prefix or path == prefix + "/":
            return "/"
        if path.startswith(prefix + "/"):
            return path[len(prefix):]
        # Tailscale Serve may strip the externally configured mount prefix.
        if path == "/" or path.startswith(("/api/", "/static/")) or path in {"/healthz", "/favicon.ico"}:
            return path
        return None

    def principal(self) -> str | None:
        login = self.headers.get("Tailscale-User-Login", "").strip().lower()
        if not login or not self.app.allowed_users or login not in self.app.allowed_users:
            return None
        return login

    def authorize(self) -> bool:
        identity = self.headers.get("Tailscale-User-Login", "").strip().lower()
        if not identity:
            self.send_json(HTTPStatus.UNAUTHORIZED, {"error": "Se requiere una identidad de Tailscale autenticada."})
            return False
        if not self.app.allowed_users or identity not in self.app.allowed_users:
            self.send_json(HTTPStatus.FORBIDDEN, {"error": "La identidad autenticada no está autorizada para NEXUS Studio."})
            return False
        return True

    def same_origin(self) -> bool:
        origin = self.headers.get("Origin")
        if not origin:
            return False
        parsed = urllib.parse.urlsplit(origin)
        host = self.headers.get("Host", "").lower()
        if parsed.netloc.lower() != host or parsed.path or parsed.query or parsed.fragment:
            return False
        if parsed.scheme == "https":
            return True
        return parsed.scheme == "http" and (host.startswith("127.0.0.1:") or host.startswith("localhost:"))

    def read_json(self) -> dict[str, Any] | None:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Content-Length inválido."})
            return None
        if length <= 0 or length > 16_384:
            self.send_json(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, {"error": "Solicitud vacía o superior a 16 KiB."})
            return None
        if self.headers.get_content_type() != "application/json":
            self.send_json(HTTPStatus.UNSUPPORTED_MEDIA_TYPE, {"error": "Se requiere application/json."})
            return None
        try:
            data = json.loads(self.rfile.read(length))
        except (json.JSONDecodeError, UnicodeDecodeError):
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "JSON inválido."})
            return None
        if not isinstance(data, dict):
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Se requiere un objeto JSON."})
            return None
        return data

    def send_bytes(self, status: int, data: bytes, content_type: str, *, cache: str = "private, no-store") -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", cache)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("X-Robots-Tag", "noindex, nofollow, noarchive")
        self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' data: blob:; style-src 'self'; script-src 'self'; connect-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def send_json(self, status: int, payload: Any) -> None:
        data = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        self.send_bytes(status, data, "application/json; charset=utf-8")

    def redirect(self, location: str) -> None:
        self.send_response(HTTPStatus.PERMANENT_REDIRECT)
        self.send_header("Location", location)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

    def do_HEAD(self) -> None:
        self.do_GET()

    def do_GET(self) -> None:
        path = self.route_path()
        if path is None:
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "Ruta no encontrada."})
            return
        if path == "/healthz":
            self.send_json(HTTPStatus.OK, {"status": "ok"})
            return
        if not self.authorize():
            return
        if path == "/index.html":
            path = "/"
        if path == "/":
            raw = (STATIC_DIR / "index.html").read_text(encoding="utf-8")
            raw = raw.replace("__STUDIO_BASE__", self.app.base_path or "")
            self.send_bytes(HTTPStatus.OK, raw.encode("utf-8"), "text/html; charset=utf-8")
            return
        if path in {"/static/app.css", "/static/app.js"}:
            filename = path.rsplit("/", 1)[-1]
            asset = STATIC_DIR / filename
            content_type = "text/css; charset=utf-8" if filename.endswith(".css") else "text/javascript; charset=utf-8"
            self.send_bytes(HTTPStatus.OK, asset.read_bytes(), content_type, cache="private, max-age=300")
            return
        if path == "/api/v1/assets":
            self.send_json(HTTPStatus.OK, {"assets": self.app.asset_list()})
            return
        if path == "/api/v1/evidence":
            evidence = json.loads(self.app.evidence_path.read_text(encoding="utf-8"))
            self.send_json(HTTPStatus.OK, {"evidence": evidence})
            return
        if path == "/api/v1/evidence/manifest.json":
            evidence = json.loads(self.app.evidence_path.read_text(encoding="utf-8"))
            self.send_json(HTTPStatus.OK, evidence["manifest"])
            return
        if path == "/api/v1/reviews":
            asset_id = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query).get("asset_id", [None])[0]
            if asset_id and not self.app.asset(asset_id):
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Recurso no encontrado."})
                return
            self.send_json(HTTPStatus.OK, {"events": self.app.review_events(asset_id=asset_id, limit=200)})
            return
        if path == "/api/v1/downloads/ola5-package.zip":
            target = (self.app.package_dir / "original.zip").resolve()
            if not target.is_relative_to(self.app.package_dir.resolve()) or not target.is_file():
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Paquete original no disponible."})
                return
            data = target.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "application/zip")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Content-Disposition", "attachment; filename=RB11-Ola5-L1-visual-review-20261209.zip")
            self.send_header("Cache-Control", "private, no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Robots-Tag", "noindex, nofollow, noarchive")
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(data)
            return
        if path.startswith("/api/v1/assets/"):
            self.serve_asset(path)
            return
        if path == "/api/v1/simulator/sessions":
            with self.app.connect() as conn:
                rows = conn.execute("SELECT session_id,fixture_id,created_at,updated_at,last_status FROM simulator_sessions ORDER BY updated_at DESC LIMIT 20").fetchall()
            self.send_json(HTTPStatus.OK, {"sessions": [dict(r) for r in rows]})
            return
        if path.startswith("/api/v1/simulator/sessions/"):
            session_id = path.rsplit("/", 1)[-1]
            with self.app.session_lock(session_id):
                if not self.app.session_row(session_id):
                    self.send_json(HTTPStatus.NOT_FOUND, {"error": "Sesión no encontrada."})
                    return
                try:
                    response = self.app.bridge.resume(session_id)
                except EngineError as exc:
                    self.send_json(HTTPStatus.BAD_GATEWAY, {"error": str(exc)})
                    return
                self.app.update_session_response(session_id, response)
                self.send_json(HTTPStatus.OK, {"session_id": session_id, "result": response})
            return
        self.send_json(HTTPStatus.NOT_FOUND, {"error": "Ruta no encontrada."})

    def serve_asset(self, path: str) -> None:
        parts = path.strip("/").split("/")
        if len(parts) not in {5, 6} or parts[:3] != ["api", "v1", "assets"]:
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "Recurso no encontrado."})
            return
        asset_id = parts[3]
        item = self.app.asset(asset_id)
        if not item:
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "Recurso no encontrado."})
            return
        package = self.app.package_dir.resolve()
        if len(parts) == 5 and parts[4] == "file":
            target = (package / item["file"]).resolve()
        elif len(parts) == 6 and parts[4] == "frames":
            frame = parts[5]
            if not re.fullmatch(r"frame-\d{3}\.png", frame) or not item.get("frame_dir"):
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Cuadro no encontrado."})
                return
            target = (package / item["frame_dir"] / frame).resolve()
        else:
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "Recurso no encontrado."})
            return
        if not target.is_relative_to(package) or not target.is_file():
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "Recurso no encontrado."})
            return
        ext = target.suffix.lower()
        self.send_bytes(HTTPStatus.OK, target.read_bytes(), MIME.get(ext, "application/octet-stream"),
                        cache="private, max-age=3600, immutable")

    def do_POST(self) -> None:
        path = self.route_path()
        if path is None:
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "Ruta no encontrada."})
            return
        if not self.authorize():
            return
        if not self.same_origin():
            self.send_json(HTTPStatus.FORBIDDEN, {"error": "Origen no permitido."})
            return
        data = self.read_json()
        if data is None:
            return
        if path == "/api/v1/reviews":
            self.post_review(data)
            return
        if path == "/api/v1/simulator/start":
            fixture = data.get("fixture")
            try:
                session_id, response = self.app.start_session(fixture)
            except (ValueError, EngineError) as exc:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return
            self.send_json(HTTPStatus.CREATED, {"session_id": session_id, "result": response})
            return
        if path.startswith("/api/v1/simulator/sessions/"):
            parts = path.strip("/").split("/")
            if len(parts) != 6 or parts[:4] != ["api", "v1", "simulator", "sessions"]:
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Ruta no encontrada."})
                return
            session_id, action = parts[4], parts[5]
            with self.app.session_lock(session_id):
                if not self.app.session_row(session_id):
                    self.send_json(HTTPStatus.NOT_FOUND, {"error": "Sesión no encontrada."})
                    return
                try:
                    if action == "submit":
                        response = self.app.bridge.submit(session_id, data.get("intervention"))
                    elif action == "skip":
                        response = self.app.bridge.skip(session_id)
                    else:
                        self.send_json(HTTPStatus.NOT_FOUND, {"error": "Acción no encontrada."})
                        return
                except (ValueError, EngineError) as exc:
                    self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return
                self.app.update_session_response(session_id, response)
            self.send_json(HTTPStatus.OK, {"session_id": session_id, "result": response})
            return
        self.send_json(HTTPStatus.NOT_FOUND, {"error": "Ruta no encontrada."})

    def post_review(self, data: dict[str, Any]) -> None:
        asset_id = data.get("asset_id")
        if not isinstance(asset_id, str) or not self.app.asset(asset_id):
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "Recurso no encontrado."})
            return
        kind = data.get("kind")
        value = data.get("value")
        if kind not in {"comment", "status"} or not isinstance(value, str):
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Tipo de revisión inválido."})
            return
        value = value.strip()
        if kind == "comment" and (not value or len(value) > 4000):
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "El comentario debe tener entre 1 y 4000 caracteres."})
            return
        if kind == "status" and value not in STATUSES:
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Estado de revisión inválido."})
            return
        with self.app.connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            conn.execute("INSERT INTO review_events(asset_id,kind,value,principal,created_at) VALUES(?,?,?,?,?)",
                         (asset_id, kind, value, self.principal(), utc_now()))
        self.send_json(HTTPStatus.CREATED, {"saved": True, "asset_id": asset_id, "kind": kind, "value": value})


class LimitedThreadingHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True
    request_slots = threading.BoundedSemaphore(12)

    def __init__(self, address: tuple[str, int], app: StudioApplication):
        self.app = app
        super().__init__(address, StudioRequestHandler)

    def process_request(self, request: Any, client_address: Any) -> None:
        if not self.request_slots.acquire(blocking=False):
            request.close()
            return
        try:
            super().process_request(request, client_address)
        except BaseException:
            self.request_slots.release()
            raise

    def process_request_thread(self, request: Any, client_address: Any) -> None:
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.request_slots.release()


def main() -> None:
    data_dir = Path(os.environ.get("NEXUS_STUDIO_DATA_DIR", ""))
    if not str(data_dir):
        raise SystemExit("NEXUS_STUDIO_DATA_DIR must point to private output storage")
    if not data_dir.is_absolute():
        raise SystemExit("NEXUS_STUDIO_DATA_DIR must be absolute")
    allowed = {value.strip() for value in os.environ.get("NEXUS_STUDIO_ALLOWED_USERS", "").split(",") if value.strip()}
    if not allowed:
        raise SystemExit("NEXUS_STUDIO_ALLOWED_USERS must contain an exact Tailscale user login")
    app = StudioApplication(data_dir, base_path=os.environ.get("NEXUS_STUDIO_BASE_PATH", "/studio"),
                           allowed_users=allowed)
    host = os.environ.get("NEXUS_STUDIO_HOST", "127.0.0.1")
    port = int(os.environ.get("NEXUS_STUDIO_PORT", "7318"))
    if host not in {"127.0.0.1", "::1", "localhost"} or not 1024 <= port <= 65535:
        raise SystemExit("NEXUS Studio must bind to loopback on a high port")
    server = LimitedThreadingHTTPServer((host, port), app)
    print(f"NEXUS Studio listening on loopback port {port}", flush=True)
    try:
        server.serve_forever(poll_interval=1.0)
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
