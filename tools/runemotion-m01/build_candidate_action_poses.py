#!/usr/bin/env python3
"""Build RB08's bounded A/B body-action candidates from the pinned Tovan base pose."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

from PIL import Image

SOURCE_SHA256 = "c30cf1ad89af3ac40840f33ed9e6998190f564789cedf879be9a54b96e0bf122"
CAMERA_SHA256 = "023249fe313d526406ce11180dd9e503e614f8aa3c2fef6b4145b0c1fe7b85bd"
H01_SHA256 = "dd20abbb9e7ed270047abddfe2606f1da519e11488e0573af444ca272e9c9d73"
NODES_Y = (0, 38, 65, 88, 111)
CELL = (96, 112)
RECIPES = {
    "evade": {
        "label": "repliegue corporal candidato · A",
        "dest_y": (2, 40, 67, 88, 111),
        "dx": (-7, -7, -4, 0, 0),
        "durations_ms": (80, 120, 180, 160, 180),
        "screen_action": "evade",
    },
    "defend": {
        "label": "postura de resistencia candidata · B",
        "dest_y": (6, 44, 68, 88, 111),
        "dx": (2, 2, 1, 0, 0),
        "durations_ms": (100, 160, 280, 180, 180),
        "screen_action": "defend",
    },
}


def half_up(value: float) -> int:
    return math.floor(value + 0.5)


def interpolate(y: float, xs: tuple[int, ...], ys: tuple[int, ...]) -> float:
    if y <= xs[0]:
        return float(ys[0])
    for i in range(1, len(xs)):
        if y <= xs[i]:
            ratio = (y - xs[i - 1]) / (xs[i] - xs[i - 1])
            return ys[i - 1] + ratio * (ys[i] - ys[i - 1])
    return float(ys[-1])


def remap_pose(source: Image.Image, dest_y: tuple[int, ...], dx_nodes: tuple[int, ...]) -> Image.Image:
    if source.mode != "RGBA" or source.size != CELL:
        raise ValueError("Source must be 96x112 RGBA")
    pixels = source.load()
    output = Image.new("RGBA", CELL, (0, 0, 0, 0))
    target = output.load()
    for y in range(CELL[1]):
        if y >= 88:
            for x in range(CELL[0]):
                target[x, y] = pixels[x, y]
            continue
        # Invert the approved source-node -> destination-node mapping.
        source_y = interpolate(y, dest_y, NODES_Y)
        dx = interpolate(source_y, NODES_Y, dx_nodes)
        source_iy = half_up(source_y)
        if source_iy < 0 or source_iy >= 88:
            continue
        for x in range(CELL[0]):
            source_x = half_up(x - dx)
            if 0 <= source_x < CELL[0]:
                target[x, y] = pixels[source_x, source_iy]
    return output


def make_atlas(source: Image.Image, dest_y: tuple[int, ...], dx: tuple[int, ...]) -> tuple[Image.Image, tuple[Image.Image, ...]]:
    midpoint_y = tuple(half_up((a + b) / 2) for a, b in zip(NODES_Y, dest_y))
    midpoint_dx = tuple(half_up(d / 2) for d in dx)
    poses = (source.copy(), remap_pose(source, midpoint_y, midpoint_dx), remap_pose(source, dest_y, dx))
    atlas = Image.new("RGBA", (CELL[0] * 3, CELL[1]), (0, 0, 0, 0))
    for i, pose in enumerate(poses):
        atlas.alpha_composite(pose, (i * CELL[0], 0))
    return atlas, poses


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--camera", type=Path)
    parser.add_argument("--hilandera-h01", type=Path)
    args = parser.parse_args()
    raw = args.source.read_bytes()
    source_hash = hashlib.sha256(raw).hexdigest()
    if source_hash != SOURCE_SHA256:
        raise SystemExit(f"Visual Lock source SHA mismatch: {source_hash}")
    source = Image.open(args.source).convert("RGBA")
    if source.size != CELL:
        raise SystemExit(f"Visual Lock dimensions mismatch: {source.size}")
    args.out.mkdir(parents=True, exist_ok=True)
    camera = hilandera = None
    if args.camera or args.hilandera_h01:
        if not args.camera or not args.hilandera_h01:
            raise SystemExit("--camera and --hilandera-h01 must be supplied together")
        for path, expected in ((args.camera, CAMERA_SHA256), (args.hilandera_h01, H01_SHA256)):
            if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
                raise SystemExit(f"Visual Lock SHA mismatch: {path.name}")
        camera = Image.open(args.camera).convert("RGBA")
        h01_atlas = Image.open(args.hilandera_h01).convert("RGBA")
        if camera.size != (410, 502) or h01_atlas.size != (672, 192):
            raise SystemExit("Camera/H01 dimensions do not match their locked manifests")
        hilandera = h01_atlas.crop((0, 0, 224, 192))
    results = {}
    for name, recipe in RECIPES.items():
        atlas, poses = make_atlas(source, recipe["dest_y"], recipe["dx"])
        atlas_path = args.out / f"tovan-{name}-candidate-atlas-v001.png"
        atlas.save(atlas_path, optimize=False)
        frames = [poses[i] for i in (0, 1, 2, 1, 0)]
        gif_frames = [frame.resize((192, 224), Image.Resampling.NEAREST) for frame in frames]
        gif_path = args.out / f"tovan-{name}-candidate-v001.gif"
        gif_frames[0].save(gif_path, save_all=True, append_images=gif_frames[1:], duration=recipe["durations_ms"],
                           disposal=2, transparency=0, optimize=False)
        qa = Image.new("RGBA", (CELL[0] * 3, CELL[1]), (52, 58, 62, 255))
        for i, pose in enumerate(poses):
            qa.alpha_composite(pose, (i * CELL[0], 0))
        qa_path = args.out / f"tovan-{name}-candidate-poses-v001.png"
        qa.save(qa_path, optimize=False)
        context_outputs = None
        if camera is not None and hilandera is not None:
            context_frames = []
            for pose in (poses[0], poses[1], poses[2], poses[1], poses[0]):
                frame = camera.copy()
                frame.alpha_composite(hilandera, (182, 80))
                frame.alpha_composite(pose.resize((192, 224), Image.Resampling.NEAREST), (8, 58))
                context_frames.append(frame.convert("RGB"))
            context_png = args.out / f"context-v004-{name}-candidate-410x502.png"
            context_frames[2].save(context_png, optimize=False)
            context_gif = args.out / f"context-v004-{name}-candidate-410x502.gif"
            context_frames[0].save(context_gif, save_all=True, append_images=context_frames[1:],
                                    duration=recipe["durations_ms"], disposal=2, optimize=False)
            context_outputs = {"png_path": context_png.name,
                               "png_sha256": hashlib.sha256(context_png.read_bytes()).hexdigest(),
                               "gif_path": context_gif.name,
                               "gif_sha256": hashlib.sha256(context_gif.read_bytes()).hexdigest(),
                               "camera_sha256": CAMERA_SHA256, "hilandera_h01_candidate_sha256": H01_SHA256,
                               "actors": "C + H01 candidate frame 0 + Tovan pose candidate; no HUD, no G01"}
        results[name] = {
            "label": recipe["label"], "screen_action": recipe["screen_action"],
            "status": "candidate_pending_RB08_and_owner_perceptual_review",
            "source": "design/characters/ursak/bambu/tovan/sprites/base-v014.png",
            "source_sha256": source_hash, "cell": list(CELL), "atlas_sha256": hashlib.sha256(atlas_path.read_bytes()).hexdigest(),
            "atlas_path": atlas_path.name, "atlas_dimensions": list(atlas.size),
            "pose_order": ["base", "mid", "extreme"], "sequence": [0, 1, 2, 1, 0],
            "frame_durations_ms": list(recipe["durations_ms"]), "duration_ms": sum(recipe["durations_ms"]),
            "ground_anchor": [104, 274], "scale": 2, "pivot": [48, 108],
            "protected_support_rows": [88, 111], "root_motion": [0, 0],
            "source_nodes_y": list(NODES_Y), "destination_nodes_y": list(recipe["dest_y"]),
            "dx_nodes": list(recipe["dx"]), "gif_path": gif_path.name,
            "gif_sha256": hashlib.sha256(gif_path.read_bytes()).hexdigest(),
            "qa_path": qa_path.name, "qa_sha256": hashlib.sha256(qa_path.read_bytes()).hexdigest(),
            "context_preview": context_outputs,
            "approval": "candidate_only; no motion, combat outcome, or art approval implied",
        }
    metadata = {"schema": "rb11-tovan-body-action-candidates-v001", "recipe": "RB08 PR #50; docs/RB08_MVP02_MOTION_CLOSE.md",
                "sampling": "inverse nearest; integer RGBA samples; no color interpolation; source rows >=88 copied byte-exact",
                "visual_lock": {"master": "base-v014.png", "sha256": source_hash, "dimensions": [96, 112],
                                "identity_change": "none", "root_motion": [0, 0], "presentation": "MVP01 action result only after confirmed RM09 event"},
                "candidates": results}
    (args.out / "metadata-v001.json").write_text(json.dumps(metadata, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
