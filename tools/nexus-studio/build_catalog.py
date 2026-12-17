#!/usr/bin/env python3
"""Build a private, read-only catalogue from tracked Git files and Drive mirror."""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import mimetypes
import os
import re
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".tif", ".tiff", ".svg"}
TEXT_EXTS = {".md", ".txt", ".json", ".csv", ".py", ".html", ".htm", ".css", ".js", ".mjs", ".xml", ".yaml", ".yml", ".toml", ".ini"}
MAX_TEXT_BYTES = 2 * 1024 * 1024
LOCK_STATES = {
    "candidate_not_approved": ("Candidato", "Candidato de producción; no es aprobación."),
    "CANDIDATE_SOURCE_REVIEW": ("En revisión", "Fuente candidata pendiente de revisión."),
    "DIAGNOSTIC_CANDIDATE_ANATOMY_PENDING": ("Bloqueado", "Diagnóstico bloqueado; anatomía pendiente."),
    "QA_BLOCKED_LOCAL_REPAIR_REQUIRED": ("Bloqueado", "QA bloqueado; requiere reparación local."),
    "candidate_pending_owner": ("En revisión", "Pendiente de revisión del propietario."),
    "approved_art_reference_not_animation": ("Aprobado", "Aprobación limitada a referencia de arte, no a animación."),
    "pilot_technical_reference": ("Candidato", "Referencia técnica piloto; no equivale a aprobación de contenido."),
    "diagnostic": ("Candidato", "Material diagnóstico; no implica aprobación."),
}
EXPLICIT_OWNER_REFERENCES = {
    # Owner-approved only as a dialogue-composition reference (Issue #176);
    # this is not approval of Maela's art or permission to use the mockup at runtime.
    "design/ux/RB_WATCH_DIALOGUE_MAELA_REFERENCE_APPROVED_v001.png": (
        "Aprobado", "Referencia de composición aprobada por el propietario (Issue #176); no es arte runtime.",
        "GitHub Issue #176 · decisión del propietario"),
}


# Exact bytes of the retained, owner-approved composition reference.
EXPLICIT_OWNER_REFERENCE_SHA256 = {
    "design/ux/RB_WATCH_DIALOGUE_MAELA_REFERENCE_APPROVED_v001.png": "0ca99c304ef769bbbceef0d7489a9d1bbb29977ea51a2f8566d42ab730f4a917",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def md5_file(path: Path) -> str:
    h = hashlib.md5(usedforsecurity=False)
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def git_files(repo: Path) -> tuple[list[str], str]:
    paths = subprocess.check_output(["git", "-C", str(repo), "ls-files", "-z"])
    commit = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    return sorted(x.decode("utf-8", "surrogateescape") for x in paths.split(b"\0") if x), commit


def load_states(repo: Path) -> dict[tuple[str, str | None], tuple[str, str, str]]:
    """Bind manifest states to exact path/hash; never inherit approval by name."""
    found: dict[tuple[str, str | None], tuple[str, str, str]] = {}
    # A contradictory manifest must not silently overwrite a more cautious state.
    conflicts: set[tuple[str, str | None]] = set()
    roots = [repo / "design", repo / "docs"]

    def visit(value: Any, source: Path) -> None:
        if isinstance(value, dict):
            raw_path = next((value.get(k) for k in ("path", "source_path", "original_path", "file")
                             if isinstance(value.get(k), str)), None)
            state = next((value.get(k) for k in ("state", "source_state", "approval_state", "status")
                          if isinstance(value.get(k), str)), None)
            if raw_path and state and state in LOCK_STATES:
                normalized = raw_path.replace("\\", "/").lstrip("./")
                if not normalized.startswith("design/") and (repo / normalized).exists():
                    normalized = f"design/{normalized}"
                status, note = LOCK_STATES[state]
                digest = value.get("sha256")
                exact = digest.lower() if isinstance(digest, str) and re.fullmatch(r"[0-9a-fA-F]{64}", digest) else None
                # Old manifests without hashes may describe candidates, but they
                # cannot confer an approval on the current bytes.
                if status == "Aprobado" and exact is None:
                    status, note = "Sin clasificación confirmada", "Aprobación de manifiesto sin SHA-256 exacto."
                key = (normalized, exact)
                evidence = source.relative_to(repo).as_posix()
                prior = found.get(key)
                if prior and prior[:2] != (status, note):
                    conflicts.add(key)
                if key in conflicts:
                    found[key] = ("Bloqueado", "Estados de manifiesto contradictorios; reconciliar evidencia exacta.", evidence)
                else:
                    found[key] = (status, note, evidence)
            for child in value.values():
                visit(child, source)
        elif isinstance(value, list):
            for child in value:
                visit(child, source)

    for root in roots:
        if not root.exists():
            continue
        for path in sorted(root.rglob("*.json")):
            if path.stat().st_size > MAX_TEXT_BYTES:
                continue
            try:
                visit(json.loads(path.read_text(encoding="utf-8")), path)
            except (OSError, UnicodeError, json.JSONDecodeError):
                continue
    return found


def discipline(path: str) -> tuple[str, str]:
    parts = [p.lower() for p in Path(path).parts]
    joined = "/".join(parts)
    # Explicit technical areas take precedence over the actor named in a path.
    if any(x in parts for x in ("animation", "animations", "clips", "rig", "rigs", "motion")):
        return "RB08", "Animation Lab"
    if any(x in parts for x in ("enemies", "bestiary", "creatures")):
        return "RB05", "Bestiario"
    if any(x in parts for x in ("characters", "npcs", "raiders")):
        return "RB01", "Personajes"
    if any(x in parts for x in ("maps", "mapas", "environments", "scenes", "escenarios")):
        return "RB02", "Mapas"
    if any(x in parts for x in ("adventures", "adventure", "narrative", "story", "storylets")):
        return "RB03", "Aventuras"
    if any(x in parts for x in ("effects", "powers", "vfx")):
        return "RB04", "Poderes y efectos"
    if "combat" in parts or "battle" in parts:
        return "RB07", "Combate"
    if "tests" in parts or "testing" in parts:
        return "RB06", "Integración y pruebas"
    if "firmware" in parts or "hardware" in parts or "tools" in parts:
        return "RB11", "Producción técnica"
    if "prototype" in parts or "prototypes" in parts:
        return "RB06", "Integración y pruebas"
    match = re.search(r"(?:^|[/_.-])rb(0[1-8]|10|11)(?:[/_.-]|$)", joined)
    if match:
        key = f"RB{match.group(1)}"
        labels = {"RB01":"Personajes", "RB02":"Mapas", "RB03":"Aventuras", "RB04":"Poderes y efectos",
                  "RB05":"Bestiario", "RB06":"Integración y pruebas", "RB07":"Combate", "RB08":"Animation Lab",
                  "RB10":"Dirección", "RB11":"Producción técnica"}
        return key, labels[key]
    if "docs" in parts or "design" in parts:
        return "RB10", "Dirección"
    return "UNCLASSIFIED", "Sin disciplina confirmada"


def inferred_version(path: str) -> str | None:
    tokens = re.findall(r"(?<![a-z0-9])(v\d{1,3}(?:\.\d{1,3}){0,2})(?![a-z0-9])", path.lower())
    return tokens[-1] if tokens else None


def title_from_name(name: str) -> str:
    return Path(name).stem.replace("_", " ").replace("-", " ")


def delivery_record(asset: dict[str, Any]) -> dict[str, Any]:
    discipline = asset["discipline"] if asset["discipline"] != "UNCLASSIFIED" else None
    classification = "unclassified" if discipline is None else "proposed"
    category_map = {"image": "other", "document": "documentation", "data": "other", "archive": "package",
                    "media": "audio", "file": "other"}
    category = category_map.get(asset["resource_type"], "other")
    lower_path = str(asset["source_path"]).lower()
    if asset["resource_type"] == "image":
        if asset.get("frame_count", 0) and asset["frame_count"] > 1:
            category = "animation"
        elif discipline == "RB01": category = "character"
        elif discipline == "RB02": category = "environment"
        elif discipline == "RB03": category = "narrative"
        elif discipline == "RB04": category = "effect"
        elif discipline == "RB05": category = "creature"
        elif discipline == "RB07": category = "combat"
        elif discipline == "RB08": category = "animation"
    role_map = {"animation":"animation", "character":"master", "creature":"master", "environment":"map",
                "narrative":"document", "effect":"effect", "combat":"preview", "documentation":"document",
                "package":"package", "audio":"audio", "other":"original"}
    role = "evidence" if any(x in lower_path for x in ("/qa/", "evidence", "review")) else role_map[category]
    store = "server_private" if asset["source"] in {"package", "local"} else asset["source"]
    artifact = {"artifact_id": asset["id"], "role": role, "store": store,
                "path": asset["source_path"], "sha256": asset["sha256"], "expected_sha256": None,
                "bytes": asset["size_bytes"], "integrity": "verified", "availability": "available",
                "mime": asset.get("mime"), "dimensions": [int(asset["width_px"]), int(asset["height_px"])]
                if asset.get("width_px") and asset.get("height_px") else None,
                "frames": asset.get("frame_count") if int(asset.get("frame_count") or 0) > 0 else None,
                "frame_delays_ms": asset.get("frame_delays_ms"), "derived_from": []}
    if asset.get("source_commit"):
        references = [{"kind":"commit", "locator":asset["source_commit"], "commit":asset["source_commit"]}]
    else:
        references = []
    if asset.get("pr_reference"):
        references.append({"kind":"pull_request", "locator":asset["pr_reference"]})
    evidence = []
    if asset.get("status_evidence") and asset["status_evidence"].startswith("design/"):
        evidence.append({"kind":"repo_manifest", "locator":asset["status_evidence"],
                         "commit":asset.get("source_commit")})
    approval_state = {"Candidato":"candidate", "En revisión":"pending"}.get(asset["status"], "unknown")
    approval_scope = "unknown"
    approval_note = str(asset.get("status_note", "")).casefold()
    if asset["status"] == "Aprobado" and any(term in approval_note for term in ("reference", "referencia")):
        approval_state, approval_scope = "approved", "reference"
    approval = {"state":approval_state, "scope":approval_scope,
                "authority":None, "evidence":evidence}
    qa = {key:{"state":"not_verified", "evidence":[], "scope":None}
          for key in ("technical", "perceptual", "functional", "hardware")}
    blocked = asset["status"] == "Bloqueado"
    return {"record_id":asset["id"], "resource_id":None, "discipline":discipline,
            "category":category, "title":asset["label"],
            "revision":asset.get("version") if asset.get("version") not in {None,"", "Ola 5 / RuneMotion M0.1"} else None,
            "classification":classification,
            "lifecycle":"candidate" if asset["status"] == "Candidato" else "historical" if asset["status"] == "Histórico" else "unknown",
            "approval":approval, "artifacts":[artifact], "dependencies":[], "references":references,
            "acceptance_criteria":[], "qa":qa,
            "production":{"blocked":blocked, "exported":None, "integrated":None,
                          "blocker":asset.get("status_note") if blocked else None},
            "supersedes":[], "notes":[asset.get("status_note") or "Sin criterio de aceptación confirmado."]}


def media_info(path: Path) -> dict[str, Any]:
    result: dict[str, Any] = {"width_px": None, "height_px": None, "frame_count": None,
                              "duration_ms": None, "frame_delays_ms": None, "format_detected": None}
    if path.suffix.lower() not in IMAGE_EXTS:
        return result
    if path.suffix.lower() == ".svg":
        result["format_detected"] = "svg"
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")[:4096]
            match = re.search(r"viewBox=[\"']\s*[-\d.]+[ ,]+[-\d.]+[ ,]+([\d.]+)[ ,]+([\d.]+)", text, re.I)
            if match:
                result["width_px"], result["height_px"] = float(match.group(1)), float(match.group(2))
        except OSError:
            pass
        return result
    cmd = ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
           "-show_entries", "stream=width,height,nb_read_frames,duration,codec_name:frame=pkt_duration_time",
           "-of", "json", str(path)]
    try:
        probe = json.loads(subprocess.check_output(cmd, stderr=subprocess.DEVNULL, timeout=30))
        stream = (probe.get("streams") or [{}])[0]
        result.update(width_px=stream.get("width"), height_px=stream.get("height"),
                      frame_count=int(stream.get("nb_read_frames") or 1),
                      format_detected=stream.get("codec_name"))
        duration = stream.get("duration")
        if duration and duration != "N/A":
            result["duration_ms"] = round(float(duration) * 1000)
        frames = probe.get("frames") or []
        delays = []
        for frame in frames:
            value = frame.get("pkt_duration_time")
            if value and value != "N/A":
                delays.append(max(1, round(float(value) * 1000)))
        if delays:
            result["frame_delays_ms"] = delays
            if result["duration_ms"] is None:
                result["duration_ms"] = sum(delays)
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, json.JSONDecodeError):
        pass
    return result


def make_thumbnail(source: Path, output: Path) -> bool:
    if source.suffix.lower() not in IMAGE_EXTS or source.suffix.lower() == ".svg":
        return False
    output.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if output.exists():
        return True
    with tempfile.NamedTemporaryFile(dir=output.parent, prefix=".thumb-", suffix=".png", delete=False) as temp:
        temp_path = Path(temp.name)
    try:
        subprocess.run(["ffmpeg", "-v", "error", "-threads", "1", "-i", str(source), "-frames:v", "1",
                        "-vf", "scale=320:320:force_original_aspect_ratio=decrease:force_divisible_by=2",
                        "-f", "image2", "-c:v", "png", "-y", str(temp_path)],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
        os.chmod(temp_path, 0o600)
        temp_path.replace(output)
        return True
    except (OSError, subprocess.SubprocessError):
        temp_path.unlink(missing_ok=True)
        return False


def collect_references(text_paths: list[Path], ref_by_abs: dict[Path, str], known: set[str]) -> dict[str, set[str]]:
    """Find exact repository/Drive relative paths mentioned by readable project docs."""
    by_name: dict[str, list[str]] = collections.defaultdict(list)
    for rel in known:
        by_name[Path(rel).name].append(rel)
    result: dict[str, set[str]] = collections.defaultdict(set)
    for doc in text_paths:
        try:
            if doc.stat().st_size > MAX_TEXT_BYTES:
                continue
            body = doc.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        doc_ref = ref_by_abs.get(doc, "unknown-document")
        for candidate in known:
            if candidate in body:
                result[candidate].add(doc_ref)
        # Bare names only create a relation when unique across both sources.
        for filename, paths in by_name.items():
            if len(paths) == 1 and filename in body:
                result[paths[0]].add(doc_ref)
    return result


def build(args: argparse.Namespace) -> dict[str, Any]:
    repo = args.repo.resolve()
    drive_root = args.drive_mirror.resolve()
    output = args.output.resolve()
    thumbs = args.thumbnails.resolve()
    output.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    thumbs.mkdir(parents=True, exist_ok=True, mode=0o700)
    previous_by_sha: dict[str, dict[str, Any]] = {}
    if output.is_file():
        try:
            old_catalog = json.loads(output.read_text(encoding="utf-8"))
            previous_by_sha = {record["sha256"]: record for record in old_catalog.get("assets", [])
                               if isinstance(record.get("sha256"), str)}
        except (OSError, json.JSONDecodeError, TypeError):
            previous_by_sha = {}
    lock_states = load_states(repo)
    known_entities = {"tovan"}
    entity_metadata: dict[str, dict[str, str]] = {}
    character_catalog = repo / "design/v06/character-catalog.json"
    if character_catalog.is_file():
        try:
            catalog_data = json.loads(character_catalog.read_text(encoding="utf-8"))
            for character in catalog_data.get("characters", []):
                if not isinstance(character, dict) or not isinstance(character.get("name"), str):
                    continue
                name = character["name"].casefold()
                known_entities.add(name)
                metadata = {}
                if isinstance(character.get("race"), str): metadata["race"] = character["race"].title()
                if isinstance(character.get("caste"), str): metadata["caste"] = character["caste"].title()
                entity_metadata[name] = metadata
        except (OSError, json.JSONDecodeError):
            pass
    remote_paths = getattr(args, "remote_paths", None)
    if remote_paths is None:
        inventory_path = output.parent / "state" / "drive-verification.json"
        try:
            inventory = json.loads(inventory_path.read_text(encoding="utf-8"))
            remote_paths = set(inventory.get("files", {}))
        except (OSError, json.JSONDecodeError, TypeError):
            # A standalone first build has no completed remote receipt yet.
            # Preserve the previous behavior until a sync supplies its inventory.
            remote_paths = None
    tracked, commit = git_files(repo)
    paths: list[tuple[str, str, Path]] = []
    for rel in tracked:
        path = repo / rel
        if path.is_file() and not path.is_symlink():
            paths.append(("github", rel, path))
    for path in sorted(p for p in drive_root.rglob("*") if p.is_file() and not p.is_symlink()):
        # Interrupted rclone transfers are not complete resources or receipts.
        if re.fullmatch(r"\..+\.rb11-[0-9a-f]{32}\.part", path.name):
            continue
        rel = path.relative_to(drive_root).as_posix()
        source = "drive" if remote_paths is None or rel in remote_paths else "local"
        paths.append((source, rel, path))
    package_items: list[dict[str, Any]] = []
    package_root = args.package_root.resolve() if args.package_root else (args.package_catalog.parent.resolve() if args.package_catalog else None)
    if args.package_catalog and args.package_catalog.is_file() and package_root:
        try:
            package_items = json.loads(args.package_catalog.read_text(encoding="utf-8")).get("assets", [])
        except (OSError, json.JSONDecodeError):
            package_items = []
        for item in package_items:
            rel = item.get("file")
            if not isinstance(rel, str):
                continue
            path = (package_root / rel).resolve()
            if path.is_relative_to(package_root) and path.is_file() and not path.is_symlink():
                paths.append(("package", rel, path))

    ref_by_abs = {path: f"{source}:{rel}" for source, rel, path in paths}
    known = {rel for _, rel, _ in paths}
    docs = [path for source, _, path in paths if path.suffix.lower() in TEXT_EXTS]
    references = collect_references(docs, ref_by_abs, known)

    package_meta: dict[tuple[str, str], dict[str, Any]] = {}
    if args.package_catalog and args.package_catalog.is_file():
        try:
            package = json.loads(args.package_catalog.read_text(encoding="utf-8"))
            for item in package.get("assets", []):
                package_meta[(item["file"], item["sha256"])] = item
        except (OSError, KeyError, json.JSONDecodeError):
            pass

    records = []
    by_sha: dict[str, list[str]] = collections.defaultdict(list)
    sha_by_ref: dict[str, str] = {}
    count = len(paths)
    for index, (source, rel, path) in enumerate(paths, 1):
        sha = sha256_file(path)
        # A Drive item retained locally after disappearing remotely keeps its
        # established asset ID; only its provenance changes to private-local.
        stable_source = "drive" if source == "local" else source
        stable_id = hashlib.sha256(f"{stable_source}\0{rel}".encode()).hexdigest()
        by_sha[sha].append(stable_id)
        full_path = rel if rel.startswith("design/") or source == "github" else f"design/{rel}"
        exact_lock = lock_states.get((full_path, sha)) or lock_states.get((rel, sha))
        legacy_lock = lock_states.get((full_path, None)) or lock_states.get((rel, None))
        lock = exact_lock or legacy_lock
        # Package-specific review metadata is not a decision on another asset ID.
        supplied = package_meta.get((rel, sha), {}) if source == "package" else {}
        if lock:
            status, status_note, status_source = lock
        elif (source in {"drive", "local"} and rel in EXPLICIT_OWNER_REFERENCES
              and sha == EXPLICIT_OWNER_REFERENCE_SHA256.get(rel)):
            status, status_note, status_source = EXPLICIT_OWNER_REFERENCES[rel]
        elif supplied.get("status") in {"Pendiente", "Candidato", "En revisión", "Aprobado", "Rechazado", "Bloqueado", "Obsoleto", "Histórico"}:
            status = supplied["status"]
            status_note = "Estado de revisión heredado del paquete Ola 5; no modifica la fuente oficial."
            status_source = "Paquete Ola 5 · evidencia privada"
        elif "retired" in rel.lower() or "deprecated" in rel.lower() or "rejected" in rel.lower():
            status, status_note, status_source = "Histórico", "Marcador de ruta histórica; validar vigencia con custodio.", None
        else:
            status, status_note, status_source = "Sin clasificación confirmada", "No se encontró evidencia de aprobación en el manifiesto consultado.", None
        rb, discipline_name = discipline(rel)
        suffix = path.suffix.lower()
        if suffix in IMAGE_EXTS:
            category, kind = "Recurso gráfico", "image"
        elif suffix in {".json", ".csv", ".xml", ".yaml", ".yml"}:
            category, kind = "Manifiesto y datos", "data"
        elif suffix in TEXT_EXTS:
            category, kind = "Documentación", "document"
        elif suffix == ".zip":
            category, kind = "Paquete", "archive"
        elif suffix in {".mp4", ".webm", ".mov", ".wav", ".mp3", ".ogg"}:
            category, kind = "Audio/Video", "media"
        else:
            category, kind = "Archivo técnico", "file"
        previous = previous_by_sha.get(sha, {})
        media = {"width_px":previous.get("width_px"), "height_px":previous.get("height_px"),
                 "frame_count":previous.get("frame_count"), "duration_ms":previous.get("duration_ms"),
                 "frame_delays_ms":previous.get("frame_delays_ms"), "format_detected":None}
        if not previous:
            media = media_info(path)
        package_label = supplied.get("label")
        name = supplied.get("filename") if source == "package" else path.name
        name = name or path.name
        if source == "package" and supplied.get("discipline"):
            discipline_key = str(supplied["discipline"]).split("—", 1)[0].strip()
            if re.fullmatch(r"RB\d{2}", discipline_key):
                rb = discipline_key
                discipline_name = str(supplied["discipline"]).split("—", 1)[-1].strip()
        thumb_rel = previous.get("thumbnail") if previous.get("thumbnail") and (thumbs / previous["thumbnail"]).is_file() else None
        if kind == "image" and suffix != ".svg":
            thumb = thumbs / f"{sha}.png"
            if args.generate_thumbnails and make_thumbnail(path, thumb):
                thumb_rel = thumb.name
        record = {
            "id": stable_id, "name": name, "filename": name, "label": package_label or title_from_name(name),
            "source": source, "source_path": name if source == "package" else rel,
            "source_commit": commit if source == "github" else None,
            "discipline": rb, "discipline_name": discipline_name, "category": category,
            "subcategory": Path(rel).parent.name if Path(rel).parent != Path(".") else "Raíz",
            "entity": None, "race": None, "caste": None, "version": supplied.get("version") or inferred_version(rel),
            "status": status, "status_note": status_note, "status_evidence": status_source,
            "sha256": sha, "size_bytes": path.stat().st_size, "bytes": path.stat().st_size, "extension": suffix,
            "storage_path": rel if source == "package" else None,
            "mime": supplied.get("mime") or (media.get("format_detected") and mimetypes.guess_type(name)[0]) or mimetypes.guess_type(name)[0] or "application/octet-stream",
            "resource_type": kind,
            "width_px": (supplied.get("dimensions") or [media.get("width_px"), media.get("height_px")])[0],
            "height_px": (supplied.get("dimensions") or [media.get("width_px"), media.get("height_px")])[1],
            "frame_count": supplied.get("frames", media.get("frame_count")),
            "frames": supplied.get("frames", media.get("frame_count")), "duration_ms": media.get("duration_ms"),
            "frame_delays_ms": supplied.get("frame_delays_ms") or media.get("frame_delays_ms"), "thumbnail": thumb_rel,
            "related": [], "related_documents": sorted(references.get(rel, set())),
            "pr_reference": supplied.get("package_pr"), "approval_evidence": status_source,
            "review_status": status,
            "classification_status": "Sin clasificación confirmada" if rb == "UNCLASSIFIED" else ("Clasificado por paquete de revisión" if source == "package" else "Clasificado por ruta"),
            "catalogued_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        # Only path segments that explicitly name a project identity are used.
        parts = [x for x in Path(rel).parts]
        races = {"ursak": "Ursak"}
        record["race"] = next((races[x.lower()] for x in parts if x.lower() in races), None)
        if "characters" in [p.lower() for p in parts]:
            idx = [p.lower() for p in parts].index("characters")
            candidates = [segment.replace("-", " ").title() for segment in parts[idx + 1:-1]]
            record["entity"] = next((candidate for candidate in candidates if candidate.casefold() in known_entities), None)
            if record["entity"]:
                record.update(entity_metadata.get(record["entity"].casefold(), {}))
        sha_by_ref[f"{source}:{rel}"] = sha
        records.append(record)

    duplicates = 0
    duplicate_groups = 0
    for digest, ids in by_sha.items():
        if len(ids) > 1:
            duplicate_groups += 1
            duplicates += len(ids) - 1
            id_set = set(ids)
            for record in records:
                if record["id"] in id_set:
                    record["duplicate_group"] = digest
                    record["duplicate_count"] = len(ids)
                    record["related"].extend(x for x in ids if x != record["id"])
    by_name: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for record in records:
        by_name[record["name"].casefold()].append(record)
    same_name_groups = 0
    same_name_extras = 0
    for name, group in by_name.items():
        if len(group) > 1:
            same_name_groups += 1
            same_name_extras += len(group) - 1
            collision = hashlib.sha256(("name\0" + name).encode()).hexdigest()
            for record in group:
                record["same_name_group"] = collision
                record["same_name_count"] = len(group)
    counts_by_discipline = collections.Counter(r["discipline"] for r in records)
    counts_by_status = collections.Counter(r["status"] for r in records)
    counts_by_type = collections.Counter(r["resource_type"] for r in records)
    counts_by_source = collections.Counter(r["source"] for r in records)
    counts_by_classification = collections.Counter(r["classification_status"] for r in records)
    counts_by_race = collections.Counter(r["race"] for r in records if r.get("race"))
    counts_by_entity = collections.Counter(r["entity"] for r in records if r.get("entity"))
    counts_by_category = collections.Counter(r["category"] for r in records)
    counts_by_caste = collections.Counter(r["caste"] for r in records if r.get("caste"))
    summary = {
        "schema": "nexus-studio-catalog-v1", "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "github_commit": commit, "github_files": sum(r["source"] == "github" for r in records),
        "drive_files": sum(r["source"] == "drive" for r in records),
        "local_files": sum(r["source"] == "local" for r in records), "total_records": len(records),
        "total_bytes": sum(r["size_bytes"] for r in records), "by_discipline": dict(sorted(counts_by_discipline.items())),
        "by_status": dict(sorted(counts_by_status.items())), "by_type": dict(sorted(counts_by_type.items())),
        "by_source": dict(sorted(counts_by_source.items())),
        "by_classification": dict(sorted(counts_by_classification.items())),
        "by_race": dict(sorted(counts_by_race.items())),
        "by_entity": dict(sorted(counts_by_entity.items())),
        "by_category": dict(sorted(counts_by_category.items())),
        "by_caste": dict(sorted(counts_by_caste.items())),
        "versions": sorted({str(r["version"]) for r in records if r.get("version")}),
        "duplicate_hash_groups": duplicate_groups, "duplicate_extra_records": duplicates,
        "same_name_groups": same_name_groups, "same_name_extra_records": same_name_extras,
        "unclassified": counts_by_discipline.get("UNCLASSIFIED", 0),
        "thumbnails": sum(bool(r["thumbnail"]) for r in records),
    }
    catalog = {"schema": "nexus-studio-catalog-v1", "summary": summary, "assets": records}
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=output.parent,
                                     prefix=".catalog-", suffix=".tmp", delete=False) as stream:
        temp_output = Path(stream.name)
        stream.write(json.dumps(catalog, ensure_ascii=False, separators=(",", ":")) + "\n")
    os.chmod(temp_output, 0o600)
    temp_output.replace(output)
    delivery = {"schema":"nexus-studio-delivery-v001", "records":[delivery_record(record) for record in records]}
    delivery_path = output.with_name("delivery-index.json")
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=output.parent,
                                     prefix=".delivery-", suffix=".tmp", delete=False) as stream:
        delivery_temp = Path(stream.name)
        stream.write(json.dumps(delivery, ensure_ascii=False, separators=(",", ":")) + "\n")
    os.chmod(delivery_temp, 0o600)
    delivery_temp.replace(delivery_path)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--drive-mirror", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--thumbnails", type=Path, required=True)
    parser.add_argument("--package-catalog", type=Path)
    parser.add_argument("--package-root", type=Path)
    parser.add_argument("--generate-thumbnails", action="store_true")
    args = parser.parse_args()
    args.package_root = args.package_root or (args.package_catalog.parent if args.package_catalog else None)
    print(json.dumps(build(args), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
