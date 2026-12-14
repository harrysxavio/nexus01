#!/usr/bin/env python3
"""Build private sprite candidates and context GIFs from generated source art.

The script never edits masters. It pins both approved references, preserves
alpha, places complete poses at the existing A20 anchors, and writes outputs
only to the caller-provided private directory.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image


TOVAN_MASTER_SHA = "c30cf1ad89af3ac40840f33ed9e6998190f564789cedf879be9a54b96e0bf122"
TOVAN_T01_SHA = "fc9bc032bbf20670ad729c3ee5d5545cf5cacd4529302332425478fcea7cb426"
HILANDERA_MASTER_SHA = "2e8b595dcbabb8d3ebbe52d5e6e0610bd6ee803042877ef3c6554c2b473f04c1"
CAMERA_SHA = "023249fe313d526406ce11180dd9e503e614f8aa3c2fef6b4145b0c1fe7b85bd"
H01_SHA = "dd20abbb9e7ed270047abddfe2606f1da519e11488e0573af444ca272e9c9d73"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(path: Path, expected: str) -> Image.Image:
    if not path.is_file() or sha(path) != expected:
        raise RuntimeError(f"missing or divergent pinned source: {path.name}")
    return Image.open(path).convert("RGBA")


def premult_resize(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    rgba = image.convert("RGBA")
    alpha = rgba.getchannel("A")
    rgb = rgba.convert("RGB")
    # Premultiply before filtering to avoid bright fringes around transparency.
    premult = Image.new("RGB", rgba.size)
    source, dest = rgb.load(), premult.load()
    alphas = alpha.load()
    for y in range(rgba.height):
        for x in range(rgba.width):
            a = alphas[x, y]
            r, g, b = source[x, y]
            dest[x, y] = (r * a // 255, g * a // 255, b * a // 255)
    premult = premult.resize(size, Image.Resampling.LANCZOS)
    alpha = alpha.resize(size, Image.Resampling.LANCZOS)
    out = Image.new("RGBA", size)
    pixels, mask, target = premult.load(), alpha.load(), out.load()
    for y in range(size[1]):
        for x in range(size[0]):
            a = mask[x, y]
            if a:
                r, g, b = pixels[x, y]
                target[x, y] = (min(255, r * 255 // a), min(255, g * 255 // a), min(255, b * 255 // a), a)
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mirror", type=Path, required=True)
    parser.add_argument("--data-root", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True, mode=0o700)
    data = args.data_root / "mvp-assets/a20-battle-v001"
    raw_tovan = verify(data / "tovan-strike-strip-source.png",
                       "0e1d71c0b43ed9e079e78797e6b3496ba1ae29bf29d9caafe1f5edc6f32675fd")
    raw_hilandera = verify(data / "hilandera-lunge-source.png",
                           "cacda317fb3aaba2eb0e91bc91dd16db8f73c5365e9c7281e92496620d432437")
    raw_fx = verify(data / "impact-vfx-source.png",
                    "a02a535b499de5c9fc9a71ee561babc0a6139f24d737c6255728f4317865cbd0")
    tovan_master = verify(args.mirror / "design/characters/ursak/bambu/tovan/sprites/base-v014.png", TOVAN_MASTER_SHA)
    tovan_t01 = verify(args.mirror / "design/characters/ursak/bambu/tovan/qa/rm08-l1-t01-candidate-v001/t01-candidate-atlas.png", TOVAN_T01_SHA)
    spider_master = verify(args.mirror / "design/enemies/rm05-qa/hilandera-k0-v003.png", HILANDERA_MASTER_SHA)
    camera = verify(args.mirror / "design/environments/bosque/camara-hilandera/revision-rm03-v001/camara-c-preview-410x502.png", CAMERA_SHA)
    h01 = verify(args.data_root / "mvp-assets/h01-v001/hilandera-h01-candidate-atlas.png", H01_SHA)
    if raw_tovan.width % 3 or raw_tovan.height < 1:
        raise RuntimeError("Tovan strip must have three equal frames")
    cell_w = raw_tovan.width // 3
    frames = []
    for i in range(3):
        panel = raw_tovan.crop((i * cell_w, 0, (i + 1) * cell_w, raw_tovan.height))
        # One common scale is calculated from the attack cell; no pose is
        # independently normalized. Feet share the bottom anchor.
        box = panel.getchannel("A").point(lambda value: 255 if value >= 96 else 0).getbbox()
        if not box:
            raise RuntimeError("Tovan frame has no opaque pose")
        crop = panel.crop(box)
        if i == 0:
            scale = 208 / crop.height
        resized = premult_resize(crop, (round(crop.width * scale), 208))
        if resized.width > 224:
            raise RuntimeError("Tovan attack pose exceeds the combat cell")
        cell = Image.new("RGBA", (192, 224))
        x = (192 - resized.width) // 2
        cell.alpha_composite(resized, (x, 220 - resized.height))
        frames.append(cell)
    tovan_atlas = Image.new("RGBA", (192 * 3, 224))
    for i, frame in enumerate(frames):
        tovan_atlas.alpha_composite(frame, (i * 192, 0))

    # Keep the enemy key at the exact existing 224x192 display cell.
    hbox = raw_hilandera.getchannel("A").point(lambda value: 255 if value >= 96 else 0).getbbox()
    if not hbox:
        raise RuntimeError("Hilandera lunge has no opaque pose")
    hcrop = raw_hilandera.crop(hbox)
    lunge = premult_resize(hcrop, (224, 192))
    fx_box = raw_fx.getchannel("A").point(lambda value: 255 if value >= 96 else 0).getbbox()
    if not fx_box:
        raise RuntimeError("impact VFX has no visible pixels")
    fx_crop = raw_fx.crop(fx_box)
    impact = premult_resize(fx_crop, (128, 128))

    tovan_path = args.out / "tovan-unarmed-strike-atlas-v001.png"
    lunge_path = args.out / "hilandera-lunge-key-v001.png"
    fx_path = args.out / "a20-impact-vfx-v001.png"
    tovan_atlas.save(tovan_path, optimize=True)
    lunge.save(lunge_path, optimize=True)
    impact.save(fx_path, optimize=True)

    h_idle = h01.crop((0, 0, 224, 192))
    t_idle = tovan_t01.crop((0, 0, 96, 112)).resize((192, 224), Image.Resampling.NEAREST)
    frames_t = []
    for index, duration in ((0, 180), (1, 140), (2, 300)):
        scene = camera.copy()
        scene.alpha_composite(h_idle, (182, 80))
        scene.alpha_composite(frames[index], (8, 58))
        if index == 1:
            scene.alpha_composite(impact, (217, 138))
        frames_t.append(scene.convert("RGB"))
    tgif = args.out / "a20-tovan-strike-context-410x502-v001.gif"
    frames_t[0].save(tgif, save_all=True, append_images=frames_t[1:], loop=0,
                     duration=[180, 140, 300], optimize=False, disposal=2)

    frames_h = []
    for key, duration in (("idle", 180), ("lunge", 160), ("recover", 300)):
        scene = camera.copy()
        scene.alpha_composite(t_idle, (8, 58))
        scene.alpha_composite(lunge if key == "lunge" else h_idle, (182, 80))
        if key == "lunge":
            scene.alpha_composite(impact, (119, 146))
        frames_h.append(scene.convert("RGB"))
    hgif = args.out / "a20-hilandera-lunge-context-410x502-v001.gif"
    frames_h[0].save(hgif, save_all=True, append_images=frames_h[1:], loop=0,
                     duration=[180, 160, 300], optimize=False, disposal=2)

    receipt = {
        "schema": "rb11-a20-battle-art-v001",
        "status": "candidate_pending_perceptual_review",
        "ruleset": "A20_BATTLE_PROTOTYPE_001",
        "canvas": [410, 502],
        "source_masters": {
            "Tovan base-v014": {"sha256": TOVAN_MASTER_SHA, "dimensions": list(tovan_master.size)},
            "Tovan T01 candidate": {"sha256": TOVAN_T01_SHA, "dimensions": list(tovan_t01.size), "approval": "candidate"},
            "Hilandera K0 v003": {"sha256": HILANDERA_MASTER_SHA, "dimensions": list(spider_master.size)},
            "Cámara C": {"sha256": CAMERA_SHA, "dimensions": list(camera.size)},
            "H01 candidate": {"sha256": H01_SHA, "dimensions": list(h01.size)},
        },
        "poses": {
            "Tovan unarmed strike": {"source_method": "ImageGen edit/strip from approved base-v014", "frames": 3,
                                      "cell": [192, 224], "sequence": [0, 1, 2],
                                      "durations_ms": [180, 140, 300], "identity": "candidate, not owner-approved"},
            "Hilandera lunge": {"source_method": "ImageGen edit from K0 v003", "frames": 1,
                                "cell": [224, 192], "identity": "candidate, not custodian-approved"},
        },
        "visual_lock": {"master_sha_verified": True, "master_modified": False,
                        "identity_and_anatomy": "pending human review", "integration": "prototype only"},
        "outputs": {},
    }
    for path in (tovan_path, lunge_path, fx_path, tgif, hgif):
        path.chmod(0o600)
        receipt["outputs"][path.name] = {"sha256": sha(path), "bytes": path.stat().st_size,
                                         "dimensions": list(Image.open(path).size)}
    receipt_path = args.out / "manifest-a20-battle-art-v001.json"
    receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    receipt_path.chmod(0o600)
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
