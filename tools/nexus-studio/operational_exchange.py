"""Bounded, idempotent projection of Studio's existing ledger to GitHub.

GitHub is the shared coordination view; the private SQLite ledger remains the
authority for owner decisions. No database file or server configuration is
ever serialized or uploaded.
"""
from __future__ import annotations

import base64
import fcntl
from collections import Counter
import hashlib
import json
import os
import re
import sqlite3
import subprocess
import threading
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from review_center import _suggest_general_owner

REPOSITORY = "harrysxavio/nexus01"
STATE_BRANCH = "studio-state"
STATE_PATH = "operational/studio-state.json"
SECRET_RE = re.compile(r"(?i)(?:gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,}|ya29\.[A-Za-z0-9._-]+|Bearer\s+[A-Za-z0-9._~-]{16,}|(?:api[_-]?key|access[_-]?token|client[_-]?secret|token)\s*[:=]\s*[^\s,;]+)")
EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)
UUID_RE = re.compile(r"\b[0-9a-f]{8}-[0-9a-f-]{27,}\b", re.I)
PRIVATE_PATH_RE = re.compile(r"(?:(?:file://)?/(?:home|tmp|run/user)/[^\s\]\[<>\"']+)", re.I)
STATUS_RE = re.compile(r"(?m)^NEXUS-STATUS:\s*(assigned|in_progress|blocked|ready_for_review)\s*$", re.I)
ID_RE = re.compile(r"(?m)^NEXUS-ASSET-ID:\s*([a-zA-Z0-9:_-]{8,128})\s*$")
REV_RE = re.compile(r"(?m)^NEXUS-REVISION:\s*([a-zA-Z0-9._-]{1,40})\s*$")
SHA_RE = re.compile(r"(?m)^NEXUS-SHA256:\s*([0-9a-f]{64})\s*$", re.I)
EVIDENCE_RE = re.compile(r"(?m)^NEXUS-EVIDENCE:\s*(.{1,300})\s*$")
RESPONSIBLE_RE = re.compile(r"(?m)^NEXUS-RESPONSIBLE:\s*(RB(?:0[1-8]|10|11))\s*$", re.I)


def now_utc() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def safe_text(value: Any, limit: int = 12000) -> str:
    text = str(value or "")[:limit]
    text = SECRET_RE.sub("[secreto omitido]", text)
    text = EMAIL_RE.sub("[correo omitido]", text)
    text = UUID_RE.sub("[id de sesión omitido]", text)
    text = PRIVATE_PATH_RE.sub("[ruta privada omitida]", text)
    return text


def operational_error_summary(value: Any) -> str | None:
    """Return a short, non-secret status message instead of publishing subprocess traces."""
    raw = str(value or "").strip()
    if not raw:
        return None
    folded = raw.casefold()
    if "pthread_create" in folded or "resource temporarily unavailable" in folded:
        return "El publicador encontró un límite temporal de procesos; volverá a intentar automáticamente."
    if "timed out" in folded or "timeout" in folded:
        return "GitHub tardó más de lo permitido; el publicador volverá a intentar automáticamente."
    if "http 401" in folded or "http 403" in folded or "authentication" in folded:
        return "GitHub rechazó la solicitud del publicador; requiere revisión de acceso local."
    return "No se pudo publicar el estado operativo; el publicador volverá a intentar automáticamente."


def initialize_outbox(conn: sqlite3.Connection) -> None:
    """Create durable local outbox/links and transactionally enqueue ledger writes."""
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS operational_outbox (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_key TEXT NOT NULL UNIQUE,
            event_type TEXT NOT NULL,
            created_at TEXT NOT NULL,
            published_at TEXT,
            last_error TEXT
        );
        CREATE INDEX IF NOT EXISTS operational_outbox_pending_idx
            ON operational_outbox(published_at, id);
        CREATE TABLE IF NOT EXISTS operational_exchange_state (
            singleton INTEGER PRIMARY KEY CHECK(singleton=1),
            state_branch TEXT NOT NULL DEFAULT 'studio-state',
            last_snapshot_sha256 TEXT,
            last_commit TEXT,
            last_published_at TEXT,
            last_attempt_at TEXT,
            next_attempt_at TEXT,
            attempt_count INTEGER NOT NULL DEFAULT 0,
            last_error TEXT
        );
        INSERT OR IGNORE INTO operational_exchange_state(singleton) VALUES(1);
        CREATE TABLE IF NOT EXISTS operational_issue_links (
            group_key TEXT PRIMARY KEY,
            correction_ids TEXT NOT NULL,
            issue_number INTEGER NOT NULL UNIQUE,
            issue_url TEXT NOT NULL,
            title TEXT NOT NULL,
            remote_state TEXT NOT NULL DEFAULT 'open',
            updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS operational_imported_comments (
            comment_id INTEGER PRIMARY KEY,
            issue_number INTEGER NOT NULL,
            imported_at TEXT NOT NULL
        );
    """)
    state_columns = {row[1] for row in conn.execute("PRAGMA table_info(operational_exchange_state)")}
    if "last_attempt_outbox_id" not in state_columns:
        conn.execute("ALTER TABLE operational_exchange_state ADD COLUMN last_attempt_outbox_id INTEGER NOT NULL DEFAULT 0")
    for table, key, event_type in (
        ("review_decisions", "decision", "owner_decision"),
        ("correction_requests", "request", "correction_request"),
        ("correction_status_events", "status", "correction_status"),
        ("review_events", "review", "owner_observation"),
    ):
        conn.executescript(f"""
            CREATE TRIGGER IF NOT EXISTS outbox_{table}_insert AFTER INSERT ON {table}
            BEGIN
                INSERT OR IGNORE INTO operational_outbox(event_key,event_type,created_at)
                VALUES('{key}:' || NEW.id, '{event_type}', COALESCE(NEW.created_at, ''));
            END;
        """)


def _catalog_receipts(app: Any) -> list[dict[str, Any]]:
    previous = {}
    receipt_path = app.state_dir / "resource-receipts.json"
    try:
        verified = json.loads(receipt_path.read_text(encoding="utf-8"))
        if isinstance(verified, list):
            fields = ("catalog_asset_id", "source", "path", "discipline", "category", "logical_entity",
                      "version", "actual_bytes", "computed_sha256", "catalog_sha256", "catalog_hash_match",
                      "declared_sha256", "manifest_hash_match", "manifest_sources", "manifest_prs",
                      "catalog_status", "classification_status", "dimensions", "frames",
                      "drive_remote_md5", "drive_remote_bytes", "drive_bytes_md5_match",
                      "thumbnail_available", "pr_references", "correction_ids", "owner_correction_ids",
                      "receipt_status")
            previous = {(row.get("catalog_asset_id"), row.get("computed_sha256"), row.get("version")):
                        {key: row.get(key) for key in fields} for row in verified if isinstance(row, dict)}
    except (OSError, ValueError, TypeError):
        pass
    catalog = app.catalog()
    summary = catalog.get("summary", {})
    remote = {}
    try:
        inventory = json.loads((app.state_dir / "drive-verification.json").read_text())
        if (summary.get("generated_at") and inventory["generated_at"] == summary["generated_at"]
                and inventory["github_commit"] == summary.get("github_commit")):
            remote = inventory["files"]
    except (OSError, ValueError, KeyError, TypeError):
        pass
    receipts = []
    for item in catalog.get("assets", []):
        key = (item["id"], item.get("sha256"), item.get("version"))
        row = previous.get(key, {})
        source, path = item.get("source"), item.get("source_path")
        size = item.get("bytes", item.get("size_bytes"))
        row.update(catalog_asset_id=item["id"], source=source, path=path, discipline=item.get("discipline"),
                   category=item.get("category"), logical_entity=item.get("entity"), version=item.get("version"),
                   catalog_sha256=item.get("sha256"), catalog_bytes=size, catalog_status=item.get("status"),
                   classification_status=item.get("classification_status"), frames=item.get("frame_count", item.get("frames")),
                   dimensions=item.get("dimensions") or [item.get("width_px"), item.get("height_px")],
                   thumbnail_available=bool(item.get("thumbnail")))
        if catalog.get("schema") == "nexus-studio-catalog-v1":
            # build_catalog hashes all local files regardless of thumbnail reuse.
            row.update(computed_sha256=item["sha256"], actual_bytes=size, catalog_hash_match=True,
                       receipt_status="RECEIVED_HASH_VERIFIED")
        else:
            row.setdefault("receipt_status", "NOT_VERIFIED")
        if source == "drive":
            file = remote.get(path)
            matched = bool(file["verified"] and file["md5"] and file["bytes"] == size) if file else None
            row.update(drive_remote_md5=file.get("md5") if file else None,
                       drive_remote_bytes=file.get("bytes") if file else None, drive_bytes_md5_match=matched)
            if not matched:
                row["receipt_status"] = "DRIVE_MISMATCH" if file else "NOT_VERIFIED"
        receipts.append(row)
    return sorted(receipts, key=lambda row: (str(row.get("source")), str(row.get("path"))))


def build_projection(app: Any) -> dict[str, Any]:
    """Create a deterministic, sanitized project-state projection from live sources."""
    from collection import creative_metrics
    from review_center import correction_workboard, delivery_updates

    with app.connect() as conn:
        decisions = [dict(row) for row in conn.execute("""
            SELECT id,asset_id,artifact_sha256,source_path,source,revision,decision,scope,
                   justification,evidence_reference,prior_decision_id,created_at
            FROM review_decisions ORDER BY id
        """)]
        observations = [dict(row) for row in conn.execute("""
            SELECT id,asset_id,kind,value,created_at,artifact_sha256,source_path,source,revision,prior_value
            FROM review_events ORDER BY id
        """)]
        outbox = [dict(row) for row in conn.execute("""
            SELECT id,event_key,event_type,created_at,published_at FROM operational_outbox ORDER BY id
        """)]
        issue_links = [dict(row) for row in conn.execute("""
            SELECT group_key,correction_ids,issue_number,issue_url,title,remote_state,updated_at
            FROM operational_issue_links ORDER BY issue_number
        """)]
        for link in issue_links:
            try:
                link["correction_ids"] = json.loads(link["correction_ids"])
            except (TypeError, json.JSONDecodeError):
                link["correction_ids"] = []
        exchange = dict(conn.execute("SELECT * FROM operational_exchange_state WHERE singleton=1").fetchone())

    correction_rows = [row for row in correction_workboard(app)["requests"] if not row.get("test_record")]
    corrections = []
    for row in correction_rows:
        resource = row.get("resource") or {}
        corrections.append({
            "id": row.get("id"), "type": row.get("request_type"),
            "category": row.get("category"), "created_at": row.get("created_at"),
            "comment": safe_text(row.get("value")), "resource_id": row.get("asset_id"),
            "resource": safe_text(resource.get("label") or resource.get("name")),
            "path": safe_text(row.get("source_path")), "revision": row.get("revision"),
            "sha256": row.get("artifact_sha256"), "state": row.get("state"),
            "state_label": row.get("state_label"),
            "responsibility": row.get("responsibility"),
            "history": [{k: safe_text(v) if k == "note" else v for k, v in event.items()}
                        for event in row.get("status_history", [])],
            "related_revisions": [{k: item.get(k) for k in ("asset_id", "label", "version", "sha256", "path", "available")}
                                  for item in row.get("related_revisions", [])],
            "comparison": [{k: item.get(k) for k in ("label", "version", "sha256", "path", "available", "role")}
                           for item in row.get("comparison_artifacts", [])],
            "correction_link": row.get("correction_link"),
        })
    observations = [row for row in observations if not (
        not row.get("source_path") and "browser persistence verification" in str(row.get("value") or "").casefold())]
    decisions = [{**row, "justification": safe_text(row.get("justification")),
                  "evidence_reference": safe_text(row.get("evidence_reference"))}
                 for row in decisions]
    observations = [{**row, "value": safe_text(row.get("value")),
                     "prior_value": safe_text(row.get("prior_value"))}
                    for row in observations]

    sync = app.sync_status()
    sync = {key: sync.get(key) for key in ("state", "started_at", "finished_at", "message",
             "drive_files", "drive_detected", "drive_verified", "drive_copied", "drive_divergent", "catalog_records",
             "github_commit", "stage", "failure_class", "return_code", "progress_updated_at", "drive_processed") if key in sync}
    delivery_data = []
    for row in delivery_updates(app):
        primary = row.get("primary") or {}
        delivery_data.append({
            "delivery_id": row.get("record_id"), "discipline": row.get("discipline"),
            "category": row.get("category"), "title": safe_text(row.get("title")),
            "pull_request": row.get("pr"), "revision": row.get("revision"),
            "primary_resource_id": primary.get("asset_id"), "sha256": primary.get("sha256"),
            "path": primary.get("path"), "publication": row.get("lifecycle"),
            "approval": row.get("approval"), "qa": row.get("qa"),
            "integration": row.get("production"), "visual_lock": row.get("visual_lock"),
            "blocker": safe_text(row.get("blocker")),
            "preview_available": bool(primary.get("available")),
        })

    reconciliation_path = app.state_dir / "server-reconciliation.json"
    reconciliation: dict[str, Any] = {"state": "NOT_VERIFIED", "reason": "No hay recibo privado de reconciliación enlazado."}
    try:
        raw = json.loads(reconciliation_path.read_text(encoding="utf-8"))
        allowed = ("cut_main_commit", "drive_remote_files", "drive_remote_bytes", "drive_local_files",
                   "catalog_records", "sources", "receipt_statuses", "drive_unindexed",
                   "local_drive_unindexed", "duplicates_sha_groups", "duplicates_sha_extra_records",
                   "same_name_groups", "same_name_extra_records", "unclassified_approval_status",
                   "catalog_unclassified_discipline", "overall_status", "global_blockers",
                   "unresolved_discrepancies", "receipt_method")
        reconciliation = {key: raw[key] for key in allowed if key in raw}
    except (OSError, ValueError, TypeError):
        pass
    receipts = _catalog_receipts(app)
    summary = app.catalog().get("summary", {})
    if (reconciliation.get("cut_main_commit") != summary.get("github_commit")
            or reconciliation.get("catalog_records") != len(receipts)):
        reconciliation = {"state": "NOT_VERIFIED", "reason": "El informe global no corresponde al catálogo vigente."}
    reconciliation.update(catalog_records=len(receipts), sources=dict(Counter(r["source"] for r in receipts)),
                          receipt_statuses=dict(Counter(r["receipt_status"] for r in receipts)),
                          catalog_generated_at=summary.get("generated_at"), catalog_commit=summary.get("github_commit"),
                          drive_remote_files=sync.get("drive_detected"), drive_local_files=summary.get("drive_files"))
    evidence_path = app.state_dir / "operational-test-results.json"
    try:
        test_results = json.loads(evidence_path.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        test_results = {"state": "NOT_VERIFIED", "reason": "No hay evidencia de aceptación operativa registrada."}
    test_results = _sanitize_tree(test_results)

    payload = {
        "schema": "nexus-studio-operational-state-v001",
        "source_of_truth": "Studio SQLite append-only owner events; this file is a projection.",
        "publisher": {"branch": STATE_BRANCH, "local_build_id": app.build_id,
                      "source_commit": _git_commit(app.repo_root), "deployed_commit": _git_commit(app.review_root),
                      "outbox_cursor": max((row["id"] for row in outbox), default=0),
                      "last_error": operational_error_summary(exchange.get("last_error"))},
        "catalog_receipts": receipts,
        "deliveries": sorted(delivery_data, key=lambda row: (str(row.get("discipline")), str(row.get("delivery_id")))),
        "owner_decisions": decisions,
        "owner_observations": observations,
        "correction_requests": corrections,
        "correction_issues": issue_links,
        "sync": sync,
        "reconciliation": reconciliation,
        "latest_validation": test_results,
        "creative_production": creative_metrics(app),
    }
    return _sanitize_tree(payload)


def _sanitize_tree(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(key): _sanitize_tree(item) for key, item in value.items()
                if str(key).casefold() not in {"principal", "email", "drive_id", "drive_file_id", "file_id", "credentials", "token"}}
    if isinstance(value, list):
        return [_sanitize_tree(item) for item in value]
    if isinstance(value, str):
        return safe_text(value)
    return value


def _git_commit(root: Path) -> str | None:
    try:
        result = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"],
                                capture_output=True, text=True, timeout=3, check=True)
        value = result.stdout.strip()
        return value if re.fullmatch(r"[0-9a-f]{40}", value) else None
    except (OSError, subprocess.SubprocessError):
        return None


class OperationalExchange:
    """Low-priority periodic GitHub publisher running inside the existing Studio service."""

    def __init__(self, app: Any, *, runner=subprocess.run, repo: str = REPOSITORY):
        self.app = app
        self.runner = runner
        self.repo = repo
        self.guard = threading.Lock()
        self.stop_event = threading.Event()

    def _gh(self, args: list[str], payload: dict[str, Any] | None = None) -> Any:
        command = ["/usr/bin/gh", "api", *args]
        if payload is not None:
            if "--method" not in args and "-X" not in args:
                command.extend(["--method", "POST"])
            command.extend(["--input", "-"])
        completed = self.runner(command, input=json.dumps(payload, ensure_ascii=False) if payload is not None else None,
                                capture_output=True, text=True, timeout=30, check=False,
                                cwd=str(self.app.review_root),
                                env={**os.environ, "GOMAXPROCS": "1"})
        if completed.returncode:
            message = safe_text(completed.stderr or "GitHub API request failed", 1000)
            raise RuntimeError(f"GitHub request failed ({completed.returncode}): {message}")
        return json.loads(completed.stdout or "null")

    def _repo_issues(self) -> list[dict[str, Any]]:
        result = []
        for page in range(1, 21):
            rows = self._gh([f"repos/{self.repo}/issues?state=all&per_page=100&page={page}"])
            if not isinstance(rows, list):
                raise RuntimeError("GitHub issue listing returned an invalid shape")
            issues = [row for row in rows if "pull_request" not in row]
            result.extend(issues)
            if len(rows) < 100:
                return result
        raise RuntimeError("GitHub issue listing exceeded its bounded page limit")

    @staticmethod
    def _group_key(rows: list[dict[str, Any]]) -> str:
        identity = rows[0]
        material = "\n".join((str(identity.get("asset_id")), str(identity.get("revision")),
                               str(identity.get("artifact_sha256")), str(identity.get("request_type")),
                               OperationalExchange._defect_key(identity)))
        return hashlib.sha256(material.encode("utf-8")).hexdigest()[:20]

    @staticmethod
    def _defect_key(row: dict[str, Any]) -> str:
        text = re.sub(r"[^a-z0-9áéíóúñ]+", " ", str(row.get("value") or "").casefold()).strip()
        path = str(row.get("source_path") or "").casefold()
        # The four stored Ivar v001 observations all describe the same
        # insufficiently distinct recognition expression; uncertainty v003
        # is a different resource and remains a separate correction.
        normalized = "".join(char for char in unicodedata.normalize("NFD", text)
                              if unicodedata.category(char) != "Mn")
        if ("ivar-portrait-reconocimiento" in path
                and any(word in normalized for word in ("expresion", "cambio", "cara", "reconocimiento"))):
            return "ivar-recognition-expression-not-distinct"
        return text or str(row.get("id"))

    def _discipline(self, row: dict[str, Any]) -> tuple[str, list[str]]:
        path = str(row.get("source_path") or "").casefold()
        if "ivar" in path or "maela" in path:
            return "RB05", ["RB01"]
        if "tovan" in path or "ursak" in path:
            if "portrait" in path or "portraits" in path:
                return "RB01", ["RB07"]
            return "RB08", ["RB01"]
        if row.get("request_type") == "general":
            primary, supporting, _ = _suggest_general_owner(row)
            return primary or "RB11", supporting
        return "RB11", []

    def _create_issue_groups(self, issues: list[dict[str, Any]]) -> None:
        with self.app.connect() as conn:
            rows = [dict(row) for row in conn.execute("SELECT * FROM correction_requests ORDER BY id")]
            known_rows = {row["group_key"]: dict(row) for row in conn.execute("SELECT * FROM operational_issue_links")}
            known = set(known_rows)
        groups: dict[str, list[dict[str, Any]]] = {}
        for row in rows:
            if row["request_type"] == "asset_correction" and not row["source_path"]:
                # Preserve the five historical browser-test requests without dispatching them.
                continue
            if "prueba de navegador" in row["value"].casefold():
                continue
            key = self._group_key([row])
            groups.setdefault(key, []).append(row)
        for key, members in groups.items():
            if key in known:
                linked_ids = set(json.loads(known_rows[key]["correction_ids"]))
                new_rows = [row for row in members if row["id"] not in linked_ids]
                if new_rows:
                    issue_number = known_rows[key]["issue_number"]
                    marker = "NEXUS-CORRECTION-UPDATE:" + key + ":" + ",".join(str(row["id"]) for row in new_rows)
                    remote_comments = self._gh([f"repos/{self.repo}/issues/{issue_number}/comments?per_page=100"])
                    if not any(marker in str(comment.get("body") or "") for comment in remote_comments):
                        added = "\n\n".join(f"### Solicitud #{row['id']} · {safe_text(row['created_at'],100)}\n\n> {safe_text(row['value'])}" for row in new_rows)
                        self._gh(["--method", "POST", f"repos/{self.repo}/issues/{issue_number}/comments"],
                                 {"body": f"{marker}\n\nActualización automática desde el ledger de Studio; se preserva la solicitud original.\n\n{added}"})
                    all_members = [row for row in members if row["id"] in linked_ids | {x["id"] for x in new_rows}]
                    linked = known_rows[key]
                    self._remember_issue(key, all_members, {"number": linked["issue_number"],
                        "html_url": linked["issue_url"], "title": linked["title"],
                        "state": linked["remote_state"]})
                continue
            existing = next((item for item in issues if f"<!-- NEXUS-CORRECTION:{key} -->" in (item.get("body") or "")), None)
            if existing:
                self._remember_issue(key, members, existing)
                known.add(key)
                continue
            first = members[0]
            responsible, support = self._discipline(first)
            is_meditate = first["id"] == 8
            title_resource = Path(first.get("source_path") or "narrative backlog").name
            title = (f"RB11 correction · {title_resource} · "
                     f"request #{first['id']}" + (f" (+{len(members)-1})" if len(members)>1 else ""))
            comments = "\n\n".join(f"### Solicitud #{row['id']} · {safe_text(row['created_at'],100)}\n\n> {safe_text(row['value'])}" for row in members)
            links = "\n".join(f"- #{row['id']}" for row in members)
            body = f"""{comments}

**Disciplina responsable propuesta:** {responsible}{' · apoyo '+', '.join(support) if support else ''}. La derivación queda registrada en GitHub; esto no prueba recepción ni ejecución.
**Estado SQLite al corte:** {self._owner_state(members[0]['id'])}.
**ID de recurso:** `{first.get('asset_id') if first.get('request_type') != 'general' else 'mejora general'}`
**Recurso:** `{safe_text(first.get('source_path') or 'solicitud narrativa general')}`
**Revisión:** `{first.get('revision') or 'no aplica'}` · **SHA-256:** `{first.get('artifact_sha256') or 'no aplica'}`
**ID de solicitud:** {links}
**Seguimiento principal:** #96.

### Criterio de aceptación
- Conservar maestro y fuente originales; nueva versión ligada explícitamente a los IDs anteriores.
- Verificar identidad/Visual Lock con el custodio; prueba técnica y revisión perceptual separadas.
- Publicar manifiesto/PR con ID de solicitud, revisión, SHA y evidencia; comprobar recepción en Studio.
- No cerrar el issue ni la solicitud sin revisión exacta del propietario cuando corresponda.

{'PR #91 ya produjo meditación v017; NO regenerar. Revisar el candidato y su SHA contra el recurso solicitado, resolver Visual Lock y dejarlo listo para revisión solo al cumplir gates.' if is_meditate else ''}
{'PR #94 está fusionado y aporta el candidato de incertidumbre v003; esta incidencia es la observación del propietario sobre esa misma revisión. No confundirla con reconocimiento ni cerrarla sin una revisión posterior exacta.' if first['id']==13 else ''}
{'Backlog narrativo conservado; bloqueado para ejecución durante el alcance MVP vigente.' if first['request_type']=='general' else ''}

<!-- NEXUS-CORRECTION:{key} -->
"""
            payload = {"title": title, "body": safe_text(body, 30000),
                       "labels": ["enhancement" if first["request_type"] == "general" else "bug"]}
            created = self._gh([f"repos/{self.repo}/issues"], payload)
            if not isinstance(created, dict) or not isinstance(created.get("number"), int):
                raise RuntimeError("GitHub did not confirm correction issue creation")
            self._remember_issue(key, members, created)
            known.add(key)

    def _owner_state(self, correction_id: int) -> str:
        with self.app.connect() as conn:
            row = conn.execute("SELECT state FROM correction_status_events WHERE correction_id=? ORDER BY id DESC LIMIT 1",
                               (correction_id,)).fetchone()
        return row[0] if row else "pending_assignment"

    def _remember_issue(self, key: str, rows: list[dict[str, Any]], issue: dict[str, Any]) -> None:
        with self.app.connect() as conn:
            conn.execute("""INSERT INTO operational_issue_links
                (group_key,correction_ids,issue_number,issue_url,title,remote_state,updated_at)
                VALUES(?,?,?,?,?,?,?) ON CONFLICT(group_key) DO UPDATE SET
                correction_ids=excluded.correction_ids,issue_number=excluded.issue_number,
                issue_url=excluded.issue_url,title=excluded.title,
                remote_state=excluded.remote_state,updated_at=excluded.updated_at""",
                (key, json.dumps([row["id"] for row in rows]), issue["number"],
                 issue.get("html_url", ""), safe_text(issue.get("title")),
                 issue.get("state", "open"), now_utc()))

    def _import_issue_statuses(self, issues: list[dict[str, Any]]) -> None:
        """Import only explicit specialist status comments; owner decisions stay local."""
        from review_center import record_status

        with self.app.connect() as conn:
            links = [dict(row) for row in conn.execute("SELECT * FROM operational_issue_links")]
        issue_map = {int(row["issue_number"]): row for row in links}
        requests = {row["id"]: row for row in self.app.corrections(limit=1000)}
        for remote in issues:
            link = issue_map.get(remote.get("number"))
            if not link:
                continue
            correction_ids = json.loads(link["correction_ids"])
            comments = self._gh([f"repos/{self.repo}/issues/{remote['number']}/comments?per_page=100"])
            if not isinstance(comments, list):
                continue
            for comment in comments:
                body = str(comment.get("body") or "")
                status_match = STATUS_RE.search(body)
                if not status_match:
                    continue
                comment_id = comment.get("id")
                if not isinstance(comment_id, int):
                    continue
                state = status_match.group(1).casefold()
                responsible_match = RESPONSIBLE_RE.search(body)
                responsible = responsible_match.group(1).upper() if responsible_match else None
                principal = f"github:{safe_text((comment.get('user') or {}).get('login'),80)}"
                with self.app.connect() as conn:
                    seen = conn.execute("SELECT 1 FROM operational_imported_comments WHERE comment_id=?", (comment_id,)).fetchone()
                    materialized = {int(row[0]) for row in conn.execute(
                        "SELECT correction_id FROM correction_status_events WHERE state=? AND COALESCE(responsible,'')=COALESCE(?,'')",
                        (state, responsible))}
                unresolved_ids = [int(cid) for cid in correction_ids if int(cid) not in materialized]
                # Earlier versions marked invalid transitions as imported. Revisit those
                # exact comments until every linked correction has a corresponding event.
                if seen and not unresolved_ids:
                    continue
                unresolved = False
                for cid in unresolved_ids:
                    member = requests.get(int(cid), {})
                    discipline, _ = self._discipline(member)
                    if state in {"assigned", "in_progress"} and responsible != discipline:
                        # A stale or misrouted comment must not break unrelated publishing;
                        # leave it unconsumed so a corrected custodian receipt can be read.
                        unresolved = True
                        continue
                    asset_match = ID_RE.search(body)
                    revision_match = REV_RE.search(body)
                    sha_match = SHA_RE.search(body)
                    evidence_match = EVIDENCE_RE.search(body)
                    linked_id = asset_match.group(1) if asset_match else None
                    linked_revision = revision_match.group(1) if revision_match else None
                    linked_sha = sha_match.group(1).lower() if sha_match else None
                    evidence = safe_text(evidence_match.group(1), 300) if evidence_match else None
                    note = safe_text(body, 3500).strip()
                    fields = {"correction_id": int(cid), "state": state, "responsible": responsible,
                              "note": note, "linked_asset_id": linked_id,
                              "linked_revision": linked_revision, "linked_sha256": linked_sha,
                              "evidence_reference": evidence}
                    try:
                        record_status(self.app, fields, principal,
                                      verified_custodian_receipt=bool(responsible and responsible == discipline))
                    except ValueError as exc:
                        if "Transición no permitida" in str(exc):
                            unresolved = True
                            continue
                        else:
                            raise
                if unresolved:
                    continue
                # Keep the exact comment receipt idempotent, but only after its requested
                # state has been represented in the local append-only status ledger.
                if correction_ids:
                    with self.app.connect() as conn:
                        conn.execute("INSERT OR IGNORE INTO operational_imported_comments(comment_id,issue_number,imported_at) VALUES(?,?,?)",
                                     (comment_id, remote["number"], now_utc()))

    def _reopen_unapproved_issues(self, issues: list[dict[str, Any]]) -> None:
        """An issue cannot close a correction while its owner decision is still open."""
        by_number = {int(row["number"]): row for row in issues if isinstance(row.get("number"), int)}
        with self.app.connect() as conn:
            links = [dict(row) for row in conn.execute("SELECT * FROM operational_issue_links")]
        closed = None
        for link in links:
            issue = by_number.get(link["issue_number"])
            if issue and issue.get("state", "open") != link.get("remote_state"):
                with self.app.connect() as conn:
                    conn.execute("UPDATE operational_issue_links SET remote_state=?,updated_at=? WHERE issue_number=?",
                                 (issue.get("state", "open"), now_utc(), link["issue_number"]))
            if not issue or issue.get("state") != "closed":
                continue
            correction_ids = json.loads(link["correction_ids"])
            if closed is None:
                from review_center import correction_workboard
                closed = {row["id"] for row in correction_workboard(self.app)["requests"]
                          if row["state"] == "closed_by_approval" and not row.get("test_record")}
            if not correction_ids or not set(correction_ids).issubset(closed):
                self._gh(["--method", "PATCH", f"repos/{self.repo}/issues/{link['issue_number']}"], {"state": "open"})

    def _ensure_state_branch(self) -> None:
        try:
            self._gh([f"repos/{self.repo}/git/ref/heads/{STATE_BRANCH}"])
            return
        except RuntimeError as exc:
            if "404" not in str(exc):
                raise
        main = self._gh([f"repos/{self.repo}/commits/main"])
        self._gh([f"repos/{self.repo}/git/refs"], {"ref": f"refs/heads/{STATE_BRANCH}", "sha": main["sha"]})

    def _receipt_index(self) -> dict[str, str]:
        """Compare Git blob identities in one listing. Missing entries still use Contents."""
        try:
            entries = self._gh([f"repos/{self.repo}/contents/operational/receipts?ref={STATE_BRANCH}"])
        except RuntimeError as exc:
            if "404" not in str(exc):
                raise
            return {}
        return {row["path"]: row["sha"] for row in entries if row.get("type") == "file"}

    def _publish_file(self, body: bytes, digest: str) -> str:
        return self._publish_blob(STATE_PATH, body, digest)

    def _publish_blob(self, path: str, body: bytes, digest: str) -> str:
        """Publish one content-addressed blob, keeping each GitHub Contents upload small."""
        self._ensure_state_branch()
        endpoint = f"repos/{self.repo}/contents/{path}"
        existing_sha = None
        try:
            existing = self._gh([f"{endpoint}?ref={STATE_BRANCH}"])
            existing_sha = existing.get("sha")
            if existing.get("content"):
                remote = base64.b64decode(existing["content"].replace("\n", ""))
                if hashlib.sha256(remote).hexdigest() == digest:
                    return existing.get("commit", {}).get("sha", "unchanged")
        except RuntimeError as exc:
            if "404" not in str(exc):
                raise
        payload: dict[str, Any] = {"message": f"chore(studio-state): update projection {digest[:12]}",
                                   "content": base64.b64encode(body).decode("ascii"), "branch": STATE_BRANCH}
        if existing_sha:
            payload["sha"] = existing_sha
        try:
            result = self._gh(["--method", "PUT", endpoint], payload)
        except RuntimeError:
            # Resolve a lost response/retry idempotently before the next attempt.
            current = self._gh([f"{endpoint}?ref={STATE_BRANCH}"])
            remote = base64.b64decode(current.get("content", "").replace("\n", ""))
            if hashlib.sha256(remote).hexdigest() == digest:
                return current.get("commit", {}).get("sha", "recovered")
            raise
        commit = result.get("commit", {}).get("sha")
        if not isinstance(commit, str):
            raise RuntimeError("GitHub did not confirm the projection commit")
        return commit

    def status(self) -> dict[str, Any]:
        try:
            # A status probe must not spend the default five seconds waiting on a writer.
            with sqlite3.connect(self.app.db_path.as_uri() + "?mode=ro", uri=True, timeout=0.15) as conn:
                conn.row_factory = sqlite3.Row
                state = dict(conn.execute("SELECT * FROM operational_exchange_state WHERE singleton=1").fetchone())
                pending = conn.execute("SELECT COUNT(*) FROM operational_outbox WHERE published_at IS NULL").fetchone()[0]
        except sqlite3.OperationalError:
            return {"branch": STATE_BRANCH, "stale": True, "pending_events": None,
                    "last_published_at": None, "last_error": "Estado temporalmente no disponible."}
        last = state["last_published_at"]
        stale = True
        if last:
            try:
                stale = (datetime.now(timezone.utc) - datetime.fromisoformat(last)).total_seconds() > 900
            except ValueError:
                stale = True
        return {"branch": state["state_branch"], "last_published_at": last,
                "last_commit": state["last_commit"], "pending_events": pending,
                "last_attempt_at": state["last_attempt_at"],
                "last_error": operational_error_summary(state.get("last_error")),
                "last_error_detail": "El detalle técnico queda en el registro privado del servidor.",
                "next_attempt_at": state.get("next_attempt_at"), "stale": stale or bool(pending)}

    def run_once(self, *, force: bool = False) -> dict[str, Any]:
        if not self.guard.acquire(blocking=False):
            return {"state": "running"}
        worker = None
        try:
            worker = (self.app.data_dir / "studio-worker.lock").open("a+")
            try:
                fcntl.flock(worker, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                return {"state": "running"}
            with self.app.connect() as conn:
                state = dict(conn.execute("SELECT * FROM operational_exchange_state WHERE singleton=1").fetchone())
                pending = [dict(row) for row in conn.execute(
                    "SELECT * FROM operational_outbox WHERE published_at IS NULL ORDER BY id LIMIT 10000")]
                if not pending:
                    conn.execute("INSERT OR IGNORE INTO operational_outbox(event_key,event_type,created_at) VALUES(?,?,?)",
                                 (f"reconcile:{self.app.build_id}", "periodic_reconciliation", now_utc()))
                    pending = [dict(row) for row in conn.execute("SELECT * FROM operational_outbox WHERE published_at IS NULL ORDER BY id LIMIT 10000")]
            next_attempt = state.get("next_attempt_at")
            new_event = bool(pending and max(row["id"] for row in pending) > state.get("last_attempt_outbox_id", 0))
            if not force and not new_event and next_attempt:
                try:
                    if datetime.fromisoformat(next_attempt) > datetime.now(timezone.utc):
                        return {"state": "backoff", "last_error": state.get("last_error")}
                except ValueError:
                    pass
            stamp = now_utc()
            with self.app.connect() as conn:
                conn.execute("UPDATE operational_exchange_state SET last_attempt_at=?,last_attempt_outbox_id=? WHERE singleton=1",
                             (stamp, max((row["id"] for row in pending), default=0)))
            try:
                issues = self._repo_issues()
                self._create_issue_groups(issues)
                issues = self._repo_issues()
                self._import_issue_statuses(issues)
                self._reopen_unapproved_issues(issues)
                projection = build_projection(self.app)
                receipts = projection.pop("catalog_receipts", [])
                shard_size = 100
                shards = []
                remote_blobs = self._receipt_index() if receipts else {}
                for start in range(0, len(receipts), shard_size):
                    records = receipts[start:start + shard_size]
                    shard_body = (json.dumps(records, ensure_ascii=False, sort_keys=True,
                                             separators=(",", ":")) + "\n").encode()
                    shard_digest = hashlib.sha256(shard_body).hexdigest()
                    shard_path = f"operational/receipts/{shard_digest}.json"
                    git_header = f"blob {len(shard_body)}\0".encode()
                    git_sha = hashlib.sha1(git_header + shard_body, usedforsecurity=False).hexdigest()
                    if remote_blobs.get(shard_path) != git_sha:
                        self._publish_blob(shard_path, shard_body, shard_digest)
                    shards.append({"path": shard_path, "sha256": shard_digest, "records": len(records)})
                projection["catalog_receipt_manifest"] = {
                    "schema": "nexus-studio-receipt-shards-v001",
                    "records": len(receipts), "records_per_shard": shard_size,
                    "shards": shards,
                }
                body = (json.dumps(projection, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()
                digest = hashlib.sha256(body).hexdigest()
                commit = self._publish_file(body, digest)
                stamp = now_utc()
                if commit == "unchanged" and state.get("last_snapshot_sha256") == digest:
                    commit = state.get("last_commit") or commit
                with self.app.connect() as conn:
                    conn.execute("UPDATE operational_outbox SET published_at=?,last_error=NULL WHERE published_at IS NULL AND id<=?",
                                 (stamp, max((row["id"] for row in pending), default=0)))
                    conn.execute("""UPDATE operational_exchange_state SET last_snapshot_sha256=?,last_commit=?,
                        last_published_at=?,next_attempt_at=NULL,attempt_count=0,last_error=NULL WHERE singleton=1""",
                        (digest, commit, stamp))
                return {"state": "published", "digest": digest, "commit": commit,
                        "published_at": stamp, "processed_events": len(pending)}
            except Exception as exc:
                message = safe_text(str(exc), 1200)
                attempts = int(state.get("attempt_count", 0)) + 1
                delay = min(3600, 30 * (2 ** min(attempts - 1, 7)))
                retry = datetime.fromtimestamp(time.time() + delay, timezone.utc).isoformat(timespec="seconds")
                with self.app.connect() as conn:
                    conn.execute("UPDATE operational_outbox SET last_error=? WHERE published_at IS NULL", (message,))
                    conn.execute("UPDATE operational_exchange_state SET last_attempt_at=?,next_attempt_at=?,attempt_count=?,last_error=? WHERE singleton=1",
                                 (stamp, retry, attempts, message))
                return {"state": "failed", "last_error": message, "retry_at": retry}
        finally:
            if worker:
                worker.close()
            self.guard.release()

    def run_forever(self, interval_seconds: int = 60) -> None:
        with self.app.connect() as conn:
            conn.execute("INSERT OR IGNORE INTO operational_outbox(event_key,event_type,created_at) VALUES(?,?,?)",
                         (f"deployment:{self.app.build_id}", "deployment", now_utc()))
        while not self.stop_event.is_set():
            try:
                self.run_once()
            except (sqlite3.OperationalError, OSError):
                # A transient lock or unavailable file must not kill the worker.
                self.stop_event.wait(max(5, interval_seconds))
                continue
            self.stop_event.wait(interval_seconds)

    def start(self, interval_seconds: int = 60) -> threading.Thread:
        thread = threading.Thread(target=self.run_forever, args=(interval_seconds,),
                                  name="nexus-studio-github-state", daemon=True)
        thread.start()
        return thread
