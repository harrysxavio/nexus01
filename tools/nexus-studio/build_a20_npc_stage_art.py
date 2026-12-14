#!/usr/bin/env python3
"""Create small transparent stage cutouts from verified NEXUS turnaround masters.

Originals are never modified. The output is a presentation candidate; it does
not imply artistic approval. Background removal is flood-fill only, so gray
detail enclosed by the painted silhouette remains intact.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import deque
from pathlib import Path

from PIL import Image, ImageFilter

SOURCES = {
    "edris": ("design/npcs/edris-turnaround-360.png",
              "c1cc9ea765711a9ba3ad98341e93b9a60e680ace09fd428cc51cdeeb7aa63f52"),
    "fen": ("design/npcs/fen-turnaround-360.png",
            "2c1b2ead628025216bc8c398bf88cf0c39247cff56a6a84ea450d05c4c1cf664"),
}


def near_background(pixel: tuple[int, ...]) -> bool:
    r, g, b = pixel[:3]
    return max(r, g, b) - min(r, g, b) <= 18 and 75 <= (r + g + b) // 3 <= 170


def cutout(source: Path, target: Path, source_sha: str) -> dict[str, object]:
    raw = source.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != source_sha:
        raise SystemExit(f"source SHA mismatch: {source}")
    image = Image.open(source).convert("RGBA")
    if image.size != (2172, 724):
        raise SystemExit(f"unexpected source dimensions: {image.size}")
    # First front-facing standing view. Its painted extent is localized here.
    crop = image.crop((30, 32, 286, 684))
    px = crop.load()
    w, h = crop.size
    seen = bytearray(w * h)
    queue: deque[tuple[int, int]] = deque()
    for x in range(w):
        for y in (0, h - 1):
            if near_background(px[x, y]):
                seen[y * w + x] = 1
                queue.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if near_background(px[x, y]) and not seen[y * w + x]:
                seen[y * w + x] = 1
                queue.append((x, y))
    while queue:
        x, y = queue.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                pos = ny * w + nx
                if not seen[pos] and near_background(px[nx, ny]):
                    seen[pos] = 1
                    queue.append((nx, ny))
    alpha = Image.new("L", (w, h), 255)
    alpha.putdata([0 if value else 255 for value in seen])
    # Soften only the cut matte edge; preserve all source color pixels.
    alpha = alpha.filter(ImageFilter.GaussianBlur(radius=0.55))
    crop.putalpha(alpha)
    box = alpha.getbbox()
    if not box:
        raise SystemExit(f"no subject after matte: {source}")
    subject = crop.crop(box)
    subject.thumbnail((230, 360), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (256, 384), (0, 0, 0, 0))
    canvas.alpha_composite(subject, ((256 - subject.width) // 2, 384 - subject.height))
    target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    canvas.save(target, format="PNG", optimize=True)
    return {"path": str(target), "source": str(source), "source_sha256": digest,
            "output_sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
            "dimensions": [256, 384], "state": "candidate_visual_review_required"}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--drive-mirror", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()
    records = {}
    for key, (rel, sha) in SOURCES.items():
        records[key] = cutout(args.drive_mirror / rel,
                              args.out_dir / f"{key}-stage-candidate-v001.png", sha)
    manifest = {"schema": "rb11-a20-npc-stage-candidates-v001",
                "source_contract": "A20 Edris and Fen existing turnarounds; flood-fill matte only",
                "approval": "candidate; perceptual approval required",
                "assets": records}
    manifest_path = args.out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
