"""Review inbox projection and correction follow-up for the existing Studio DB."""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import struct
import subprocess
import uuid
import zlib
from functools import lru_cache
from pathlib import Path
from typing import Any

STATES = {
    "pending_assignment": "Pendiente de asignación",
    "assigned": "Asignada",
    "in_progress": "En corrección",
    "blocked": "Bloqueada",
    "ready_for_review": "Lista para revisar",
    "closed_by_approval": "Cerrada por aprobación",
}


@lru_cache(maxsize=8)
def _merged_pr_dates(repo_root: str, head: str) -> dict[int, str]:
    """Return only dates backed by merge commits present in this source checkout."""
    try:
        result = subprocess.run(
            ["git", "-C", repo_root, "log", "--all", "--merges", "--format=%cI%x09%s"],
            check=True, capture_output=True, text=True, timeout=4,
        )
    except (OSError, subprocess.SubprocessError):
        return {}
    dates: dict[int, str] = {}
    for line in result.stdout.splitlines():
        stamp, sep, subject = line.partition("\t")
        match = re.match(r"Merge pull request #(\d+) from ", subject) if sep else None
        if match:
            dates.setdefault(int(match.group(1)), stamp)
    return dates


def _published_pr_dates(repo_root: Path) -> dict[int, str]:
    try:
        head = subprocess.run(["git", "-C", str(repo_root), "rev-parse", "HEAD"],
                              check=True, capture_output=True, text=True, timeout=2).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return {}
    return _merged_pr_dates(str(repo_root), head)
TRANSITIONS = {
    "pending_assignment": {"assigned", "blocked"},
    "assigned": {"in_progress", "blocked", "pending_assignment"},
    "in_progress": {"blocked", "ready_for_review", "pending_assignment"},
    "blocked": {"assigned", "in_progress", "pending_assignment"},
    "ready_for_review": {"in_progress", "closed_by_approval", "blocked"},
    "closed_by_approval": set(),
}
GENERAL_CATEGORIES = {
    "characters": "Personajes y NPC", "expressions": "Expresiones", "creatures": "Criaturas",
    "animations": "Animaciones", "effects": "Habilidades y efectos", "scenarios": "Escenarios",
    "objects": "Objetos y equipamiento", "narrative": "Narrativa", "interface": "Interfaz",
    "gameplay": "Jugabilidad", "functionality": "Funcionalidad",
}
GENERAL_OWNER_DISCIPLINE = {
    "characters": "RB01", "expressions": "RB01/RB05", "creatures": "RB05", "animations": "RB08",
    "effects": "RB04", "scenarios": "RB02", "objects": "RB01/RB04", "narrative": "RB03",
    "interface": "RB07/RB11", "gameplay": "RB06/RB07", "functionality": "RB06/RB11",
}


@lru_cache(maxsize=512)
def _verified_png(verify, target, digest, dims):
    # Digest and dimensions are part of the cache key.
    return verify(target, list(dims))


@lru_cache(maxsize=512)
def _artifact_signature(path, device, inode, size, mtime, ctime):
    """Cache only digest and header of unchanged local files, never image bodies."""
    with path.open("rb") as stream:
        header = stream.read(10)
        stream.seek(0)
        return hashlib.file_digest(stream, "sha256").hexdigest(), header


def _review_artifact(app: Any, artifact: dict[str, Any]) -> dict[str, Any]:
    rel, expected_sha, expected_bytes = artifact.get("path"), artifact.get("sha256"), artifact.get("bytes")
    result = {key: artifact.get(key) for key in
              ("artifact_id", "asset_id", "version", "role", "path", "sha256", "bytes", "dimensions", "mime", "frames", "frame_delays_ms")}
    result["available"] = False
    if not isinstance(rel, str) or not rel or rel.startswith("/") or "\\" in rel or ".." in Path(rel).parts:
        return result
    root = app.drive_root.resolve()
    target = (root / rel).resolve()
    try:
        if not target.is_relative_to(root) or not target.is_file():
            return result
        stat = target.stat()
        actual_bytes = stat.st_size
        if expected_bytes is not None and actual_bytes != expected_bytes:
            return result
        digest, data = _artifact_signature(target, stat.st_dev, stat.st_ino, actual_bytes,
                                           stat.st_mtime_ns, stat.st_ctime_ns)
        result["bytes"] = actual_bytes
        if digest != expected_sha:
            return result
        dims = artifact.get("dimensions")
        if dims and target.suffix.lower() == ".png" and not _verified_png(app.verify_png, target, expected_sha, tuple(dims)):
            return result
        if dims and target.suffix.lower() == ".gif":
            if not data.startswith((b"GIF87a", b"GIF89a")) or len(data) < 10:
                return result
            if list(struct.unpack_from("<HH", data, 6)) != dims:
                return result
        result["available"] = True
        if isinstance(expected_sha, str) and re.fullmatch(r"[0-9a-f]{64}", expected_sha):
            with app.review_artifact_paths_lock:
                app.review_artifact_paths[expected_sha] = target
        result["url"] = f"{app.base_path}/api/v1/review-center/files/{expected_sha}"
        item = next((asset for asset in app.assets() if asset.get("source") == "drive"
                     and asset.get("source_path") == rel and asset.get("sha256") == expected_sha), None)
        if item:
            # The delivery manifest identifies the review target. Catalog identity
            # is a fallback for legacy entries, not authority to rewrite an explicit
            # delivery ID/revision (owner decisions are keyed to that exact tuple).
            if not result.get("asset_id"):
                result["asset_id"] = item["id"]
            if not result.get("version"):
                result["version"] = item.get("version")
            result["label"] = item.get("label") or item.get("name")
    except (OSError, TypeError, ValueError, struct.error, zlib.error):
        return result
    return result


def _visual_lock(record: dict[str, Any]) -> str:
    if record.get("lifecycle") != "candidate":
        return "NOT_APPLICABLE"
    qa = record.get("qa", {})
    # Specialist identity lock and owner perceptual review are separate gates.
    lock = record.get("visual_lock_evidence") or record.get("visual_lock") or qa.get("visual_lock") or qa.get("identity") or {}
    state = str(lock.get("state", "not_verified") if isinstance(lock, dict) else lock).casefold()
    return "FAIL" if state == "fail" else "PASS" if state == "pass" else "NOT_VERIFIED"


def _make_delivery(app: Any, *, record_id: str, title: str, discipline: str, category: str,
                   revision: str, pr: int, lifecycle: str, approval: dict[str, Any],
                   qa: dict[str, Any], production: dict[str, Any], artifacts: list[dict[str, Any]],
                   source_manifest: str, decision_scope: str, blocker: str | None = None,
                   comparison: list[dict[str, Any]] | None = None,
                   correction_links: list[dict[str, Any]] | None = None,
                   visual_lock: dict[str, Any] | None = None,
                   presentation_artifact_id: str | None = None) -> dict[str, Any]:
    all_artifacts = [_review_artifact(app, item) for item in artifacts]
    visible_roles = {"master", "pose", "sprite", "spritesheet", "animation", "map", "effect", "preview",
                     "portrait_expression_candidate", "portrait_master_candidate"}
    visible = [item for item in all_artifacts if item.get("role") in visible_roles and item["available"]]
    primary = next((item for item in visible if item.get("role") == "animation"), None)
    if primary is None:
        primary = next((item for item in visible if item.get("asset_id") and item.get("role") in {
            "portrait_expression_candidate", "pose", "sprite", "spritesheet", "effect", "master",
            "portrait_master_candidate"}), None)
    if primary is None:
        primary = next((item for item in visible if item.get("role") in {"portrait_expression_candidate",
                      "pose", "master", "portrait_master_candidate"}), None)
    if primary is None:
        primary = next((item for item in visible if item.get("role") not in {"evidence", "preview"}), None)
    if primary is None:
        primary = next((item for item in visible if item.get("role") in {"preview", "evidence"}), None)
    presentation = next((item for item in all_artifacts
                         if item.get("artifact_id") == presentation_artifact_id), None)
    for artifact in all_artifacts:
        if artifact.get("asset_id") and not artifact.get("version"):
            artifact["version"] = revision
    row = {"record_id": record_id, "title": title, "discipline": discipline, "category": category,
           "revision": revision, "pr": pr, "lifecycle": lifecycle, "approval": approval, "qa": qa,
           "production": production, "blocker": blocker or production.get("blocker"),
           "source_manifest": source_manifest, "artifacts": all_artifacts,
           "visible_artifacts": visible, "primary": primary,
           "presentation_artifact": presentation,
           "correction_links": correction_links or [],
           "visual_lock_evidence": visual_lock or qa.get("visual_lock") or qa.get("identity"),
           "auxiliary_count": max(0, len(artifacts) - len(visible)),
           "comparison": [_review_artifact(app, item) for item in (comparison or [])],
           "decision_scope": decision_scope, "owner_decision": None,
           "decision_required": bool(primary and primary.get("asset_id") and lifecycle == "candidate")}
    if not row["comparison"] and primary:
        primary_identity = (primary.get("sha256"), primary.get("path"))
        master = next((item for item in all_artifacts if item.get("role") == "master"
                      and (item.get("sha256"), item.get("path")) != primary_identity
                      and item.get("available")), None)
        if master:
            row["comparison"] = [master, primary]
    if primary and primary.get("asset_id"):
        matches = [item for item in app.decisions(asset_id=primary["asset_id"], limit=200)
                   if item.get("artifact_sha256") == primary.get("sha256")
                   and item.get("revision") == primary.get("version") and item.get("scope") == decision_scope]
        if matches:
            row["owner_decision"] = matches[0]["decision"]
            latest = matches[0]
            row["owner_decision"] = latest["decision"]
            row["deferred"] = latest["decision"] == "pending" and str(latest.get("justification", "")).startswith("REVIEW_LATER:")
            row["decision_required"] = latest["decision"] not in {"approved", "rejected"} and not row["deferred"]
        corrections = [item for item in app.corrections(asset_id=primary["asset_id"], limit=200)
                       if item.get("artifact_sha256") == primary.get("sha256")
                       and item.get("revision") == primary.get("version")]
        latest_correction = max(corrections, key=lambda item: (item.get("created_at", ""), item.get("id", 0)), default=None)
        latest_decision = matches[0] if matches else None
        if latest_correction and (not latest_decision or latest_correction.get("created_at", "") > latest_decision.get("created_at", "")):
            row["owner_decision"] = "correction_requested"
            row["correction_request_id"] = latest_correction["id"]
            row["correction_requested"] = True
            row["decision_required"] = False
            row["deferred"] = False
    row["visual_lock"] = _visual_lock(row)
    available = bool(primary and primary.get("available") and primary.get("asset_id")
                     and primary.get("sha256") and primary.get("version"))
    # Owner approval is gated by explicit specialist identity review and exact bytes.
    row["eligible_for_owner_decision"] = bool(row["decision_required"] and available and row["visual_lock"] == "PASS")
    row["decision_blocked_reason"] = (
        "Visual Lock de identidad falló; no se puede aprobar." if row["visual_lock"] == "FAIL" else
        "Falta la validación de identidad del especialista." if row["visual_lock"] == "NOT_VERIFIED" else
        "Archivo/revisión exacta no verificada." if row["decision_required"] and not available else None)
    blockers = []
    if production.get("blocked"):
        blockers.append(production.get("blocker") or "Integración técnica marcada como bloqueada.")
    if row["visual_lock"] == "FAIL":
        blockers.append("Visual Lock de identidad: FAIL.")
    elif row["visual_lock"] == "NOT_VERIFIED":
        blockers.append("Visual Lock de identidad: pendiente de especialista.")
    row["integration_blockers"] = blockers
    row["integration_blocked"] = bool(blockers)
    row["integration_pending"] = production.get("integrated") is False and not bool(blockers)
    # A preview or QA sheet can be opened, but is never an individual approval target.
    if primary and primary.get("role") in {"preview", "evidence"}:
        row["decision_required"] = False
    return row


def delivery_updates(app: Any) -> list[dict[str, Any]]:
    repo = app.review_root
    result: list[dict[str, Any]] = []
    try:
        portraits = json.loads((repo / "design/asset-manifest-raider-portraits.json").read_text(encoding="utf-8"))
        neutral = json.loads((repo / "design/npcs/rb05-a01-neutral-portraits-v001.json").read_text(encoding="utf-8"))
        for portrait in portraits.get("portraits", []):
            lock = portrait.get("visualLock")
            if portrait.get("id") != "tovan" or not isinstance(lock, dict) or lock.get("revision") != "v002":
                continue
            source = lock.get("source", {})
            candidate_artifacts = lock.get("artifacts", [])
            comparison = [{"artifact_id": "neutral-master", "role": "master", **source},
                          *[item for item in candidate_artifacts if item.get("role") == "portrait_expression_candidate"]]
            result.append(_make_delivery(app, record_id="RB01:tovan:curiosity:v002",
                title="Tovan · curiosidad contenida", discipline="RB01", category="expression",
                revision="v002", pr=75, lifecycle="candidate",
                approval={"state": "pending", "scope": "art", "authority": "RB01/propietario"},
                qa={"technical": lock.get("technicalIdentityQA", {}),
                    "perceptual": {"state": "not_verified", "scope": lock.get("technicalIdentityQA", {}).get("perceptualAt128", "Revisión perceptual pendiente")}},
                production={"blocked": True, "integrated": False, "blocker": "La legibilidad perceptual y la aprobación exacta siguen pendientes."},
                artifacts=candidate_artifacts, comparison=comparison,
                source_manifest="design/asset-manifest-raider-portraits.json", decision_scope="art"))
            determination = portrait.get("spriteFirst", {}).get("determinationCandidate")
            if isinstance(determination, dict) and isinstance(determination.get("artifacts"), list):
                source = determination.get("source", {})
                comparison = [{"artifact_id": "neutral-master", "role": "master", **source}]
                result.append(_make_delivery(app, record_id="RB01:tovan:determination:v001",
                    title="Tovan · determinación contenida", discipline="RB01", category="expression",
                    revision=determination.get("revision", "v001"), pr=81, lifecycle="candidate",
                    approval={"state": "pending", "scope": "art", "authority": "RB01/propietario"},
                    qa={"technical": determination.get("technicalIdentityQA", {}),
                        "perceptual": {"state": "not_verified", "scope": determination.get("technicalIdentityQA", {}).get("perceptual", "Revisión del propietario pendiente.")}},
                    production={"blocked": True, "integrated": False,
                        "blocker": "La expresión es sutil a 128 px; sigue pendiente de revisión del propietario y no está integrada."},
                    artifacts=determination["artifacts"], comparison=comparison,
                    source_manifest="design/asset-manifest-raider-portraits.json", decision_scope="art"))
        # The owner has already made exact-hash art decisions on the two neutral NPC masters.
        # Keep the identity/canon and discipline gates visible without asking for the same art decision again.
        for asset in neutral.get("assets", []):
            if asset.get("role") != "portrait_master_candidate" or not asset.get("portal_owner_review"):
                continue
            prior = asset["portal_owner_review"]
            row = _make_delivery(app, record_id=f"RB05:{asset.get('id')}:neutral-master:{asset.get('sha256')}",
                title=f"{asset.get('id')} · retrato neutral candidato", discipline="RB05", category="characters",
                revision=prior.get("artifact_revision", "PR #59"), pr=65, lifecycle="candidate",
                approval={"state": "owner_art_approved_exact_source_hash", "scope": "art"},
                qa={"perceptual": {"state": "not_verified"}},
                production={"blocked": True, "integrated": False,
                            "blocker": "La aprobación artística del maestro no confirma canon, revisión disciplinar ni integración."},
                artifacts=[asset], source_manifest="design/npcs/rb05-a01-neutral-portraits-v001.json",
                decision_scope="art")
            exact = prior.get("artifact_sha256") == asset.get("sha256") and prior.get("decision") == "approved"
            if exact:
                row["owner_decision"] = "approved · maestro exacto según manifiesto"
                row["decision_required"] = False
            result.append(row)
    except (OSError, ValueError, TypeError):
        pass
    try:
        pack = json.loads((repo / "design/studio/overrides/rb08-v001.json").read_text(encoding="utf-8"))
        for record in pack.get("records", []):
            if record.get("record_id") not in {"RB08:RB05-049:idle-light:v001", "RB08:Tovan:guard-local:v001"}:
                continue
            is_guard = record.get("record_id") == "RB08:Tovan:guard-local:v001"
            comparison = ([{"artifact_id": "tovan-v014-master", "role": "master",
                "path": "design/characters/ursak/bambu/tovan/sprites/base-v014.png",
                "sha256": "c30cf1ad89af3ac40840f33ed9e6998190f564789cedf879be9a54b96e0bf122",
                "dimensions": [96, 112], "mime": "image/png"}] if is_guard else [])
            result.append(_make_delivery(app, record_id=record["record_id"], title=record["title"],
                discipline=record["discipline"], category="animation" if is_guard else "creature_animation", revision=record["revision"],
                pr=82 if is_guard else 78, lifecycle=record["lifecycle"], approval=record.get("approval", {}), qa=record.get("qa", {}),
                production=record.get("production", {}), artifacts=record.get("artifacts", []),
                source_manifest="design/studio/overrides/rb08-v001.json", decision_scope="perceptual" if is_guard else "art",
                comparison=comparison, correction_links=record.get("correction_links") or []))
    except (OSError, ValueError, TypeError):
        pass
    try:
        expressions = json.loads((repo / "design/studio/overrides/rb05-a01-expressions-v001.json").read_text(encoding="utf-8"))
        masters = {item.get("id"): item for item in neutral.get("assets", [])
                   if isinstance(item, dict) and item.get("role") == "portrait_master_candidate"}
        for record in expressions.get("records", []):
            if record.get("category") != "portrait" or record.get("lifecycle") != "candidate":
                continue
            artifacts = record.get("artifacts", [])
            if artifacts and all(item.get("role") in {"evidence", "qa_preview", "manifest", "code"} for item in artifacts):
                continue
            dependency = (record.get("dependencies") or [{}])[0]
            master = masters.get(dependency.get("resource_id"))
            comparison = []
            if master:
                comparison.append({"artifact_id": "neutral-master", "role": "master", "path": master.get("path"),
                    "sha256": master.get("sha256"), "bytes": master.get("bytes"),
                    "dimensions": master.get("dimensions"), "mime": "image/png"})
            result.append(_make_delivery(app, record_id=record["record_id"], title=record["title"],
                discipline=record["discipline"], category="expression", revision=record["revision"], pr=80,
                lifecycle=record["lifecycle"], approval=record.get("approval", {}), qa=record.get("qa", {}),
                production=record.get("production", {}), artifacts=record.get("artifacts", []),
                source_manifest="design/studio/overrides/rb05-a01-expressions-v001.json",
                blocker=record.get("production", {}).get("blocker"), comparison=comparison, decision_scope="art",
                correction_links=record.get("correction_links") or []))
    except (OSError, ValueError, TypeError):
        pass
    try:
        env = json.loads((repo / "design/environments/rb02-mvp-ambient-anchors-v001.json").read_text(encoding="utf-8"))
        for slug, title, paths, scope in (
            ("posada-ambient", "Posada · lluvia, fuego y capas ambientales", "/posada/", "perceptual"),
            ("santuario-anchors", "Santuario · anclas de actividad", "/santuario/", "functional"),
        ):
            artifacts = [item for item in env.get("assets", []) if paths in str(item.get("path", ""))]
            result.append(_make_delivery(app, record_id=f"RB02:{slug}:v001", title=title,
                discipline="RB02", category="environment", revision="v001", pr=79,
                lifecycle=env.get("lifecycle", "candidate"), approval=env.get("approval", {}),
                qa=env.get("qa", {}), production=env.get("production", {}), artifacts=artifacts,
                source_manifest="design/environments/rb02-mvp-ambient-anchors-v001.json",
                blocker=env.get("production", {}).get("blocker"), decision_scope=scope))
    except (OSError, ValueError, TypeError):
        pass
    # Accept the normalized delivery exchange format from any discipline. A new
    # candidate can arrive by adding a record to an existing/new override manifest;
    # Studio does not need a PR-specific adapter in code. Old/historical packages
    # are kept in the source but excluded from the owner decision queue.
    existing = {row["record_id"] for row in result}
    overrides = repo / "design/studio/overrides"
    for path in sorted(overrides.glob("*.json")) if overrides.exists() else []:
        if path.name == "rb05-a01-expressions-v001.json":
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if payload.get("schema") != "nexus-studio-delivery-v001":
            continue
        for record in payload.get("records", []):
            record_id = record.get("record_id")
            if (not isinstance(record_id, str) or record_id in existing
                    or record.get("lifecycle") != "candidate"):
                continue
            artifacts = record.get("artifacts")
            if not isinstance(artifacts, list) or not artifacts:
                continue
            visible = [item for item in artifacts if item.get("role") in {
                "master", "pose", "sprite", "spritesheet", "animation", "map", "effect"}]
            if not visible:
                continue
            reference = next((ref for ref in record.get("references", [])
                              if ref.get("kind") == "pull_request"), {})
            try:
                pr = int(reference.get("locator"))
            except (TypeError, ValueError):
                pr = 0
            category = str(record.get("category", "functionality"))
            scope = str((record.get("approval") or {}).get("scope") or
                        (record.get("qa") or {}).get("perceptual", {}).get("scope") or "art")
            comparison = []
            dependency = next(iter(record.get("dependencies") or []), {})
            master_ref = dependency.get("master") if isinstance(dependency, dict) else None
            if isinstance(master_ref, dict):
                comparison.append({"role": "master", **master_ref})
            artifact_by_id = {item.get("artifact_id"): item for item in artifacts
                              if isinstance(item, dict) and item.get("artifact_id")}
            for artifact_id in record.get("comparison_artifact_ids", []):
                if artifact_id in artifact_by_id:
                    comparison.append(artifact_by_id[artifact_id])
            result.append(_make_delivery(app, record_id=record_id,
                title=str(record.get("title") or record_id),
                discipline=str(record.get("discipline") or "Sin disciplina confirmada"),
                category=category, revision=str(record.get("revision") or "Sin revisión"), pr=pr,
                lifecycle="candidate", approval=record.get("approval") or {}, qa=record.get("qa") or {},
                production=record.get("production") or {}, artifacts=artifacts,
                source_manifest=str(path.relative_to(repo)), decision_scope=scope,
                blocker=(record.get("production") or {}).get("blocker"), comparison=comparison,
                correction_links=record.get("correction_links") or [],
                visual_lock=record.get("visual_lock") or (record.get("qa") or {}).get("visual_lock"),
                presentation_artifact_id=record.get("presentation_artifact_id")))
            existing.add(record_id)
    merged_dates = _published_pr_dates(repo)
    for delivery in result:
        pr = delivery.get("pr")
        try:
            delivery["published_at"] = merged_dates.get(int(pr)) if pr else None
        except (TypeError, ValueError):
            delivery["published_at"] = None
        delivery["published_date_source"] = "git_merge_commit" if delivery["published_at"] else "not_recorded"
    # Each exact revision has one owner decision surface even across aliases.
    unique = {}
    for row in result:
        p = row["primary"] or {}
        key = (p["asset_id"], p["version"], p["sha256"]) if p.get("asset_id") else row["record_id"]
        if row.get("owner_decision") or not row.get("decision_required"):
            row["eligible_for_owner_decision"] = False
        if key not in unique:
            unique[key] = row
            row["exact_duplicate_records_suppressed"] = 0
        else:
            unique[key]["exact_duplicate_records_suppressed"] = unique[key].get("exact_duplicate_records_suppressed", 0) + 1
    return list(unique.values())


def correction_workboard(app: Any) -> dict[str, Any]:
    requests = app.corrections(limit=1000)
    with app.connect() as conn:
        events = [dict(row) for row in conn.execute("SELECT * FROM correction_status_events ORDER BY id").fetchall()]
    event_map: dict[int, list[dict[str, Any]]] = {}
    for event in events:
        event_map.setdefault(event["correction_id"], []).append(event)
    explicit_links: dict[int, list[dict[str, Any]]] = {}
    overrides = app.review_root / "design/studio/overrides"
    for manifest_path in sorted(overrides.glob("*.json")) if overrides.exists() else []:
        try:
            payload = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if payload.get("schema") != "nexus-studio-delivery-v001":
            continue
        for record in payload.get("records", []):
            artifacts = {item.get("artifact_id"): item for item in record.get("artifacts", [])
                         if isinstance(item, dict) and item.get("artifact_id")}
            for link in record.get("correction_links", []):
                if not isinstance(link, dict) or not isinstance(link.get("correction_id"), int):
                    continue
                target = artifacts.get(link.get("target_artifact_id"))
                if not target:
                    continue
                evidence = [_review_artifact(app, artifacts[key]) for key in link.get("evidence_artifact_ids", [])
                            if key in artifacts]
                explicit_links.setdefault(link["correction_id"], []).append({
                    "record_id": record.get("record_id"), "source": link.get("source", {}),
                    "target": _review_artifact(app, target), "comparison": evidence,
                    "status": link.get("status", "candidate")})
    for request in requests:
        request_type = request.get("request_type", "asset_correction")
        request["test_record"] = "prueba de navegador" in request.get("value", "").casefold() or (
            request_type == "asset_correction" and not request.get("source_path"))
        asset = app.asset_detail(request["asset_id"]) if request_type != "general" else None
        request["resource"] = asset
        request["category"] = request.get("category") or ((asset or {}).get("category"))
        path = request.get("source_path") or ""
        discipline = (asset or {}).get("discipline")
        if (request_type == "general" and request.get("id") == 9
                and request.get("category") == "characters"):
            request["responsibility"] = {"primary": "RB03", "supporting": [],
                "reason": "La solicitud #9 es una propuesta narrativa sobre historia antigua; permanece en backlog, sin encargo ni ejecución."}
        elif "ivar" in path.casefold() or "maela" in path.casefold():
            request["responsibility"] = {"primary": "RB05", "supporting": ["RB01"],
                "reason": "RB05 custodia identidad NPC y expresiones; RB01 apoya consistencia. Ruta inferida del recurso; no implica recepción del encargo."}
        elif "tovan" in path or "ursak" in path:
            is_portrait = "portrait" in path or "portraits" in path
            request["responsibility"] = {"primary": "RB08", "supporting": ["RB01"],
                "reason": "RB08 dirige movimiento y clips; RB01 conserva la custodia visual de Tovan. Ruta inferida; no implica recepción del encargo."}
            if is_portrait:
                request["responsibility"] = {"primary": "RB01", "supporting": ["RB08"],
                    "reason": "El recurso es un retrato de Tovan: RB01 custodia identidad; RB08 apoya cues de movimiento cuando corresponda."}
        elif discipline:
            request["responsibility"] = {"primary": discipline, "supporting": [],
                "reason": "Responsable propuesto por disciplina y recurso; todavía no asignado."}
        else:
            suggested, support, reason = _suggest_general_owner(request)
            request["responsibility"] = {"primary": suggested, "supporting": support,
                "reason": reason if suggested else
                          "Responsable no confirmado con la referencia persistida."}
        history = event_map.get(request["id"], [])
        latest = history[-1] if history else None
        request["state"] = latest["state"] if latest else "pending_assignment"
        request["state_label"] = STATES[request["state"]]
        if (latest and latest.get("state") in {"assigned", "in_progress", "ready_for_review"}
                and latest.get("responsible")):
            request["responsibility"] = {
                "primary": latest["responsible"], "supporting": [],
                "reason": f"Asignada a {latest['responsible']} el {latest['created_at']}; el estado no acredita inicio del trabajo."}
        request["status_history"] = [{key: value for key, value in item.items() if key != "principal"} for item in history]
        request["related_revisions"] = []
        request["comparison_artifacts"] = []
        for link in explicit_links.get(request["id"], []):
            source = link["source"]
            if (source.get("sha256") != request.get("artifact_sha256")
                    or source.get("revision") != request.get("revision")
                    or source.get("asset_id") != request.get("asset_id")
                    or (source.get("path") and source.get("path") != request.get("source_path"))
                    or not link["target"].get("available")):
                continue
            request["related_revisions"].append({key: link["target"].get(key) for key in
                ("asset_id", "label", "version", "sha256", "path", "url", "role", "available")})
            request["comparison_artifacts"].extend(link["comparison"])
            request["correction_link"] = {"record_id": link["record_id"], "status": link["status"],
                "source_revision": source.get("revision"), "source_sha256": source.get("sha256"),
                "target_revision": link["target"].get("version"), "target_sha256": link["target"].get("sha256")}
            # Project the outcome without rewriting the original request or ACK.
            target = link["target"]
            if not target.get("asset_id") or not target.get("version"):
                continue
            detail = app.asset_detail(target["asset_id"])
            if not detail or (detail["version"], detail["sha256"]) != (target["version"], target["sha256"]):
                continue
            request["received"] = True
            if detail.get("owner_correction_pending") or detail.get("owner_art_decision") == "rejected":
                request["state_label"] = "Recibida · nuevo ajuste solicitado"
            elif detail.get("visual_lock") == "PASS" and detail.get("owner_art_decision") == "approved":
                request.update(state="closed_by_approval", state_label=STATES["closed_by_approval"])
            elif detail.get("decision_required") and detail.get("visual_lock") == "PASS":
                request.update(state="ready_for_review", state_label=STATES["ready_for_review"])
            elif request["state"] != "closed_by_approval":
                request["state_label"] = "Recibida · pendiente de validación"

    # Group duplicate comments by the exact reviewed asset/revision/SHA. Keep
    # every SQLite row and full verbatim comment; this is a presentation group.
    groups: dict[tuple[str, str | None, str | None], list[dict[str, Any]]] = {}
    for request in requests:
        if request.get("request_type", "asset_correction") != "general" and request.get("source_path"):
            key = (request.get("asset_id", ""), request.get("revision"), request.get("artifact_sha256"))
            groups.setdefault(key, []).append(request)
    for key, members in groups.items():
        if len(members) < 2:
            continue
        ordered = sorted(members, key=lambda item: (item.get("created_at", ""), item["id"]))
        group_id = f"{key[0]}:{key[1]}:{key[2]}"
        comments = [{"id": item["id"], "value": item["value"], "created_at": item["created_at"],
                     "state": item["state"], "state_label": item["state_label"]} for item in ordered]
        for index, item in enumerate(ordered):
            item["correction_group"] = group_id
            item["group_member_ids"] = [member["id"] for member in ordered]
            item["group_comments"] = comments
            item["group_duplicate"] = index > 0
    safe_requests = []
    for item in requests:
        item["work_order"] = work_order_message(item)
        safe_requests.append({key: value for key, value in item.items() if key != "principal"})
    return {"requests": safe_requests,
            "real_count": sum(not item["test_record"] for item in requests),
            "test_history_count": sum(item["test_record"] for item in requests)}


def work_order_message(request: dict[str, Any]) -> str:
    responsible = request.get("responsibility", {})
    support = ", ".join(responsible.get("supporting", []))
    state = request.get("state", "pending_assignment")
    status_line = (f"Assignment routed to {responsible.get('primary')}; specialist receipt/execution not confirmed."
                   if state == "assigned" else
                   f"Current tracking state: {STATES.get(state, state)}.")
    return (f"NEXUS correction request #{request['id']} — {request.get('resource', {}).get('label') if request.get('resource') else request.get('asset_id')}\n"
            f"Responsible discipline: {responsible.get('primary') or 'unconfirmed'}"
            f"{f' · coordinate with {support}' if support else ''}. {status_line}\n"
            f"Resource: {request.get('source_path') or 'general request'}\nRevision: {request.get('revision') or 'not recorded'}\n"
            f"SHA-256: {request.get('artifact_sha256') or 'not recorded'}\nCreated: {request.get('created_at')}\n"
            f"Owner request (verbatim): {request.get('value')}\n"
            "Create a new version linked to this correction ID. Preserve the source master, record exact input master ID/revision/SHA and requested change, evaluate Visual Lock, and leave approval independent. Do not overwrite the source. Return the candidate and evidence through the NEXUS delivery manifest/PR. Do not mark work in progress until the assigned specialist confirms receipt and starts.")


def _suggest_general_owner(request: dict[str, Any]) -> tuple[str | None, list[str], str]:
    """Route owner observations by the concrete defect, not the generic gameplay label."""
    value = str(request.get("value") or "").split("\n\ncontext", 1)[0].casefold()
    category = str(request.get("category") or "").casefold()
    has = lambda *words: any(word in value for word in words)
    if request.get("request_type") == "general" and category == "characters" and request.get("id") == 9:
        return "RB03", [], "Propuesta de historia antigua: RB03 conserva el backlog narrativo."
    if has("observar hace ataque", "observar ataca", "observar inicia un ataque") or (has("observar") and has("ataque", "golpe", "daño", "dano")):
        return "RB06", ["RB07"], "Acción o resultado incorrecto: RB06 valida funcionalidad; RB07 apoya presentación."
    if has("no funciona", "resultado incorrecto", "eventos de ataque", "laboratorio de combate", "características con esta interacción", "caracteristicas con esta interaccion"):
        return "RB06", ["RB07"], "Comportamiento, eventos o estado de juego: RB06 valida la funcionalidad; RB07 apoya presentación."
    if has("no puedo entrar", "no puedo ir a la galería", "no puedo ir a la galeria"):
        return "RB11", ["RB07"], "Bloqueo del flujo navegable: RB11 corrige integración; RB07 apoya control e interacción."
    if has("lluvia", "fuego", "ambiente", "máscara", "mascara", "ancla", "anclas"):
        return "RB02", ["RB07"], "Defecto de escenario o ambiente: RB02 custodia el recurso; RB07 revisa composición."
    if has("primer texto", "tovan primero vio", "siguiente aparezca", "nuevo texto") and has("hilandera", "araña", "arana"):
        return "RB03", ["RB05", "RB07"], "Ajuste de secuencia narrativa/revelación: RB03 conserva continuidad; RB05/07 integran arte y escena."
    if has("es un pésimo mvp", "pésimo mvp", "pesimo mvp", "solicitudes de mejora en combate"):
        return "RB11", ["RB06", "RB07", "RB08", "RB04"], "Mejora transversal del encuentro: RB11 coordina una entrega jugable con las disciplinas funcionales, visuales y de efectos."
    if has("corrección visual no aplicada", "reincidencia"):
        return "RB07", ["RB11"], "Corrección de escena reiterada: RB07 revisa composición; RB11 comprueba que el arreglo llegue al build."
    if has("presentación", "presentacion", "imagen sobre el enemigo", "imagen de la hilandera", "imagen de hilandera", "revelación de la hilandera", "revelacion de la hilandera") and has("enemigo", "araña", "arana", "hilandera"):
        return "RB05", ["RB04", "RB07"], "Arte de presentación de criatura: RB05 custodia; RB04/RB07 apoyan efectos y composición."
    if has("recuadro oscuro", "dentro del cuadro", "fuera del cuadro", "espacio entre", "espacio vacío", "espacio vacio", "botón es grande", "boton es grande", "botón de leer", "boton de leer", "distribución de los botones", "distribucion de los botones", "a la izquierda del texto", "a la derecha del texto", "logos encerrados", "perfil según", "perfil segun", "según quien hable", "segun quien hable", "cuerpo entero", "cuadro negro", "toda la pantalla", "se corta con el botón", "se corta con el boton", "tamaño de letra", "letra es grande", "ubicación de maela", "ubicacion de maela"):
        return "RB07", ["RB11"], "Composición de diálogo/escena o control: RB07 custodia layout; RB11 integra y verifica interfaz."
    if has("g01", "partícula", "particula", "skill", "habilidad", "poder", "efecto", "barrera", "magia") and not has("no tiene casi ninguna animación", "animaciones por sprite", "falta animación", "falta animacion"):
        return "RB04", ["RB06"], "Presentación o binding de habilidad/efecto: RB04 custodia; RB06 valida el evento funcional."
    if has("camin", "animaci", "pose", "esquivar", "defender", "ataque", "atacar", "retirada", "movimiento", "sprites"):
        if has("hilandera", "araña", "arana", "bestia", "enemigo"):
            return "RB08", ["RB05"], "Acción corporal/continuidad: RB08 dirige movimiento; RB05 custodia criatura."
        return "RB08", ["RB01"], "Movimiento o animación: RB08 dirige secuencia; RB01 custodia identidad del Raider."
    if has("raider") and has("npc") and has("expresi"):
        return "RB01", ["RB05"], "Expresiones de Raider y NPC: RB01 custodia al Raider; RB05 entrega cues NPC."
    if has("ivar", "maela", "npc", "nutria") and has("retrato", "expresi", "rostro", "cara", "reconocimiento", "incertidumbre", "dimensiones", "aparece"):
        return "RB05", ["RB01"], "Corrección de identidad/expresión NPC: RB05 custodia; RB01 apoya coherencia."
    if has("historia", "diálogo", "dialogo", "narrativa", "consentimiento", "recuerdo", "crónica", "cronica", "pista", "desenlace"):
        return "RB03", ["RB06"], "Continuidad o consecuencia narrativa: RB03 custodia; RB06 valida estado persistido."
    if has("perfil", "retrato", "expresi", "rostro", "cara") and has("tovan", "raider"):
        return "RB01", ["RB07"], "Corrección de retrato del Raider: RB01 custodia identidad; RB07 integra composición."
    if has("scroll", "perfil", "distribución", "distribucion", "pantalla", "tamaño", "tamano", "leer", "entrada", "fade", "a la derecha del texto", "a la izquierda del texto"):
        return "RB07", ["RB11"], "Composición, lectura o controles: RB07 custodia layout; RB11 integra y verifica interfaz."
    if has("combate", "golpe", "daño", "dano", "observar", "resolver", "resultado", "elegibilidad", "autonomía", "autonomia", "laboratorio"):
        return "RB06", ["RB07"], "Regla/resultado de juego: RB06 conserva autoridad funcional; RB07 apoya presentación."
    return "RB11", [], "Defecto de integración general: RB11 coordina la corrección y conserva contratos existentes."


def review_center_data(app: Any) -> dict[str, Any]:
    workboard = correction_workboard(app)
    deliveries = delivery_updates(app)
    test_ids = {row["id"] for row in workboard["requests"] if row["test_record"]}
    history = app.review_projection([{**row, "kind": "owner_decision",
        "value": f"{row.get('decision')} · {row.get('scope')} · {row.get('justification')}"}
        for row in app.decisions(limit=1000)])
    review_events = app.review_events(limit=1000)
    for row in review_events:
        if "browser persistence verification" in row.get("value", "").casefold():
            row["test_record"] = True
    history.extend(app.review_projection(review_events))
    history.extend(app.review_projection([{**row, "kind": "correction_request", "test_record": row["id"] in test_ids}
        for row in app.corrections(limit=1000)]))
    with app.connect() as conn:
        status_events = [dict(row) for row in conn.execute(
            "SELECT * FROM correction_status_events ORDER BY id DESC LIMIT 1000").fetchall()]
    history.extend(app.review_projection([{**row, "asset_id": f"correction:{row['correction_id']}",
        "kind": "correction_status", "value": f"{STATES.get(row['state'], row['state'])} · {row['note']}"}
        for row in status_events]))
    history.sort(key=lambda row: (row.get("created_at", ""), row.get("id", 0)), reverse=True)
    requests = workboard["requests"]
    groups = [r for r in requests if not r["test_record"] and not r.get("group_duplicate")]
    def identity(item):
        return tuple(item.get(k) for k in ("asset_id", "version", "sha256"))
    ready = {identity(r["related_revisions"][0]) for r in groups
             if r.get("correction_link") and r["state"] == "ready_for_review"}
    for row in deliveries:
        row["ready_correction"] = identity(row.get("primary") or {}) in ready
    pending = sum(bool(row["eligible_for_owner_decision"] and not row["ready_correction"]) for row in deliveries)
    # Keep previewability distinct from complete receipt. A delivery with its main
    # image locally available may still be missing comparison/source/QA files.
    deliveries_with_preview = sum(any(item.get("available") for item in row.get("visible_artifacts", []))
                                  for row in deliveries)
    artifact_rows = [item for row in deliveries for item in row.get("artifacts", [])]
    artifact_available = sum(bool(item.get("available")) for item in artifact_rows)
    artifact_missing = len(artifact_rows) - artifact_available
    complete_receipts = sum(bool(row.get("artifacts")) and all(
        item.get("available") for item in row.get("artifacts", [])) for row in deliveries)
    incomplete_receipts = len(deliveries) - complete_receipts
    exact_duplicates = sum(int(row.get("exact_duplicate_records_suppressed", 0)) for row in deliveries)
    return {"sync": app.sync_status(), "corrections": requests, "deliveries": deliveries,
        "history": [row for row in history if not row.get("test_record")],
        "history_test_records_excluded": sum(bool(row.get("test_record")) for row in history),
        "counts": {"corrections_real": workboard["real_count"], "corrections_test_history": workboard["test_history_count"],
                   "corrections_pending": sum(row["state"] == "pending_assignment" and not row["test_record"] for row in groups),
                   "corrections_active": sum(row["state"] in {"assigned", "in_progress"} and not row["test_record"] for row in groups),
                   "corrections_blocked": sum(row["state"] == "blocked" and not row["test_record"] for row in groups),
                   "corrections_ready": sum(row["state"] == "ready_for_review" and not row["test_record"] for row in groups),
                   "deliveries": len(deliveries),
                   # Compatibility receipt fields retain receipt semantics;
                   # visual previewability has its own explicit counter.
                   "deliveries_available": complete_receipts,
                   "deliveries_pending_receipt": incomplete_receipts,
                   "deliveries_with_preview": deliveries_with_preview,
                   "deliveries_complete_receipt": complete_receipts,
                   "deliveries_incomplete_receipt": incomplete_receipts,
                   "delivery_artifacts_total": len(artifact_rows),
                   "delivery_artifacts_available": artifact_available,
                   "delivery_artifacts_missing": artifact_missing,
                   "deliveries_exact_duplicates_suppressed": exact_duplicates,
                   "approvals_pending": pending}}


def record_status(app: Any, data: dict[str, Any], principal: str, *, verified_custodian_receipt: bool = False) -> dict[str, Any]:
    correction_id, state = data.get("correction_id"), data.get("state")
    if not isinstance(correction_id, int) or state not in STATES:
        raise ValueError("Solicitud o estado inválido.")
    note = data.get("note", "")
    if not isinstance(note, str) or not note.strip() or len(note.strip()) > 4000:
        raise ValueError("El seguimiento requiere una nota de 1 a 4000 caracteres.")
    with app.connect() as conn:
        conn.execute("BEGIN IMMEDIATE")
        original = conn.execute("SELECT * FROM correction_requests WHERE id=?", (correction_id,)).fetchone()
        if not original:
            raise LookupError("Solicitud de corrección no encontrada.")
        previous = conn.execute("SELECT state FROM correction_status_events WHERE correction_id=? ORDER BY id DESC LIMIT 1",
                                (correction_id,)).fetchone()
        current = previous[0] if previous else "pending_assignment"
        direct_verified_start = (verified_custodian_receipt and current == "pending_assignment"
                                 and state == "in_progress")
        if state not in TRANSITIONS[current] and not direct_verified_start:
            raise ValueError(f"Transición no permitida desde {STATES[current]}.")
        responsible = data.get("responsible")
        if state in {"assigned", "in_progress"} and responsible not in {"RB01","RB02","RB03","RB04","RB05","RB06","RB07","RB08","RB10","RB11"}:
            raise ValueError("Indica la disciplina que realmente aceptó o inició el encargo.")
        linked_id, linked_revision, linked_sha = data.get("linked_asset_id"), data.get("linked_revision"), data.get("linked_sha256")
        evidence = data.get("evidence_reference")
        if state == "ready_for_review":
            asset = app.asset(linked_id) if isinstance(linked_id, str) else None
            if not asset or linked_revision != asset.get("version") or linked_sha != asset.get("sha256"):
                raise ValueError("Lista para revisar requiere vincular la revisión nueva y su SHA exactos del catálogo.")
            if not isinstance(evidence, str) or not evidence.strip():
                raise ValueError("La nueva revisión requiere referencia a PR o manifiesto.")
        if state == "closed_by_approval":
            if current != "ready_for_review" or not linked_id or not linked_sha:
                raise ValueError("Primero vincula una revisión y registra su aprobación exacta.")
            approved = conn.execute("SELECT 1 FROM review_decisions WHERE asset_id=? AND artifact_sha256=? AND revision=? AND decision='approved' AND scope IN ('art','perceptual','narrative','functional') LIMIT 1",
                                    (linked_id, linked_sha, linked_revision)).fetchone()
            if not approved:
                raise ValueError("No existe aprobación para el ID, revisión y SHA vinculados.")
        conn.execute("INSERT INTO correction_status_events(correction_id,state,responsible,note,linked_asset_id,linked_revision,linked_sha256,evidence_reference,principal,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)",
                     (correction_id, state, responsible, note.strip(), linked_id, linked_revision, linked_sha,
                      evidence.strip() if isinstance(evidence, str) and evidence.strip() else None, principal,
                      app.utc_now() if hasattr(app, "utc_now") else __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(timespec="seconds")))
    return {"saved": True, "correction_id": correction_id, "state": state}
