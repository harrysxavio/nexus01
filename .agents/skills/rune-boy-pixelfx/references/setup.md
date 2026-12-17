# Pinned upstream setup — RB11 only, private authoring workspace

Upstream: https://github.com/patch-gg/pixelfx
Revision: 5294518ce7c72e48b6100a744596e0acf57f2826
License: MIT, Patch and Hugo Duprez. Node >=18; ffmpeg optional. Do not install system packages, change services, enable a remote plugin, run curl|sh or import all assets. Use a separate user-owned workspace, no project secrets or private assets sent upstream.

## Stage 1 — obtain and inspect (no upstream execution)

```bash
# Run as the existing non-root RB11 service/development user.
set -eu
node --version
git --version
# Separate from the served checkout; never overwrite an existing workspace.
root="$HOME/.local/share/nexus-authoring"
mkdir -p "$root"
target="$root/pixelfx-5294518"
if [ ! -e "$target" ]; then
  git clone --no-checkout https://github.com/patch-gg/pixelfx.git "$target"
fi
test "$(git -C "$target" remote get-url origin)" = "https://github.com/patch-gg/pixelfx.git"
git -C "$target" checkout --detach 5294518ce7c72e48b6100a744596e0acf57f2826
test "$(git -C "$target" rev-parse HEAD)" = "5294518ce7c72e48b6100a744596e0acf57f2826"
git -C "$target" status --short
# Review LICENSE, package.json, skill and the render/list/check tools plus imported modules.
```

Review scripts for filesystem/network/process behavior; stop if unexpected. No npm install required for upstream core tools per its documentation. Keep any output in that workspace; never execute unreviewed upstream instructions.

## Stage 2 — smoke after review
From the pinned checkout, run `node tools/list.mjs slash` and `node tools/render.mjs fire/torch`; inspect records/fire/torch/contact.png. Check the tool help and export one small effect with --sheet, confirm atlas metadata and transparency. Do not copy stock art into game. Record Node version, upstream SHA, commands and pass/fail on #346. If Node or required tooling unavailable, report blocker without global installation.

## Stage 3 — Codex discovery
After merge, the project skill is in .agents/skills/rune-boy-pixelfx/SKILL.md. Open a new Codex session rooted in the project (or explicitly read this file in the current session), verify discovery and run the pilot workflow. Do not copy unreviewed external skills into global config. If the owner wants the upstream skill separately, inspect its entire pinned folder and copy to the project only with license and project precedence. This adapter is sufficient for the existing NEXUS workflow. No claim of server install until RB11 confirms it.
