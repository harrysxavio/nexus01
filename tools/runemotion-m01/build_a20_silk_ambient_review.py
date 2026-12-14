#!/usr/bin/env python3
"""Build private 410x502 review still and GIF for the new A20 silk layer.

The generated layer is independent of the scene and actors. Source art remains
read-only; all outputs are written to the caller's private review directory.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image


REPO = Path(__file__).resolve().parents[2]
MANIFEST_PATH = REPO / "prototype/runemotion-m01/manifest-mvp-a20-v001.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verified(root: Path, asset: dict) -> Image.Image:
    path = (root / asset["path"]).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise RuntimeError(f"missing asset: {asset['path']}")
    if digest(path) != asset["sha256"]:
        raise RuntimeError(f"SHA256 mismatch: {asset['path']}")
    image = Image.open(path).convert("RGBA")
    if list(image.size) != asset["dimensions"]:
        raise RuntimeError(f"dimensions mismatch: {asset['path']}")
    return image


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--drive-root", type=Path, required=True)
    parser.add_argument("--data-root", type=Path, required=True)
    parser.add_argument("--review-out", type=Path, required=True)
    args = parser.parse_args()
    args.review_out.mkdir(parents=True, exist_ok=True, mode=0o700)

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assets = manifest["assets"]
    background = verified(args.drive_root, assets["cameraC"])
    tovan_atlas = verified(args.drive_root, assets["tovanT01"])
    enemy_atlas = verified(args.data_root, assets["hilanderaH01"])
    silk = verified(args.data_root, assets["ambientSilk"])

    # Match the reviewed screen area at native ratio, crop at the canvas edge,
    # and leave the original background/actor masters untouched.
    target_w = 420
    target_h = round(silk.height * target_w / silk.width)
    silk_layer = silk.resize((target_w, target_h), Image.Resampling.LANCZOS)
    t01 = tovan_atlas.crop((0, 0, 96, 112)).resize((192, 224), Image.Resampling.NEAREST)
    h01 = enemy_atlas.crop((0, 0, 224, 192))

    still = background.copy()
    still_silk = silk_layer.copy()
    still_silk.putalpha(still_silk.getchannel("A").point(lambda p: round(p * 0.82)))
    still.alpha_composite(still_silk, (-5, -30))
    still.alpha_composite(h01, (182, 80))
    still.alpha_composite(t01, (8, 58))
    png_path = args.review_out / "a20-silk-ambient-context-410x502-v002.png"
    still.save(png_path, optimize=True)

    frames = []
    for dy, opacity in ((0, 0.72), (2, 0.82), (4, 0.92), (2, 0.82)):
        frame = background.copy()
        moving_silk = silk_layer.copy()
        moving_silk.putalpha(moving_silk.getchannel("A").point(lambda p, o=opacity: round(p * o)))
        frame.alpha_composite(moving_silk, (-5, -30 + dy))
        frame.alpha_composite(h01, (182, 80))
        frame.alpha_composite(t01, (8, 58))
        frames.append(frame.convert("RGB"))
    gif_path = args.review_out / "a20-silk-ambient-context-v002.gif"
    frames[0].save(gif_path, save_all=True, append_images=frames[1:], loop=0,
                   duration=[700, 700, 700, 700], optimize=False, disposal=2)

    receipt = {
        "schema": "rb11-a20-ambient-review-v002",
        "status": "candidate_pending_perceptual_and_owner_review",
        "canvas": [410, 502],
        "layer": "A20_AMBIENT_SILK_V002",
        "placement": {"width": target_w, "offset": [-5, -30], "opacity_review_still": 0.82,
                      "order": "background < ambient silk < H01 < T01"},
        "motion_preview": {"type": "ambient-only four-pixel vertical sway and slow alpha shimmer", "frames": 4,
                           "duration_ms": [700, 700, 700, 700],
                           "world_state_change": False},
        "inputs": {key: {"path": assets[key]["path"], "sha256": assets[key]["sha256"],
                         "dimensions": assets[key]["dimensions"]}
                   for key in ("cameraC", "tovanT01", "hilanderaH01", "ambientSilk")},
        "outputs": {},
        "review": {"technical": "PASS: source hashes/dimensions verified; originals unchanged",
                   "perceptual": "NOT_VERIFIED: awaiting RB02/RB07/RB08 and owner review",
                   "integration": "candidate in A20 Cámara C; no combat result/event mutation"},
    }
    for path in (png_path, gif_path):
        receipt["outputs"][path.name] = {"sha256": digest(path), "bytes": path.stat().st_size}
    receipt_path = args.review_out / "manifest-a20-silk-ambient-review-v002.json"
    receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    receipt_path.chmod(0o600)
    for path in (png_path, gif_path):
        path.chmod(0o600)
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
