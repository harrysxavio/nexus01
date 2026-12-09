#!/usr/bin/env python3
"""Compose a labeled, noncanonical RM-07 v004 L1 review image.

Inputs are read-only; output goes to a caller-selected directory. This does not
validate occlusion, collision, artistic approval, or physical display.
"""
import argparse
import hashlib
from pathlib import Path
from PIL import Image, ImageDraw

T01_ATLAS_SHA = "fc9bc032bbf20670ad729c3ee5d5545cf5cacd4529302332425478fcea7cb426"
K0_SHA = "2e8b595dcbabb8d3ebbe52d5e6e0610bd6ee803042877ef3c6554c2b473f04c1"
C_SHA = "023249fe313d526406ce11180dd9e503e614f8aa3c2fef6b4145b0c1fe7b85bd"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--background", type=Path, required=True)
    p.add_argument("--tovan", type=Path, required=True, help="T01 four-frame atlas 384x112")
    p.add_argument("--hilandera", type=Path, required=True, help="K0 RGBA diagnostic source")
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    expected = ((a.background, C_SHA), (a.tovan, T01_ATLAS_SHA), (a.hilandera, K0_SHA))
    for path, digest in expected:
        if sha(path) != digest:
            raise SystemExit(f"input hash mismatch: {path.name}")
    bg = Image.open(a.background).convert("RGBA")
    k0 = Image.open(a.hilandera).convert("RGBA")
    atlas = Image.open(a.tovan).convert("RGBA")
    if bg.size != (410, 502) or k0.size != (224, 192) or atlas.size != (384, 112):
        raise SystemExit("unexpected source dimensions")

    a.out.mkdir(parents=True, exist_ok=True)
    frames = []
    for idx in range(4):
        scene = bg.copy()
        # Diagnostic candidates projected by RM07 v003 anchors/pivots.
        scene.alpha_composite(k0, (182, 80))  # v004: anchor (294,246), pivot (112,166), 1x
        pose = atlas.crop((idx * 96, 0, (idx + 1) * 96, 112)).resize(
            (192, 224), Image.Resampling.NEAREST)
        scene.alpha_composite(pose, (8, 58))  # anchor (104,274), pivot (48,108), 2x
        draw = ImageDraw.Draw(scene)
        draw.rectangle((0, 0, 409, 34), fill=(10, 15, 19, 220))
        draw.text((8, 7), f"RM-07 v004 | S04 | QA DIAGNOSTICA | T01 frame {idx}",
                  fill=(255, 223, 135, 255))
        draw.text((8, 482), "K0 y T01 candidatos; sin máscara de columna ni QA perceptual",
                  fill=(255, 223, 135, 255), stroke_width=1, stroke_fill=(0, 0, 0, 255))
        frames.append(scene.convert("RGB"))
    for i, frame in enumerate(frames):
        frame.save(a.out / f"rm07-v003-diagnostic-t01-{i}.png", optimize=False)
    # One still contact sheet; no fabricated H01 animation.
    sheet = Image.new("RGB", (820, 1004), (20, 25, 30))
    for i, frame in enumerate(frames):
        sheet.paste(frame, ((i % 2) * 410, (i // 2) * 502))
    sheet.save(a.out / "rm07-v003-diagnostic-contact-sheet.png", optimize=False)
    print("wrote 4 labeled stills and one contact sheet; no H01/H02 animation generated")


if __name__ == "__main__":
    main()
