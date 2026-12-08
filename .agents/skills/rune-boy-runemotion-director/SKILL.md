---
name: rune-boy-runemotion-director
description: Coordinate Rune-Boy vertical slices, demand-driven assets, animation cues and acceptance gates. Use before any RB production or scope change.
---
# RuneMotion Director
Read docs/RB10_RUNEMOTION_M01.md, AGENTS.md, discipline standards and applicable owner decisions. No firmware/backend/IA until explicit authorization and ROADMAP gates. M0.1 is a demo of A20.S04, not a completed A20.
1. Identify RM backlog ID, active scene and minimum deliverable. If no ID or concrete blocker, log for future and stop. Do not expand catalogs.
2. Verify actual source/version/hash and approval separately from export, transfer and physical QA. Reuse before adapting; create only missing required assets.
3. For anatomical primary motion, use complete master-guided poses with fixed scale, weight, contacts, silhouette, asymmetry and oclusion; use cutout rig only for safe secondary motion. No free redraw, no live rig/3D on ESP32. Use existing rune-boy-character-rig and NEXUS QA skills where available; do not treat geometric checks as visual proof.
4. Define cue IDs, scene/actor, view, clip, frame durations, loop, pivot, per-frame sockets, layers, motion, contact and fallback; no arbitrary instructions from narrator. Persist resolved state before animation. Threat cue must not cause gameplay effects; consequences only match motor output. VFX compatible and anchored; no damage from animation callback.
5. Produce real GIF, pose sheet, 410×502 preview, QA; block failing controls. Human approval before production export. PNG RGBA source, runtime format candidate after measurement. Drive mirror for binaries, GitHub for manifests.
6. Record owner, RM ID, dependencies, artifact path, commit, evidence and next smallest action. Do not confuse visual approval, publication, runtime and plate QA. Stop at acceptance; escalate scope changes to RB10.
7. Before scale-up, run G-A through G-F from master plan; benchmark on board only after authorization. Prefer LVGL or existing BSP/Muse capabilities rather than importing a full game engine. External skills and repos must be read, license/dependency/security checked and selectively adapted, never installed blindly.
