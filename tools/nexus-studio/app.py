#!/usr/bin/env python3
"""Small, private NEXUS Studio HTTP application using Python's standard library."""
from __future__ import annotations

import json
import hashlib
import mimetypes
import os
import re
import sqlite3
import subprocess
import sys
import struct
import threading
import urllib.parse
import uuid
import zlib
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from rm09_bridge import EngineError, RM09Bridge, SESSION_RE
from review_center import review_center_data, record_status
from operational_exchange import OperationalExchange, initialize_outbox
from collection import collection_data


APP_DIR = Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "static"
REPO_ROOT = APP_DIR.parents[1]
DEFAULT_CLI = REPO_ROOT / "prototype/runemotion-m01/rm09_cli.py"
HEX_RE = re.compile(r"^[0-9a-f]{64}$")
STATUSES = {"Pendiente", "Candidato", "En revisión", "Aprobado", "Rechazado", "Bloqueado", "Obsoleto", "Histórico", "Sin clasificación confirmada"}
PORTAL_REVIEW_STATUSES = STATUSES - {"Aprobado", "Rechazado"}
OWNER_REVIEW_EVIDENCE_MARKERS = (
    "qa", "review", "comparison", "overlay", "sheet", "preview", "key pose",
    "technical", "historical", "duplicate", "context-v004", "camera c",
    "base-v014", "base v014",
)
MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif"}
TEXT_MIME = {".md": "text/markdown; charset=utf-8", ".txt": "text/plain; charset=utf-8",
             ".json": "application/json; charset=utf-8", ".csv": "text/csv; charset=utf-8",
             ".py": "text/x-python; charset=utf-8", ".html": "text/html; charset=utf-8",
             ".htm": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
             ".js": "text/javascript; charset=utf-8", ".mjs": "text/javascript; charset=utf-8",
             ".xml": "application/xml; charset=utf-8", ".yaml": "text/yaml; charset=utf-8",
             ".yml": "text/yaml; charset=utf-8", ".toml": "text/plain; charset=utf-8", ".ini": "text/plain; charset=utf-8"}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def owner_decision_required(asset: dict[str, Any], status: str | None = None) -> bool:
    """Only offer owner art decisions for actual visual candidates, never QA evidence."""
    label = " ".join(str(asset.get(key) or "") for key in
                     ("label", "name", "source_path", "category", "kind")).casefold()
    effective = status if status is not None else asset.get("status")
    return (asset.get("resource_type") == "image"
            and effective == "Candidato"
            and not any(marker in label for marker in OWNER_REVIEW_EVIDENCE_MARKERS))


class StudioApplication:
    def __init__(self, data_dir: Path, *, base_path: str = "/studio",
                 allowed_users: set[str] | None = None, cli: Path | None = None,
                 catalog_path: Path | None = None, repo_root: Path | None = None,
                 drive_root: Path | None = None, thumbnail_dir: Path | None = None):
        self.data_dir = data_dir.resolve()
        self.package_dir = self.data_dir / "package-ola5"
        self.catalog_path = (catalog_path or self.data_dir / "package-ola5/catalog.json").resolve()
        self.repo_root = (repo_root or REPO_ROOT).resolve()
        # Keep the immutable source checkout used by catalog sync separate from
        # the deployed build's review manifests. The sync job may advance the
        # former to main while this build remains available for review/rollback.
        self.review_root = REPO_ROOT
        self.drive_root = (drive_root or self.data_dir / "drive-mirror").resolve()
        self.thumbnail_dir = (thumbnail_dir or self.data_dir / "catalog-thumbnails").resolve()
        self.animation_lab_manifest_path = APP_DIR.parents[1] / "prototype/animation-lab/manifest-sprite-first-v001.json"
        self.sanctuary_manifest_path = APP_DIR.parents[1] / "prototype/runemotion-m01/manifest-sanctuary-v001.json"
        self.mvp_manifest_path = APP_DIR.parents[1] / "prototype/runemotion-m01/manifest-mvp-a20-v001.json"
        self.a20_playable_path = APP_DIR.parents[1] / "docs/adventures/RB03/A20_MVP_JUGABLE01_V001.json"
        self.a20_rm02_path = APP_DIR.parents[1] / "docs/adventures/RB03/RM02_A20_M01.json"
        self.a20_dialogue_cues_path = APP_DIR.parents[1] / "docs/adventures/RB03/A01_A20_INTERACCIONES_PROGRESION_V001.json"
        self.mvp_action_manifest_path = APP_DIR.parents[1] / "prototype/runemotion-m01/manifest-mvp-a20-action-candidates-v001.json"
        self.g01_depth_binding_path = APP_DIR.parents[1] / "design/effects/g01-depth-binding-v003.json"
        self.a20_entry_transition_path = APP_DIR.parents[1] / "design/environments/rb02-a20-entry-transition-v001.json"
        self.a01_ambient_receipts_path = APP_DIR.parents[1] / "design/environments/rb02-dimension-audit-increment-v001.json"
        self.a01_manifest_path = APP_DIR.parents[1] / "prototype/runemotion-m01/manifest-a01-v001.json"
        self.a01_contract_path = APP_DIR.parents[1] / "docs/adventures/RB03/A01_SANTUARIO_MVP_V001.json"
        self.character_review_manifest_path = APP_DIR.parents[1] / "prototype/runemotion-m01/manifest-character-review-v001.json"
        self.evidence_path = self.package_dir / "evidence.json"
        self.state_dir = self.data_dir / "state"
        self.state_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.db_path = self.state_dir / "studio.sqlite3"
        self.base_path = "/" + base_path.strip("/") if base_path.strip("/") else ""
        self.allowed_users = {u.strip().lower() for u in (allowed_users or set()) if u.strip()}
        self.bridge = RM09Bridge(self.data_dir, cli=cli or DEFAULT_CLI,
                                  g01_gate=self.g01_binding_available)
        self.session_locks: dict[str, threading.RLock] = {}
        self.session_locks_guard = threading.Lock()
        self.frame_extract_lock = threading.Lock()
        self.sync_guard = threading.Lock()
        self.sync_thread: threading.Thread | None = None
        self.review_artifact_paths: dict[str, Path] = {}
        self.review_artifact_paths_lock = threading.RLock()
        self.catalog_cache: dict[str, Any] | None = None
        self.catalog_mtime_ns = -1
        self.visual_gate_cache: dict[tuple[str, str, str], dict[str, Any]] | None = None
        self.visual_gate_cache_lock = threading.RLock()
        build_hash = hashlib.sha256()
        for source in (APP_DIR / "app.py", APP_DIR / "review_center.py", APP_DIR / "operational_exchange.py", APP_DIR / "collection.py", APP_DIR / "rm09_bridge.py", STATIC_DIR / "app.js",
                       STATIC_DIR / "app.css", STATIC_DIR / "a20-battle.js", STATIC_DIR / "a20-timing.js", STATIC_DIR / "a20-combat-presentation.js", STATIC_DIR / "a20-quest.js", STATIC_DIR / "a20-hit-response.js", DEFAULT_CLI, REPO_ROOT / "prototype/runemotion-m01/engine.py",
                       self.animation_lab_manifest_path, self.sanctuary_manifest_path,
                       self.mvp_manifest_path, self.a20_playable_path, self.a20_rm02_path, self.a20_dialogue_cues_path, self.a01_manifest_path, self.a01_contract_path,
                       self.character_review_manifest_path, self.mvp_action_manifest_path,
                       self.g01_depth_binding_path, self.a20_entry_transition_path, REPO_ROOT / "docs/adventures/RB03/RB-A20-reina-hilos-negros.md",
                       APP_DIR / "audit_dimensions.py",
                       REPO_ROOT / "design/studio/resource-dimension-contract-v001.json"):
            try:
                build_hash.update(source.relative_to(REPO_ROOT).as_posix().encode("utf-8"))
                build_hash.update(source.read_bytes())
            except (OSError, ValueError):
                build_hash.update(b"unavailable")
        self.build_id = build_hash.hexdigest()
        self.initialize_database()

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=5.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA synchronous=FULL")
        return conn

    def initialize_database(self) -> None:
        if not self.catalog_path.is_file() or not self.evidence_path.is_file():
            raise RuntimeError("NEXUS Studio catalogue and Ola 5 evidence must be available")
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
                    created_at TEXT NOT NULL,
                    artifact_sha256 TEXT,
                    source_path TEXT,
                    source TEXT,
                    revision TEXT,
                    prior_value TEXT
                );
                CREATE INDEX IF NOT EXISTS review_asset_idx
                    ON review_events(asset_id, id DESC);
                CREATE TABLE IF NOT EXISTS correction_requests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    asset_id TEXT NOT NULL,
                    value TEXT NOT NULL,
                    principal TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    artifact_sha256 TEXT,
                    source_path TEXT,
                    source TEXT,
                    revision TEXT
                );
                CREATE INDEX IF NOT EXISTS correction_asset_idx
                    ON correction_requests(asset_id, id DESC);
                CREATE TABLE IF NOT EXISTS review_decisions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    asset_id TEXT NOT NULL,
                    artifact_sha256 TEXT NOT NULL,
                    source_path TEXT NOT NULL,
                    source TEXT NOT NULL,
                    revision TEXT,
                    decision TEXT NOT NULL CHECK(decision IN ('pending','candidate','approved','rejected')),
                    scope TEXT NOT NULL CHECK(scope IN ('art','perceptual','narrative','functional','technical','reference','not_applicable','unknown')),
                    justification TEXT NOT NULL,
                    evidence_reference TEXT,
                    prior_decision_id INTEGER,
                    principal TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS decision_asset_idx ON review_decisions(asset_id, artifact_sha256, id DESC);
                CREATE TABLE IF NOT EXISTS simulator_sessions (
                    session_id TEXT PRIMARY KEY,
                    fixture_id TEXT NOT NULL CHECK(fixture_id IN ('RM09_A','RM09_B')),
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    last_status TEXT NOT NULL DEFAULT 'created',
                    last_response TEXT NOT NULL DEFAULT '{}'
                );
                CREATE TABLE IF NOT EXISTS mvp_sessions (
                    session_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    last_status TEXT NOT NULL DEFAULT 'created',
                    last_response TEXT NOT NULL DEFAULT '{}'
                );
                CREATE TABLE IF NOT EXISTS sanctuary_sessions (
                    session_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    last_status TEXT NOT NULL DEFAULT 'created',
                    last_response TEXT NOT NULL DEFAULT '{}'
                );
                CREATE TABLE IF NOT EXISTS a01_sessions (
                    session_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    last_status TEXT NOT NULL DEFAULT 'created',
                    last_response TEXT NOT NULL DEFAULT '{}'
                );
            """)
            self.migrate_review_metadata(conn)
            self.migrate_review_center(conn)
            initialize_outbox(conn)
        os.chmod(self.db_path, 0o600)

    def migrate_review_center(self, conn: sqlite3.Connection) -> None:
        """Add append-only follow-up events and perceptual decisions to the existing private DB."""
        request_columns = {row[1] for row in conn.execute("PRAGMA table_info(correction_requests)")}
        decision_sql = conn.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='review_decisions'").fetchone()[0]
        needs_decision_rebuild = "'perceptual'" not in decision_sql
        needs_status_table = not conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='correction_status_events'").fetchone()
        additions = [(name, sql) for name, sql in (
            ("request_type", "TEXT NOT NULL DEFAULT 'asset_correction'"),
            ("category", "TEXT"),
        ) if name not in request_columns]
        if not additions and not needs_decision_rebuild and not needs_status_table:
            return
        backup_path = self.state_dir / f"studio.sqlite3.pre-review-center-{int(datetime.now().timestamp())}.bak"
        target = sqlite3.connect(backup_path)
        try:
            conn.backup(target)
        finally:
            target.close()
        os.chmod(backup_path, 0o600)
        conn.execute("BEGIN IMMEDIATE")
        try:
            for name, sql in additions:
                conn.execute(f"ALTER TABLE correction_requests ADD COLUMN {name} {sql}")
            if needs_decision_rebuild:
                conn.execute("DROP INDEX IF EXISTS decision_asset_idx")
                conn.execute("ALTER TABLE review_decisions RENAME TO review_decisions_pre_perceptual")
                conn.execute("""CREATE TABLE review_decisions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    asset_id TEXT NOT NULL,
                    artifact_sha256 TEXT NOT NULL,
                    source_path TEXT NOT NULL,
                    source TEXT NOT NULL,
                    revision TEXT,
                    decision TEXT NOT NULL CHECK(decision IN ('pending','candidate','approved','rejected')),
                    scope TEXT NOT NULL CHECK(scope IN ('art','perceptual','narrative','functional','technical','reference','not_applicable','unknown')),
                    justification TEXT NOT NULL,
                    evidence_reference TEXT,
                    prior_decision_id INTEGER,
                    principal TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )""")
                conn.execute("""INSERT INTO review_decisions
                    SELECT id,asset_id,artifact_sha256,source_path,source,revision,decision,scope,
                           justification,evidence_reference,prior_decision_id,principal,created_at
                    FROM review_decisions_pre_perceptual""")
                conn.execute("DROP TABLE review_decisions_pre_perceptual")
                conn.execute("CREATE INDEX decision_asset_idx ON review_decisions(asset_id, artifact_sha256, id DESC)")
            conn.execute("""CREATE TABLE IF NOT EXISTS correction_status_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                correction_id INTEGER NOT NULL,
                state TEXT NOT NULL CHECK(state IN ('pending_assignment','assigned','in_progress','blocked','ready_for_review','closed_by_approval')),
                responsible TEXT,
                note TEXT NOT NULL,
                linked_asset_id TEXT,
                linked_revision TEXT,
                linked_sha256 TEXT,
                evidence_reference TEXT,
                principal TEXT NOT NULL,
                created_at TEXT NOT NULL
            )""")
            conn.execute("CREATE INDEX IF NOT EXISTS correction_status_idx ON correction_status_events(correction_id, id DESC)")
            conn.commit()
        except BaseException:
            conn.rollback()
            raise

    def migrate_review_metadata(self, conn: sqlite3.Connection) -> None:
        required = {
            "review_events": {"artifact_sha256":"TEXT", "source_path":"TEXT", "source":"TEXT",
                              "revision":"TEXT", "prior_value":"TEXT"},
            "correction_requests": {"artifact_sha256":"TEXT", "source_path":"TEXT", "source":"TEXT",
                                    "revision":"TEXT"},
        }
        missing = {table: [(name, sql) for name, sql in fields.items()
                           if name not in {row[1] for row in conn.execute(f"PRAGMA table_info({table})")}]
                   for table, fields in required.items()}
        missing = {table: fields for table, fields in missing.items() if fields}
        if not missing:
            return
        backup_path = self.state_dir / f"studio.sqlite3.pre-metadata-{int(datetime.now().timestamp())}.bak"
        target = sqlite3.connect(backup_path)
        try:
            conn.backup(target)
        finally:
            target.close()
        os.chmod(backup_path, 0o600)
        for table, fields in missing.items():
            for name, sql in fields:
                conn.execute(f"ALTER TABLE {table} ADD COLUMN {name} {sql}")
        conn.commit()

    def catalog(self) -> dict[str, Any]:
        mtime = self.catalog_path.stat().st_mtime_ns
        if self.catalog_cache is None or mtime != self.catalog_mtime_ns:
            self.catalog_cache = json.loads(self.catalog_path.read_text(encoding="utf-8"))
            with self.visual_gate_cache_lock:
                self.visual_gate_cache = None
            self.catalog_mtime_ns = mtime
        return self.catalog_cache

    def assets(self) -> list[dict[str, Any]]:
        data = self.catalog()
        return data.get("assets", data.get("resources", []))

    def catalog_summary(self) -> dict[str, Any]:
        data = self.catalog()
        if isinstance(data.get("summary"), dict):
            return data["summary"]
        assets = self.assets()
        by_discipline: dict[str, int] = {}
        by_status: dict[str, int] = {}
        by_type: dict[str, int] = {}
        for asset in assets:
            for key, group in (("discipline", by_discipline), ("status", by_status), ("resource_type", by_type)):
                value = str(asset.get(key) or "Sin clasificación confirmada")
                group[value] = group.get(value, 0) + 1
        return {"total_records": len(assets), "total_bytes": sum(int(a.get("size_bytes", a.get("bytes", 0))) for a in assets),
                "by_discipline": by_discipline, "by_status": by_status, "by_type": by_type,
                "versions": sorted({str(a["version"]) for a in assets if a.get("version")}),
                "duplicate_hash_groups": 0, "duplicate_extra_records": 0}

    def asset(self, asset_id: str) -> dict[str, Any] | None:
        if asset_id.startswith("rb11:delivery:"):
            overrides = self.review_root / "design/studio/overrides"
            for manifest_path in sorted(overrides.glob("*.json")) if overrides.exists() else []:
                try:
                    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    continue
                if manifest.get("schema") != "nexus-studio-delivery-v001":
                    continue
                for record in manifest.get("records", []):
                    for artifact in record.get("artifacts", []):
                        if artifact.get("asset_id") != asset_id:
                            continue
                        rel = artifact.get("path")
                        if not isinstance(rel, str) or not rel or rel.startswith("/") or "\\" in rel or ".." in Path(rel).parts:
                            return None
                        root = self.drive_root if artifact.get("store", "drive") == "drive" else self.repo_root
                        target = (root / rel).resolve()
                        try:
                            if not target.is_relative_to(root) or not target.is_file():
                                return None
                            if artifact.get("bytes") is not None and target.stat().st_size != artifact["bytes"]:
                                return None
                            if hashlib.sha256(target.read_bytes()).hexdigest() != artifact.get("sha256"):
                                return None
                        except OSError:
                            return None
                        dims = artifact.get("dimensions") or []
                        return {"id": asset_id, "label": record.get("title"), "name": target.name,
                                "sha256": artifact.get("sha256"), "size_bytes": target.stat().st_size,
                                "source_path": rel, "source": "drive" if root == self.drive_root else "github",
                                "version": artifact.get("version") or record.get("revision"),
                                "status": "Candidato · decisión del propietario pendiente",
                                "resource_type": "image", "category": record.get("category"),
                                "extension": target.suffix.lower(), "mime": artifact.get("mime") or mimetypes.guess_type(target.name)[0],
                                "width_px": dims[0] if len(dims) > 0 else None,
                                "height_px": dims[1] if len(dims) > 1 else None}
            return None
        if asset_id.startswith("rb11:portrait:"):
            try:
                manifest = json.loads(self.character_review_manifest_path.read_text(encoding="utf-8"))
                item = next((value for value in manifest["assets"].values()
                             if value.get("id") == asset_id), None)
                if item is None:
                    return None
                source_path = item["path"]
                return {"id": asset_id, "label": item["label"], "name": Path(item["path"]).name,
                        "sha256": item["sha256"], "source_path": source_path,
                        "source": "private_candidate" if source_path.startswith("mvp-assets/") else "drive",
                        "version": item.get("revision") or f"PR #{item['source_pr']}", "status": item["status"],
                        "resource_type": "image", "category": item["kind"]}
            except (OSError, KeyError, ValueError, TypeError):
                return None
        if asset_id == "rb11:tovan:curiosity-v001":
            try:
                item = json.loads(self.mvp_manifest_path.read_text(encoding="utf-8"))["assets"]["tovanCuriosityCandidate"]
                return {"id": asset_id, "label": "Tovan · curiosidad contenida · candidato v001",
                        "name": "tovan-portrait-curious-candidate-v001.png", "sha256": item["sha256"],
                        "source_path": item["path"], "source": "private_candidate", "version": "v001",
                        "status": "Candidato · pendiente de aprobación artística y perceptual",
                        "resource_type": "image", "category": "portrait_expression"}
            except (OSError, KeyError, ValueError):
                return None
        if not HEX_RE.fullmatch(asset_id):
            return None
        return next((a for a in self.assets() if a.get("id") == asset_id), None)

    def asset_detail(self, asset_id: str) -> dict[str, Any] | None:
        """Return one exact asset with the same viewer URLs as a paginated list row."""
        asset = self.asset(asset_id)
        if not asset:
            return None
        item = dict(asset)
        portal_status = self.portal_statuses().get(
            (item["id"], item.get("sha256")), item.get("status", "Sin clasificación confirmada"))
        item["source_status"] = item.get("status", "Sin clasificación confirmada")
        item["status"] = portal_status
        item["decision_required"] = owner_decision_required(item, portal_status)
        gate = self.visual_decision_gate(item)
        item["visual_lock"] = gate.get("visual_lock", "NOT_VERIFIED")
        item["visual_lock_available"] = bool(gate.get("available"))
        item["decision_blocker"] = None
        item["decision_scope"] = gate.get("scope", "art")
        if gate.get("primary"):
            item["decision_required"] = True
        if item["decision_required"]:
            item["decision_required"] = bool(item["visual_lock"] == "PASS" and item["visual_lock_available"])
            if not item["decision_required"]:
                item["decision_blocker"] = gate.get("blocker") or "Validación de identidad de especialista pendiente; se puede inspeccionar o solicitar cambios."
        item["url"] = f"{self.base_path}/api/v1/assets/{item['id']}/file"
        item["thumbnail_url"] = f"{self.base_path}/api/v1/assets/{item['id']}/thumbnail" if item.get("thumbnail") else item["url"]
        if item.get("extension") == ".svg" and not item.get("thumbnail"):
            item["thumbnail_url"] = None
            item["preview_unavailable"] = True
        item["content_url"] = f"{self.base_path}/api/v1/assets/{item['id']}/content"
        item["download_url"] = f"{self.base_path}/api/v1/assets/{item['id']}/download"
        frame_count = int(item.get("frame_count") or 0)
        if item.get("frame_dir"):
            item["frame_urls"] = [f"{self.base_path}/api/v1/assets/{item['id']}/frames/frame-{n:03d}.png"
                                   for n in range(1, len(item.get("frame_delays_ms") or []) + 1)]
        elif (frame_count > 1 and frame_count <= 120
              and max(int(item.get("width_px") or 0), int(item.get("height_px") or 0)) <= 2048):
            item["frame_urls"] = [f"{self.base_path}/api/v1/assets/{item['id']}/frames/frame-{n:03d}.png"
                                   for n in range(1, min(frame_count, 120) + 1)]
        else:
            item["frame_urls"] = []
        item["frame_controls_available"] = bool(item["frame_urls"])
        with self.connect() as conn:
            decision = conn.execute("SELECT decision,created_at FROM review_decisions WHERE asset_id=? AND artifact_sha256=? AND revision=? AND scope=? ORDER BY id DESC LIMIT 1",
                                    (item["id"], item.get("sha256"), item.get("version"), item["decision_scope"])).fetchone()
            correction = conn.execute("SELECT created_at FROM correction_requests WHERE asset_id=? AND artifact_sha256=? AND revision=? ORDER BY id DESC LIMIT 1",
                                      (item["id"], item.get("sha256"), item.get("version"))).fetchone()
        item["owner_art_decision"] = decision["decision"] if decision else None
        item["owner_art_decision_at"] = decision["created_at"] if decision else None
        item["owner_correction_pending"] = bool(correction and (not decision or correction["created_at"] > decision["created_at"]))
        if item["owner_correction_pending"] or item["owner_art_decision"] in ("approved","rejected","pending"):
            item["decision_required"] = False
        return item

    def visual_decision_gate(self, asset: dict[str, Any]) -> dict[str, Any]:
        """Exact primary-art Visual Lock cache; owner ledger state is read live separately."""
        cache_key = (str(asset.get("id") or ""), str(asset.get("sha256") or ""), str(asset.get("version") or ""))
        with self.visual_gate_cache_lock:
            if self.visual_gate_cache is None:
                gates: dict[tuple[str, str, str], dict[str, Any]] = {}
                try:
                    from review_center import delivery_updates
                    for delivery in delivery_updates(self):
                        primary = delivery.get("primary") or {}
                        if not (primary.get("asset_id") and primary.get("sha256") and primary.get("version")):
                            continue
                        key = (str(primary["asset_id"]), str(primary["sha256"]), str(primary["version"]))
                        gates[key] = {"primary": delivery.get("lifecycle") == "candidate", "scope": delivery.get("decision_scope", "art"), "visual_lock": delivery.get("visual_lock"),
                                      "available": bool(primary.get("available")),
                                      "blocker": delivery.get("decision_blocked_reason")}
                except (OSError, ValueError, RuntimeError, KeyError, TypeError):
                    gates = {}
                self.visual_gate_cache = gates
            return dict(self.visual_gate_cache.get(cache_key) or {
                "visual_lock": "NOT_VERIFIED", "available": False,
                "blocker": "Validación exacta de identidad no recibida."})

    def character_review_manifest(self) -> dict[str, Any]:
        manifest = json.loads(self.character_review_manifest_path.read_text(encoding="utf-8"))
        if manifest.get("schema") != "rb11-character-review-sprite-first-v001":
            raise RuntimeError("Character review manifest schema is invalid")
        for key, asset in manifest.get("assets", {}).items():
            target = self.character_review_asset_path(key, manifest=manifest)
            asset["available"] = target is not None
            revision = asset.get("revision") or (f"PR #{asset.get('source_pr')}" if asset.get("source_pr") else None)
            exact_decisions = [item for item in self.decisions(asset.get("id"), limit=200)
                               if item.get("artifact_sha256") == asset.get("sha256")
                               and item.get("revision") == revision and item.get("scope") == "art"]
            latest_decision = max(exact_decisions,
                                  key=lambda item: (item.get("created_at", ""), item.get("id", 0)),
                                  default=None)
            exact_corrections = [item for item in self.corrections(asset.get("id"), limit=200)
                                 if item.get("artifact_sha256") == asset.get("sha256")
                                 and item.get("revision") == revision]
            latest_correction = max(exact_corrections,
                                    key=lambda item: (item.get("created_at", ""), item.get("id", 0)),
                                    default=None)
            correction_pending = bool(latest_correction and (
                not latest_decision or latest_correction.get("created_at", "") >= latest_decision.get("created_at", "")))
            # This is an exact, read-only projection of the existing owner ledger.
            # It never promotes a changed SHA or carries a decision to an export.
            asset["owner_review"] = {
                "state": "correction_requested" if correction_pending else
                         latest_decision.get("decision") if latest_decision else "pending",
                "decision": latest_decision.get("decision") if latest_decision else None,
                "correction_pending": correction_pending,
                "revision": revision,
            }
            if target is not None:
                asset["url"] = f"{self.base_path}/api/v1/game-assets/character-review-{key}"
        return manifest

    def character_review_asset_path(self, asset_key: str, *, manifest: dict[str, Any] | None = None) -> Path | None:
        try:
            data = manifest or json.loads(self.character_review_manifest_path.read_text(encoding="utf-8"))
            asset = data.get("assets", {}).get(asset_key)
            if not isinstance(asset, dict):
                return None
            source = asset.get("path")
            if not isinstance(source, str) or not source or source.startswith("/") or "\\" in source:
                return None
            root = self.data_dir if source.startswith("mvp-assets/") else self.drive_root
            target = (root / source).resolve()
            if not target.is_relative_to(root) or not target.is_file():
                return None
            if target.stat().st_size != asset.get("bytes"):
                return None
            if hashlib.sha256(target.read_bytes()).hexdigest() != asset.get("sha256"):
                return None
            if not self.verify_png(target, asset.get("dimensions")):
                return None
            return target
        except (OSError, ValueError, TypeError, zlib.error, struct.error):
            return None

    def effective_status(self, asset: dict[str, Any]) -> str:
        with self.connect() as conn:
            row = conn.execute("SELECT value FROM review_events WHERE asset_id=? AND artifact_sha256=? AND kind='status' ORDER BY id DESC LIMIT 1",
                               (asset["id"], asset.get("sha256"))).fetchone()
        return row["value"] if row else asset.get("status", "Sin clasificación confirmada")

    def portal_statuses(self) -> dict[tuple[str, str], str]:
        with self.connect() as conn:
            rows = conn.execute("SELECT asset_id,artifact_sha256,value FROM review_events WHERE kind='status' AND artifact_sha256 IS NOT NULL ORDER BY id DESC").fetchall()
        result = {}
        for row in rows:
            key = (row["asset_id"], row["artifact_sha256"])
            result.setdefault(key, row["value"])
        return result

    def asset_list(self, *, q: str = "", discipline: str = "", category: str = "", status: str = "",
                   source: str = "", kind: str = "", version: str = "", race: str = "", caste: str = "", entity: str = "",
                   animated: str = "", page: int = 1, page_size: int = 24) -> dict[str, Any]:
        all_assets = self.assets()
        portal_status = self.portal_statuses()
        q = q.casefold().strip()
        filtered = []
        for asset in all_assets:
            if discipline and asset.get("discipline") != discipline:
                continue
            if category and asset.get("category") != category:
                continue
            local_status = portal_status.get((asset["id"], asset.get("sha256")), asset.get("status", "Sin clasificación confirmada"))
            if status and local_status != status:
                continue
            if source and asset.get("source") != source:
                continue
            if kind and asset.get("resource_type") != kind:
                continue
            if version and str(asset.get("version") or "") != version:
                continue
            if race and str(asset.get("race") or "") != race:
                continue
            if caste and str(asset.get("caste") or "") != caste:
                continue
            if entity and str(asset.get("entity") or "") != entity:
                continue
            if animated:
                animated_image = asset.get("resource_type") == "image" and int(asset.get("frame_count") or 0) > 1
                if animated_image != (animated == "true"):
                    continue
            if q:
                haystack = " ".join(str(asset.get(k) or "") for k in ("name", "label", "source_path", "discipline_name", "version", "status", "category", "entity", "race", "sha256")).casefold()
                if q not in haystack:
                    continue
            filtered.append(asset)
        page_size = max(1, min(page_size, 60))
        page = max(1, page)
        start = (page - 1) * page_size
        result = []
        for asset in filtered[start:start + page_size]:
            item = dict(asset)
            item["source_status"] = item["status"]
            item["status"] = portal_status.get((item["id"], item.get("sha256")), item["status"])
            item["decision_required"] = owner_decision_required(item, item["status"])
            item["url"] = f"{self.base_path}/api/v1/assets/{item['id']}/file"
            item["thumbnail_url"] = f"{self.base_path}/api/v1/assets/{item['id']}/thumbnail" if item.get("thumbnail") else item["url"]
            if item.get("extension") == ".svg" and not item.get("thumbnail"):
                item["thumbnail_url"] = None
                item["preview_unavailable"] = True
            item["content_url"] = f"{self.base_path}/api/v1/assets/{item['id']}/content"
            item["download_url"] = f"{self.base_path}/api/v1/assets/{item['id']}/download"
            frame_count = int(item.get("frame_count") or 0)
            if item.get("frame_dir"):
                item["frame_urls"] = [
                    f"{self.base_path}/api/v1/assets/{item['id']}/frames/frame-{n:03d}.png"
                    for n in range(1, len(item.get("frame_delays_ms") or []) + 1)
                ]
            elif (frame_count > 1 and frame_count <= 120
                  and max(int(item.get("width_px") or 0), int(item.get("height_px") or 0)) <= 2048):
                item["frame_urls"] = [
                    f"{self.base_path}/api/v1/assets/{item['id']}/frames/frame-{n:03d}.png"
                    for n in range(1, min(frame_count, 120) + 1)
                ]
            else:
                item["frame_urls"] = []
            item["frame_controls_available"] = bool(item["frame_urls"])
            result.append(item)
        # Review state is scoped to the exact ID, revision, and SHA; a new version starts pending.
        if result:
            ids = [item["id"] for item in result]
            placeholders = ",".join("?" for _ in ids)
            with self.connect() as conn:
                decisions = conn.execute(f"SELECT * FROM review_decisions WHERE asset_id IN ({placeholders}) AND scope='art' ORDER BY id DESC", ids).fetchall()
                corrections = conn.execute(f"SELECT * FROM correction_requests WHERE asset_id IN ({placeholders}) ORDER BY id DESC", ids).fetchall()
            latest_decision, latest_correction = {}, {}
            for row in decisions:
                record = dict(row)
                latest_decision.setdefault((record["asset_id"], record.get("revision"), record.get("artifact_sha256")), record)
            for row in corrections:
                record = dict(row)
                latest_correction.setdefault((record["asset_id"], record.get("revision"), record.get("artifact_sha256")), record)
            for item in result:
                key = (item["id"], item.get("version"), item.get("sha256"))
                decision, correction = latest_decision.get(key), latest_correction.get(key)
                item["owner_art_decision"] = decision.get("decision") if decision and decision.get("scope") == "art" else None
                item["owner_art_decision_at"] = decision.get("created_at") if decision and decision.get("scope") == "art" else None
                item["owner_correction_pending"] = bool(correction and (not decision or correction["created_at"] > decision["created_at"]))
        return {"assets": result, "total": len(filtered), "page": page, "page_size": page_size,
                "pages": max(1, (len(filtered) + page_size - 1) // page_size)}

    def resource_path(self, asset: dict[str, Any]) -> Path | None:
        source = asset.get("source")
        root = (self.repo_root if source == "github" else self.drive_root
                if source in {"drive", "local"} else self.package_dir if source == "package" else None)
        rel = asset.get("storage_path") if source == "package" else asset.get("source_path")
        if root is None or not isinstance(rel, str) or not rel or "\\" in rel:
            return None
        candidate = (root / rel).resolve()
        return candidate if candidate.is_relative_to(root) and candidate.is_file() else None

    @staticmethod
    def exact_resource_bytes(path: Path, asset: dict[str, Any]) -> bool:
        """Verify the catalogue receipt against the current file, not just its path."""
        expected = asset.get("sha256")
        if not isinstance(expected, str) or not HEX_RE.fullmatch(expected):
            return False
        try:
            digest = hashlib.sha256()
            count = 0
            with path.open("rb") as stream:
                while block := stream.read(1024 * 1024):
                    digest.update(block)
                    count += len(block)
            size = asset.get("size_bytes", asset.get("bytes"))
            return digest.hexdigest() == expected and (size is None or count == size)
        except OSError:
            return False

    def thumbnail_path(self, asset: dict[str, Any]) -> Path | None:
        thumb = asset.get("thumbnail")
        if not isinstance(thumb, str) or not re.fullmatch(r"[0-9a-f]{64}\.png", thumb):
            return None
        candidate = (self.thumbnail_dir / thumb).resolve()
        return candidate if candidate.is_relative_to(self.thumbnail_dir) and candidate.is_file() else None

    def review_events(self, asset_id: str | None = None, limit: int = 100) -> list[dict[str, Any]]:
        with self.connect() as conn:
            if asset_id:
                rows = conn.execute("SELECT * FROM review_events WHERE asset_id=? ORDER BY id DESC LIMIT ?",
                                    (asset_id, limit)).fetchall()
            else:
                rows = conn.execute("SELECT * FROM review_events ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(row) for row in rows]

    def corrections(self, asset_id: str | None = None, limit: int = 200) -> list[dict[str, Any]]:
        with self.connect() as conn:
            if asset_id:
                rows = conn.execute("SELECT * FROM correction_requests WHERE asset_id=? ORDER BY id DESC LIMIT ?",
                                    (asset_id, limit)).fetchall()
            else:
                rows = conn.execute("SELECT * FROM correction_requests ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(row) for row in rows]

    def decisions(self, asset_id: str | None = None, limit: int = 200) -> list[dict[str, Any]]:
        with self.connect() as conn:
            if asset_id:
                rows = conn.execute("SELECT * FROM review_decisions WHERE asset_id=? ORDER BY id DESC LIMIT ?",
                                    (asset_id, limit)).fetchall()
            else:
                rows = conn.execute("SELECT * FROM review_decisions ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(row) for row in rows]

    @staticmethod
    def review_projection(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
        projected = []
        for event in events:
            item = dict(event)
            item["role"] = "owner" if item.pop("principal", None) else "unknown"
            item["record_id"] = item.get("asset_id")
            projected.append(item)
        return projected

    def sync_status(self) -> dict[str, Any]:
        status_path = self.data_dir / "sync-status.json"
        if not status_path.is_file():
            return {"state": "not_run", "message": "Aún no hay una sincronización registrada."}
        try:
            status = json.loads(status_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {"state": "unavailable", "message": "El estado de sincronización no se pudo leer."}
        return {key: value for key, value in status.items() if key != "drive_divergent_paths"}

    def queue_operational_publication(self, event_key: str, event_type: str) -> None:
        with self.connect() as conn:
            conn.execute("INSERT OR IGNORE INTO operational_outbox(event_key,event_type,created_at) VALUES(?,?,?)",
                         (event_key[:240], event_type[:80], utc_now()))

    def animation_lab_manifest(self) -> dict[str, Any]:
        try:
            manifest = json.loads(self.animation_lab_manifest_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise RuntimeError("Manifiesto acotado de Animation Lab no disponible.") from exc
        if (manifest.get("schema") != "nexus-animation-lab-sprite-first-v001"
                or not isinstance(manifest.get("clips"), list)
                or not isinstance(manifest.get("scenes"), list)):
            raise RuntimeError("Manifiesto Sprite-First inválido.")
        assets = self.assets()
        for entry in [*manifest["clips"], *manifest["scenes"]]:
            matches = [asset for asset in assets
                       if asset.get("sha256") == entry.get("sha256")
                       and asset.get("source_path") == entry.get("source_path")]
            if len(matches) != 1:
                raise RuntimeError("Una referencia del Animation Lab no resuelve a un recurso único.")
            asset = matches[0]
            if (asset.get("width_px"), asset.get("height_px"), int(asset.get("frame_count") or 0)) != (
                    entry["dimensions"][0], entry["dimensions"][1], entry["frames"]):
                raise RuntimeError("Las dimensiones o cuadros de un recurso no coinciden con el manifiesto.")
            entry["asset"] = {
                "id": asset["id"],
                "decision_revision": asset.get("version"),
                "url": f"{self.base_path}/api/v1/assets/{asset['id']}/file",
                "frame_urls": [
                    f"{self.base_path}/api/v1/assets/{asset['id']}/frames/frame-{n:03d}.png"
                    for n in range(1, entry["frames"] + 1)
                ],
            }
        return manifest

    def effects_manifest(self) -> dict[str, Any]:
        """Resolve RB04's visual family registry to exact, locally verified catalog assets."""
        try:
            registry_asset = next((a for a in self.assets()
                                   if a.get("source") in {"drive", "local"}
                                   and a.get("source_path") == "design/effects/v025/skills_registry.json"), None)
            if registry_asset is None:
                raise RuntimeError("Registro RB04 v025 pendiente de recepción.")
            registry_path = self.resource_path(registry_asset)
            if registry_path is None or hashlib.sha256(registry_path.read_bytes()).hexdigest() != registry_asset.get("sha256"):
                raise RuntimeError("Registro RB04 v025 no supera la verificación SHA.")
            registry = json.loads(registry_path.read_text(encoding="utf-8"))
            if registry.get("revision") != "v025" or not isinstance(registry.get("skills"), list):
                raise RuntimeError("Registro RB04 v025 inválido.")
        except (OSError, json.JSONDecodeError) as exc:
            raise RuntimeError("No se pudo leer el registro visual RB04 v025.") from exc

        by_path = {(a.get("source"), a.get("source_path")): a for a in self.assets()}
        families = []
        for skill in registry["skills"]:
            family = {key: skill.get(key) for key in (
                "skill_id", "effect_id", "name", "origin", "mechanic", "description",
                "anchor", "revision", "status", "art_approval", "assignment_status")}
            for key in ("gif", "atlas"):
                rel = skill.get(key)
                rel_path = Path("design/effects") / str(rel or "")
                normalized = rel_path.as_posix()
                # Retained mirror files remain reviewable; the exact hash gate below still applies.
                item = (by_path.get(("drive", normalized)) or by_path.get(("local", normalized))) if not rel_path.is_absolute() and ".." not in rel_path.parts else None
                target = self.resource_path(item) if item else None
                try:
                    verified = bool(target and hashlib.sha256(target.read_bytes()).hexdigest() == item.get("sha256"))
                except OSError:
                    verified = False
                family[key] = None
                if verified:
                    frames = int(item.get("frame_count") or 0)
                    family[key] = {
                        "asset_id": item["id"], "label": item.get("label") or item.get("name"),
                        "decision_revision": item.get("version"),
                        "source_path": normalized, "sha256": item["sha256"],
                        "width_px": item.get("width_px"), "height_px": item.get("height_px"),
                        "frame_count": frames,
                        "duration_ms": sum(item.get("frame_delays_ms") or []) or None,
                        "url": f"{self.base_path}/api/v1/assets/{item['id']}/file",
                        "frame_urls": [f"{self.base_path}/api/v1/assets/{item['id']}/frames/frame-{n:03d}.png"
                                       for n in range(1, min(frames, 120) + 1)] if key == "gif" else [],
                        "state": "Disponible · SHA verificado",
                    }
                else:
                    family[key] = {"source_path": normalized, "state": "Pendiente de recepción o SHA divergente"}
            family["runtime_state"] = "Reproducción gráfica solamente; sin binding funcional autorizado"
            if family["skill_id"] == "G01":
                family["runtime_state"] = "Binding visual candidato; integración funcional sujeta a RB04/RB06"
            families.append(family)
        return {"schema": "nexus-rb04-visual-families-v025", "revision": "v025",
                "registry_sha256": registry_asset["sha256"], "families": families}

    def start_sync(self) -> bool:
        with self.sync_guard:
            if self.sync_thread and self.sync_thread.is_alive():
                return False
            status_path = self.data_dir / "sync-status.json"
            status_path.write_text(json.dumps({"state": "running", "started_at": utc_now(),
                                               "finished_at": None, "message": "Actualización incremental en ejecución."}),
                                   encoding="utf-8")
            os.chmod(status_path, 0o600)
            script = APP_DIR / "sync_catalog.py"
            command = [sys.executable, str(script), "--repo", str(self.repo_root),
                       "--drive-remote", "nexusdrive:RuneBoy", "--drive-mirror", str(self.drive_root),
                       "--data-dir", str(self.data_dir), "--catalog", str(self.catalog_path),
                       "--thumbnails", str(self.thumbnail_dir),
                       "--package-catalog", str(self.package_dir / "catalog.json")]

            def worker() -> None:
                try:
                    with open(os.devnull, "wb") as sink:
                        completed = subprocess.run(command, cwd=APP_DIR, stdin=subprocess.DEVNULL,
                                                   stdout=sink, stderr=sink, timeout=3600, check=False)
                    self.queue_operational_publication(f"catalog-sync:{utc_now()}", "catalog_sync")
                    if completed.returncode != 0 and self.sync_status().get("state") == "running":
                        failed = {"state": "failed", "started_at": None, "finished_at": utc_now(),
                                  "message": "No se pudo completar la actualización; revisar logs locales."}
                        temporary = status_path.with_suffix(".tmp")
                        temporary.write_text(json.dumps(failed), encoding="utf-8")
                        os.chmod(temporary, 0o600)
                        temporary.replace(status_path)
                except (OSError, subprocess.SubprocessError):
                    pass

            self.sync_thread = threading.Thread(target=worker, name="nexus-catalog-sync", daemon=True)
            self.sync_thread.start()
            return True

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
        if not isinstance(fixture, str):
            raise ValueError("fixture must be text")
        if fixture not in {"RM09_A", "RM09_B"}:
            raise ValueError("fixture must be RM09_A or RM09_B")
        session_id = uuid.uuid4().hex + uuid.uuid4().hex[:8]
        now = utc_now()
        with self.connect() as conn:
            conn.execute("INSERT INTO simulator_sessions(session_id,fixture_id,created_at,updated_at) VALUES(?,?,?,?)",
                         (session_id, fixture, now, now))
        try:
            response = self.bridge.start(session_id, fixture)
        except EngineError:
            response = {"status": "save_error", "snapshot": None, "event": None,
                        "trace": [], "presentation": {"choices": [], "result": None,
                        "boundary": "TECH_CHECKPOINT", "fallback": True, "played_cues": []}}
        try:
            self.update_session_response(session_id, response)
        except sqlite3.Error:
            # The session ID remains stable; clients can reconcile via RM09.
            pass
        return session_id, response

    def mvp_session_row(self, session_id: str) -> dict[str, Any] | None:
        if not SESSION_RE.fullmatch(session_id):
            return None
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM mvp_sessions WHERE session_id=?", (session_id,)).fetchone()
        return dict(row) if row else None

    def update_mvp_response(self, session_id: str, response: dict[str, Any]) -> None:
        with self.connect() as conn:
            conn.execute("UPDATE mvp_sessions SET updated_at=?, last_status=?, last_response=? WHERE session_id=?",
                         (utc_now(), str(response.get("status", "unknown")),
                          json.dumps(response, ensure_ascii=False), session_id))

    def start_mvp_session(self) -> tuple[str, dict[str, Any]]:
        session_id = uuid.uuid4().hex + uuid.uuid4().hex[:8]
        now = utc_now()
        with self.connect() as conn:
            conn.execute("INSERT INTO mvp_sessions(session_id,created_at,updated_at) VALUES(?,?,?)",
                         (session_id, now, now))
        # If this bridge call fails, retain and return the ID so the browser
        # can reconcile that same RM09 database instead of orphaning it.
        try:
            response = self.bridge.start(session_id, "MVP01")
            self.update_mvp_response(session_id, response)
        except (EngineError, sqlite3.Error, OSError):
            response = {"status": "save_error", "snapshot": None, "event": None,
                        "trace": [], "presentation": {"choices": [], "result": None,
                        "boundary": "TECH_CHECKPOINT", "fallback": True, "played_cues": []}}
        return session_id, response

    def start_battle_session(self) -> tuple[str, dict[str, Any]]:
        """Start an isolated A20 combat lab in the existing RM09 Store."""
        session_id = uuid.uuid4().hex + uuid.uuid4().hex[:8]
        now = utc_now()
        with self.connect() as conn:
            conn.execute("INSERT INTO mvp_sessions(session_id,created_at,updated_at) VALUES(?,?,?)",
                         (session_id, now, now))
        try:
            response = self.bridge.battle_start(session_id)
            self.update_mvp_response(session_id, response)
        except (EngineError, sqlite3.Error, OSError):
            response = {"status": "save_error", "snapshot": None, "event": None,
                        "trace": [], "presentation": {"choices": [],
                        "boundary": "TECH_CHECKPOINT", "fallback": True}}
        return session_id, response

    def start_a20_quest_session(self) -> tuple[str, dict[str, Any]]:
        """Start the full A20 story run in the existing RM09 lab Store."""
        session_id = uuid.uuid4().hex + uuid.uuid4().hex[:8]
        now = utc_now()
        with self.connect() as conn:
            conn.execute("INSERT INTO mvp_sessions(session_id,created_at,updated_at) VALUES(?,?,?)",
                         (session_id, now, now))
        try:
            response = self.bridge.quest_start(session_id)
            self.update_mvp_response(session_id, response)
        except (EngineError, sqlite3.Error, OSError):
            response = {"status": "save_error", "snapshot": None, "event": None,
                        "trace": [], "presentation": {"mode": "a20_full_quest", "choices": [],
                        "boundary": "TECH_CHECKPOINT", "fallback": True}}
        return session_id, response

    def sanctuary_manifest(self) -> dict[str, Any]:
        manifest = json.loads(self.sanctuary_manifest_path.read_text(encoding="utf-8"))
        if manifest.get("schema") != "rb11-sanctuary-mvp-sprite-lock-v001":
            raise RuntimeError("Santuario manifest schema is invalid")
        for key, asset in manifest.get("assets", {}).items():
            source = asset.get("path")
            if not isinstance(source, str) or "\\" in source or source.startswith("/"):
                raise RuntimeError("Santuario asset path is invalid")
            path = (self.drive_root / source).resolve()
            if not path.is_relative_to(self.drive_root) or not path.is_file():
                raise RuntimeError(f"Santuario asset {key} is unavailable in the private mirror")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if digest != asset.get("sha256"):
                raise RuntimeError(f"Santuario asset {key} SHA256 mismatch")
            asset["url"] = f"{self.base_path}/api/v1/game-assets/{key}"
        return manifest

    def sanctuary_asset_path(self, asset_key: str) -> tuple[Path, str] | None:
        manifest = json.loads(self.sanctuary_manifest_path.read_text(encoding="utf-8"))
        asset = manifest.get("assets", {}).get(asset_key)
        if not isinstance(asset, dict):
            return None
        path = (self.drive_root / asset["path"]).resolve()
        if not path.is_relative_to(self.drive_root) or not path.is_file():
            return None
        if hashlib.sha256(path.read_bytes()).hexdigest() != asset.get("sha256"):
            return None
        return path, Path(asset["path"]).suffix.lower()

    def resolve_pre_reveal_gate(self, pre_reveal: dict[str, Any]) -> None:
        # The approved illustration is the master; the pinned Watch export is
        # a mechanically reproduced derivative, not a separately approved artwork.
        # Match both identities and never inherit approval from another revision.
        exact_assets = []
        for id_key, hash_key in (("asset_id", "sha256"), ("master_asset_id", "master_sha256")):
            asset_id = pre_reveal.get(id_key)
            exact_asset = self.asset(asset_id) if asset_id else None
            if (exact_asset and exact_asset.get("sha256") == pre_reveal.get(hash_key)
                    and exact_asset.get("version") == pre_reveal.get("revision")):
                exact_assets.append(exact_asset)
        decisions = []
        corrections = []
        for exact_asset in exact_assets:
            decisions.extend(item for item in self.decisions(asset_id=exact_asset["id"], limit=200)
                             if item.get("artifact_sha256") == exact_asset.get("sha256")
                             and item.get("revision") == exact_asset.get("version")
                             and item.get("scope") == "art")
            corrections.extend(item for item in self.corrections(asset_id=exact_asset["id"], limit=200)
                               if item.get("artifact_sha256") == exact_asset.get("sha256")
                               and item.get("revision") == exact_asset.get("version"))
        latest_decision = max(decisions, key=lambda item: (item.get("created_at", ""), item.get("id", 0)), default=None)
        latest_correction = max(corrections, key=lambda item: (item.get("created_at", ""), item.get("id", 0)), default=None)
        # mvp_source_path verifies the exact SHA-256; the derivative must also
        # have passed the existing dimensions/PNG validation above.
        master = self.mvp_source_path({"path": pre_reveal.get("master_path"),
                                       "sha256": pre_reveal.get("master_sha256")})
        direct_export_approval = bool(latest_decision and
                                      latest_decision.get("artifact_sha256") == pre_reveal.get("sha256"))
        approved = bool(pre_reveal.get("available") and pre_reveal.get("visual_lock") == "PASS"
                        and latest_decision and latest_decision.get("decision") == "approved"
                        and (direct_export_approval or master is not None)
                        and (not latest_correction or latest_decision.get("created_at", "") > latest_correction.get("created_at", "")))
        pre_reveal["owner_art_approved"] = approved
        pre_reveal["presentation_gate"] = (
            "eligible" if approved else "watch_export_missing_or_invalid" if not pre_reveal.get("available")
            else "master_receipt_missing" if master is None and not direct_export_approval
            else "visual_lock_not_passed" if pre_reveal.get("visual_lock") != "PASS"
            else "exact_owner_decision_missing_or_superseded")

    def mvp_manifest(self) -> dict[str, Any]:
        manifest = json.loads(self.mvp_manifest_path.read_text(encoding="utf-8"))
        if manifest.get("schema") != "rb11-mvp-a20-sprite-lock-v001":
            raise RuntimeError("MVP asset manifest schema is invalid")
        for key, asset in manifest["assets"].items():
            target = self.mvp_source_path(asset)
            if target is None:
                asset["available"] = False
                continue
            valid_image = self.verify_png(target, asset.get("dimensions"))
            if not valid_image:
                asset["available"] = False
                continue
            asset["available"] = True
            asset["url"] = f"{self.base_path}/api/v1/game-assets/{key}"
        idle = manifest["assets"].get("tovanIdleV014", {})
        review = idle.get("context_approval", {})
        idle["owner_perceptual_approved"] = False
        if idle.get("available") and review.get("decision_id") == 33 and self.mvp_source_path(review):
            asset_id = review.get("asset_id")
            decisions = [item for item in self.decisions(asset_id=asset_id, limit=200)
                         if item.get("artifact_sha256") == review.get("sha256")
                         and item.get("revision") == review.get("revision")]
            corrections = [item for item in self.corrections(asset_id=asset_id, limit=200)
                           if item.get("artifact_sha256") == review.get("sha256")
                           and item.get("revision") == review.get("revision")]
            latest = max(decisions, key=lambda item: (item.get("created_at", ""), item.get("id", 0)), default=None)
            correction = max(corrections, key=lambda item: (item.get("created_at", ""), item.get("id", 0)), default=None)
            idle["owner_perceptual_approved"] = bool(
                latest and latest.get("id") == review["decision_id"] and latest.get("decision") == "approved"
                and latest.get("scope") == "perceptual" and latest.get("source_path") == review.get("path")
                and (not correction or latest.get("created_at", "") > correction.get("created_at", "")))
        for key in ("tovanPortraitMaster", "tovanCuriosityCandidate"):
            manifest["assets"][key]["url"] = f"{self.base_path}/api/v1/game-assets/{key}"
        pre_reveal = manifest.get("assets", {}).get("hilanderaPreRevealV001", {})
        self.resolve_pre_reveal_gate(pre_reveal)
        action_manifest = json.loads(self.mvp_action_manifest_path.read_text(encoding="utf-8"))
        if action_manifest.get("schema") != "rb11-mvp-a20-action-candidates-v001":
            raise RuntimeError("MVP action candidate manifest schema is invalid")
        for key, asset in action_manifest.get("assets", {}).items():
            target = self.mvp_source_path(asset)
            asset["available"] = target is not None and self.verify_png(target, asset.get("dimensions"))
            if asset["available"]:
                asset["url"] = f"{self.base_path}/api/v1/game-assets/{key}"
        manifest["action_candidates"] = action_manifest
        manifest["g01_depth"] = self.g01_depth_manifest()
        transition = json.loads(self.a20_entry_transition_path.read_text(encoding="utf-8"))
        if transition.get("schema") != "rb02-a20-entry-transition-v001" or transition.get("lifecycle") != "diagnostic_reference_only":
            raise RuntimeError("A20 entry transition reference is invalid or promoted beyond its recorded gate")
        source_index = {item.get("id"): item for item in transition.get("sources", [])}
        for key, source_id in (("sceneE", "E"), ("sceneG", "G"), ("tovanWalk", "walk")):
            expected = source_index.get(source_id, {})
            asset = manifest.get("assets", {}).get(key, {})
            if (asset.get("path") != expected.get("path") or asset.get("sha256") != expected.get("sha256")
                    or asset.get("dimensions") != expected.get("dimensions")):
                raise RuntimeError(f"A20 transition source does not match pinned {source_id} revision")
        manifest["entry_transition"] = transition
        manifest["g01_available"] = self.g01_binding_available()
        return manifest

    def a20_playable_text(self) -> dict[str, Any]:
        """Serve only authored A20 passages selected for the NPC-free playable route."""
        selected = json.loads(self.a20_playable_path.read_text(encoding="utf-8"))
        rm02 = json.loads(self.a20_rm02_path.read_text(encoding="utf-8"))
        passages = selected.get("passages", {})
        source_text = rm02.get("texts", {})
        keys = ("forest", "entrance_sound", "gallery_light", "gallery_detail", "chalk",
                "chalk_examined", "p2_intro", "p2_clear", "p2_blocked", "p2_flank",
                "threat", "evade", "evade_short", "evade_failed",
                "defense_failed", "barrier")
        result: dict[str, str] = {}
        for key in keys:
            passage = passages.get(key)
            value = passage.get("text") if isinstance(passage, dict) else None
            if not isinstance(value, str):
                item = source_text.get(key)
                value = item.get("text") if isinstance(item, dict) else None
            if isinstance(value, str) and value.strip():
                result[key] = value.strip()
        for key in ("gallery", "chamber", "reveal", "threat", "evade", "evade_short",
                    "evade_failed", "defense_failed", "barrier"):
            if key not in result:
                item = source_text.get(key)
                value = item.get("text") if isinstance(item, dict) else None
                if isinstance(value, str) and value.strip():
                    result[key] = value.strip()
        return {"schema": "rb11-a20-playable-text-v001", "passages": result,
                "source": "RB03 A20_MVP_JUGABLE01_V001 + RM02_A20_M01"}

    def a20_full_quest_text(self) -> dict[str, Any]:
        """Expose manuscript passages only, keeping controls and author notes private from play."""
        import re
        path = APP_DIR.parents[1] / "docs/adventures/RB03/RB-A20-reina-hilos-negros.md"
        source = path.read_text(encoding="utf-8")
        matches = list(re.finditer(r"^## (A20\.(?:S\d{2}[A-Z]?|END)) · .*?$", source, re.MULTILINE))
        scenes: dict[str, str] = {}
        for index, match in enumerate(matches):
            end = matches[index + 1].start() if index + 1 < len(matches) else len(source)
            section = source[match.end():end]
            scene = match.group(1)
            if scene == "A20.END":
                with_clue = re.search(r"\*\*Manuscrito con pista:?\*\*\s*(.*?)(?=\n\*\*Manuscrito sin pista:?)", section, re.DOTALL)
                without_clue = re.search(r"\*\*Manuscrito sin pista:?\*\*\s*(.*?)(?=\n\*\*Hechos:?\*\*|\Z)", section, re.DOTALL)
                if with_clue:
                    scenes["A20.END.withClue"] = with_clue.group(1).strip().replace("[R]", "Tovan")
                if without_clue:
                    scenes[scene] = without_clue.group(1).strip().replace("[R]", "Tovan")
                continue
            marker = re.search(r"\*\*Manuscrito(?: de entrada| con Fen)?:?\*\*:?", section)
            if marker:
                body = section[marker.end():]
                body = re.split(r"\n\*\*(?:Control|Elecciones|Ramas|Sin Fen):?\*\*", body, maxsplit=1)[0]
                text = body.strip().replace("[R]", "Tovan")
                if scene == "A20.S07":
                    text = re.split(r"\n(?:Si Fen está en cobertura:|A\. )", text, maxsplit=1)[0]
                scenes[scene] = text
                if scene == "A20.S06":
                    without = re.search(r"\*\*Sin Fen:?\*\*\s*(.*?)(?=\n\*\*Control:?\*\*|\Z)", section, re.DOTALL)
                    if without:
                        no_fen = re.split(r"\nA\. ", without.group(1), maxsplit=1)[0]
                        scenes["A20.S06.withoutFen"] = no_fen.strip().replace("[R]", "Tovan")
            else:
                body = re.split(r"\n\*\*(?:Control|Elecciones|Ramas):?\*\*", section, maxsplit=1)[0].strip()
                if body:
                    scenes[scene] = body.replace("[R]", "Tovan")
        selected = json.loads(self.a20_playable_path.read_text(encoding="utf-8"))
        interaction_contract = json.loads(self.a20_dialogue_cues_path.read_text(encoding="utf-8"))
        dialogue_cues = interaction_contract.get("avanza_197_dialogue_cues", {})
        # Normalize RB03 PR #224's reviewed focus and owner-follow-up contracts
        # alongside the existing dialogue map. These remain presentation cues,
        # never authored dialogue or runtime events.
        for key in ("narrative_focus_212", "owner_followup_65_69"):
            focus = dialogue_cues.get("narrative_focus_212", {})
            value = interaction_contract.get(key, dialogue_cues.get(key, focus.get(key)))
            if isinstance(value, dict):
                dialogue_cues[key] = value
        if dialogue_cues.get("status") != "author-side machine-readable cues ready for integration; not runtime or artwork approval":
            raise RuntimeError("A20 dialogue cue map is not the reviewed RB03 deliverable")
        beats = {key: item.get("text", "") for key, item in selected.get("passages", {}).items()
                 if isinstance(item, dict) and isinstance(item.get("text"), str)}
        beats["fen_contact"] = "—Estoy aquí. No te muevas hasta que vea dónde estás."
        edris_reply = next((item.get("source_substring") for item in dialogue_cues.get("a20_cues", {}).get("lines", [])
                            if item.get("id") == "edris_route_reply"), None)
        if isinstance(edris_reply, str) and edris_reply:
            beats["ask_edris_reply"] = edris_reply
        return {"experience": "a20_full_quest", "source": "RB-A20-reina-hilos-negros.md",
                "scenes": scenes, "beats": beats, "dialogue_cues": dialogue_cues, "campaign_write": False}

    def g01_depth_manifest(self) -> dict[str, Any]:
        """Resolve RB04's candidate depth package from the authorized mirror, pinned by SHA and bytes."""
        binding = json.loads(self.g01_depth_binding_path.read_text(encoding="utf-8"))
        if (binding.get("schema") != "rb04-g01-depth-binding-v003"
                or binding.get("resource_id") != "VFX_G01"
                or binding.get("revision") != "depth-v003"
                or binding.get("scope") != "MVP01 laboratory presentation only; no change to effect, eligibility, rules, mitigation, cost, persisted event, fixture namespaces, or new mechanics."):
            raise RuntimeError("G01 depth-v003 binding is invalid or outside its authorized lab scope.")
        by_path = {(a.get("source"), a.get("source_path")): a for a in self.assets()}
        resolved = {}
        for artifact in binding.get("artifacts", []):
            rel = artifact.get("path")
            if not isinstance(rel, str) or rel.startswith("/") or "\\" in rel or ".." in Path(rel).parts:
                continue
            catalog_asset = by_path.get(("drive", rel))
            target = self.resource_path(catalog_asset) if catalog_asset else None
            # Normalized delivery may precede catalog refresh. The checked-in
            # binding itself is an exact SHA/size allowlist, so resolve that
            # pinned path directly inside the read-only mirror as a fallback.
            if target is None:
                candidate = (self.drive_root / rel).resolve()
                if candidate.is_relative_to(self.drive_root) and candidate.is_file():
                    target = candidate
            try:
                verified = bool(target and target.stat().st_size == artifact.get("bytes")
                                and hashlib.sha256(target.read_bytes()).hexdigest() == artifact.get("sha256"))
            except OSError:
                verified = False
            item = {**artifact, "available": verified,
                    "asset_id": catalog_asset.get("id") if catalog_asset else None,
                    "decision_revision": catalog_asset.get("version") if catalog_asset else None}
            if verified and artifact.get("role") in {"spritesheet", "preview", "animation", "evidence"}:
                item["url"] = f"{self.base_path}/api/v1/game-assets/g01-depth-{artifact['artifact_id']}"
            resolved[artifact.get("artifact_id")] = item
        # Every artifact declared by RB04 remains visible; missing or divergent files never become usable.
        expected = {str(a.get("artifact_id")) for a in binding.get("artifacts", [])}
        complete = len(expected) == 7 and len(resolved) == 7 and all(resolved[k].get("available") for k in expected)
        return {"schema": binding["schema"], "revision": binding["revision"],
                "approval": binding.get("approval"), "state": "candidate_verified" if complete else "incomplete_or_divergent",
                "original": binding.get("original"), "binding": binding.get("binding"),
                "artifacts": resolved, "artifact_count": len(expected),
                "verified_count": sum(bool(x.get("available")) for x in resolved.values()),
                "runtime_policy": "presentation candidate only; RM09 eligibility, mitigation, reserve, event, and persistence unchanged"}

    def g01_depth_asset_path(self, artifact_id: str) -> tuple[Path, str] | None:
        if artifact_id not in {"front", "compare", "native", "peak"}:
            return None
        artifact = self.g01_depth_manifest().get("artifacts", {}).get(artifact_id)
        if not artifact or not artifact.get("available"):
            return None
        path = Path(artifact["path"])
        target = (self.drive_root / path).resolve()
        if not target.is_relative_to(self.drive_root) or not target.is_file():
            return None
        try:
            if hashlib.sha256(target.read_bytes()).hexdigest() != artifact.get("sha256"):
                return None
        except OSError:
            return None
        return target, target.suffix.lower()

    def mvp_source_path(self, asset: dict[str, Any]) -> Path | None:
        source = asset.get("path")
        if not isinstance(source, str) or "\\" in source or source.startswith("/"):
            return None
        roots = [self.data_dir] if source.startswith("mvp-assets/") else [self.drive_root, self.repo_root]
        for root in roots:
            path = (root / source).resolve()
            if not path.is_relative_to(root) or not path.is_file():
                continue
            try:
                if hashlib.sha256(path.read_bytes()).hexdigest() == asset.get("sha256"):
                    return path
            except OSError:
                continue
        return None

    def g01_binding_available(self) -> bool:
        try:
            manifest = json.loads(self.mvp_manifest_path.read_text(encoding="utf-8"))
            assets = manifest.get("assets", {})
            required = ("cameraC", "tovanT01", "hilanderaK0", "g01")
            if manifest.get("namespace") != "MVP01" or manifest.get("schema") != "rb11-mvp-a20-sprite-lock-v001":
                return False
            for key in required:
                asset = assets.get(key)
                target = self.mvp_source_path(asset or {})
                if target is None:
                    return False
                if not self.verify_png(target, asset.get("dimensions")):
                    return False
            binding = json.loads((self.repo_root / "design/effects/g01-mvp02-binding-v001.json").read_text(encoding="utf-8"))
            return (binding.get("status") == "laboratory_binding_parameters_verified_offline_pending_RB11_integration"
                    and binding.get("binding", {}).get("canvas") == [410, 502]
                    and binding.get("binding", {}).get("recipient_ground_screen") == [104, 274]
                    and binding.get("asset", {}).get("sha256") == assets["g01"].get("sha256"))
        except (OSError, ValueError, KeyError, zlib.error, struct.error):
            return False

    def mvp_asset_path(self, asset_key: str) -> tuple[Path, str] | None:
        if asset_key.startswith("g01-depth-"):
            return self.g01_depth_asset_path(asset_key.removeprefix("g01-depth-"))
        try:
            manifest = json.loads(self.mvp_manifest_path.read_text(encoding="utf-8"))
            asset = manifest.get("assets", {}).get(asset_key)
            if not isinstance(asset, dict):
                actions = json.loads(self.mvp_action_manifest_path.read_text(encoding="utf-8"))
                asset = actions.get("assets", {}).get(asset_key)
            if not isinstance(asset, dict) and asset_key == "a01Posada":
                a01 = json.loads(self.a01_manifest_path.read_text(encoding="utf-8"))
                asset = a01.get("scene_master")
            if not isinstance(asset, dict):
                return None
            path = self.mvp_source_path(asset)
            if path is None:
                return None
            if not self.verify_png(path, asset.get("dimensions")):
                return None
            return path, Path(asset["path"]).suffix.lower()
        except (OSError, ValueError, zlib.error, struct.error):
            return None

    def a01_manifest(self) -> dict[str, Any]:
        manifest = json.loads(self.a01_manifest_path.read_text(encoding="utf-8"))
        if manifest.get("schema") != "rb11-a01-runtime-v001":
            raise RuntimeError("A01 runtime manifest schema is invalid")
        contract_root = APP_DIR.parents[1].resolve()
        contract_path = (contract_root / manifest.get("execution_contract", "")).resolve()
        if not contract_path.is_relative_to(contract_root) or not contract_path.is_file():
            raise RuntimeError("A01 source execution contract is unavailable")
        raw_contract = contract_path.read_bytes()
        blob_digest = hashlib.sha1(b"blob " + str(len(raw_contract)).encode() + b"\0" + raw_contract).hexdigest()
        if blob_digest != manifest.get("execution_contract_blob"):
            raise RuntimeError("A01 execution contract blob changed; refresh the pinned manifest before serving")
        contract = json.loads(raw_contract)
        manifest["passages"] = contract.get("passages", {})
        manifest["speakers"] = {"narrador": "Narración", "Tovan": "Tovan",
                                 "RB05-005": "Maela", "RB05-006": "Ivar"}
        scene = manifest.get("scene_master")
        target = self.mvp_source_path(scene or {})
        if target is None or not self.verify_png(target, scene.get("dimensions")):
            scene["available"] = False
        else:
            scene["available"] = True
            scene["url"] = f"{self.base_path}/api/v1/game-assets/a01Posada"
        manifest["ambient_layers"] = self.a01_ambient_manifest()
        return manifest

    def a01_ambient_manifest(self) -> dict[str, Any]:
        """Expose only the hash-pinned rain/fire candidate layers from RB02's receipt."""
        receipt = json.loads(self.a01_ambient_receipts_path.read_text(encoding="utf-8"))
        by_path = {item.get("path"): item for item in receipt.get("artifacts", [])
                   if isinstance(item, dict) and isinstance(item.get("path"), str)}
        root = self.drive_root / "design/environments/posada/salon/ambient-v001"
        manifest_path = root / "manifest.json"
        manifest_receipt = by_path.get("design/environments/posada/salon/ambient-v001/manifest.json")
        if not manifest_receipt or not manifest_path.is_file():
            return {"status": "unavailable", "layers": {}, "reason": "Manifiesto ambiental no recibido."}
        try:
            data = manifest_path.read_bytes()
            if (len(data) != manifest_receipt.get("bytes")
                    or hashlib.sha256(data).hexdigest() != manifest_receipt.get("sha256")):
                return {"status": "blocked", "layers": {}, "reason": "SHA del manifiesto ambiental divergente."}
            source = json.loads(data)
        except (OSError, ValueError):
            return {"status": "unavailable", "layers": {}, "reason": "No se pudo leer el manifiesto ambiental."}
        layers: dict[str, Any] = {}
        for layer_id in ("rain", "fire"):
            layer = source.get("ambient", {}).get(layer_id)
            if not isinstance(layer, dict):
                continue
            artifacts = {}
            valid = True
            for kind, name in (("atlas", layer.get("path")), ("mask", layer.get("mask"))):
                if not isinstance(name, str) or "/" in name or "\\" in name:
                    valid = False
                    break
                rel = f"design/environments/posada/salon/ambient-v001/{name}"
                expected = by_path.get(rel)
                target = (root / name).resolve()
                if (not expected or not target.is_relative_to(root.resolve()) or not target.is_file()):
                    valid = False
                    break
                try:
                    raw = target.read_bytes()
                except OSError:
                    valid = False
                    break
                if (len(raw) != expected.get("bytes")
                        or hashlib.sha256(raw).hexdigest() != expected.get("sha256")
                        or not self.verify_png(target, expected.get("dimensions"))):
                    valid = False
                    break
                artifacts[kind] = {"url": f"{self.base_path}/api/v1/game-assets/a01-ambient-{layer_id}-{kind}",
                                   "sha256": expected["sha256"], "dimensions": expected.get("dimensions")}
            cell = layer.get("cell")
            if not (valid and len(cell or []) == 2 and layer.get("frames") == 12
                    and layer.get("rect_xyxy") == [*layer.get("offset_xy", []),
                                                    layer.get("offset_xy", [0, 0])[0] + cell[0],
                                                    layer.get("offset_xy", [0, 0])[1] + cell[1]]
                    and layer.get("activation")):
                continue
            layers[layer_id] = {"id": layer_id, "status": "candidate_not_runtime_approved",
                "rect": layer["rect_xyxy"], "offset": layer["offset_xy"], "cell": cell,
                "frames": layer["frames"], "delays_ms": layer.get("delay_ms") or [100] * 12,
                "activation": layer["activation"], "atlas": artifacts["atlas"], "mask": artifacts["mask"]}
        return {"status": "candidate_visual_test", "layers": layers,
                "note": "Capa candidata para laboratorio A01; no implica aprobación artística ni integración de producción."}

    def a01_ambient_asset_path(self, asset_key: str) -> tuple[Path, str] | None:
        parts = asset_key.split("-")
        if len(parts) != 4 or parts[:2] != ["a01", "ambient"] or parts[2] not in {"rain", "fire"} or parts[3] not in {"atlas", "mask"}:
            return None
        try:
            layer = self.a01_ambient_manifest().get("layers", {}).get(parts[2])
            if not layer:
                return None
            artifact = layer[parts[3]]
            filename = "posada-" + parts[2] + ("-atlas.png" if parts[3] == "atlas" else "-mask.png")
            path = (self.drive_root / "design/environments/posada/salon/ambient-v001" / filename).resolve()
            if not path.is_relative_to(self.drive_root) or hashlib.sha256(path.read_bytes()).hexdigest() != artifact["sha256"]:
                return None
            return path, ".png"
        except (KeyError, OSError, ValueError):
            return None

    @staticmethod
    def verify_png(path: Path, expected_dimensions: Any) -> bool:
        """Validate a pinned PNG using stdlib only; Chromium performs final decode/render."""
        data = path.read_bytes()
        if not data.startswith(b"\x89PNG\r\n\x1a\n") or len(data) < 45:
            return False
        offset, width, height = 8, 0, 0
        color_type = bit_depth = interlace = None
        compressed = bytearray()
        saw_idat = saw_iend = False
        while offset + 12 <= len(data):
            length = struct.unpack_from(">I", data, offset)[0]
            end = offset + 12 + length
            if end > len(data):
                return False
            kind = data[offset + 4:offset + 8]
            payload = data[offset + 8:offset + 8 + length]
            crc = struct.unpack_from(">I", data, offset + 8 + length)[0]
            if zlib.crc32(kind + payload) & 0xffffffff != crc:
                return False
            if kind == b"IHDR":
                if offset != 8 or length != 13:
                    return False
                width, height, bit_depth, color_type, compression, filtering, interlace = struct.unpack(">IIBBBBB", payload)
                if compression != 0 or filtering != 0 or interlace != 0:
                    return False
            elif kind == b"IDAT":
                saw_idat = True
                compressed.extend(payload)
            elif kind == b"IEND":
                saw_iend = length == 0 and end == len(data)
                break
            offset = end
        if not saw_idat or not saw_iend or [width, height] != expected_dimensions:
            return False
        channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(color_type)
        if channels is None or bit_depth not in {1, 2, 4, 8, 16}:
            return False
        row_bytes = (width * channels * bit_depth + 7) // 8
        pixels = zlib.decompress(bytes(compressed))
        return (len(pixels) == (row_bytes + 1) * height
                and all(pixels[row * (row_bytes + 1)] <= 4 for row in range(height)))

    def sanctuary_session_row(self, session_id: str) -> dict[str, Any] | None:
        if not SESSION_RE.fullmatch(session_id):
            return None
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM sanctuary_sessions WHERE session_id=?", (session_id,)).fetchone()
        return dict(row) if row else None

    def update_sanctuary_response(self, session_id: str, response: dict[str, Any]) -> None:
        with self.connect() as conn:
            conn.execute("UPDATE sanctuary_sessions SET updated_at=?, last_status=?, last_response=? WHERE session_id=?",
                         (utc_now(), str(response.get("status", "unknown")),
                          json.dumps(response, ensure_ascii=False), session_id))

    def start_sanctuary_session(self) -> tuple[str, dict[str, Any]]:
        session_id = uuid.uuid4().hex + uuid.uuid4().hex[:8]
        now = utc_now()
        with self.connect() as conn:
            conn.execute("INSERT INTO sanctuary_sessions(session_id,created_at,updated_at) VALUES(?,?,?)",
                         (session_id, now, now))
        try:
            response = self.bridge.sanctuary_start(session_id)
            self.update_sanctuary_response(session_id, response)
        except (EngineError, sqlite3.Error, OSError):
            response = {"status": "save_error", "snapshot": None, "event": None,
                        "trace": [], "presentation": {"mode": "sanctuary_lab", "choices": [],
                        "boundary": "TECH_CHECKPOINT", "fallback": True}}
        return session_id, response

    def a01_session_row(self, session_id: str) -> dict[str, Any] | None:
        if not SESSION_RE.fullmatch(session_id):
            return None
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM a01_sessions WHERE session_id=?", (session_id,)).fetchone()
        return dict(row) if row else None

    def update_a01_response(self, session_id: str, response: dict[str, Any]) -> None:
        with self.connect() as conn:
            conn.execute("UPDATE a01_sessions SET updated_at=?, last_status=?, last_response=? WHERE session_id=?",
                         (utc_now(), str(response.get("status", "unknown")),
                          json.dumps(response, ensure_ascii=False), session_id))

    def start_a01_session(self) -> tuple[str, dict[str, Any]]:
        session_id = uuid.uuid4().hex + uuid.uuid4().hex[:8]
        now = utc_now()
        with self.connect() as conn:
            conn.execute("INSERT INTO a01_sessions(session_id,created_at,updated_at) VALUES(?,?,?)",
                         (session_id, now, now))
        try:
            response = self.bridge.a01_start(session_id)
            self.update_a01_response(session_id, response)
        except (EngineError, sqlite3.Error, OSError):
            response = {"status": "save_error", "snapshot": None, "event": None, "trace": [],
                        "presentation": {"mode": "a01_lab", "choices": [],
                                         "boundary": "TECH_CHECKPOINT", "fallback": True}}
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
        try:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", cache)
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("X-Robots-Tag", "noindex, nofollow, noarchive")
            self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'")
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):
            # Browser navigation can cancel an outstanding lazy image request.
            pass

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
            raw = raw.replace("__BUILD_ID__", self.app.build_id)
            self.send_bytes(HTTPStatus.OK, raw.encode("utf-8"), "text/html; charset=utf-8")
            return
        if path in {"/static/app.css", "/static/app.js", "/static/a20-battle.js", "/static/a20-timing.js", "/static/a20-combat-presentation.js", "/static/a20-quest.js", "/static/a20-hit-response.js"}:
            filename = path.rsplit("/", 1)[-1]
            asset = STATIC_DIR / filename
            content_type = "text/css; charset=utf-8" if filename.endswith(".css") else "text/javascript; charset=utf-8"
            self.send_bytes(HTTPStatus.OK, asset.read_bytes(), content_type, cache="private, max-age=300")
            return
        if path == "/api/v1/assets":
            query = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query)
            try:
                page = int(query.get("page", ["1"])[0])
                page_size = int(query.get("page_size", ["24"])[0])
            except ValueError:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Paginación inválida."})
                return
            result = self.app.asset_list(q=query.get("q", [""])[0], discipline=query.get("discipline", [""])[0],
                                         category=query.get("category", [""])[0], status=query.get("status", [""])[0],
                                         source=query.get("source", [""])[0], kind=query.get("kind", [""])[0],
                                         version=query.get("version", [""])[0], race=query.get("race", [""])[0],
                                         caste=query.get("caste", [""])[0], entity=query.get("entity", [""])[0],
                                         animated=query.get("animated", [""])[0],
                                         page=page, page_size=page_size)
            result["catalog_summary"] = self.app.catalog_summary()
            self.send_json(HTTPStatus.OK, result)
            return
        if path.startswith("/api/v1/assets/by-id/"):
            asset_id = urllib.parse.unquote(path.removeprefix("/api/v1/assets/by-id/"))
            if not asset_id or "/" in asset_id:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Identificador de recurso inválido."})
                return
            item = self.app.asset_detail(asset_id)
            if not item:
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Recurso no encontrado."})
                return
            self.send_json(HTTPStatus.OK, item)
            return
        if path == "/api/v1/catalog/summary":
            self.send_json(HTTPStatus.OK, self.app.catalog_summary())
            return
        if path == "/api/v1/collection":
            query = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query)
            try:
                page = int(query.get("page", ["1"])[0])
                page_size = int(query.get("page_size", ["12"])[0])
                data = collection_data(self.app, section=query.get("section", [None])[0],
                                       view=query.get("view", ["approved"])[0],
                                       page=page, page_size=page_size,
                                       include_recent=query.get("include_recent", ["0"])[0] == "1")
            except (ValueError, TypeError) as exc:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc) or "Consulta de colección inválida."})
                return
            self.send_json(HTTPStatus.OK, data)
            return
        if path == "/api/v1/build":
            self.send_json(HTTPStatus.OK, {"build_id": self.app.build_id,
                                           "runtime": "nexus-studio-rm09-mvp",
                                           "engine": "prototype/runemotion-m01/rm09_cli.py",
                                           "campaign_write": False})
            return
        if path == "/api/v1/animation-lab/manifest":
            try:
                self.send_json(HTTPStatus.OK, self.app.animation_lab_manifest())
            except RuntimeError as exc:
                self.send_json(HTTPStatus.SERVICE_UNAVAILABLE, {"error": str(exc)})
            return
        if path == "/api/v1/effects/manifest":
            try:
                self.send_json(HTTPStatus.OK, self.app.effects_manifest())
            except RuntimeError as exc:
                self.send_json(HTTPStatus.SERVICE_UNAVAILABLE, {"error": str(exc)})
            return
        if path == "/api/v1/sanctuary/manifest":
            try:
                self.send_json(HTTPStatus.OK, self.app.sanctuary_manifest())
            except (OSError, ValueError, RuntimeError) as exc:
                self.send_json(HTTPStatus.SERVICE_UNAVAILABLE, {"error": str(exc)})
            return
        if path == "/api/v1/mvp/manifest":
            try:
                self.send_json(HTTPStatus.OK, self.app.mvp_manifest())
            except (OSError, ValueError, RuntimeError) as exc:
                self.send_json(HTTPStatus.SERVICE_UNAVAILABLE, {"error": str(exc)})
            return
        if path == "/api/v1/mvp/story":
            try:
                self.send_json(HTTPStatus.OK, self.app.a20_playable_text())
            except (OSError, ValueError, RuntimeError) as exc:
                self.send_json(HTTPStatus.SERVICE_UNAVAILABLE, {"error": str(exc)})
            return
        if path == "/api/v1/a20/quest/text":
            try:
                self.send_json(HTTPStatus.OK, self.app.a20_full_quest_text())
            except (OSError, ValueError, RuntimeError) as exc:
                self.send_json(HTTPStatus.SERVICE_UNAVAILABLE, {"error": str(exc)})
            return
        if path == "/api/v1/a01/manifest":
            try:
                self.send_json(HTTPStatus.OK, self.app.a01_manifest())
            except (OSError, ValueError, RuntimeError) as exc:
                self.send_json(HTTPStatus.SERVICE_UNAVAILABLE, {"error": str(exc)})
            return
        if path == "/api/v1/character-review/manifest":
            try:
                self.send_json(HTTPStatus.OK, self.app.character_review_manifest())
            except (OSError, ValueError, RuntimeError) as exc:
                self.send_json(HTTPStatus.SERVICE_UNAVAILABLE, {"error": str(exc)})
            return
        if path == "/api/v1/sanctuary/sessions":
            with self.app.connect() as conn:
                rows = conn.execute("SELECT session_id,created_at,updated_at,last_status FROM sanctuary_sessions ORDER BY updated_at DESC LIMIT 1").fetchall()
            self.send_json(HTTPStatus.OK, {"sessions": [dict(row) for row in rows]})
            return
        if path == "/api/v1/a01/sessions":
            with self.app.connect() as conn:
                rows = conn.execute("SELECT session_id,created_at,updated_at,last_status FROM a01_sessions ORDER BY updated_at DESC LIMIT 1").fetchall()
            self.send_json(HTTPStatus.OK, {"sessions": [dict(row) for row in rows]})
            return
        if path.startswith("/api/v1/a01/sessions/"):
            session_id = path.rsplit("/", 1)[-1]
            with self.app.session_lock(session_id):
                if not self.app.a01_session_row(session_id):
                    self.send_json(HTTPStatus.NOT_FOUND, {"error": "Partida A01 no encontrada."})
                    return
                try:
                    response = self.app.bridge.a01_resume(session_id)
                    self.app.update_a01_response(session_id, response)
                except (EngineError, sqlite3.Error):
                    self.send_json(HTTPStatus.SERVICE_UNAVAILABLE,
                                   {"session_id": session_id, "state": "unconfirmed", "retry_reconcile": True})
                    return
            self.send_json(HTTPStatus.OK, {"session_id": session_id, "result": response})
            return
        if path.startswith("/api/v1/game-assets/"):
            key = path.rsplit("/", 1)[-1]
            if key.startswith("character-review-"):
                target = self.app.character_review_asset_path(key.removeprefix("character-review-"))
                asset = (target, Path(target).suffix.lower()) if target is not None else None
            else:
                asset = (self.app.a01_ambient_asset_path(key) or self.app.sanctuary_asset_path(key)
                         or self.app.mvp_asset_path(key))
            if asset is None:
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Recurso no disponible o hash divergente."})
                return
            target, suffix = asset
            self.send_file(target, MIME.get(suffix, "application/octet-stream"))
            return
        if path == "/api/v1/sync/status":
            self.send_json(HTTPStatus.OK, self.app.sync_status())
            return
        if path == "/api/v1/ops/status":
            self.send_json(HTTPStatus.OK, OperationalExchange(self.app).status())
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
            events = self.app.review_events(asset_id=asset_id, limit=200)
            events += [{**event, "kind": "correction_request"}
                       for event in self.app.corrections(asset_id=asset_id, limit=200)]
            events += [{**event, "kind": "owner_decision",
                        "value": f"{event['decision']} · {event['scope']} · {event['justification']}"}
                       for event in self.app.decisions(asset_id=asset_id, limit=200)]
            events.sort(key=lambda event: (event["created_at"], event["id"]), reverse=True)
            self.send_json(HTTPStatus.OK, {"events": self.app.review_projection(events[:200])})
            return
        if path == "/api/v1/review-center":
            self.send_json(HTTPStatus.OK, review_center_data(self.app))
            return
        if path.startswith("/api/v1/review-center/files/"):
            digest = path.rsplit("/", 1)[-1]
            if not HEX_RE.fullmatch(digest):
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Recurso no encontrado."})
                return
            with self.app.review_artifact_paths_lock:
                target = self.app.review_artifact_paths.get(digest)
            if target is None or not target.is_file():
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Recurso sin SHA verificado en el Centro de revisión."})
                return
            self.send_file(target, MIME.get(target.suffix.lower(), "application/octet-stream"))
            return
        if path == "/api/v1/reviews/export.json":
            with self.app.connect() as conn:
                status_events = self.app.review_projection([
                    {**dict(row), "asset_id": f"correction:{row['correction_id']}",
                     "kind": "correction_status", "value": row["note"]}
                    for row in conn.execute("SELECT * FROM correction_status_events ORDER BY id").fetchall()
                ])
            self.send_json(HTTPStatus.OK, {"exported_at": utc_now(), "project_approval": False,
                                           "observations": self.app.review_projection(self.app.review_events(limit=10000)),
                                           "correction_requests": self.app.review_projection(self.app.corrections(limit=10000)),
                                           "correction_status_events": status_events,
                                           "owner_decisions": self.app.review_projection(self.app.decisions(limit=10000))})
            return
        if path == "/api/v1/catalog/download.json":
            try:
                payload = self.app.catalog_path.read_bytes()
            except OSError:
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Catálogo no disponible."})
                return
            self.send_bytes(HTTPStatus.OK, payload, "application/json; charset=utf-8")
            return
        if path == "/api/v1/catalog/delivery-v001.json":
            target = self.app.catalog_path.with_name("delivery-index.json")
            try:
                payload = target.read_bytes()
            except OSError:
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Índice de intercambio no disponible."})
                return
            self.send_bytes(HTTPStatus.OK, payload, "application/json; charset=utf-8")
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
        if path.startswith("/api/v1/battle/sessions/"):
            parts = path.strip("/").split("/")
            if len(parts) != 5 or parts[:4] != ["api", "v1", "battle", "sessions"]:
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Ruta no encontrada."})
                return
            session_id = parts[4]
            with self.app.session_lock(session_id):
                if not self.app.mvp_session_row(session_id):
                    self.send_json(HTTPStatus.NOT_FOUND, {"error": "Batalla no encontrada."})
                    return
                try:
                    response = self.app.bridge.battle_resume(session_id)
                    self.app.update_mvp_response(session_id, response)
                except (EngineError, sqlite3.Error):
                    self.send_json(HTTPStatus.SERVICE_UNAVAILABLE,
                                   {"session_id": session_id, "state": "unconfirmed", "retry_reconcile": True})
                    return
            self.send_json(HTTPStatus.OK, {"session_id": session_id, "result": response})
            return
        if path.startswith("/api/v1/a20/quest/sessions/"):
            parts = path.strip("/").split("/")
            if len(parts) != 6 or parts[:5] != ["api", "v1", "a20", "quest", "sessions"]:
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Ruta no encontrada."})
                return
            session_id = parts[5]
            with self.app.session_lock(session_id):
                if not self.app.mvp_session_row(session_id):
                    self.send_json(HTTPStatus.NOT_FOUND, {"error": "Aventura no encontrada."})
                    return
                try:
                    response = self.app.bridge.quest_resume(session_id)
                    self.app.update_mvp_response(session_id, response)
                except (EngineError, sqlite3.Error):
                    self.send_json(HTTPStatus.SERVICE_UNAVAILABLE,
                                   {"session_id": session_id, "state": "unconfirmed", "retry_reconcile": True})
                    return
            self.send_json(HTTPStatus.OK, {"session_id": session_id, "result": response})
            return
        if path == "/api/v1/mvp/sessions":
            with self.app.connect() as conn:
                rows = conn.execute("SELECT session_id,created_at,updated_at,last_status FROM mvp_sessions ORDER BY updated_at DESC LIMIT 20").fetchall()
            self.send_json(HTTPStatus.OK, {"sessions": [dict(r) for r in rows]})
            return
        if path.startswith("/api/v1/mvp/sessions/"):
            session_id = path.rsplit("/", 1)[-1]
            with self.app.session_lock(session_id):
                if not self.app.mvp_session_row(session_id):
                    self.send_json(HTTPStatus.NOT_FOUND, {"error": "Partida no encontrada."})
                    return
                try:
                    response = self.app.bridge.resume(session_id)
                except EngineError:
                    self.send_json(HTTPStatus.SERVICE_UNAVAILABLE,
                                   {"session_id": session_id, "state": "unconfirmed", "retry_reconcile": True})
                    return
                try:
                    self.app.update_mvp_response(session_id, response)
                except sqlite3.Error:
                    # The RM09 Store read-back is authoritative; a metadata
                    # cache failure must not fabricate or hide that receipt.
                    pass
                self.send_json(HTTPStatus.OK, {"session_id": session_id, "result": response})
            return
        if path.startswith("/api/v1/sanctuary/sessions/"):
            session_id = path.rsplit("/", 1)[-1]
            with self.app.session_lock(session_id):
                if not self.app.sanctuary_session_row(session_id):
                    self.send_json(HTTPStatus.NOT_FOUND, {"error": "Partida de Santuario no encontrada."})
                    return
                try:
                    response = self.app.bridge.sanctuary_resume(session_id)
                    self.app.update_sanctuary_response(session_id, response)
                except (EngineError, sqlite3.Error):
                    self.send_json(HTTPStatus.SERVICE_UNAVAILABLE,
                                   {"session_id": session_id, "state": "unconfirmed", "retry_reconcile": True})
                    return
            self.send_json(HTTPStatus.OK, {"session_id": session_id, "result": response})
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
                    self.send_json(HTTPStatus.SERVICE_UNAVAILABLE,
                                   {"session_id": session_id, "state": "unconfirmed", "retry_reconcile": True})
                    return
                try:
                    self.app.update_session_response(session_id, response)
                except sqlite3.Error:
                    self.send_json(HTTPStatus.SERVICE_UNAVAILABLE,
                                   {"session_id": session_id, "state": "unconfirmed", "retry_reconcile": True})
                    return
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
        if item.get("source") in {"github", "drive", "local", "package"}:
            self.serve_catalog_resource(item, parts[4:])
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

    def send_file(self, target: Path, content_type: str, *, attachment: bool = False) -> None:
        try:
            size = target.stat().st_size
            stream = target.open("rb")
        except OSError:
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "Archivo no disponible."})
            return
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(size))
        # These catalogue URLs may retain their stable path across revisions.
        self.send_header("Cache-Control", "private, no-cache" if not attachment else "private, no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Robots-Tag", "noindex, nofollow, noarchive")
        self.send_header("Content-Security-Policy", "default-src 'none'; sandbox")
        if attachment:
            filename = urllib.parse.quote(target.name, safe="._-")
            self.send_header("Content-Disposition", f"attachment; filename*=UTF-8''{filename}")
        self.end_headers()
        try:
            if self.command != "HEAD":
                while block := stream.read(64 * 1024):
                    self.wfile.write(block)
        except (BrokenPipeError, ConnectionResetError):
            pass
        finally:
            stream.close()

    def serve_catalog_resource(self, item: dict[str, Any], tail: list[str]) -> None:
        if len(tail) != 1:
            if len(tail) != 2 or tail[0] != "frames" or not re.fullmatch(r"frame-\d{3}\.png", tail[1]):
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Recurso no encontrado."})
                return
            target = self.catalog_frame_path(item, int(tail[1][6:9]))
            if target is None:
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Cuadro no disponible para este recurso."})
                return
            self.send_file(target, "image/png")
            return
        action = tail[0]
        if action == "thumbnail":
            target = self.app.thumbnail_path(item)
            if target is None:
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Miniatura no disponible."})
                return
            self.send_file(target, "image/png" if target.suffix.lower() == ".png" else item.get("mime", "application/octet-stream"))
            return
        source = self.app.resource_path(item)
        if source is None:
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "Origen no disponible."})
            return
        if not self.app.exact_resource_bytes(source, item):
            self.send_json(HTTPStatus.CONFLICT, {"error": "El archivo actual no coincide con el catálogo. Actualiza la sincronización antes de revisarlo."})
            return
        if action == "content":
            if source.suffix.lower() not in TEXT_MIME or source.stat().st_size > 1024 * 1024:
                self.send_json(HTTPStatus.UNSUPPORTED_MEDIA_TYPE, {"error": "Vista de texto no disponible para este formato o tamaño."})
                return
            try:
                body = source.read_bytes()
                body.decode("utf-8")
            except (OSError, UnicodeDecodeError):
                self.send_json(HTTPStatus.UNSUPPORTED_MEDIA_TYPE, {"error": "El archivo no contiene texto UTF-8 legible."})
                return
            self.send_bytes(HTTPStatus.OK, body, "text/plain; charset=utf-8")
            return
        if action in {"file", "download"}:
            if action == "file" and item.get("resource_type") in {"image", "media"} and source.suffix.lower() != ".svg":
                content_type = item.get("mime") or mimetypes.guess_type(source.name)[0] or "application/octet-stream"
                self.send_file(source, content_type)
            else:
                self.send_file(source, item.get("mime") or "application/octet-stream", attachment=True)
            return
        self.send_json(HTTPStatus.NOT_FOUND, {"error": "Recurso no encontrado."})

    def catalog_frame_path(self, item: dict[str, Any], frame: int) -> Path | None:
        if (not 1 <= frame <= 120 or int(item.get("frame_count") or 0) <= 1
                or max(int(item.get("width_px") or 0), int(item.get("height_px") or 0)) > 2048):
            return None
        # Catalogue IDs are stable by path, not by contents. Cache each exact
        # animation SHA independently and never return a frame beyond its count.
        count = min(int(item.get("frame_count") or 0), 120)
        digest = item.get("sha256")
        if frame > count or not isinstance(digest, str) or not HEX_RE.fullmatch(digest):
            return None
        source = self.app.resource_path(item)
        if source is None or source.suffix.lower() != ".gif":
            return None
        cache = self.app.thumbnail_dir / "frames" / item["id"] / digest
        cache.mkdir(parents=True, exist_ok=True, mode=0o700)
        target = cache / f"frame-{frame:03d}.png"
        if target.is_file():
            return target
        with self.app.frame_extract_lock:
            if target.is_file():
                return target
            count = min(int(item.get("frame_count") or 0), 120)
            if count <= 0 or frame > count:
                return None
            if not self.app.exact_resource_bytes(source, item):
                return None
            temp_dir = cache / ".frames-tmp"
            temp_dir.mkdir(mode=0o700, exist_ok=True)
            for attempt in range(2):
                try:
                    for stale in temp_dir.glob("frame-*.png"):
                        stale.unlink(missing_ok=True)
                    subprocess.run(["ffmpeg", "-v", "error", "-cpucount", "1", "-threads", "1",
                                    "-filter_threads", "1", "-filter_complex_threads", "1",
                                    "-i", str(source), "-threads", "1", "-vsync", "0",
                                    "-frames:v", str(count), "-f", "image2",
                                    str(temp_dir / "frame-%03d.png")], check=True, timeout=90,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    outputs = [temp_dir / f"frame-{n:03d}.png" for n in range(1, count + 1)]
                    if not all(output.is_file() and output.stat().st_size > 0 for output in outputs):
                        raise OSError("incomplete extracted frame set")
                    # A sync might have replaced the source during extraction.
                    if not self.app.exact_resource_bytes(source, item):
                        raise OSError("animation source changed during extraction")
                    for output in outputs:
                        os.chmod(output, 0o600)
                        output.replace(cache / output.name)
                    os.chmod(cache / f"frame-{frame:03d}.png", 0o600)
                    break
                except (OSError, subprocess.SubprocessError) as exc:
                    status = f" exit={exc.returncode}" if isinstance(exc, subprocess.CalledProcessError) else ""
                    print(f"NEXUS Studio frame extraction retry {attempt + 1}: {type(exc).__name__}{status}", file=sys.stderr)
                    if attempt == 1:
                        return None
                    for output in temp_dir.glob("*"):
                        output.unlink(missing_ok=True)
            if temp_dir.is_dir():
                for output in temp_dir.glob("*"):
                    output.unlink(missing_ok=True)
                temp_dir.rmdir()
        return target if target.is_file() else None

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
        if path == "/api/v1/sanctuary/start":
            session_id, response = self.app.start_sanctuary_session()
            status = HTTPStatus.OK if response.get("status") in {"ok", "replay"} else HTTPStatus.SERVICE_UNAVAILABLE
            self.send_json(status, {"session_id": session_id, "result": response})
            return
        if path == "/api/v1/a01/start":
            session_id, response = self.app.start_a01_session()
            status = HTTPStatus.CREATED if response.get("status") in {"ok", "replay"} and "readback_ok" in response.get("trace", []) else HTTPStatus.SERVICE_UNAVAILABLE
            self.send_json(status, {"session_id": session_id, "result": response})
            return
        if path.startswith("/api/v1/a01/sessions/"):
            parts = path.strip("/").split("/")
            if len(parts) != 6 or parts[:4] != ["api", "v1", "a01", "sessions"] or parts[5] != "action":
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Ruta de misión A01 no encontrada."})
                return
            session_id = parts[4]
            action = data.get("action")
            expected_revision = data.get("expected_revision")
            if action not in {"ask_private", "examine_seal", "observe", "mediate", "guard_closed", "close"}:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Acción A01 inválida."})
                return
            if isinstance(expected_revision, bool) or not isinstance(expected_revision, int) or expected_revision < 0:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Revisión esperada inválida."})
                return
            with self.app.session_lock(session_id):
                if not self.app.a01_session_row(session_id):
                    self.send_json(HTTPStatus.NOT_FOUND, {"error": "Partida A01 no encontrada."})
                    return
                try:
                    response = self.app.bridge.a01_action(session_id, action, expected_revision)
                    self.app.update_a01_response(session_id, response)
                except (ValueError, EngineError, sqlite3.Error):
                    self.send_json(HTTPStatus.SERVICE_UNAVAILABLE,
                                   {"session_id": session_id, "state": "unconfirmed", "retry_reconcile": True})
                    return
            status = HTTPStatus.OK if response.get("status") in {"ok", "replay"} and "readback_ok" in response.get("trace", []) else HTTPStatus.CONFLICT
            self.send_json(status, {"session_id": session_id, "result": response})
            return
        if path.startswith("/api/v1/sanctuary/sessions/"):
            parts = path.strip("/").split("/")
            if len(parts) != 6 or parts[:4] != ["api", "v1", "sanctuary", "sessions"] or parts[5] != "action":
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Ruta de Santuario no encontrada."})
                return
            session_id = parts[4]
            action = data.get("action")
            expected_revision = data.get("expected_revision")
            if action not in {"walk", "study", "rest", "autonomous", "guide_suggest", "ambient_toggle"}:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Acción de Santuario inválida."})
                return
            if isinstance(expected_revision, bool) or not isinstance(expected_revision, int) or expected_revision < 0:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Revisión esperada inválida."})
                return
            with self.app.session_lock(session_id):
                if not self.app.sanctuary_session_row(session_id):
                    self.send_json(HTTPStatus.NOT_FOUND, {"error": "Partida de Santuario no encontrada."})
                    return
                try:
                    response = self.app.bridge.sanctuary_action(session_id, action, expected_revision)
                    self.app.update_sanctuary_response(session_id, response)
                except (ValueError, EngineError, sqlite3.Error):
                    self.send_json(HTTPStatus.SERVICE_UNAVAILABLE,
                                   {"session_id": session_id, "state": "unconfirmed", "retry_reconcile": True})
                    return
            status = HTTPStatus.OK if response.get("status") in {"ok", "replay"} else HTTPStatus.CONFLICT
            self.send_json(status, {"session_id": session_id, "result": response})
            return
        if path == "/api/v1/reviews":
            self.post_review(data)
            return
        if path == "/api/v1/sync":
            started = self.app.start_sync()
            if not started:
                self.send_json(HTTPStatus.CONFLICT, {"error": "Ya hay una actualización en curso."})
                return
            self.send_json(HTTPStatus.ACCEPTED, {"state": "running", "message": "Actualización iniciada."})
            return
        if path == "/api/v1/corrections":
            self.post_correction(data)
            return
        if path == "/api/v1/corrections/status":
            try:
                saved = record_status(self.app, data, self.principal())
            except LookupError as exc:
                self.send_json(HTTPStatus.NOT_FOUND, {"error": str(exc)})
                return
            except ValueError as exc:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return
            except sqlite3.Error:
                self.send_json(HTTPStatus.SERVICE_UNAVAILABLE, {"error": "No se pudo guardar el seguimiento."})
                return
            self.send_json(HTTPStatus.CREATED, saved)
            return
        if path == "/api/v1/decisions":
            self.post_decision(data)
            return
        if path == "/api/v1/simulator/start":
            fixture = data.get("fixture")
            try:
                session_id, response = self.app.start_session(fixture)
            except (ValueError, EngineError) as exc:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return
            valid = (response.get("status") == "ok" and isinstance(response.get("snapshot"), dict)
                     and response["snapshot"].get("stage") == "PRE_DECISION"
                     and response.get("event") is None and "readback_ok" in response.get("trace", []))
            self.send_json(HTTPStatus.CREATED if valid else HTTPStatus.SERVICE_UNAVAILABLE,
                           {"session_id": session_id, "result": response,
                            **({} if valid else {"state": "unconfirmed", "retry_reconcile": True})})
            return
        if path == "/api/v1/battle/start":
            try:
                session_id, response = self.app.start_battle_session()
            except sqlite3.Error:
                self.send_json(HTTPStatus.SERVICE_UNAVAILABLE, {"state": "unconfirmed"})
                return
            valid = (response.get("status") == "ok"
                     and response.get("snapshot", {}).get("experience") == "a20_battle_lab"
                     and response.get("snapshot", {}).get("pulse") == 1
                     and response.get("snapshot", {}).get("revision") == 0
                     and response.get("snapshot", {}).get("campaign_write") is False
                     and response.get("event") is None
                     and "readback_ok" in response.get("trace", []))
            self.send_json(HTTPStatus.CREATED if valid else HTTPStatus.SERVICE_UNAVAILABLE,
                           {"session_id": session_id, "result": response,
                            **({} if valid else {"state": "unconfirmed", "retry_reconcile": True})})
            return
        if path == "/api/v1/a20/quest/start":
            try:
                session_id, response = self.app.start_a20_quest_session()
            except sqlite3.Error:
                self.send_json(HTTPStatus.SERVICE_UNAVAILABLE, {"state": "unconfirmed"})
                return
            valid = (response.get("status") == "ok"
                     and response.get("snapshot", {}).get("experience") == "a20_full_quest"
                     and response.get("snapshot", {}).get("scene_id") == "A20.S01"
                     and response.get("snapshot", {}).get("revision") == 0
                     and response.get("snapshot", {}).get("campaign_write") is False
                     and "readback_ok" in response.get("trace", []))
            self.send_json(HTTPStatus.CREATED if valid else HTTPStatus.SERVICE_UNAVAILABLE,
                           {"session_id": session_id, "result": response,
                            **({} if valid else {"state": "unconfirmed", "retry_reconcile": True})})
            return
        if path.startswith("/api/v1/battle/sessions/"):
            parts = path.strip("/").split("/")
            if len(parts) != 6 or parts[:4] != ["api", "v1", "battle", "sessions"] or parts[5] != "act":
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Ruta no encontrada."})
                return
            session_id = parts[4]
            action = data.get("action")
            expected_revision = data.get("expected_revision")
            if action not in {"ATTACK", "EVADE", "DEFEND", "OBSERVE", "G01", "HEAL", "RETREAT"}:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Acción de batalla inválida."})
                return
            if isinstance(expected_revision, bool) or not isinstance(expected_revision, int) or expected_revision < 0:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Revisión esperada inválida."})
                return
            with self.app.session_lock(session_id):
                if not self.app.mvp_session_row(session_id):
                    self.send_json(HTTPStatus.NOT_FOUND, {"error": "Batalla no encontrada."})
                    return
                try:
                    response = self.app.bridge.battle_action(session_id, action, expected_revision)
                    self.app.update_mvp_response(session_id, response)
                except (ValueError, EngineError):
                    self.send_json(HTTPStatus.SERVICE_UNAVAILABLE,
                                   {"session_id": session_id, "state": "unconfirmed", "retry_reconcile": True})
                    return
            status = HTTPStatus.OK if response.get("status") in {"ok", "replay"} else HTTPStatus.CONFLICT
            self.send_json(status, {"session_id": session_id, "result": response})
            return
        if path.startswith("/api/v1/a20/quest/sessions/"):
            parts = path.strip("/").split("/")
            if len(parts) != 7 or parts[:5] != ["api", "v1", "a20", "quest", "sessions"] or parts[6] != "act":
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Ruta no encontrada."})
                return
            session_id = parts[5]
            action = data.get("action")
            revision = data.get("expected_revision")
            if not isinstance(action, str) or isinstance(revision, bool) or not isinstance(revision, int) or revision < 0:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Acción o revisión inválida."})
                return
            with self.app.session_lock(session_id):
                if not self.app.mvp_session_row(session_id):
                    self.send_json(HTTPStatus.NOT_FOUND, {"error": "Aventura no encontrada."})
                    return
                try:
                    response = self.app.bridge.quest_action(session_id, action, revision)
                    self.app.update_mvp_response(session_id, response)
                except (ValueError, EngineError, sqlite3.Error):
                    self.send_json(HTTPStatus.SERVICE_UNAVAILABLE,
                                   {"session_id": session_id, "state": "unconfirmed", "retry_reconcile": True})
                    return
            status = HTTPStatus.OK if response.get("status") in {"ok", "replay"} else HTTPStatus.CONFLICT
            self.send_json(status, {"session_id": session_id, "result": response})
            return
        if path == "/api/v1/mvp/start":
            try:
                session_id, response = self.app.start_mvp_session()
            except sqlite3.Error:
                self.send_json(HTTPStatus.SERVICE_UNAVAILABLE, {"state": "unconfirmed"})
                return
            valid = (response.get("status") == "ok" and isinstance(response.get("snapshot"), dict)
                     and response["snapshot"].get("mode") == "mvp01"
                     and response["snapshot"].get("node") == "E"
                     and response["snapshot"].get("revision") == 0
                     and response["snapshot"].get("stage") == "ROUTE"
                     and response.get("event") is None and "readback_ok" in response.get("trace", []))
            self.send_json(HTTPStatus.CREATED if valid else HTTPStatus.SERVICE_UNAVAILABLE,
                           {"session_id": session_id, "result": response,
                            **({} if valid else {"state": "unconfirmed", "retry_reconcile": True})})
            return
        if path.startswith("/api/v1/mvp/sessions/"):
            parts = path.strip("/").split("/")
            if len(parts) != 6 or parts[:4] != ["api", "v1", "mvp", "sessions"]:
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Ruta no encontrada."})
                return
            session_id, action = parts[4], parts[5]
            with self.app.session_lock(session_id):
                if not self.app.mvp_session_row(session_id):
                    self.send_json(HTTPStatus.NOT_FOUND, {"error": "Partida no encontrada."})
                    return
                if action not in {"advance", "announce", "submit"}:
                    self.send_json(HTTPStatus.NOT_FOUND, {"error": "Acción no encontrada."})
                    return
                try:
                    if action == "advance":
                        expected_revision = data.get("expected_revision")
                        if isinstance(expected_revision, bool) or not isinstance(expected_revision, int) or expected_revision < 0:
                            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Revisión esperada inválida."})
                            return
                        response = self.app.bridge.advance(session_id, expected_revision)
                    elif action == "announce":
                        response = self.app.bridge.announce(session_id)
                    else:
                        intervention = data.get("intervention")
                        if not isinstance(intervention, str) or intervention not in {"A", "B", "O", "G01"}:
                            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Intervención inválida."})
                            return
                        response = self.app.bridge.submit(session_id, intervention)
                except (ValueError, EngineError):
                    self.send_json(HTTPStatus.SERVICE_UNAVAILABLE,
                                   {"session_id": session_id, "state": "unconfirmed", "retry_reconcile": True})
                    return
                try:
                    self.app.update_mvp_response(session_id, response)
                except sqlite3.Error:
                    # Preserve the Store-confirmed result; expose cache trouble
                    # in the response so it can be reconciled after refresh.
                    self.send_json(HTTPStatus.SERVICE_UNAVAILABLE,
                                   {"session_id": session_id, "state": "unconfirmed", "retry_reconcile": True})
                    return
            status = HTTPStatus.OK if response.get("status") in {"ok", "replay"} else HTTPStatus.CONFLICT
            self.send_json(status, {"session_id": session_id, "result": response})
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
        if asset_id == "rb11:tovan:curiosity-v001" and kind != "comment":
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "El candidato admite observaciones; el portal no puede aprobar arte."})
            return
        value = value.strip()
        if kind == "comment" and (not value or len(value) > 4000):
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "El comentario debe tener entre 1 y 4000 caracteres."})
            return
        if kind == "status" and value not in PORTAL_REVIEW_STATUSES:
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Estado de revisión inválido."})
            return
        asset = self.app.asset(asset_id)
        previous = self.app.effective_status(asset) if kind == "status" else None
        with self.app.connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            conn.execute("INSERT INTO review_events(asset_id,kind,value,principal,created_at,artifact_sha256,source_path,source,revision,prior_value) VALUES(?,?,?,?,?,?,?,?,?,?)",
                         (asset_id, kind, value, self.principal(), utc_now(), asset.get("sha256"),
                          asset.get("source_path"), asset.get("source"), asset.get("version"), previous))
        self.send_json(HTTPStatus.CREATED, {"saved": True, "asset_id": asset_id, "kind": kind, "value": value})

    def post_correction(self, data: dict[str, Any]) -> None:
        request_type = data.get("request_type", "asset_correction")
        asset_id = data.get("asset_id")
        value = data.get("value")
        if not isinstance(value, str) or not value.strip() or len(value.strip()) > 4000:
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "La solicitud debe tener entre 1 y 4000 caracteres."})
            return
        if request_type == "general":
            from review_center import GENERAL_CATEGORIES
            category = data.get("category")
            if category not in GENERAL_CATEGORIES:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Selecciona una categoría válida."})
                return
            asset_id = f"general:{uuid.uuid4()}"
            with self.app.connect() as conn:
                conn.execute("BEGIN IMMEDIATE")
                cursor = conn.execute("INSERT INTO correction_requests(asset_id,value,principal,created_at,request_type,category) VALUES(?,?,?,?,?,?)",
                             (asset_id, value.strip(), self.principal(), utc_now(), "general", category))
            self.send_json(HTTPStatus.CREATED, {"saved": True, "asset_id": asset_id,
                                                "id": cursor.lastrowid, "kind": "general_request", "category": category})
            return
        if request_type != "asset_correction":
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Tipo de solicitud inválido."})
            return
        if not isinstance(asset_id, str) or not self.app.asset(asset_id):
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "Recurso no encontrado."})
            return
        asset = self.app.asset(asset_id)
        if (data.get("artifact_sha256") != asset.get("sha256")
                or data.get("artifact_revision") != asset.get("version")):
            self.send_json(HTTPStatus.CONFLICT, {"error": "El recurso cambió desde que abriste la galería. Actualízala antes de registrar la corrección."})
            return
        with self.app.connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            cursor = conn.execute("INSERT INTO correction_requests(asset_id,value,principal,created_at,artifact_sha256,source_path,source,revision,request_type,category) VALUES(?,?,?,?,?,?,?,?,?,?)",
                         (asset_id, value.strip(), self.principal(), utc_now(), asset.get("sha256"),
                          asset.get("source_path"), asset.get("source"), asset.get("version"),
                          "asset_correction", asset.get("category")))
        self.send_json(HTTPStatus.CREATED, {"saved": True, "asset_id": asset_id,
                                           "id": cursor.lastrowid, "kind": "correction_request", "value": value.strip()})

    def post_decision(self, data: dict[str, Any]) -> None:
        asset_id = data.get("asset_id")
        asset = self.app.asset(asset_id) if isinstance(asset_id, str) else None
        if not asset:
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "Recurso no encontrado."})
            return
        decision, scope = data.get("decision"), data.get("scope")
        justification = data.get("justification")
        evidence = data.get("evidence_reference")
        allowed_decisions = {"pending", "candidate", "approved", "rejected"}
        allowed_scopes = {"art", "perceptual", "narrative", "functional", "technical", "reference", "not_applicable", "unknown"}
        if decision not in allowed_decisions or scope not in allowed_scopes:
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Decisión o alcance inválido."})
            return
        if not isinstance(justification, str) or not justification.strip() or len(justification.strip()) > 4000:
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "La justificación debe tener entre 1 y 4000 caracteres."})
            return
        if not isinstance(evidence, str):
            evidence = ""
        evidence = evidence.strip()
        if decision in {"approved", "rejected"} and (scope in {"unknown", "not_applicable"} or not evidence):
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Aprobación/rechazo requiere alcance concreto y referencia de evidencia."})
            return
        if (data.get("confirmed") is not True or data.get("artifact_sha256") != asset.get("sha256")
                or data.get("artifact_revision") != asset.get("version")):
            self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Confirma la decisión para el ID, revisión y SHA-256 exactos del recurso."})
            return
        if asset.get("source") in {"github", "drive", "package"}:
            target = self.app.resource_path(asset)
            if target is None or not self.app.exact_resource_bytes(target, asset):
                self.send_json(HTTPStatus.CONFLICT, {"error": "No se puede confirmar una decisión: el archivo actual no coincide con su SHA-256 registrado."})
                return
        previous_id = data.get("prior_decision_id")
        if previous_id is not None:
            with self.app.connect() as conn:
                prior = conn.execute("SELECT id FROM review_decisions WHERE id=? AND asset_id=? AND artifact_sha256=?",
                                     (previous_id, asset_id, asset["sha256"])).fetchone()
            if not prior:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "La decisión anterior no coincide con este recurso y hash."})
                return
        if decision == "approved" and scope == "art":
            from review_center import delivery_updates
            delivery = next((row for row in delivery_updates(self.app)
                             if (row.get("primary") or {}).get("asset_id") == asset_id
                             and (row.get("primary") or {}).get("sha256") == asset.get("sha256")
                             and (row.get("primary") or {}).get("version") == asset.get("version")), None)
            if delivery and delivery.get("visual_lock") != "PASS":
                self.send_json(HTTPStatus.CONFLICT, {"error": delivery.get("decision_blocked_reason") or
                                   "Falta una validación Visual Lock de identidad aprobada por especialista."})
                return
        with self.app.connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            # Only the current decision can be replayed; an old approval must
            # never swallow a new approval after an intervening rejection.
            latest = conn.execute("SELECT id,decision,prior_decision_id,created_at FROM review_decisions WHERE asset_id=? AND artifact_sha256=? AND revision IS ? AND scope=? ORDER BY id DESC LIMIT 1",
                (asset_id, asset["sha256"], asset.get("version"), scope)).fetchone()
            ready = []
            if decision == "approved":
                ready = conn.execute("""SELECT e.correction_id,e.evidence_reference FROM correction_status_events e
                    WHERE e.state='ready_for_review' AND e.linked_asset_id=? AND e.linked_revision IS ?
                    AND e.linked_sha256=? AND e.id=(SELECT MAX(last.id) FROM correction_status_events last
                        WHERE last.correction_id=e.correction_id)""",
                    (asset_id, asset.get("version"), asset["sha256"])).fetchall()
            newer_correction = conn.execute("SELECT id FROM correction_requests WHERE asset_id=? AND artifact_sha256=? AND revision IS ? AND created_at>? LIMIT 1",
                (asset_id, asset["sha256"], asset.get("version"), latest["created_at"])).fetchone() if latest else None
            duplicate = latest and latest["decision"] == decision and not ready and not newer_correction
            if duplicate:
                self.send_json(HTTPStatus.OK, {"saved": True, "duplicate": True, "decision_id": latest["id"],
                    "asset_id": asset_id, "decision": decision, "scope": scope,
                    "artifact_sha256": asset["sha256"], "project_approval_changed": False})
                return
            # Keep the append-only decision chain linked to the actual previous
            # decision of this exact revision and scope.
            if previous_id is not None and (not latest or previous_id != latest["id"]):
                self.send_json(HTTPStatus.CONFLICT, {"error": "La decisión vigente cambió; recarga el recurso antes de confirmar."})
                return
            previous_id = latest["id"] if latest else None
            conn.execute("INSERT INTO review_decisions(asset_id,artifact_sha256,source_path,source,revision,decision,scope,justification,evidence_reference,prior_decision_id,principal,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                         (asset_id, asset["sha256"], asset.get("source_path") or asset.get("file") or "legacy-package",
                          asset.get("source") or "package", asset.get("version"),
                          decision, scope, justification.strip(), evidence or None, previous_id,
                          self.principal(), utc_now()))
            if decision == "approved":
                for item in ready:
                    conn.execute("INSERT INTO correction_status_events(correction_id,state,responsible,note,linked_asset_id,linked_revision,linked_sha256,evidence_reference,principal,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)",
                        (item["correction_id"], "closed_by_approval", None,
                         f"Cerrada por decisión explícita aprobada en alcance {scope}.", asset_id,
                         asset.get("version"), asset.get("sha256"), evidence or item["evidence_reference"],
                         self.principal(), utc_now()))
        self.send_json(HTTPStatus.CREATED, {"saved": True, "asset_id": asset_id, "decision": decision, "scope": scope,
                                           "artifact_sha256": asset["sha256"], "project_approval_changed": False})


class LimitedThreadingHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True
    request_queue_size = 32
    # Leave task headroom for one bounded FFmpeg extraction under TasksMax=16.
    request_slots = threading.BoundedSemaphore(4)

    def __init__(self, address: tuple[str, int], app: StudioApplication):
        self.app = app
        super().__init__(address, StudioRequestHandler)

    def process_request(self, request: Any, client_address: Any) -> None:
        # Keep the worker cap, but queue short browser image bursts instead of
        # dropping accepted private requests and turning them into proxy 502s.
        if not self.request_slots.acquire(timeout=5):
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
                           allowed_users=allowed,
                           catalog_path=Path(os.environ["NEXUS_STUDIO_CATALOG_PATH"]) if os.environ.get("NEXUS_STUDIO_CATALOG_PATH") else None,
                           repo_root=Path(os.environ["NEXUS_STUDIO_REPO_ROOT"]) if os.environ.get("NEXUS_STUDIO_REPO_ROOT") else None,
                           drive_root=Path(os.environ["NEXUS_STUDIO_DRIVE_ROOT"]) if os.environ.get("NEXUS_STUDIO_DRIVE_ROOT") else None,
                           thumbnail_dir=Path(os.environ["NEXUS_STUDIO_THUMBNAIL_DIR"]) if os.environ.get("NEXUS_STUDIO_THUMBNAIL_DIR") else None)
    host = os.environ.get("NEXUS_STUDIO_HOST", "127.0.0.1")
    port = int(os.environ.get("NEXUS_STUDIO_PORT", "7318"))
    if host not in {"127.0.0.1", "::1", "localhost"} or not 1024 <= port <= 65535:
        raise SystemExit("NEXUS Studio must bind to loopback on a high port")
    publisher = OperationalExchange(app)
    publisher.start(interval_seconds=300)
    server = LimitedThreadingHTTPServer((host, port), app)
    print(f"NEXUS Studio listening on loopback port {port}", flush=True)
    try:
        server.serve_forever(poll_interval=1.0)
    except KeyboardInterrupt:
        pass
    finally:
        publisher.stop_event.set()
        server.server_close()


if __name__ == "__main__":
    main()
