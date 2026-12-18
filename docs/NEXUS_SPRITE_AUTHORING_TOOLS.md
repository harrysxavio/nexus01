# Sprite authoring tools — evaluation and installation
Direction 2026-12-17. Owner requests Sprite Stacking and Sprite Hop. Stacking identified; Sprite Shop is a plausible but unconfirmed match. This document installs project adapters only; actual upstream execution and Codex discovery remain pending.

| Tool | Source / pinned revision | Requirements | Scope |
|---|---|---|---|
| Sprite Stacking | https://github.com/danielwh2/sprite-stacking @ 4293acec55c96c79c74c641f3bde5e8e6d07bf4c | Python 3, Pillow, NumPy; Node 22.20+ only for optional skills CLI | Rigid props, orthographic volume study, baked PNG |
| Sprite Shop (provisional) | https://github.com/bokajon/skills @ d319af0b41c79659d37aef94c55bb111759d0aa9, plugins/sprite-shop/skills/sprite-shop | Blender >=4.4, Python 3, Pillow, NumPy, animated GLB/FBX | Offline baking, not rigging |
| PixelFX | PR #353 | Node >=18 | VFX only |
| Pixelcore 0.2.0 | xikhar/pixelcore @ `d6ed15e496217985402e6ef0f6c37bb6d35d7b42` | Node >=22, Chromium/WebGL2 for authoring | Offline scene look-development; bake output to current renderer; no runtime engine |

## RB11 installation
1. Finish current deploy/backup first. Check free disk, RAM, CPU, existing Blender/Python/Node. Use non-root and private authoring workspace separate from served checkout; no system changes, no external upload, no global dependency upgrade. Clone each verified repository to a separate user-owned path, checkout exact SHA detached, verify origin and HEAD. Read LICENSE, SKILL.md, all invoked scripts/imports, dependencies and network/file/process behavior before execution. Do not use npx installer or curl|sh. If Blender missing, assess isolated official binary compatibility and resource cost before installing; report blockers rather than disrupting services.
2. Use a dedicated venv or existing approved environment, record package versions. For stacking, run python3 tests/check.py at repository root after inspection; run the upstream documented views_to_slices.py on demo or an authorized existing rigid prop; inspect slices, preview, turntable and baked PNG. No fake 3D runtime.
3. Sprite Shop: after identity and license confirmed, use its pinned folder, run python -I scripts/bake.py where, then clips on a licensed demo; bake one short clip into a new directory at modest resolution. Inspect report, alpha, fixed palette, stable scale, raw and final outputs; log time and memory. No new character model required, no substitute for approved assets. If no authorized animated source for NEXUS, mark pipeline ready only for demo, actual project use blocked.
4. Project adapters are .agents/skills/rune-boy-sprite-stacking and rune-boy-sprite-shop. After PR merge use project-root Codex session to check skill discovery; explicitly read the adapters if current session cannot rediscover. If importing original skills, copy only audited pinned folders plus license into project-local .agents/skills, preserve relative scripts, no global copy and no conflict with custom adapters. For provisional Sprite Shop wait for identification confirmation before upstream install; can inspect documentation without executing.
5. Pilot only corrections already requested: #251 thread/pose geometry if compatible, #323 missing action poses if compatible. Do not delay actual A20 integration or rework approved art. Compare against Sprite-First baseline and decline tools if quality degrades. Existing approved pixels and Visual Lock take precedence. Report installed paths, exact upstream commits, versions, commands, output hashes, smoke results, Codex discovery and blockers in #346/#96. No claim of installation from repository PR alone.


## Pixelcore one-scene pilot

See [NEXUS Pixelcore adapter](../.agents/skills/rune-boy-pixelcore/SKILL.md). Pixelcore is scoped to offline scene composition and baked assets. It cannot supply game controls or RM09. Run a single private A20 scene pilot only if existing Node/Chromium resources are available; do not delay the playable simulator or install system-wide dependencies. Keep approved character sprites intact, review the baked scene at 410×502, and add only after the owner accepts the exact candidate.
