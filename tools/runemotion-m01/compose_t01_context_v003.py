#!/usr/bin/env python3
"""Compose the verified T01 candidate and static K0 on the RB07 v003 camera.

This is a private diagnostic projection. It does not edit or approve the RB07
layout, validate collision/occlusion, or play an unapproved H01/H02 animation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[2]
LAYOUT = ROOT / "design/combat/rb07/runemotion-m01/context-layout-v003.json"
EXPECTED_C = "023249fe313d526406ce11180dd9e503e614f8aa3c2fef6b4145b0c1fe7b85bd"
EXPECTED_T01 = "fc9bc032bbf20670ad729c3ee5d5545cf5cacd4529302332425478fcea7cb426"
EXPECTED_K0 = "2e8b595dcbabb8d3ebbe52d5e6e0610bd6ee803042877ef3c6554c2b473f04c1"
SEQUENCE = [0, 1, 2, 3, 2, 1]
DURATIONS_MS = [560, 240, 240, 480, 320, 320]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--background", type=Path, required=True)
    parser.add_argument("--t01-atlas", type=Path, required=True)
    parser.add_argument("--hilandera-k0", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    layout = json.loads(LAYOUT.read_text(encoding="utf-8"))
    sources = (("C", args.background, EXPECTED_C),
               ("T01", args.t01_atlas, EXPECTED_T01),
               ("K0", args.hilandera_k0, EXPECTED_K0))
    for name, path, expected in sources:
        actual = sha(path)
        if actual != expected:
            raise SystemExit(f"{name} SHA mismatch: expected {expected}, got {actual}")

    bg = Image.open(args.background).convert("RGBA")
    atlas = Image.open(args.t01_atlas).convert("RGBA")
    k0 = Image.open(args.hilandera_k0).convert("RGBA")
    if bg.size != tuple(layout["canvas"]) or bg.size != (410, 502):
        raise SystemExit("C canvas differs from the verified CONTEXTO v003 canvas")
    if atlas.size != (384, 112) or k0.size != (224, 192):
        raise SystemExit("unexpected T01 atlas or K0 cell size")
    actor = layout["actors"]["Tovan"]
    enemy = layout["actors"]["RB05-055"]
    if actor["start"] != [104, 274] or actor["scale"] != 2 or actor["pivot"] != [48, 108]:
        raise SystemExit("Tovan anchor/scale/pivot does not match v003")
    if enemy["start"] != [296, 246]:
        raise SystemExit("K0 diagnostic anchor does not match v003")

    args.out.mkdir(parents=True, exist_ok=True)
    frames: list[Image.Image] = []
    overlay = Image.new("RGBA", (410, 502), (0, 0, 0, 0))
    for pose_index in SEQUENCE:
        scene = bg.copy()
        # Static K0 is an explicitly unapproved fallback; never interpolate K2.
        scene.alpha_composite(k0, (184, 80))  # anchor 296,246 minus candidate pivot 112,166
        overlay.alpha_composite(k0, (184, 80))
        pose = atlas.crop((pose_index * 96, 0, (pose_index + 1) * 96, 112))
        pose = pose.resize((192, 224), Image.Resampling.NEAREST)
        scene.alpha_composite(pose, (8, 58))  # anchor 104,274 minus pivot (48,108) at 2x
        overlay.alpha_composite(pose, (8, 58))
        draw = ImageDraw.Draw(scene)
        draw.rectangle((0, 0, 409, 34), fill=(10, 15, 19, 220))
        draw.text((8, 7), f"CONTEXTO v003 | DIAGNOSTICO | T01 {pose_index} + K0 estatica",
                  fill=(255, 223, 135, 255))
        draw.text((8, 482), "K0 candidata; sin HUD, mascara ni QA perceptual/aprobacion",
                  fill=(255, 223, 135, 255), stroke_width=1, stroke_fill=(0, 0, 0, 255))
        frames.append(scene.convert("RGB"))

    gif_path = args.out / "scene-context-v003-t01-k0-review-410x502.gif"
    png_path = args.out / "scene-context-v003-t01-k0-review-410x502.png"
    overlay_path = args.out / "scene-context-v003-overlay-410x502.png"
    frames[0].save(gif_path, save_all=True, append_images=frames[1:],
                   duration=DURATIONS_MS, loop=0, disposal=2, optimize=False)
    frames[0].save(png_path, optimize=False)
    overlay.save(overlay_path, optimize=False)
    decoded = Image.open(gif_path)
    decoded_durations = []
    for i in range(decoded.n_frames):
        decoded.seek(i)
        decoded_durations.append(decoded.info["duration"])
    if decoded.n_frames != len(SEQUENCE) or decoded_durations != DURATIONS_MS:
        raise SystemExit("GIF decode/frame duration check failed")

    report = {
        "status": "diagnostic_candidate_not_approved",
        "layout_path": "design/combat/rb07/runemotion-m01/context-layout-v003.json",
        "layout_sha256": sha(LAYOUT),
        "scene_id": "A20.S04",
        "canvas": [410, 502],
        "camera": "CONTEXTO v003",
        "sources": {name: {"path": str(path), "sha256": digest, "bytes": path.stat().st_size}
                    for name, path, digest in sources},
        "Tovan": {"anchor": [104, 274], "pivot": [48, 108], "scale": 2,
                  "top_left": [8, 58], "root_motion": [0, 0]},
        "RB05-055": {"pose": "K0 static fallback", "anchor": [296, 246],
                     "pivot_candidate": [112, 166], "scale": 1, "top_left": [184, 80]},
        "sequence": SEQUENCE,
        "frame_durations_ms": decoded_durations,
        "cycle_ms": sum(decoded_durations),
        "G01_visible": False,
        "HUD": "NOT_VERIFIED; no HUD source in authorized inputs",
        "occlusion_perceptual": "NOT_VERIFIED",
        "owner_approval": "PENDING",
        "hardware": "NOT_VERIFIED",
        "outputs": {p.name: {"sha256": sha(p), "bytes": p.stat().st_size}
                    for p in (gif_path, png_path, overlay_path)},
    }
    report_path = args.out / "scene-context-v003-t01-k0-review-qa.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
