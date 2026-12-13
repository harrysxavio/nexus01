"""Visual collection projection over the normalized catalog and existing review ledger."""
from __future__ import annotations

import json
import re
import subprocess
import threading
import time
from collections import defaultdict
from pathlib import PurePosixPath
from typing import Any

SECTIONS = [
    {"id": "raiders", "label": "Raiders", "description": "Personajes jugables y sus recursos gráficos.", "discipline": "RB01"},
    {"id": "npcs", "label": "NPC", "description": "Retratos y poses de personajes de historia.", "discipline": "RB01"},
    {"id": "bestiary", "label": "Bestiario", "description": "Criaturas y enemigos con recursos disponibles.", "discipline": "RB05"},
    {"id": "skills", "label": "Libro de habilidades", "description": "Poderes, dones y técnicas con estado funcional explícito.", "discipline": "RB04"},
    {"id": "animations", "label": "Animaciones", "description": "Clips reales agrupados por personaje o criatura.", "discipline": "RB08"},
    {"id": "scenes", "label": "Escenarios", "description": "Mapas, cámaras y ambientes recibidos.", "discipline": "RB02"},
    {"id": "equipment", "label": "Equipamiento", "description": "Objetos y equipo cuando existe arte verificable.", "discipline": None},
]
SECTION_BY_ID = {item["id"]: item for item in SECTIONS}
AUX_MARKERS = ("/qa/", "/evidence/", "/masks/", "/mask", "/atlases/", "/manifest")
EQUIPMENT_MARKERS = ("/equipment/", "/equipamiento/", "/objects/", "/items/", "/weapons/", "/gear/")
VISUAL_ROLES = {"animation", "effect", "map", "master", "pose", "portrait_expression_candidate",
                "portrait_master_candidate", "sprite", "spritesheet"}

_pr_cache: dict[int, dict[str, Any]] = {}
_pr_cache_at = 0.0
_pr_cache_lock = threading.Lock()


def _pull_requests() -> dict[int, dict[str, Any]]:
    """Read public PR dates through the existing gh login; cache briefly and fail closed."""
    global _pr_cache, _pr_cache_at
    if time.monotonic() - _pr_cache_at < 3600:
        return _pr_cache
    with _pr_cache_lock:
        if time.monotonic() - _pr_cache_at < 3600:
            return _pr_cache
        try:
            proc = subprocess.run(
                ["gh", "pr", "list", "--repo", "harrysxavio/nexus01", "--state", "all",
                 "--limit", "200", "--json", "number,createdAt,mergedAt,title,url"],
                capture_output=True, text=True, timeout=8, check=True,
            )
            rows = json.loads(proc.stdout)
            _pr_cache = {int(row["number"]): row for row in rows if isinstance(row, dict) and row.get("number")}
        except (OSError, subprocess.SubprocessError, ValueError, TypeError, KeyError):
            _pr_cache = {}
        _pr_cache_at = time.monotonic()
    return _pr_cache


def _section_for(asset: dict[str, Any]) -> str | None:
    if asset.get("resource_type") != "image":
        return None
    path = "/" + str(asset.get("source_path") or "").casefold().strip("/") + "/"
    discipline = str(asset.get("discipline") or "")
    if any(marker in path for marker in EQUIPMENT_MARKERS):
        return "equipment"
    if path.startswith("/design/npcs/"):
        return "npcs"
    if path.startswith("/design/enemies/") or discipline == "RB05":
        return "bestiary"
    if path.startswith("/design/effects/") or discipline == "RB04":
        return "skills"
    if path.startswith("/design/maps/") or path.startswith("/design/environments/") or discipline == "RB02":
        return "scenes"
    if path.startswith("/design/characters/") or discipline == "RB01":
        return "raiders"
    suffix = PurePosixPath(str(asset.get("source_path") or "")).suffix.casefold()
    if suffix == ".gif" or int(asset.get("frame_count") or 0) > 1 or "/animations/" in path:
        return "animations"
    return None


def _is_auxiliary(asset: dict[str, Any]) -> bool:
    path = "/" + str(asset.get("source_path") or "").casefold().strip("/") + "/"
    label = str(asset.get("label") or asset.get("name") or "").casefold()
    return any(marker in path for marker in ("/masks/", "/mask", "/atlases/", "/manifest")) or any(
        marker in label for marker in ("qa sheet", "review sheet", "comparison", "portrait review", "mask", "atlas", "overlay", "evidence", "metadata")
    )


def _decisions(app: Any) -> tuple[dict[tuple[str, str, str, str], dict[str, Any]], dict[tuple[str, str, str], dict[str, Any]]]:
    by_artifact: dict[tuple[str, str, str, str], dict[str, Any]] = {}
    corrections: dict[tuple[str, str, str], dict[str, Any]] = {}
    with app.connect() as conn:
        for row in conn.execute("SELECT asset_id,source_path,artifact_sha256,revision,decision,scope,created_at FROM review_decisions ORDER BY id"):
            if row["source_path"] and row["artifact_sha256"]:
                by_artifact[(row["asset_id"], row["revision"], row["artifact_sha256"], row["scope"])] = dict(row)
        for row in conn.execute("SELECT id,asset_id,source_path,artifact_sha256,revision,created_at,value FROM correction_requests WHERE request_type!='general' ORDER BY id"):
            if row["source_path"] and row["artifact_sha256"]:
                corrections[(row["asset_id"], row["revision"], row["artifact_sha256"])] = dict(row)
    return by_artifact, corrections


def _approval(asset: dict[str, Any], decisions: dict, corrections: dict, scope: str = "art") -> tuple[str, dict[str, Any] | None, dict[str, Any] | None]:
    key = (asset.get("id"), asset.get("version"), asset.get("sha256"))
    decision, correction = decisions.get((*key, scope)), corrections.get(key)
    if correction and (not decision or correction.get("created_at", "") > decision.get("created_at", "")):
        return "Corrección solicitada", decision, correction
    if decision:
        return {"approved": "Aprobado · propietario", "rejected": "Rechazado · propietario",
                "pending": "Revisar después", "candidate": "Candidato"}.get(decision.get("decision"), "En revisión"), decision, correction
    source = str(asset.get("status") or "Sin clasificación confirmada")
    return source, None, correction


def _in_visual_view(record: dict[str, Any], view: str) -> bool:
    state = str(record.get("collection_state") or "")
    if view == "approved":
        return (state.startswith("Aprobado") and record.get("visual_lock") == "PASS"
                and bool(record.get("preview_available")))
    if view == "corrections":
        return state.startswith("Corrección solicitada")
    if view == "candidates":
        return (state.startswith(("Candidato", "En revisión", "Bloqueado", "Revisar después", "Aprobado"))
                and not _in_visual_view(record, "approved")
                and not state.startswith("Corrección solicitada")
                and record.get("source_status") not in {"Histórico", "Obsoleto", "Rechazado"})
    return view == "all"


def _human_entity(asset: dict[str, Any], section: str) -> tuple[str, str]:
    entity = str(asset.get("entity") or "").strip()
    if entity:
        return entity.casefold(), entity
    text = " ".join((str(asset.get("label") or ""), str(asset.get("name") or ""), str(asset.get("source_path") or ""))).casefold()
    for name in ("tovan", "maela", "ivar", "centinela", "capitán", "capitan", "acechador"):
        if name in text:
            return name, name.title()
    parts = [part for part in PurePosixPath(str(asset.get("source_path") or "")).parts if part not in {"design", "characters", "npcs", "enemies", "maps", "environments"}]
    folder = parts[0] if parts else str(asset.get("label") or asset.get("name") or "Recurso")
    if folder in {"qa", "reference", "sources", "portraits", "sprites", "previews", "animations"} and len(parts) > 1:
        folder = parts[1]
    friendly = re.sub(r"[-_]+", " ", folder).strip().title() or "Recurso sin identidad confirmada"
    return folder.casefold(), friendly


def _resource_role(asset: dict[str, Any]) -> str:
    path = str(asset.get("source_path") or "").casefold()
    name = str(asset.get("name") or "").casefold()
    if path.endswith(".gif") or int(asset.get("frame_count") or 0) > 1:
        return "Animación"
    if "portrait" in path or "retrato" in path:
        return "Retrato"
    if "expression" in path or "expresion" in path:
        return "Expresión"
    if "turnaround" in path or "view" in path or "vista" in path:
        return "Vistas"
    if "pose" in path or "postura" in path:
        return "Pose"
    if any(marker in path for marker in EQUIPMENT_MARKERS):
        return "Equipamiento"
    return "Arte relacionado"


def collection_data(app: Any, *, section: str | None = None, view: str = "approved",
                    page: int = 1, page_size: int = 12,
                    include_recent: bool = False) -> dict[str, Any]:
    """Return a small page of logical visual resources; archive remains source of all files."""
    if view not in {"approved", "candidates", "corrections", "all"}:
        raise ValueError("Vista de colección inválida.")
    page_size = max(1, min(int(page_size), 24))
    page = max(1, int(page))
    catalog_assets = [asset for asset in app.assets() if asset.get("resource_type") == "image"]
    decisions, corrections = _decisions(app)
    closed = set()
    if corrections:
        from review_center import correction_workboard
        closed = {r["id"] for r in correction_workboard(app)["requests"]
                  if r.get("state") == "closed_by_approval"}
    originals = {(a.get("sha256"), a.get("version")) for a in catalog_assets
                 if a.get("source")=="drive" and a.get("sha256")}
    # Warm the application's exact Visual Lock cache once. The same projection
    # is then reused by asset details and owner controls during this process.
    try:
        app.visual_decision_gate(catalog_assets[0] if catalog_assets else {})
    except (AttributeError, OSError, ValueError, RuntimeError, KeyError, TypeError):
        pass
    classified: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for asset in catalog_assets:
        if _is_auxiliary(asset):
            continue
        category = _section_for(asset)
        categories = [category] if category else []
        suffix = PurePosixPath(str(asset.get("source_path") or "")).suffix.casefold()
        if (suffix == ".gif" or int(asset.get("frame_count") or 0) > 1 or "/animations/" in str(asset.get("source_path") or "").casefold()) and "animations" not in categories:
            categories.append("animations")
        if categories:
            try:
                gate = app.visual_decision_gate(asset)
            except (AttributeError, OSError, ValueError, RuntimeError, KeyError, TypeError):
                gate = {}
            state, decision, correction = _approval(asset, decisions, corrections, gate.get("scope", "art"))
            if correction and correction["id"] in closed:
                state = "Histórico"
            if (asset.get("source")=="package" and (asset.get("sha256"),asset.get("version")) in originals
                    and not correction and not decision):
                continue
            available = bool(app.resource_path(asset))
            for selected_category in categories:
                classified[selected_category].append({**asset, "collection_state": state,
                                         "visual_lock": gate.get("visual_lock") or "NOT_VERIFIED",
                                         "decision_eligible": bool(gate.get("primary") and gate.get("visual_lock") == "PASS" and gate.get("available") and not decision and not correction and state in {"Candidato","En revisión"}),
                                         "decision_blocker": gate.get("blocker"),
                                         "preview_available": available,
                                         "decision_revision": decision.get("revision") if decision else None,
                                         "decision_scope": gate.get("scope", "art"),
                                         "decision_at": decision.get("created_at") if decision else None,
                                         "correction_id": correction.get("id") if correction else None,
                                         "correction_at": correction.get("created_at") if correction else None})

    # Collapse byte-identical aliases for one logical identity/revision/role,
    # preferring the exact row with an owner decision or an active correction.
    for category, rows in tuple(classified.items()):
        unique: dict[tuple[str, str, str, str], dict[str, Any]] = {}
        rank = {"Aprobado · propietario": 4, "Aprobado": 3, "Corrección solicitada": 5,
                "Candidato": 1, "En revisión": 1, "Bloqueado": 0}
        for row in rows:
            entity_key, _ = _human_entity(row, category)
            key = (entity_key, str(row.get("version") or ""), _resource_role(row), str(row.get("sha256") or ""))
            current = unique.get(key)
            if current is None or rank.get(row.get("collection_state"), 0) > rank.get(current.get("collection_state"), 0):
                unique[key] = row
        classified[category] = list(unique.values())

    counts = {}
    section_previews: dict[str, dict[str, Any] | None] = {}
    for item in SECTIONS:
        records = classified.get(item["id"], [])
        approved = [r for r in records if _in_visual_view(r, "approved")]
        candidates = [r for r in records if _in_visual_view(r, "candidates")]
        correction_rows = [r for r in records if _in_visual_view(r, "corrections")]
        source_pool = approved or candidates
        preview_row = next((r for r in source_pool if app.resource_path(r)), None)
        section_previews[item["id"]] = _safe_preview(app, preview_row) if preview_row else None
        counts[item["id"]] = {
            "resource_count": len(records),
            "approved_resources": len(approved),
            "candidate_resources": len(candidates),
            "correction_resources": len(correction_rows),
            "approved_identities": len({_human_entity(r, item["id"])[0] for r in approved}),
            "candidate_identities": len({_human_entity(r, item["id"])[0] for r in candidates}),
            "preview_available": bool(approved or candidates),
        }
    if section is None:
        try:
            selection = json.loads((app.review_root / "design/effects/skill-selection-v032.json").read_text(encoding="utf-8"))
            family_count = len(selection.get("catalog", []))
        except (OSError, ValueError, TypeError):
            family_count = 0
        counts["skills"].update({"resource_count": family_count, "approved_resources": 0,
                                 "candidate_resources": family_count, "correction_resources": 0,
                                 "approved_identities": 0, "candidate_identities": 0})
        section_previews["skills"] = _safe_preview(app, next((a for a in catalog_assets
            if a.get("source") == "drive" and a.get("name") == "G01.gif" and app.resource_path(a)),None))
        return {"schema": "nexus-studio-visual-collection-v001", "sections": SECTIONS,
                "counts": counts, "previews": section_previews, "view": view,
                "recent": recent_deliveries(app, limit=12) if include_recent else []}
    if section not in SECTION_BY_ID:
        raise ValueError("Sección de colección desconocida.")
    if section == "skills":
        return {"schema": "nexus-studio-visual-collection-v001", "section": SECTION_BY_ID[section],
                "view": view, "groups": [], "total": 0, "page": 1, "pages": 1,
                "skillbook": _skillbook(app)}

    records = [r for r in classified.get(section, []) if _in_visual_view(r, view)]
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    labels: dict[str, str] = {}
    for asset in records:
        key, label = _human_entity(asset, section)
        groups[key].append(asset)
        labels.setdefault(key, label)
    logical_groups = []
    for key, items in groups.items():
        items.sort(key=lambda r: (str(r.get("version") or ""), str(r.get("label") or "")), reverse=True)
        primary = next((r for r in items if _resource_role(r) in {"Retrato", "Animación"}), items[0])
        preview = _safe_preview(app, primary)
        fields = {k: primary.get(k) for k in ("entity", "race", "caste") if primary.get(k)}
        logical_groups.append({"key": key, "label": labels[key], "fields": fields,
                               "resource_count": len(items), "preview": preview,
                               "resources": [_safe_resource(app, row) for row in items[:8]],
                               "remaining_resources": max(0, len(items) - 8),
                               "states": sorted({r["collection_state"] for r in items})})
    logical_groups.sort(key=lambda row: row["label"].casefold())
    total = len(logical_groups)
    start = (page - 1) * page_size
    return {"schema": "nexus-studio-visual-collection-v001", "section": SECTION_BY_ID[section],
            "view": view, "groups": logical_groups[start:start + page_size], "total": total,
            "resource_total": len(records), "page": page, "page_size": page_size,
            "pages": max(1, (total + page_size - 1) // page_size), "counts": counts[section]}


def _safe_resource(app: Any, row: dict[str, Any]) -> dict[str, Any]:
    item = app.asset_detail(row["id"]) or {}
    digest = str(row.get("sha256") or "")
    revision = str(row.get("version") or "s/revisión")
    owner_decision = item.get("owner_art_decision")
    if item.get("owner_correction_pending") or str(row.get("collection_state") or "").startswith("Corrección solicitada"):
        approval_label = "Corrección solicitada"
    elif owner_decision == "approved":
        approval_label = "Arte revisado por el propietario"
    elif owner_decision == "rejected":
        approval_label = "Rechazado por el propietario"
    elif owner_decision == "pending":
        approval_label = "Revisar después"
    else:
        source_state = str(row.get("status") or "").casefold()
        approval_label = ("Pendiente de revisión" if source_state in {"candidato", "candidate"} else
                          "Aprobación fuente registrada" if source_state in {"aprobado", "approved"} else
                          "En revisión" if source_state in {"en revisión", "in review"} else
                          "Estado por confirmar")
    return {"id": row.get("id"), "label": row.get("label") or row.get("name"),
            "version": row.get("version"), "role": _resource_role(row),
            "state": row.get("collection_state"), "decision_revision": row.get("decision_revision"), "decision_scope": row.get("decision_scope") or "art",
            "correction_id": row.get("correction_id"), "url": item.get("url"),
            "thumbnail_url": item.get("thumbnail_url"), "frame_urls": item.get("frame_urls", []),
            "frame_count": row.get("frame_count"), "width_px": row.get("width_px"),
            "height_px": row.get("height_px"), "preview_available": bool(app.resource_path(row)),
            "short_id": f"{str(row.get('id') or digest)[:8]}-{re.sub(r'[^a-z0-9]+', '', revision.casefold())[-8:] or 'rev'}",
            "vigency": "Vigente" if str(row.get("collection_state") or "").startswith("Aprobado") and row.get("visual_lock") == "PASS" else "Candidato",
            "owner_decision": item.get("owner_art_decision"), "owner_art_decision": item.get("owner_art_decision"),
            "approval_label": approval_label,
            "owner_correction_pending": bool(item.get("owner_correction_pending")),
            "source_status": row.get("status"), "sha256": digest,
            "decision_required": bool(item.get("decision_required") and row.get("decision_eligible")), "resource_type": "image",
            "visual_lock": row.get("visual_lock"), "decision_blocker": row.get("decision_blocker"),
            "owner_status": row.get("collection_state"), "name": row.get("name")}


def _safe_preview(app: Any, row: dict[str, Any]) -> dict[str, Any] | None:
    resource = _safe_resource(app, row) if row else {}
    return resource if resource.get("preview_available") else None


def _skillbook(app: Any) -> dict[str, Any]:
    try:
        effects = app.effects_manifest()
    except (OSError, RuntimeError, ValueError):
        # The skill book can still report the official RB04 families without
        # pretending their unreceived binary VFX are available.
        effects = {"families": []}
    selection_path = app.review_root / "design/effects/skill-selection-v032.json"
    try:
        selection = json.loads(selection_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        selection = {"catalog": []}
    catalog = {item.get("id"): item for item in selection.get("catalog", []) if item.get("id")}
    mvp = app.mvp_manifest()
    g01_functional = bool(mvp.get("g01_available"))
    families = []
    available_families = {str(family.get("skill_id") or ""): family
                          for family in effects.get("families", [])}
    family_ids = list(dict.fromkeys([*available_families, *[str(item.get("id") or "") for item in selection.get("catalog", [])]]))
    for ident in family_ids:
        family = available_families.get(ident, {"skill_id": ident, "name": ident,
                                               "description": "", "gif": None, "atlas": None,
                                               "runtime_state": "Solo revisión gráfica; no funcional en juego"})
        if not ident:
            continue
        selection_item = catalog.get(ident, {})
        owner = selection_item.get("owner")
        owner_label = {"guide": "Poder del Guía", "raider_gift": "Don individual del Raider",
                       "raider_technique": "Técnica del Raider"}.get(owner)
        runtime = "Solo revisión gráfica; no funcional en juego"
        if ident == "G01" and g01_functional:
            runtime = "Funcional en el laboratorio A20; sujeto a sus condiciones y persistencia RM09"
        families.append({**family, "owner_type": owner, "owner_label": owner_label or "Tipo no confirmado",
                         "runtime_whitelisted": bool(selection_item.get("runtime_whitelist")),
                         "runtime_display": runtime,
                         "runtime_state": runtime,
                         "art_state": family.get("art_approval") or family.get("status") or
                                     selection_item.get("visual_review") or "Recursos visuales pendientes de recepción"})
    return {"revision": selection.get("revision"), "state": selection.get("status"),
            "live_opportunity_count": selection.get("live_opportunity_count"),
            "live_authorized_count": selection.get("live_authorized_count"),
            "families": families}


def creative_metrics(app: Any) -> dict[str, Any]:
    """Sanitized counts for the existing studio-state operational projection."""
    data = collection_data(app, include_recent=False)
    dimensional_audit = {"state": "NOT_VERIFIED", "reason": "Aún no existe auditoría material bajo el contrato dimensional."}
    try:
        report = json.loads((app.state_dir / "dimensional-audit.json").read_text(encoding="utf-8"))
        dimensional_audit = {"state": dimensional_gate_state(report.get("counts", {})),
                             "contract": report.get("contract"), "record_count": report.get("record_count"),
                             "image_count": report.get("image_count"), "counts": report.get("counts"),
                             "generated_at": report.get("generated_at")}
    except (OSError, ValueError, TypeError):
        pass
    try:
        skill_selection = json.loads((app.review_root / "design/effects/skill-selection-v032.json").read_text(encoding="utf-8"))
        live_authorized = int(skill_selection.get("live_authorized_count", 0))
    except (OSError, ValueError, TypeError):
        live_authorized = None
    return {"as_of_commit": app.build_id, "resource_counts": {
        key: {name: value[name] for name in ("approved_resources", "candidate_resources", "approved_identities", "candidate_identities")}
        for key, value in data["counts"].items()},
        "skill_families": 21, "skill_groups": {"guide": 7, "raider_gifts": 8, "raider_techniques": 6},
        "skill_authorized_live_opportunities": live_authorized,
        "dimensional_audit": dimensional_audit,
        "production_period": {"state": "NOT_VERIFIED",
                              "reason": "El catálogo normalizado no contiene una fecha creativa por recurso; no se usa la fecha de recopia/sincronización."},
        "note": "Counts use exact catalog/ledger evidence; technical and unclassified assets remain in Archivo técnico."}


def dimensional_gate_state(counts: dict[str, Any]) -> str:
    if int(counts.get("FAIL", 0)) > 0:
        return "FAIL"
    if int(counts.get("NOT_VERIFIED", 0)) > 0:
        return "NOT_VERIFIED"
    return "PASS"


def recent_deliveries(app: Any, *, limit: int = 12) -> list[dict[str, Any]]:
    from review_center import delivery_updates
    pr_dates = _pull_requests()
    result = []
    for row in delivery_updates(app):
        primary = row.get("primary") or {}
        if row.get("owner_decision") in {"rejected","correction_requested"} or row.get("visual_lock") == "FAIL":
            continue
        is_technical = row.get("category") in {"technical", "documentation", "code", "test"}
        if not is_technical and (not primary.get("available") or primary.get("role") not in VISUAL_ROLES):
            continue
        pr = row.get("pr")
        meta = pr_dates.get(int(pr)) if pr and str(pr).isdigit() else None
        published = meta.get("mergedAt") if meta else None
        created = meta.get("createdAt") if meta else None
        event_date = row.get("published_at") or published or created
        kind = "Corrección" if row.get("correction_links") else "Nueva creación"
        if is_technical:
            kind = "Cambio técnico"
        result.append({"title": row.get("title"), "discipline": row.get("discipline"),
                       "kind": kind, "revision": row.get("revision"), "pr": pr,
                       "date": event_date, "date_kind": "Fusión del PR" if published else "Apertura del PR" if created else "Fecha no registrada",
                       "resource_id": primary.get("asset_id") if primary.get("available") else None,
                       "resource_label": primary.get("label") or row.get("title"),
                       "preview_url": primary.get("thumbnail_url") or primary.get("url"),
                       "resource_url": primary.get("url"), "resource_available": True,
                       "approval": row.get("owner_decision") or row.get("approval", {}).get("state"),
                       "integration": row.get("production", {}).get("integrated"),
                       "correction_ids": [x.get("correction_id") for x in row.get("correction_links", []) if x.get("correction_id")],
                       "auxiliary_count": row.get("auxiliary_count", 0)})
    result.sort(key=lambda item: (bool(item["date"]), item["date"] or "", int(item["pr"] or 0)), reverse=True)
    return result[:max(1, min(limit, 24))]
