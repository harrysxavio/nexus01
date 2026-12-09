#!/usr/bin/env python3
"""Verify and index the private RB11 Ola 5 review package."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import tempfile
import zipfile
from pathlib import Path, PurePosixPath
from typing import Any


MAX_ARCHIVE_BYTES = 32 * 1024 * 1024
MAX_MEMBER_BYTES = 16 * 1024 * 1024
MAX_TOTAL_BYTES = 64 * 1024 * 1024
MAX_GIF_FRAMES = 120
EXPECTED_SCHEMA = "rb11-ola5-private-visual-review-v001"
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
PACKAGE_PR = "https://github.com/harrysxavio/nexus01/pull/38"
REPO_ROOT = Path(__file__).resolve().parents[2]


class PackageError(ValueError):
    """The source archive cannot be safely or accurately imported."""


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def safe_member_name(name: str) -> str:
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or "\\" in name or not path.parts:
        raise PackageError(f"unsafe archive member path: {name!r}")
    return str(path)


def _discipline(filename: str) -> str | None:
    if filename == "t01-review.gif":
        return "RB08 — Animation Lab"
    if filename.startswith(("camera-c", "context-v004")):
        return "RB07 — Combate / layout CONTEXTO"
    if filename.startswith(("k0-", "k1-k2-")):
        return "RB11 — QA visual; fuente bajo custodia RB05/RB08"
    return None


def _initial_status(asset: dict[str, Any]) -> str:
    raw = str(asset.get("status", ""))
    if raw == "candidate_pending_owner":
        return "En revisión"
    if raw == "blocked_repair_required":
        return "Bloqueado"
    if raw in {"diagnostic_regions_not_paint_masks", "diagnostic_anatomy_pending"}:
        return "En revisión"
    return "Candidato"


def _notes(filename: str) -> list[str]:
    if filename == "t01-review.gif":
        return ["Candidato visual; no aprobación perceptual afirmada."]
    if filename == "camera-c.png":
        return ["Candidata pendiente de revisión del propietario."]
    if filename in {"context-v004.png", "context-v004.gif"}:
        return ["CONTEXTO v004; layout bajo propiedad de RB07. GIF fuente sin HUD."]
    if filename == "context-v004-overlay.png":
        return ["Overlay técnico, no arte. R2: raster (244,239); etiqueta conservada (243,239), revisar metadato con RB07."]
    if filename == "k0-dark-light-c-review.png":
        return ["K0 preservada; Hilandera estática candidata, no H01 terminada. Aceptación RB05/RB08 pendiente."]
    if filename == "k1-k2-defect-regions.png":
        return ["Regiones diagnósticas, no máscaras de pintura. K2 v003 bloqueada; no interpolar."]
    return []


def _load_layout_spec(layout: dict[str, Any]) -> dict[str, Any] | None:
    if not layout or not layout.get("path"):
        return None
    rel = safe_member_name(str(layout.get("path", "")))
    path = (REPO_ROOT / rel).resolve(strict=True)
    if not path.is_relative_to(REPO_ROOT.resolve()):
        raise PackageError("layout source resolves outside the repository")
    expected_hash = str(layout.get("sha256", ""))
    raw = path.read_bytes()
    source_commit = None
    if sha256(raw) != expected_hash:
        # Review packages may intentionally reference the exact historical
        # layout used to render them. Verify that blob from repository history;
        # never silently substitute the current layout or its coordinates.
        try:
            history = subprocess.run(
                ["/usr/bin/git", "-C", str(REPO_ROOT), "log", "--all", "--format=%H",
                 "--", rel], capture_output=True, text=True, timeout=15, check=True,
            ).stdout.splitlines()[:64]
        except (OSError, subprocess.SubprocessError) as exc:
            raise PackageError("cannot verify the package's historical CONTEXTO v004 source") from exc
        for commit in history:
            try:
                candidate = subprocess.run(
                    ["/usr/bin/git", "-C", str(REPO_ROOT), "show", f"{commit}:{rel}"],
                    capture_output=True, timeout=5, check=True,
                ).stdout
            except (OSError, subprocess.SubprocessError):
                continue
            if sha256(candidate) == expected_hash:
                raw = candidate
                source_commit = commit
                break
        if source_commit is None:
            raise PackageError("CONTEXTO v004 layout SHA-256 does not match a verified repository revision")
    spec = json.loads(raw)
    if spec.get("schema") != "rm07-context-layout-v004" or spec.get("owner") != "RB07":
        raise PackageError("layout source is not the RB07 v004 contract")
    if spec.get("canvas") != [410, 502] or spec.get("ui", {}).get("G01_visible") is not False:
        raise PackageError("layout canvas or hidden G01 contract is invalid")
    return {"source_path": rel, "source_commit": source_commit,
            "sha256": sha256(raw), "spec": spec}


def _run_ffprobe(path: Path) -> list[int] | None:
    """Return GIF frame delays in ms, or None when ffprobe is unavailable."""
    command = [
        "/usr/bin/ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "frame=pkt_duration_time,best_effort_timestamp_time",
        "-of", "json", str(path),
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True,
                                timeout=15, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode:
        return None
    try:
        frames = json.loads(result.stdout).get("frames", [])
    except (json.JSONDecodeError, AttributeError):
        return None
    if not frames or len(frames) > MAX_GIF_FRAMES:
        return None
    delays: list[int] = []
    for frame in frames:
        raw = frame.get("pkt_duration_time")
        try:
            delays.append(max(10, min(2000, round(float(raw) * 1000))))
        except (TypeError, ValueError):
            delays.append(100)
    return delays


def _extract_gif_frames(source: Path, target: Path) -> list[int] | None:
    delays = _run_ffprobe(source)
    if not delays:
        return None
    target.mkdir(parents=True, exist_ok=True)
    command = [
        "/usr/bin/ffmpeg", "-nostdin", "-v", "error", "-threads", "1",
        "-i", str(source), "-fps_mode", "passthrough", "-frames:v",
        str(MAX_GIF_FRAMES + 1), str(target / "frame-%03d.png"),
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True,
                                timeout=30, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None
    files = sorted(target.glob("frame-*.png"))
    if result.returncode or not files or len(files) != len(delays):
        shutil.rmtree(target, ignore_errors=True)
        return None
    return delays


def import_package(archive: Path, data_dir: Path) -> dict[str, Any]:
    archive = archive.resolve(strict=True)
    if archive.stat().st_size > MAX_ARCHIVE_BYTES:
        raise PackageError("archive exceeds 32 MiB import limit")
    data_dir = data_dir.resolve()
    data_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(data_dir, 0o700)
    staging_parent = data_dir / ".staging"
    staging_parent.mkdir(mode=0o700, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix="import-", dir=staging_parent))
    try:
        with zipfile.ZipFile(archive) as zf:
            infos = zf.infolist()
            names = [safe_member_name(info.filename) for info in infos]
            if len(names) != len(set(names)):
                raise PackageError("archive contains duplicate member names")
            total = sum(info.file_size for info in infos)
            if total > MAX_TOTAL_BYTES:
                raise PackageError("archive expands beyond 64 MiB")
            if any(info.file_size > MAX_MEMBER_BYTES for info in infos):
                raise PackageError("archive member exceeds 16 MiB")
            for info in infos:
                mode = info.external_attr >> 16
                if stat.S_ISLNK(mode):
                    raise PackageError("symbolic links are not accepted")
            root_candidates = [PurePosixPath(name).parts[0] for name in names]
            if len(set(root_candidates)) != 1:
                raise PackageError("archive must contain one top-level package folder")
            root = root_candidates[0]
            manifest_name = f"{root}/manifest.json"
            replay_name = f"{root}/replays.json"
            if manifest_name not in names or replay_name not in names:
                raise PackageError("manifest or replay evidence is missing")
            manifest_bytes = zf.read(manifest_name)
            manifest = json.loads(manifest_bytes)
            if manifest.get("schema") != EXPECTED_SCHEMA:
                raise PackageError("unsupported review package schema")
            if manifest.get("status") != "private_review_not_approval":
                raise PackageError("package approval state is unexpected")
            if manifest.get("scene") != "A20.S04":
                raise PackageError("review package scene does not match A20.S04")
            if manifest.get("G01_visible") is not False:
                raise PackageError("G01 must remain hidden in the review package")
            index_meta = manifest.get("index", {})
            index_name = f"{root}/index.html"
            if index_name not in names or index_meta.get("self_contained") is not True:
                raise PackageError("self-contained offline review HTML is missing")
            index_bytes = zf.read(index_name)
            if len(index_bytes) != index_meta.get("bytes") or sha256(index_bytes) != index_meta.get("sha256"):
                raise PackageError("offline review HTML hash or byte count mismatch")
            replay_bytes = zf.read(replay_name)
            expected_replays = manifest.get("replays", {})
            if sha256(replay_bytes) != expected_replays.get("sha256"):
                raise PackageError("replay evidence hash mismatch")
            replays = json.loads(replay_bytes)
            if set(replays) != {"A", "B", "O"}:
                raise PackageError("expected A/B/O replay captures")
            layout_spec = _load_layout_spec(manifest.get("layout", {}))

            assets = manifest.get("assets")
            if not isinstance(assets, list) or len(assets) != 7:
                raise PackageError("expected exactly seven real review resources")
            asset_root = staging / "assets"
            asset_root.mkdir(mode=0o700)
            catalog_assets: list[dict[str, Any]] = []
            for item in assets:
                rel = safe_member_name(item.get("file", ""))
                archive_rel = f"{root}/{rel}"
                if archive_rel not in names:
                    raise PackageError(f"listed asset missing from package: {rel}")
                raw = zf.read(archive_rel)
                digest = item.get("sha256", "")
                if not SHA_RE.fullmatch(digest) or sha256(raw) != digest:
                    raise PackageError(f"asset hash mismatch: {rel}")
                if len(raw) != item.get("bytes"):
                    raise PackageError(f"asset byte count mismatch: {rel}")
                extension = Path(rel).suffix.lower()
                if extension not in {".png", ".jpg", ".jpeg", ".gif"}:
                    raise PackageError(f"unsupported image type: {rel}")
                dest_name = f"{digest}{extension}"
                dest = asset_root / dest_name
                dest.write_bytes(raw)
                os.chmod(dest, 0o600)
                delays = None
                if extension == ".gif":
                    delays = _extract_gif_frames(dest, staging / "frames" / digest)
                catalog_assets.append({
                    "id": digest,
                    "filename": Path(rel).name,
                    "label": item.get("label", Path(rel).name),
                    "mime": item.get("mime", "application/octet-stream"),
                    "bytes": len(raw),
                    "sha256": digest,
                    "dimensions": item.get("dimensions"),
                    "frames": item.get("frames", 1),
                    "frame_delays_ms": delays,
                    "status": _initial_status(item),
                    "source_state": item.get("status"),
                    "discipline": _discipline(Path(rel).name),
                    "version": "Ola 5 / RuneMotion M0.1",
                    "source": "Paquete privado RB11-Ola5-L1-visual-review-20261209",
                    "source_date": "2026-12-09",
                    "package_pr": PACKAGE_PR,
                    "notes": _notes(Path(rel).name),
                    "file": f"assets/{dest_name}",
                    "frame_dir": f"frames/{digest}" if delays else None,
                })

            source_manifest = {
                "manifest": manifest,
                "manifest_sha256": sha256(manifest_bytes),
                "replays": replays,
                "replays_sha256": sha256(replay_bytes),
                "archive_sha256": sha256(archive.read_bytes()),
                "archive_bytes": archive.stat().st_size,
                "layout_spec": layout_spec,
                "imported_at": None,
                "package_pr": PACKAGE_PR,
                "limitations": {
                    "K0": "Hilandera estática candidata; H01 no terminada.",
                    "H02": "Bloqueada; K1/K2 v003 no se interpolan.",
                    "RM09": "Fixtures deterministas offline; no representan reglas de combate aprobadas ni campaña real.",
                },
            }
        (staging / "catalog.json").write_text(
            json.dumps({"assets": catalog_assets}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
        (staging / "evidence.json").write_text(
            json.dumps(source_manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
        shutil.copyfile(archive, staging / "original.zip")
        os.chmod(staging / "catalog.json", 0o600)
        os.chmod(staging / "evidence.json", 0o600)
        os.chmod(staging / "original.zip", 0o600)

        destination = data_dir / "package-ola5"
        if destination.exists():
            existing = destination / "evidence.json"
            if existing.is_file():
                try:
                    old = json.loads(existing.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError):
                    old = {}
                if old.get("archive_sha256") == source_manifest["archive_sha256"]:
                    if source_manifest.get("layout_spec") and not old.get("layout_spec"):
                        old["layout_spec"] = source_manifest["layout_spec"]
                        evidence_path = destination / "evidence.json"
                        temporary_evidence = destination / ".evidence.json.new"
                        temporary_evidence.write_text(
                            json.dumps(old, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                        os.chmod(temporary_evidence, 0o600)
                        os.replace(temporary_evidence, evidence_path)
                    shutil.rmtree(staging, ignore_errors=True)
                    return {
                        "assets": len(catalog_assets),
                        "archive_bytes": source_manifest["archive_bytes"],
                        "archive_sha256": source_manifest["archive_sha256"],
                        "manifest_sha256": source_manifest["manifest_sha256"],
                        "gif_frames_extracted": sum(bool(x["frame_delays_ms"]) for x in catalog_assets),
                        "private_path": str(destination),
                        "result": "already_imported",
                    }
            raise PackageError("package-ola5 already exists with different or unverifiable content; refusing overwrite")
        os.replace(staging, destination)
        os.chmod(destination, 0o700)
        os.chmod(destination / "assets", 0o700)
        if (destination / "frames").exists():
            os.chmod(destination / "frames", 0o700)
        return {
            "assets": len(catalog_assets),
            "archive_bytes": source_manifest["archive_bytes"],
            "archive_sha256": source_manifest["archive_sha256"],
            "manifest_sha256": source_manifest["manifest_sha256"],
            "gif_frames_extracted": sum(bool(x["frame_delays_ms"]) for x in catalog_assets),
            "private_path": str(destination),
        }
        original_zip = staging / "original.zip"
        shutil.copyfile(archive, original_zip)
        os.chmod(original_zip, 0o600)
    finally:
        if staging.exists():
            shutil.rmtree(staging, ignore_errors=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", type=Path, required=True)
    parser.add_argument("--data-dir", type=Path, required=True)
    args = parser.parse_args()
    result = import_package(args.zip, args.data_dir)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
