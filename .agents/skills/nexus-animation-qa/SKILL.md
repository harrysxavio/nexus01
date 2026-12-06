---
name: nexus-animation-qa
description: Review or produce Rune-Boy character motion, sprite sheets, atlas frames, GIF previews and runtime-ready animation evidence; prevent identity drift, sliding feet, incorrect timing and inconsistent pivots.
---
# Animation QA — complementary to rune-boy-character-rig
Read AGENTS.md, docs/CHARACTER_RIG_STANDARD.md (v0.20 rule), design/characters/RIG_LAB_HANDOFF.md and the active character manifest. This skill adds evidence and troubleshooting; it never relaxes existing gates.

## 1. Prepare
- Resolve approved master binary and SHA-256; for Tovan v0.14 use 96×112 and ground pivot (48,108), 2× display. Preserve asymmetry, palette, scale, silhouette and camera. Never stretch each frame to fit a cell.
- Select primary full-body poses for broad motion or occlusion changes; limited cutout rigs only for short secondary motion. Plan contact/weight, leading limb, layer order and timing per key pose before creating in-betweens. Treat props separately.
- For cycles, specify whether movement is in-place or translating. Evaluate planted foot in world coordinates using documented root displacement. For creatures, define species-specific locomotion; do not force human anatomy.

## 2. Produce and check
- Render a contact sheet with frame numbers and equal cell/pivot; export an actual GIF and a 410×502 preview at intended scale. Use the same images for the previews and atlas, not regenerated lookalikes.
- Check dimensions, alpha, clipping, pivots, frame counts, duration, atlas rects, hashes and exact duplicates (intentional holds allowed with documented timing). Record the decoded byte count separately from disk bytes.
- Inspect every frame for anatomy, clothing, occlusions, contacts, identity and pose readability. Inspect at intended speed and frame-by-frame including cycle seam; verify no foot sliding, duplicated limbs, floating objects or discontinuity. A binary check cannot prove these.
- If using Sprite Gen after review, perform a single controlled trial; keep reference, generated intermediate and normalized frames separately. Do not silently normalize incorrect anatomy or use a paid provider by default.
- Score each check PASS / FAIL / NOT VERIFIED, include observed evidence and offending frame IDs. Repair and rerun the relevant checks before owner review. Do not submit a failed candidate for approval or publish production assets before owner approval.

## 3. Deliver
Each clip needs ID, master hash/version, camera, dimensions, pivot, scale, frame IDs and duration, loop/transitional type, contacts, source PNG/atlas, GIF and screen preview, QA, approval and storage state. If a tool cannot load binaries or actually render the GIF, state that limitation and block the affected gate. Preserve previous approved clips. Physical FPS, PSRAM and SD performance remain NOT VERIFIED until real hardware testing is authorized and executed.

## Offline mechanical checker
Install Pillow in an isolated Python virtual environment if missing. Invoke from repository root with ordered individual PNGs (extract atlas cells according to existing manifest first):

```powershell
# Example only: replace paths with actual frames in playback order.
python .agents/skills/nexus-animation-qa/scripts/check_frames.py --size 96 112 --pivot 48 108 frame01.png frame02.png
```
Exit 0 = mechanical pass, 1 = error, 2 = review warnings. A declared pivot is only checked for bounds; actual alignment, timing, atlas rectangles, visual coherence, contacts and physical performance require separate checks. JSON includes per-file hashes and decoded size. Five synthetic scenarios passed locally (valid frame, duplicates, empty/incorrect-size RGB, invalid pivot, missing file); no real Rune-Boy sprites were tested. Do not treat checker results as owner approval.
