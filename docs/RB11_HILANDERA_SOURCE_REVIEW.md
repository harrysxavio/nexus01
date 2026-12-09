# RB11 · Hilandera K0/K1/K2 source review

Date: 2026-12-09 (America/Santiago)  
Branch: `feature/rb11-hilandera-source-qa`  
Base: `d7122ef0de51743e86654cb6e8ec9ae3af5fbe44` (`origin/main`)  
Scene: A20.S04, L1 only

## Read-only source verification

After explicit owner confirmation of OAuth revocation/rotation and read-only access, the operation was restricted to `nexusdrive:RuneBoy`. The 12 paths in `design/asset-manifest-rb11-m01-l1.json` were read individually with `rclone cat`; remote byte counts and SHA-256 values matched the lock 12/12. No files needed copying: the existing local mirror matched all 12 locked sizes and hashes. No Drive IDs or credentials were retrieved or recorded. No remote writes were made.

The local source inspection additionally verified the K0/K1/K2 v003 sprites, V08 master, two RM05 evidence sheets and C background against their declared SHA-256 and byte counts. Inputs remain unchanged.

## Reproduction

```sh
/home/harrys/nexus/.venv/bin/python tools/runemotion-m01/inspect_hilandera_source.py \
  --mirror /home/harrys/nexus/drive-mirror \
  --out /home/harrys/nexus/out/runemotion-m01/ola4/rb11-hilandera-source-qa-20261209
```

Environment: Python 3.12.3, Pillow 12.3.0; no NumPy or extra package used. The script verifies locked input hashes, dimensions and binary alpha, counts the RB05 neutral-edge candidates without changing them, checks exact protected raster regions, and produces private review sheets. It never writes into the source mirror.

## Results

| Check | Result | Evidence |
|---|---|---|
| Locked source hashes and byte counts | PASS | K0 `2e8b595d…73f04c1`, K1 `486e62de…04a1f14`, K2 `3d32d802…b458ca6`, V08 `3c1f0c2c…d92c7568`; full values in the lock and generated JSON |
| K0/K1/K2 dimensions and binary alpha | PASS | 224×192 RGBA, alpha values `{0,255}` |
| K0/K1 rows y=153..191 identical | PASS | exact RGBA comparison |
| K2 four protected support windows match K0 | PASS | exact RGBA comparison |
| K2 old R1/L1 lifted-tip windows empty | PASS | zero opaque pixels in both declared windows |
| K0 neutral edge classification | NOT_VERIFIED | detector returns 40, 14, 5 and 24 candidate pixels in the four RB05 ROIs; inspection on dark, light and C shows material/highlight versus matte cannot be resolved safely |
| K1 joint and occlusion review | NOT_VERIFIED | RB05/RB08 perceptual review still required |
| K2 repair | BLOCKED | supplied V08/K0 references do not identify the flattened raised-leg underpaint, local segment ownership, or exact R1/R2 and L1/L2 layer boundaries needed to remove the wedges without guessing |
| H01 motion | BLOCKED | RB05/RB08 must classify K0 and accept its source baseline first |
| H02 clip | BLOCKED | corrected K1/K2 and explicit RB05/RB08 review required; no interpolation or clip generated |

Private evidence outputs:

- `k0-matte-review-dark-light-context.png` — 2688×1012 RGB, SHA-256 `2172d9f35cbd822cee12caf2792569f9e6d3fd2277721be9db5422d4a00eaea2`.
- `k1-k2-search-regions-6x.png` — 1344×864 RGB, SHA-256 `466520a6d379a6992cf4bcda481a62e19b7819277fd90205b703e8529e58aed5`.
- `hilandera-source-inspection.json` — counts, source/output hashes, exact raster checks, states and reviewer questions.

These are inspection aids, not pose edits or approvals. RB05 search polygons are drawn as guides only; they are not paint masks. K0, K1 and K2 originals were not altered. No candidate v004 pose, animation, or layout was generated.

## Custodian input needed

1. **RB05 + RB08 / K0:** classify the candidate neutral pixels by ROI and coordinate as retained material/highlight or confirmed matte/shadow. If K0 passes unchanged, record acceptance of the original as the H01 source baseline.
2. **RB05 / K2:** identify a source-backed patch or approved segment/layer map for the raised R1 and L1 joins. Specify which pixels in each K2 wedge can be removed, where the joint caps and underpaint come from, and how R1/R2 and L1/L2 overlap. Confirm whether V08 is sufficient evidence. Raised-tip guides are not ground contacts; hidden roots remain null.
3. **RB08:** review any corrected K1/K2 only after the RB05 source mapping is supplied. RB07 retains layout ownership; RB10 retains the L1 gate.

No binary art is included in this PR. No new adventure, creature, mechanic, L2/L3 work, firmware, service, or backend was added.
