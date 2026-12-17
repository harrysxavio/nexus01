---
name: rune-boy-pixelfx
description: Repair and evaluate existing Rune-Boy pixel-art VFX and sprite timing using pinned PixelFX as an offline authoring tool; RB04, RB07, RB08 and RB11 must preserve Visual Lock, RM09 and exact approval gates.
---
# NEXUS PixelFX — offline authoring and acceptance

Read AGENTS.md, rune-boy-arcane-vfx, rune-boy-character-rig and RuneMotion Director. Read the exact owner correction and studio-state receipts. This is an additive project skill, not a replacement engine. Upstream: https://github.com/patch-gg/pixelfx/tree/5294518ce7c72e48b6100a744596e0acf57f2826 (MIT, Patch and Hugo Duprez; preserve LICENSE for copied code). See references/setup.md. No network or third-party runtime dependency on the watch.

## Corrective workflow
1. Choose one existing defect with a correction ID: FXP04 strike geometry/timing, confirmation particles, G01/G02 depth or visibility. Preserve the original approved master and manifest; no new mechanics, skills, characters or variants under #346. If a matching asset already works, integrate it rather than regenerate.
2. Inspect actual source atlas, palette, decoded frames, current camera and cue/actor binding. Search the pinned PixelFX library for techniques, not for a new canon. Use procedural color/light layers only for effects; never export stock actors as Tovan or Hilandera. Body keys require RB01/RB05/RB08 custodial art.
3. Render candidates offline in the reviewed checkout. Inspect contact sheet, then GIF at native size and on the actual 410×502 scene. Compare with approved original; do not accept generic neon or arcade aesthetics. Iterate against concrete defects. For impact, align wind-up, contact, recovery and dissipation with the persisted cue; no simulated damage or hitstop that delays RM09 persistence.
4. Export only the corrected VFX as transparent PNG atlas and metadata; use independent front/back layers where appropriate, never a baked dummy actor/background. Record frame cell, grid, order, delays in ms, duration, pivot, scale, seed, palette, layer, clip, exact allowed cue and fallback. Check full decoded RGBA memory (width × height × 4 bytes) and avoid global preload. Use existing format and adapter; no new runtime engine.
5. Validate first/last frame and alpha edges, atlas↔preview correspondence, identical seed reproducibility, actual actor silhouette and occlusion, head readability, real placement and reduced-motion representative frame. One confirmed event = one presentation, replay/resume = no repeat; compare both A20 quest and lab. Test failure/no asset, expiry, damage/cost invariance and no state mutation. Do not infer contact from a graphic.
6. Publish corrected binary + exact revision/SHA/size/dimensions in the authorized private store and project manifest; report receipt and playback in Studio, before any owner decision. Keep candidate status until the exact artistic decision and runtime gates. No direct edits to SQLite, no Drive writes by RB11, no change to approved source.
7. If blocked, report exact missing pose/file/hash/decision and continue independent integration. Never label generated output as approved or available without receipts.

## First pilot
FXP04 (#317, PR #328/#336): preserve the authored 480ms effect; do not retime to the 140ms candidate strike by default. If current geometry/gate already passes, do not regenerate. Use the skill to repair the real mismatch only, with actual pose and camera. Confirmation particles (#265) are second priority; G01/G02 only if actual playtest proves a defect.
