#!/usr/bin/env python3
"""Reproduce pixel/mask QA and diagnostic scene outputs for CONTEXTO v004.

Inputs are read-only. Outputs are review artifacts only; this tool does not
repair art, approve it, or validate the physical Waveshare display.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

VIEW = (24, 50, 386, 278)  # half-open XYXY from RB07 v004
SUPPORT_RECT = (210, 234, 381, 256)
TOVAN_TIPS = {
    "near": ((34, 107), (44, 107)),
    "far": ((60, 107), (68, 107)),
}
SPIDER_TIPS = {
    "K0": {"R1": (30, 170), "R2": (62, 159), "R3": (128, 157),
           "L1": (153, 173), "L2": (185, 166), "L3": (196, 157)},
    "K1": {"R1": (30, 170), "R2": (62, 159), "R3": (128, 157),
           "L1": (153, 173), "L2": (185, 166), "L3": (196, 157)},
    "K2": {"R2": (62, 159), "R3": (128, 157), "L2": (185, 166), "L3": (196, 157)},
}
SPIDER_ORIGIN = (182, 80)  # v004 anchor (294,246), pivot (112,166), scale 1
TOVAN_ORIGIN = (8, 58)     # v004 anchor (104,274), pivot (48,108), scale 2
T01_SHA = "fc9bc032bbf20670ad729c3ee5d5545cf5cacd4529302332425478fcea7cb426"
K0_SHA = "2e8b595dcbabb8d3ebbe52d5e6e0610bd6ee803042877ef3c6554c2b473f04c1"
K1_SHA = "486e62deca71535524b6f0cd45e44f073923378c128bb63d0e050de6c04a1f14"
K2_SHA = "3d32d802831ba4cd5e19ef95df064d7d5d694fe8338551140512f07a5b458ca6"


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def image_rgba(path: Path) -> Image.Image:
    with Image.open(path) as im:
        im.load()
        return im.convert("RGBA")


def projected_alpha(alpha: np.ndarray, origin: tuple[int, int], scale: int,
                    canvas: tuple[int, int]) -> tuple[np.ndarray, list[int], int]:
    h, w = alpha.shape
    out = np.zeros((canvas[1], canvas[0]), dtype=bool)
    ys, xs = np.nonzero(alpha)
    px = origin[0] + xs * scale
    py = origin[1] + ys * scale
    offscreen = int(np.count_nonzero((px < 0) | (py < 0) | (px + scale > canvas[0]) | (py + scale > canvas[1])))
    for dx in range(scale):
        for dy in range(scale):
            out[py + dy, px + dx] = True
    if np.any(out):
        yy, xx = np.nonzero(out)
        bbox = [int(xx.min()), int(yy.min()), int(xx.max()) + 1, int(yy.max()) + 1]
    else:
        bbox = [0, 0, 0, 0]
    return out, bbox, offscreen


def point_disk(point: tuple[int, int], radius: float = 2.0) -> list[tuple[int, int]]:
    px, py = point
    # Pixel-center distance as required by RB08: center=(x+.5,y+.5).
    return [(x, y) for y in range(py - 3, py + 3) for x in range(px - 3, px + 3)
            if (x + .5 - px) ** 2 + (y + .5 - py) ** 2 <= radius ** 2]


def neutral_edge_candidates(rgb: np.ndarray, alpha: np.ndarray,
                             roi: tuple[int, int, int, int]) -> list[dict]:
    x0, y0, x1, y1 = roi
    h, w = alpha.shape
    found = []
    for y in range(max(1, y0), min(h - 1, y1)):
        for x in range(max(1, x0), min(w - 1, x1)):
            pixel = rgb[y, x].astype(int)
            if alpha[y, x] != 255 or int(pixel.max() - pixel.min()) > 12:
                continue
            if int(pixel.min()) < 105 or int(pixel.max()) > 175:
                continue
            if any(alpha[ny, nx] == 0 for ny, nx in ((y-1,x),(y+1,x),(y,x-1),(y,x+1))):
                found.append({"xy": [x, y], "rgb": pixel.tolist()})
    return found


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, default=Path.cwd())
    p.add_argument("--mirror", type=Path, required=True)
    p.add_argument("--t01-dir", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    repo, mirror, t01_dir, out = args.repo, args.mirror, args.t01_dir, args.out
    out.mkdir(parents=True, exist_ok=True)
    layout = json.loads((repo / "design/combat/rb07/runemotion-m01/context-layout-v004.json").read_text())
    floor_spec, column_spec = layout["floor"]["mask"], layout["column"]["base_mask"]
    t01_path = t01_dir / "t01-candidate-atlas.png"
    bg_path = mirror / "design/environments/bosque/camara-hilandera/revision-rm03-v001/camara-c-preview-410x502.png"
    floor_path, column_path = mirror / floor_spec["path"], mirror / column_spec["path"]
    poses = {
        key: mirror / f"design/enemies/rm05-qa/hilandera-{key.lower()}-v003.png"
        for key in ("K0", "K1", "K2")
    }
    expected = {"T01 atlas": (t01_path, T01_SHA),
                "K0": (poses["K0"], K0_SHA), "K1": (poses["K1"], K1_SHA),
                "K2": (poses["K2"], K2_SHA),
                "Cámara C": (bg_path, "023249fe313d526406ce11180dd9e503e614f8aa3c2fef6b4145b0c1fe7b85bd"),
                "floor mask": (floor_path, floor_spec["sha256"]),
                "column mask": (column_path, column_spec["sha256"])}
    hashes = {}
    for label, (path, wanted) in expected.items():
        if not path.is_file():
            raise SystemExit(f"missing input: {label}: {path}")
        got = sha(path)
        hashes[label] = {"path": str(path.name), "sha256": got, "match": got == wanted}
        if got != wanted:
            raise SystemExit(f"input hash mismatch: {label}: expected {wanted}; got {got}")

    atlas = image_rgba(t01_path)
    background = image_rgba(bg_path)
    floor = np.asarray(Image.open(floor_path).convert("L"))
    column = np.asarray(Image.open(column_path).convert("L"))
    if atlas.size != (384, 112) or background.size != (410, 502):
        raise SystemExit("unexpected T01 atlas or C dimensions")
    if floor.shape != (502, 410) or column.shape != floor.shape:
        raise SystemExit("unexpected mask dimensions")
    if set(np.unique(floor)) - {0, 255} or set(np.unique(column)) - {0, 255}:
        raise SystemExit("masks are not binary L 0/255")
    viewport = np.zeros_like(floor, dtype=bool)
    x0, y0, x1, y1 = VIEW
    viewport[y0:y1, x0:x1] = True
    usable = (floor == 255) & (column != 255) & viewport

    qa = {"schema": "rb11-rm07-context-v004-pixel-qa-v001", "status": "REVIEW_ONLY",
          "source_base_commit": "809e678c5006ad8cb1ed9f5ae28cb9e3e64b8644",
          "hashes": hashes, "viewport_xyxy": list(VIEW),
          "tools": {"python": __import__("sys").version.split()[0],
                    "pillow": __import__("PIL").__version__, "numpy": np.__version__},
          "tovan": [], "hilandera": {}, "tips": {}, "composition": {}, "gif_decode": {},
          "k0_neutral_edge_probe": [], "approval": {"rb05": "PENDING", "rb07": "PENDING",
              "rb08": "PENDING", "owner_visual": "PENDING", "hardware": "NOT_VERIFIED"}}

    # Reproduce actual per-cell alpha bounds, support rows and off-viewport pixels.
    cel_masks, projected_tovan = [], []
    seq = [0, 1, 2, 3, 2, 1]
    durations = [560, 240, 240, 480, 320, 320]
    for i in range(4):
        cel = atlas.crop((96 * i, 0, 96 * (i + 1), 112))
        alpha = np.asarray(cel.getchannel("A"))
        bbox = list(cel.getchannel("A").getbbox())
        assert bbox == [16, 4, 74, 108], (i, bbox)
        assert set(np.unique(alpha)) <= {0, 255}
        runs = int(np.count_nonzero(alpha[107, 34:45])) + int(np.count_nonzero(alpha[107, 60:69]))
        assert runs == 20, (i, runs)
        scene_mask, projected_bbox, offscreen = projected_alpha(alpha, TOVAN_ORIGIN, 2, (410, 502))
        outside_view = int(np.count_nonzero(scene_mask & ~viewport))
        support_coords = []
        for (sx0, sy), (sx1, _) in TOVAN_TIPS.values():
            for x in range(sx0, sx1 + 1):
                for dx in (0, 1):
                    for dy in (0, 1):
                        support_coords.append((TOVAN_ORIGIN[0] + x * 2 + dx,
                                               TOVAN_ORIGIN[1] + sy * 2 + dy))
        support_bad = [[x, y] for x, y in support_coords if not usable[y, x]]
        cel_masks.append(cel)
        projected_tovan.append(scene_mask)
        qa["tovan"].append({"frame": i, "bbox_source": bbox, "bbox_projected": projected_bbox,
                            "support_source_pixels_per_row": runs,
                            "support_projected_pixels": len(support_coords),
                            "support_outside_usable_or_inside_column": support_bad,
                            "alpha_outside_canvas": offscreen, "alpha_outside_viewport": outside_view,
                            "status": "PASS" if not support_bad and not offscreen and not outside_view else "FAIL"})

    # Fixed v004 projection; K1/K2 are still diagnostic/blocked and never animated.
    spider_masks = {}
    projected_bboxes = {}
    for name, path in poses.items():
        sprite = image_rgba(path)
        alpha = np.asarray(sprite.getchannel("A"))
        bbox = list(sprite.getchannel("A").getbbox())
        if sprite.size != (224, 192) or set(np.unique(alpha)) - {0, 255}:
            raise SystemExit(f"{name} format/dimensions/alpha mismatch")
        mask, screen_bbox, offscreen = projected_alpha(alpha, SPIDER_ORIGIN, 1, (410, 502))
        outside_view = int(np.count_nonzero(mask & ~viewport))
        spider_masks[name] = mask
        projected_bboxes[name] = screen_bbox
        qa["hilandera"][name] = {"source_sha256": hashes[name]["sha256"], "source_bbox": bbox,
                                 "opaque_pixels": int(np.count_nonzero(alpha == 255)),
                                 "projected_bbox": screen_bbox, "alpha_outside_canvas": offscreen,
                                 "alpha_outside_viewport": outside_view,
                                 "source_status": {"K0":"CANDIDATE_STATIC_REVIEW",
                                                   "K1":"DIAGNOSTIC_ANATOMY_PENDING",
                                                   "K2":"BLOCKED_REPAIR_REQUIRED"}[name]}

        contacts = {}
        for tip_id, (lx, ly) in SPIDER_TIPS[name].items():
            # RB05 Ola 4 corrected R2 local pixel 61 -> 62; layout v004 is not edited here.
            source_alpha = int(alpha[ly, lx])
            screen_point = (SPIDER_ORIGIN[0] + lx, SPIDER_ORIGIN[1] + ly)
            disk = point_disk(screen_point, 2.0)
            bad = [[x, y] for x, y in disk if not (SUPPORT_RECT[0] <= x < SUPPORT_RECT[2]
                                                     and SUPPORT_RECT[1] <= y < SUPPORT_RECT[3]
                                                     and usable[y, x])]
            contacts[tip_id] = {"source_xy": [lx, ly], "source_alpha": source_alpha,
                                "screen_xy": list(screen_point), "radius2_pixels": len(disk),
                                "radius2_outside_support_or_unusable": bad,
                                "status": "PASS" if source_alpha == 255 and not bad else "FAIL"}
        qa["tips"][name] = contacts

    overlap = int(np.count_nonzero(projected_tovan[0] & spider_masks["K0"]))
    qa["composition"] = {"actor_alpha_overlap_pixels": overlap,
                          "order": ["background C", "K0 static candidate", "T01 candidate", "HUD omitted"],
                          "scene_png_includes_hud": False,
                          "mask_is_used_as_foreground_occluder": False,
                          "t01_gif_sequence": seq, "t01_frame_durations_ms": durations,
                          "t01_cycle_ms": sum(durations),
                          "h01_animation_generated": False, "h02_animation_generated": False,
                          "visual_occlusion": "NOT_VERIFIED", "physical_display": "NOT_VERIFIED"}

    repair = json.loads((repo / "design/enemies/rm05-hilandera-repair-ola4-v004.json").read_text())
    regions = repair["repair_jobs"][0]["inspection_regions"]
    k0 = image_rgba(poses["K0"])
    rgb = np.asarray(k0.convert("RGB"))
    alpha = np.asarray(k0.getchannel("A"))
    for region in regions:
        roi = tuple(region["xyxy"])
        candidates = neutral_edge_candidates(rgb, alpha, roi)
        qa["k0_neutral_edge_probe"].append({"id": region["id"], "xyxy": list(roi),
                                             "declared_candidate_count": region["neutral_edge_candidates"],
                                             "observed_candidate_count": len(candidates),
                                             "samples": candidates[:24],
                                             "meaning": "inspection candidates only; not confirmed contamination"})

    # Human-review aid: inspect the same preserved source over contrasting
    # backgrounds. It does not classify pixels or change the K0 source.
    roi_rows = len(regions)
    tile_w, tile_h = 500, 260
    sheet = Image.new("RGB", (tile_w * 2, tile_h * roi_rows), (38, 42, 45))
    sd = ImageDraw.Draw(sheet)
    src_rgb = k0.convert("RGB")
    src_alpha = k0.getchannel("A")
    for row, region in enumerate(regions):
        x0r, y0r, x1r, y1r = region["xyxy"]
        crop_rgb = src_rgb.crop((x0r, y0r, x1r, y1r))
        crop_alpha = src_alpha.crop((x0r, y0r, x1r, y1r))
        for col, color, label in ((0, (20, 22, 24), "dark"), (1, (238, 238, 232), "light")):
            tile_x, tile_y = col * tile_w, row * tile_h
            canvas = Image.new("RGBA", (tile_w, tile_h), (*color, 255))
            zoom = Image.new("RGBA", crop_rgb.size, (*color, 255))
            zoom.alpha_composite(Image.merge("RGBA", (*crop_rgb.split(), crop_alpha)))
            zoom = zoom.resize((zoom.width * 4, zoom.height * 4), Image.Resampling.NEAREST)
            canvas.alpha_composite(zoom, (8, 24))
            sheet.paste(canvas.convert("RGB"), (tile_x, tile_y))
            sd.text((tile_x + 8, tile_y + 6), f"{region['id']} / {label} / source x{region['xyxy']}",
                    fill=(255, 220, 80) if col == 0 else (30, 36, 42))
    sheet.save(out / "k0-matte-inspection-dark-light.png", optimize=False)

    # Compose six T01 frames with a static K0. No mask is applied to artwork.
    scenes = []
    for frame_idx in seq:
        scene = background.copy()
        scene.alpha_composite(k0, SPIDER_ORIGIN)
        pose = cel_masks[frame_idx].resize((192, 224), Image.Resampling.NEAREST)
        scene.alpha_composite(pose, TOVAN_ORIGIN)
        scenes.append(scene.convert("RGB"))
    scenes[0].save(out / "scene-t01-k0-review-410x502.png", optimize=False)
    scenes[0].save(out / "scene-t01-k0-review-410x502.gif", save_all=True,
                   append_images=scenes[1:], duration=durations, loop=0,
                   optimize=False, disposal=2)
    with Image.open(out / "scene-t01-k0-review-410x502.gif") as gif:
        actual_durations = []
        for frame in range(gif.n_frames):
            gif.seek(frame)
            gif.load()
            actual_durations.append(gif.info.get("duration"))
        qa["gif_decode"] = {"frames": gif.n_frames, "durations_ms": actual_durations,
                             "loop_extension": gif.info.get("loop"),
                             "expected_frames": len(seq), "expected_durations_ms": durations,
                             "status": "PASS" if gif.n_frames == len(seq)
                             and actual_durations == durations and gif.info.get("loop") == 0 else "FAIL"}
    overlay = Image.new("RGBA", (410, 502), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    draw.rectangle(VIEW, outline=(70, 225, 255, 230), width=1)
    for rect, color in ((projected_bboxes["K0"], (255, 210, 40, 240)),
                        (qa["tovan"][0]["bbox_projected"], (50, 255, 115, 240))):
        draw.rectangle(rect, outline=color, width=1)
    for entity, points, color in (("K0", qa["tips"]["K0"], (255, 210, 40, 255)),
                                  ("Tovan", None, (50, 255, 115, 255))):
        if points:
            for tip, item in points.items():
                x, y = item["screen_xy"]
                draw.ellipse((x-2, y-2, x+2, y+2), outline=color, width=1)
                draw.text((x+3, y-4), tip, fill=color)
    draw.ellipse((294-2, 246-2, 294+2, 246+2), outline=(255,255,255,255), width=1)
    draw.ellipse((104-2, 274-2, 104+2, 274+2), outline=(255,255,255,255), width=1)
    overlay.save(out / "scene-t01-k0-overlay-410x502.png")
    qa_path = out / "qa-context-v004.json"
    qa_path.write_text(json.dumps(qa, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS_PIXEL_CHECKS_REVIEW_GATES_PENDING",
                      "tovan_frames": len(qa["tovan"]), "tip_sets": {k: len(v) for k,v in qa["tips"].items()},
                      "k0_probe_counts": {x["id"]: x["observed_candidate_count"] for x in qa["k0_neutral_edge_probe"]},
                      "outputs": [p.name for p in out.iterdir() if p.is_file()]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
