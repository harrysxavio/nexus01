#!/usr/bin/env python3
"""Read-only RB05 source and defect inspection for K0/K1/K2 v003.

The script verifies the locked local mirror, runs declared raster checks and
creates private annotated evidence. It never edits the input sprites.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import PIL
from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[2]
LOCK = ROOT / "design/asset-manifest-rb11-m01-l1.json"
SPEC = ROOT / "design/enemies/rm05-hilandera-repair-ola4-v004.json"
LAYOUT = ROOT / "design/combat/rb07/runemotion-m01/context-layout-v004.json"
POSE_NAMES = ("K0", "K1", "K2")
NEUTRAL_ROIS = (
    ("abdomen_right_matte", (160, 30, 184, 85)),
    ("right_distal_interleg_gap", (185, 123, 201, 158)),
    ("left_inner_leg_gap", (60, 125, 83, 156)),
    ("mouth_lower_edge", (77, 125, 127, 144)),
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def image_hash(path: Path) -> dict[str, object]:
    return {"sha256": sha(path), "bytes": path.stat().st_size}


def neutral_edge_candidates(image: Image.Image, rect: tuple[int, int, int, int]) -> list[dict[str, object]]:
    rgb = image.convert("RGBA")
    px = rgb.load()
    x0, y0, x1, y1 = rect
    found = []
    for y in range(y0, y1):
        for x in range(x0, x1):
            r, g, b, a = px[x, y]
            if a != 255 or max(r, g, b) - min(r, g, b) > 12 or min(r, g, b) < 105 or max(r, g, b) > 175:
                continue
            if any(px[nx, ny][3] == 0 for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))):
                found.append({"xy": [x, y], "rgb": [r, g, b]})
    return found


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mirror", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    layout = json.loads(LAYOUT.read_text(encoding="utf-8"))
    by_path = {entry["path"]: entry for entry in lock["drive_inputs"]}

    required = [
        spec["inputs"]["master"]["path"],
        *(pose["path"] for pose in spec["inputs"]["poses"]),
        *(e["path"] for e in spec["inputs"]["evidence"]),
        layout["background"]["path"],
    ]
    # Evidence assets are locked too, even though the compact input lock lists only 12 priority files.
    expected_by_path = dict(by_path)
    expected_by_path[spec["inputs"]["master"]["path"]] = spec["inputs"]["master"]
    expected_by_path.update({p["path"]: p for p in spec["inputs"]["poses"]})
    expected_by_path.update({e["path"]: e for e in spec["inputs"]["evidence"]})
    expected_by_path.setdefault(layout["background"]["path"], layout["background"])

    sources: dict[str, Path] = {}
    source_report = {}
    for logical in required:
        path = args.mirror / logical
        expected = expected_by_path[logical]
        digest = sha(path)
        size = path.stat().st_size
        ok = digest == expected["sha256"] and size == expected["bytes"]
        source_report[logical] = {"sha256": digest, "bytes": size, "match": ok}
        if not ok:
            raise SystemExit(f"locked source mismatch: {logical}")
        sources[logical] = path

    poses = {
        name: Image.open(sources[spec["inputs"]["poses"][i]["path"]]).convert("RGBA")
        for i, name in enumerate(POSE_NAMES)
    }
    for pose in poses.values():
        alpha_colors = pose.getchannel("A").getcolors(maxcolors=256) or []
        if pose.size != (224, 192) or any(value not in (0, 255) for _, value in alpha_colors):
            raise SystemExit("pose must be 224x192 RGBA with binary alpha")

    # Count only the declared neutral-edge probe. These are candidates for human review, not a matte mask.
    matte_report = {}
    for name, rect in NEUTRAL_ROIS:
        found = neutral_edge_candidates(poses["K0"], rect)
        matte_report[name] = {"xyxy": rect, "count": len(found), "examples": found[:8], "classification": "NOT_VERIFIED"}

    # K0 at the current RB07 v004 diagnostic placement, composited over both flat values and real C.
    bg_path = sources[layout["background"]["path"]]
    bg = Image.open(bg_path).convert("RGBA")
    x, y = layout["actors"]["RB05-055"]["top_left"]
    region = (x, y, x + 224, y + 192)
    real_c_crop = bg.crop(region)
    panels = []
    for name, base in (("dark", (24, 27, 31, 255)), ("light", (239, 239, 239, 255))):
        canvas = Image.new("RGBA", (224, 192), base)
        canvas.alpha_composite(poses["K0"])
        panels.append((name, canvas.convert("RGB")))
    c_panel = real_c_crop.copy()
    c_panel.alpha_composite(poses["K0"])
    panels.append(("CONTEXTO v004 crop", c_panel.convert("RGB")))
    matte_sheet = Image.new("RGB", (896 * 3, 244 + 768), (250, 250, 250))
    draw = ImageDraw.Draw(matte_sheet)
    for i, (name, panel) in enumerate(panels):
        draw.text((i * 224 + 4, 2), f"{name} 1x", fill=(0, 0, 0))
        matte_sheet.paste(panel, (i * 224, 18))
        draw.text((i * 224 + 4, 226), f"{name} 4x nearest", fill=(0, 0, 0))
        matte_sheet.paste(panel.resize((896, 768), Image.Resampling.NEAREST), (i * 896, 244))
    matte_sheet.save(args.out / "k0-matte-review-dark-light-context.png", optimize=False)

    # Annotate maximum search regions only; they are not automatic paint masks.
    roi_sheet = Image.new("RGB", (224 * 2, 192 + 48), (250, 250, 250))
    draw = ImageDraw.Draw(roi_sheet)
    for i, name in enumerate(("K1", "K2")):
        tile = poses[name].convert("RGB")
        td = ImageDraw.Draw(tile)
        if name == "K1":
            for job in spec["repair_jobs"]:
                if job["id"] == "RB11-06A":
                    for box in job["inspection_regions"]:
                        td.rectangle(box["xyxy"], outline=(0, 180, 255), width=1)
        else:
            for job in spec["repair_jobs"]:
                if job["id"] == "RB11-06B":
                    for item in job["inspection_regions"]:
                        if "polygon" in item:
                            td.line(item["polygon"] + [item["polygon"][0]], fill=(255, 35, 45), width=1)
                        elif "xyxy" in item:
                            td.rectangle(item["xyxy"], outline=(255, 185, 0), width=1)
        draw.text((i * 224 + 4, 2), f"{name} v003 | search regions only", fill=(0, 0, 0))
        roi_sheet.paste(tile, (i * 224, 24))
    roi_sheet.resize((1344, 864), Image.Resampling.NEAREST).save(args.out / "k1-k2-search-regions-6x.png", optimize=False)

    # Declared exact raster comparisons that can be checked without anatomical judgment.
    k0k1_rows_equal = poses["K0"].crop((0, 153, 224, 192)).tobytes() == poses["K1"].crop((0, 153, 224, 192)).tobytes()
    job_k2 = next(j for j in spec["repair_jobs"] if j["id"] == "RB11-06B")
    protected = spec["protection"]["K2_exact_vs_K0"]["rects_xyxy"]
    k2_support_equal = all(poses["K0"].crop(tuple(r)).tobytes() == poses["K2"].crop(tuple(r)).tobytes() for r in protected)
    tip_counts = {
        key: sum(count for count, value in poses["K2"].crop(tuple(rect)).getchannel("A").getcolors(maxcolors=256) or [] if value)
        for key, rect in zip(("R1_old_tip", "L1_old_tip"), spec["protection"]["K2_lifted_old_tip_neighborhoods_xyxy"])
    }
    tests = {
        "locked_local_sources_sha_and_bytes": "PASS",
        "pose_dimensions_and_binary_alpha": "PASS",
        "K0_K1_rows_153_191_exact": "PASS" if k0k1_rows_equal else "FAIL",
        "K2_four_protected_support_patches_exact_K0": "PASS" if k2_support_equal else "FAIL",
        "K2_old_lifted_tip_windows_empty": "PASS" if all(v == 0 for v in tip_counts.values()) else "FAIL",
        "K0_neutral_edge_classification": "NOT_VERIFIED; candidate counts are not a matte diagnosis",
        "K1_joint_and_occlusion_perceptual_review": "NOT_VERIFIED; RB05/RB08 review required",
        "K2_local_repair_and_underpaint_support": "BLOCKED; no source-backed raised-pose underpaint/layer map in the supplied views",
        "H01_motion": "BLOCKED pending K0 RB05/RB08 review",
        "H02_clip": "BLOCKED pending corrected K1/K2 RB05/RB08 review",
    }
    if "FAIL" in tests.values():
        raise SystemExit("a declared exact raster comparison failed")

    outputs = (args.out / "k0-matte-review-dark-light-context.png", args.out / "k1-k2-search-regions-6x.png")
    report = {
        "schema": "rb11-hilandera-source-inspection-v001",
        "status": "source_verified_diagnostic_only",
        "scene": "A20.S04",
        "layout": {"path": str(LAYOUT.relative_to(ROOT)), "sha256": sha(LAYOUT), "version": "v004 current diagnostic"},
        "inputs": source_report,
        "tools": {"python": "3.12.3", "pillow": PIL.__version__, "numpy": "not used"},
        "K0_neutral_edge_candidates": matte_report,
        "exact_raster_checks": {"K0_K1_rows_153_191_equal": k0k1_rows_equal, "K2_support_rectangles_exact_K0": k2_support_equal, "K2_old_lifted_tip_alpha_present": tip_counts},
        "tests": tests,
        "review_question_RB05": "Provide source-backed raised-pose segment/underpaint and front/behind layer map for R1 and L1 at the two bend joins, including which portions of the flattened K2 wedge may be removed and where R1/R2 and L1/L2 overlap. Confirm whether V08 is sufficient for those exact surfaces or supply an approved source patch; do not infer roots or contacts.",
        "review_question_RB05_RB08": "Classify the listed K0 neutral edge candidates as genuine material/highlights or confirmed matte/shadow, by ROI and coordinates. No pixels were changed.",
        "outputs": {p.name: image_hash(p) for p in outputs},
        "approval": "none; no pose modified, no H01/H02 generated, no layout changed",
    }
    report_path = args.out / "hilandera-source-inspection.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
