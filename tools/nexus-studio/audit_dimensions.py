#!/usr/bin/env python3
"""Read-only dimensional/SHA audit for indexed visual assets; unknown profiles stay NOT_VERIFIED."""
from __future__ import annotations
import argparse
import hashlib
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
    results=[]
    for row in rows:
        if row.get("resource_type") != "image":
            continue
        source=row.get("source"); root=repo_root if source=="github" else drive_root if source=="drive" else package_root if source=="package" else None
        rel=row.get("storage_path") if source=="package" else row.get("source_path")
        target=(root / rel).resolve() if root and isinstance(rel,str) and rel and "\\" not in rel else None
        if target is not None and not target.is_relative_to(root.resolve()):
            target=None
        state="NOT_VERIFIED"; reason="archivo local no disponible"; actual=None; actual_bytes=None; actual_frames=None; actual_sha=None
        if target is not None and target.is_file():
            raw=target.read_bytes(); actual_bytes=len(raw); actual_sha=hashlib.sha256(raw).hexdigest()
            p,expected=profile(row)
            sizes = contracts.get((source, rel, actual_sha), set())
            if len(sizes)==1 and (not expected or (source, rel, actual_sha) in evidence) and p!="atlas_or_sequence":
                p,expected="manifest_canvas",next(iter(sizes))
            sha_ok=actual_sha==row.get("sha256")
            size_ok=actual_bytes==int(row.get("size_bytes",row.get("bytes",-1)) or -1)
            try:
                if target.suffix.casefold()==".svg":
                    root=ET.fromstring(raw)
                    viewbox=root.attrib.get("viewBox","").replace(","," ").split()
                    w=root.attrib.get("width","").removesuffix("px");h=root.attrib.get("height","").removesuffix("px")
                    actual=(int(float(w)),int(float(h))) if w and h else (int(float(viewbox[2])),int(float(viewbox[3]))) if len(viewbox)==4 else None
                else:
                    with Image.open(target) as image:
                        image.load()
                        actual=(int(image.width),int(image.height))
                        if getattr(image,"n_frames",1)>1:
                            frames=[]
                            for frame in ImageSequence.Iterator(image):
                                frame.load()
                                frames.append((int(frame.width),int(frame.height)))
                            actual_frames=frames
                catalog_dims_ok=actual is None or actual==(int(row.get("width_px") or 0),int(row.get("height_px") or 0))
                dims_ok=actual==expected if expected else catalog_dims_ok
                if len(sizes)>1 or (sizes and actual not in sizes) or not sha_ok or not size_ok or not catalog_dims_ok or (expected and not dims_ok):
                    state="FAIL";reason="SHA, bytes, catálogo o dimensiones del perfil aplicable difieren"
                elif actual is None or p in {"NOT_VERIFIED_PROFILE","atlas_or_sequence"} or (p=="master_original" and not sizes):
                    state="NOT_VERIFIED";reason="perfil/metadata de celda o ancla insuficiente" if p=="atlas_or_sequence" else "integridad de catálogo comprobada; sin perfil dimensional explícito"
                else:
                    state="PASS";reason="SHA, bytes y dimensiones reales coinciden con el perfil explícito"
            except Exception as exc:
                if p in {"NOT_VERIFIED_PROFILE","atlas_or_sequence"}:
                    state="NOT_VERIFIED";reason="formato no rasterizable por Pillow o metadatos de perfil insuficientes"
                else:
                    state="FAIL";reason=f"recurso no decodificable bajo perfil explícito: {type(exc).__name__}"
        else:
            p,_=profile(row)
        results.append({"asset_id":row.get("id"),"discipline":row.get("discipline"),"source":source,
                        "source_path":rel,"revision":row.get("version"),"sha_expected":row.get("sha256"),
                        "sha_actual":actual_sha,"bytes_expected":row.get("size_bytes",row.get("bytes")),
                        "bytes_actual":actual_bytes,"dimensions_expected":list(expected) if actual_sha and expected else None,
                        "dimensions_actual":list(actual) if actual else None,"frames_actual":len(actual_frames or []),
                        "profile":p,"state":state,"reason":reason})
    counts={name:sum(1 for row in results if row["state"]==name) for name in ("PASS","FAIL","NOT_VERIFIED","NOT_APPLICABLE")}
    return {"schema":"nexus-dimensional-audit-v001","generated_at":datetime.now(timezone.utc).isoformat(timespec="seconds"),"contract":"design/studio/resource-dimension-contract-v001.json",
            "record_count":len(rows),"image_count":len(results),"counts":counts,"results":results}

def main() -> int:
    parser=argparse.ArgumentParser()
    parser.add_argument("--catalog",type=Path,required=True);parser.add_argument("--repo-root",type=Path,required=True)
    parser.add_argument("--drive-root",type=Path,required=True);parser.add_argument("--package-root",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args(); result=audit(args.catalog,args.repo_root,args.drive_root,args.package_root)
    args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"record_count":result["record_count"],"image_count":result["image_count"],"counts":result["counts"]},ensure_ascii=False))
    return 1 if result["counts"]["FAIL"] else 0
if __name__=="__main__": raise SystemExit(main())
