#!/usr/bin/env python3
"""Read-only dimensional/SHA audit for indexed visual assets; unknown profiles stay NOT_VERIFIED."""
from __future__ import annotations
import argparse
import hashlib
import io
import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    from PIL import Image, ImageSequence
except ImportError as exc:
    raise SystemExit("Pillow is required from the existing NEXUS virtualenv; no install is attempted.") from exc

EXPECTED = re.compile(r"(?:^|[^0-9])410x502(?:[^0-9]|$)", re.I)

def profile(row: dict[str, Any]) -> tuple[str, tuple[int, int] | None]:
    path = str(row.get("source_path") or "").casefold()
    role = " ".join(str(row.get(k) or "") for k in ("category", "subcategory", "role", "label", "name")).casefold()
    if any(x in role or x in path for x in ("master", "source-original", "source original")):
        return "master_original", None
    if EXPECTED.search(path) or EXPECTED.search(str(row.get("name") or "")):
        return "watch_scene_410x502", (410, 502)
    if "128x128" in path or "runtime_portrait_128" in role:
        return "runtime_portrait_128", (128, 128)
    try:
        multiple_frames = int(row.get("frame_count") or 0) > 1
    except (TypeError, ValueError):
        multiple_frames = True
    if multiple_frames or Path(str(row.get("source_path") or "")).suffix.casefold() == ".gif" or "atlas" in role or "spritesheet" in role:
        return "atlas_or_sequence", None
    return "NOT_VERIFIED_PROFILE", None

def mvp_specs(repo: Path):
    """Only versioned Studio inputs. Never import receipt outcomes or approvals."""
    for name, field in (
        ("prototype/animation-lab/manifest-sprite-first-v001.json", "clips"),
        ("prototype/animation-lab/manifest-sprite-first-v001.json", "scenes"),
        ("design/environments/rb02-dimension-audit-increment-v001.json", "artifacts"),
        ("design/npcs/rb05-dimension-audit-increment-v001.json", "entries"),
        ("prototype/runemotion-m01/manifest-a01-v001.json", "scene_master"),
        ("prototype/runemotion-m01/manifest-character-review-v001.json", "assets"),
        ("prototype/runemotion-m01/manifest-sanctuary-v001.json", "assets"),
        ("prototype/runemotion-m01/manifest-mvp-01-v001.json", "resources"),
        ("prototype/runemotion-m01/manifest-mvp-a20-v001.json", "assets"),
        ("prototype/runemotion-m01/manifest-mvp-a20-action-candidates-v001.json", "assets"),
    ):
        if not (repo / name).is_file():
            continue
        doc = json.loads((repo / name).read_text())
        entries = doc[field]
        if field == "assets":
            for action in doc.get("actions", {}).values():
                entries[action["asset"]].update(action)
            entries = entries.values()
        elif field == "scene_master":
            entries = [entries]
        ambient = doc.get("profiles", {}).get("rb02_ambient_atlas", {})
        for asset in entries:
            path = asset.get("path") or asset.get("source_path") or ""
            if not asset.get("dimensions") or not asset.get("sha256") or not path.startswith(("design/", "mvp-assets/")):
                continue
            for layer in ambient.get("layers", []):
                if layer["atlas"] == path:
                    asset.update(layer, grid=[ambient["columns"], ambient["rows"]],
                                 frame_ms=ambient["cell_delays_ms"], frames=ambient["columns"] * ambient["rows"])
            yield name, path, asset


def atlas_geometry(spec, size):
    """Check the complete regular tiling of a decoded sheet and its playback indices."""
    w, h = spec["cell"]
    if any(type(n) is not int or n <= 0 for n in (w, h)):
        raise ValueError("cell")
    cols, rows = spec.get("grid", [size[0] // w, size[1] // h])
    count = cols * rows
    if any(type(n) is not int or n <= 0 for n in (cols, rows)):
        raise ValueError("grid")
    if (cols*w, rows*h) != size or count != spec.get("frames", count):
        raise ValueError("grid")
    if "pivot" in spec:
        x, y = spec["pivot"]
        if not (0 <= x <= w and 0 <= y <= h):
            raise ValueError("pivot")
    elif "offset" in spec:
        x, y = spec["offset"]
        if spec.get("rect") != [x, y, x+w, y+h] or x < 0 or y < 0 or x+w > 410 or y+h > 502:
            raise ValueError("offset")
    else:
        return None
    sequence = spec.get("sequence", range(count))
    delays = spec.get("delays_ms", spec.get("frame_durations_ms"))
    if delays is None and "frame_ms" in spec:
        delays = [spec["frame_ms"]] * len(sequence)
    if delays is None:
        return None
    if (not sequence or len(sequence) != len(delays)
            or any(type(i) is not int or not 0 <= i < count for i in sequence)
            or any(type(ms) is not int or ms <= 0 for ms in delays)
            or sum(delays) != spec.get("duration_ms", spec.get("cycle_ms", sum(delays)))):
        raise ValueError("timing")
    return {"cell": [w, h], "grid": [cols, rows], "cells": count, "duration_ms": sum(delays)}


def audit(catalog: Path, repo_root: Path, drive_root: Path, package_root: Path) -> dict[str, Any]:
    payload = json.loads(catalog.read_text(encoding="utf-8"))
    rows = payload.get("assets", payload.get("resources", []))
    evidence = set()
    contracts = {}
    for file in sorted((repo_root / "design/studio/overrides").glob("*.json")):
        for record in json.loads(file.read_text()).get("records", []):
            for artifact in record.get("artifacts", []):
                dims = artifact.get("dimensions")
                if isinstance(dims, list) and len(dims)==2:
                    key = (artifact.get("store"), artifact.get("path"), artifact.get("sha256"))
                    if artifact.get("role") == "evidence":
                        evidence.add(key)
                    contracts.setdefault(key, set()).add(tuple(dims))
    specs = {}
    private = {}
    for name, path, spec in mvp_specs(repo_root):
        source = "drive"
        if path.startswith("mvp-assets/"):
            source = "private_mvp"
            private[path] = dict(source=source, source_path=path, resource_type="image",
                                 sha256=spec["sha256"], bytes=spec.get("bytes"),
                                 width_px=spec["dimensions"][0], height_px=spec["dimensions"][1])
        specs.setdefault((source, path), []).append((name, spec))
    results=[]
    private_results=[]
    for row in [*rows, *private.values()]:
        if row.get("resource_type") != "image":
            continue
        source=row.get("source"); root=repo_root if source=="github" else drive_root if source=="drive" else package_root if source=="package" else None
        is_private = source == "private_mvp" and row is private.get(row.get("source_path"))
        if is_private:
            root = catalog.parent / "mvp-assets"
        rel=row.get("storage_path") if source=="package" else row.get("source_path")
        local = rel.removeprefix("mvp-assets/") if is_private else rel
        target=(root / local).resolve() if root and isinstance(rel,str) and rel and "\\" not in rel else None
        if target is not None and not target.is_relative_to(root.resolve()):
            target=None
        bindings = specs.get((source, rel), [])
        geometry = None
        state="NOT_VERIFIED"; reason="archivo local no disponible"; actual=None; actual_bytes=None; actual_frames=None; actual_sha=None
        if target is not None and target.is_file():
            raw=target.read_bytes(); actual_bytes=len(raw); actual_sha=hashlib.sha256(raw).hexdigest()
            p,expected=profile(row)
            sizes = set(contracts.get((source, rel, actual_sha), set()))
            sizes.update(tuple(spec["dimensions"]) for _, spec in bindings)
            sheets = [spec for _, spec in bindings if "cell" in spec]
            if sheets or (bindings and "atlas" in Path(rel).stem.casefold()):
                p = "atlas_or_sequence"
            if len(sizes)==1 and (not expected or (source, rel, actual_sha) in evidence) and p!="atlas_or_sequence":
                p,expected="manifest_canvas",next(iter(sizes))
            sha_ok=actual_sha==row.get("sha256")
            size_ok=actual_bytes==int(row.get("size_bytes",row.get("bytes",-1)) or -1)
            if is_private and row["bytes"] is None:
                size_ok = True  # SHA pinned, no separate length declared.
            if bindings and any(spec["sha256"] != actual_sha or spec.get("bytes", actual_bytes) != actual_bytes
                                for _, spec in bindings):
                sha_ok = False
            try:
                if target.suffix.casefold()==".svg":
                    root=ET.fromstring(raw)
                    viewbox=root.attrib.get("viewBox","").replace(","," ").split()
                    w=root.attrib.get("width","").removesuffix("px");h=root.attrib.get("height","").removesuffix("px")
                    actual=(int(float(w)),int(float(h))) if w and h else (int(float(viewbox[2])),int(float(viewbox[3]))) if len(viewbox)==4 else None
                else:
                    with Image.open(io.BytesIO(raw)) as image:
                        image.load()
                        actual=(int(image.width),int(image.height))
                        if getattr(image,"n_frames",1)>1:
                            frames=[]
                            delays=[]
                            for frame in ImageSequence.Iterator(image):
                                frame.load()
                                delays.append(frame.info.get("duration"))
                                frames.append((int(frame.width),int(frame.height)))
                            actual_frames=frames
                if actual_frames:
                    p = "atlas_or_sequence"
                    if any(size != actual for size in actual_frames):
                        raise ValueError("frame dimensions")
                    for _, spec in bindings:
                        count = spec.get("frames", len(delays))
                        if count != len(delays):
                            raise ValueError("frame count")
                        declared = spec.get("frame_delays_ms")
                        if not declared and "frame_ms" in spec:
                            declared = [spec["frame_ms"]] * count
                        if declared is None:
                            continue
                        if (delays != declared or any(type(d) is not int or d <= 0 for d in delays)
                                or sum(delays) != spec.get("duration_ms", sum(delays))):
                            raise ValueError("GIF timing")
                        p = "manifest_gif"
                elif sheets and actual:
                    expected = tuple(sheets[0]["dimensions"])
                    for sheet in sheets:
                        checked = atlas_geometry(sheet, actual)
                        if checked:
                            geometry = checked
                            p = "manifest_atlas"
                catalog_dims_ok=actual is None or actual==(int(row.get("width_px") or 0),int(row.get("height_px") or 0))
                dims_ok=actual==expected if expected else catalog_dims_ok
                if len(sizes)>1 or (sizes and actual not in sizes) or not sha_ok or not size_ok or not catalog_dims_ok or (expected and not dims_ok):
                    state="FAIL";reason="SHA, bytes, catálogo o dimensiones del perfil aplicable difieren"
                elif actual is None or p in {"NOT_VERIFIED_PROFILE","atlas_or_sequence"} or (p=="master_original" and not sizes):
                    state="NOT_VERIFIED";reason="perfil/metadata de celda o ancla insuficiente" if p=="atlas_or_sequence" else "integridad de catálogo comprobada; sin perfil dimensional explícito"
                else:
                    state="PASS";reason="SHA, dimensiones reales y bytes declarados (si existen) coinciden con el perfil explícito"
            except Exception as exc:
                if not bindings and sha_ok and size_ok and p in {"NOT_VERIFIED_PROFILE","atlas_or_sequence"}:
                    state="NOT_VERIFIED";reason="formato no rasterizable por Pillow o metadatos de perfil insuficientes"
                else:
                    state="FAIL";reason=f"error de decodificación o de contrato dimensional: {type(exc).__name__}"
        else:
            p,_=profile(row)
        destination = private_results if is_private else results
        destination.append({"manifests":[name for name, _ in bindings],"atlas":geometry,"asset_id":row.get("id"),"discipline":row.get("discipline"),"source":source,
                        "source_path":rel,"revision":row.get("version"),"sha_expected":row.get("sha256"),
                        "sha_actual":actual_sha,"bytes_expected":row.get("size_bytes",row.get("bytes")),
                        "bytes_actual":actual_bytes,"dimensions_expected":list(expected) if actual_sha and expected else None,
                        "dimensions_actual":list(actual) if actual else None,"frames_actual":len(actual_frames or []),
                        "profile":p,"state":state,"reason":reason})
    indexed = {(row["source"], row["source_path"]) for row in results + private_results}
    unindexed = [{"source": source, "source_path": path, "state": "NOT_VERIFIED",
                  "reason": "referencia sin entrada en catálogo", "manifests": [name for name, _ in entries]}
                 for (source, path), entries in specs.items() if (source, path) not in indexed]
    counts={name:sum(1 for row in results if row["state"]==name) for name in ("PASS","FAIL","NOT_VERIFIED","NOT_APPLICABLE")}
    return {"schema":"nexus-dimensional-audit-v001","generated_at":datetime.now(timezone.utc).isoformat(timespec="seconds"),"contract":"design/studio/resource-dimension-contract-v001.json",
            "scope":"Dimensiones e integridad. Sin aprobación artística, reproducción ni integración.",
            "unindexed":unindexed,"private_mvp":private_results,"record_count":len(rows),"image_count":len(results),"counts":counts,"results":results}

def main() -> int:
    parser=argparse.ArgumentParser()
    parser.add_argument("--catalog",type=Path,required=True);parser.add_argument("--repo-root",type=Path,required=True)
    parser.add_argument("--drive-root",type=Path,required=True);parser.add_argument("--package-root",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args(); result=audit(args.catalog,args.repo_root,args.drive_root,args.package_root)
    args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"record_count":result["record_count"],"image_count":result["image_count"],"counts":result["counts"]},ensure_ascii=False))
    return 1 if result["counts"]["FAIL"] or any(r["state"] == "FAIL" for r in result["private_mvp"]) else 0
if __name__=="__main__": raise SystemExit(main())
