#!/usr/bin/env python3
"""Build the authorized localized K0 H01 micro-motion candidate.

This tool reproduces only the RB08/RB05 dorsal-mask experiment. It does not
approve a clip, infer hidden anatomy, alter contact supports, or edit sources.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from collections import deque

import numpy as np
from PIL import Image, ImageDraw


SOURCE_SHA = "2e8b595dcbabb8d3ebbe52d5e6e0610bd6ee803042877ef3c6554c2b473f04c1"
MASK_SHA = "01b250c10683c99d8709f0352cd169045e7b9ff69d88a01aed8b5294e8388f9b"
SIZE = (224, 192)
POLYGON = [(95,43),(105,31),(126,22),(153,31),(169,45),(176,59),
           (168,69),(144,67),(115,72),(99,68),(90,56)]
STRENGTHS = (0.0, 0.55, 1.0)
SEQUENCE = (0, 1, 2, 1)
DURATIONS = (720, 360, 560, 360)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def make_mask(source: Image.Image) -> np.ndarray:
    if source.size != SIZE or source.mode != "RGBA":
        raise ValueError("K0 must be 224x192 RGBA")
    region = Image.new("L", SIZE, 0)
    ImageDraw.Draw(region).polygon(POLYGON, fill=255)
    mask = (np.asarray(region) == 255) & (np.asarray(source.getchannel("A")) == 255)
    for _ in range(2):
        eroded = mask.copy()
        eroded[1:, :] &= mask[:-1, :]
        eroded[:-1, :] &= mask[1:, :]
        eroded[:, 1:] &= mask[:, :-1]
        eroded[:, :-1] &= mask[:, 1:]
        mask = eroded
    mask[74:, :] = False
    raw = np.where(mask, 255, 0).astype(np.uint8).tobytes(order="C")
    digest = hashlib.sha256(raw).hexdigest()
    ys, xs = np.where(mask)
    bbox = [int(xs.min()), int(ys.min()), int(xs.max()+1), int(ys.max()+1)]
    if digest != MASK_SHA or int(mask.sum()) != 2639 or bbox != [92,24,175,71]:
        raise ValueError(f"reproduced dorsal mask differs: {digest}, {mask.sum()}, {bbox}")
    return mask


def distances(mask: np.ndarray) -> np.ndarray:
    """Manhattan distance from each permitted texel to the outside mask."""
    h, w = mask.shape
    dist = np.zeros((h, w), dtype=np.uint8)
    queue: deque[tuple[int, int]] = deque()
    ys, xs = np.where(mask)
    for y, x in zip(ys.tolist(), xs.tolist()):
        if (y == 0 or x == 0 or y == h-1 or x == w-1
                or not mask[y-1, x] or not mask[y+1, x]
                or not mask[y, x-1] or not mask[y, x+1]):
            dist[y, x] = 1
            queue.append((y, x))
    while queue:
        y, x = queue.popleft()
        next_distance = dist[y, x] + 1
        for ny, nx in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)):
            if mask[ny, nx] and dist[ny, nx] == 0:
                dist[ny, nx] = next_distance
                queue.append((ny, nx))
    return dist


def build_frames(source: Image.Image, mask: np.ndarray) -> list[Image.Image]:
    original = np.asarray(source, dtype=np.uint8)
    dmap = distances(mask)
    frames = [source.copy()]
    for strength in STRENGTHS[1:]:
        output = original.copy()
        ys, xs = np.where(mask)
        for y, x in zip(ys.tolist(), xs.tolist()):
            weight = min(1.0, int(dmap[y, x]) / 4.0)
            source_y = int(np.floor(y + strength * weight + 0.5))
            # Source texels outside the approved mask or not fully opaque are
            # never sampled. If unavailable, preserve the target texel.
            if mask[source_y, x] and original[source_y, x, 3] == 255:
                output[y, x] = original[source_y, x]
        frame = Image.fromarray(output, "RGBA")
        frames.append(frame)
    return frames


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path, help="verified local K0 v003 PNG")
    parser.add_argument("--output", required=True, type=Path, help="private output directory")
    args = parser.parse_args()
    source_path = args.source.resolve(strict=True)
    if sha256(source_path) != SOURCE_SHA:
        raise SystemExit("K0 source SHA does not match RB05/RB08 accepted baseline")
    source = Image.open(source_path)
    source.load()
    if source.mode != "RGBA" or source.size != SIZE:
        raise SystemExit("K0 source dimensions/mode differ from accepted baseline")
    mask = make_mask(source)
    frames = build_frames(source, mask)
    if len({frame.tobytes() for frame in frames}) < 2:
        raise SystemExit("microaction produced fewer than two distinct poses")
    base = np.asarray(source)
    mask_img = Image.fromarray(np.where(mask, 255, 0).astype(np.uint8), "L")
    mask_sha = hashlib.sha256(mask_img.tobytes()).hexdigest()
    for frame in frames:
        out = np.asarray(frame)
        if np.any(out[~mask] != base[~mask]):
            raise SystemExit("pixels outside authorized dorsal mask changed")
        if not np.array_equal(out[..., 3], base[..., 3]):
            raise SystemExit("alpha changed")
        if not np.array_equal(out[74:, :, :], base[74:, :, :]):
            raise SystemExit("attachment/support rows changed")
    args.output.mkdir(parents=True, exist_ok=True)
    mask_img.save(args.output / "h01-dorsal-mask-2639px.png")
    atlas = Image.new("RGBA", (SIZE[0] * len(frames), SIZE[1]))
    for index, frame in enumerate(frames):
        frame.save(args.output / f"h01-pose-{index:02d}.png")
        atlas.alpha_composite(frame, (index * SIZE[0], 0))
    atlas.save(args.output / "hilandera-h01-candidate-atlas.png")
    playback = [frames[index] for index in SEQUENCE]
    playback[0].save(args.output / "hilandera-h01-candidate.gif", save_all=True,
                     append_images=playback[1:], duration=list(DURATIONS), loop=0,
                     disposal=2, optimize=False)
    unique_pairs = sum(frames[a].tobytes() != frames[b].tobytes()
                       for a, b in ((0,1),(1,2)))
    metadata = {
        "schema": "rb11-hilandera-h01-microaction-candidate-v001",
        "tools": {"python": sys.version.split()[0], "Pillow": Image.__version__,
                  "NumPy": np.__version__},
        "source": {"path": "design/enemies/rm05-qa/hilandera-k0-v003.png",
                   "sha256": SOURCE_SHA, "bytes": source_path.stat().st_size},
        "mask": {"sha256_raw_0_255": mask_sha, "pixels": int(mask.sum()),
                 "bbox_xyxy": [92,24,175,71], "size": list(SIZE)},
        "method": {"spec": "design/characters/rm08-l1-motion-qa-ola4-v001.json#H01",
                   "strengths": list(STRENGTHS), "max_displacement_native_px": 1,
                   "root_motion": [0,0], "sampling": "inverse nearest, permitted mask only"},
        "sequence": list(SEQUENCE), "durations_ms": list(DURATIONS),
        "cycle_ms": sum(DURATIONS), "loop": True,
        "qa": {"distinct_pose_pairs": unique_pairs, "outside_mask_exact": True,
               "alpha_exact": True, "rows_74_191_exact": True,
               "support_points_unchanged": True, "source_pixels_only": True,
               "perceptual": "NOT_VERIFIED", "approval": "CANDIDATE_NOT_APPROVED"},
        "outputs": {},
        "limitations": ["Localized dorsal microaction only; not a full-body idle.",
                        "No physical contact, hidden roots or anatomy is inferred.",
                        "RB08/owner real-speed perceptual review remains required."],
    }
    for name in ("h01-dorsal-mask-2639px.png", "h01-pose-00.png", "h01-pose-01.png",
                 "h01-pose-02.png", "hilandera-h01-candidate-atlas.png",
                 "hilandera-h01-candidate.gif"):
        path = args.output / name
        metadata["outputs"][name] = {"sha256": sha256(path), "bytes": path.stat().st_size}
    (args.output / "hilandera-h01-metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metadata, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
