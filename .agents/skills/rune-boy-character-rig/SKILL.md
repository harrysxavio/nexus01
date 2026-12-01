---
name: rune-boy-character-rig
description: Produce, articulate and validate reusable 2D character artwork for Rune-Boy without anatomical drift. Mandatory for Raider, NPC, enemy and creature sprites and animations.
---

# Rig 2D — Rune-Boy
Read AGENTS.md, docs/ART_BIBLE_V013.md and docs/CHARACTER_RIG_STANDARD.md first. This skill is a repository instruction file, not an installed external plugin. Do not generate a fresh full character for each frame.

## Workflow
1. Resolve the approved reference, version, file hash, render scale and camera view. For Tovan use sprites/base-v014.png, 96×112, pivot (48,108), scale 2×. Do not use rejected art or the older v013 anchor as production anatomy.
2. Establish a character-specific model sheet and landmarks (head/face/ears/hair, neck, shoulders, elbows, wrists, hips, knees, ankles, feet, tails/wings if any). Record neutral dimensions, joint offsets, palette, clothing and props. Define equivalent landmarks in other views; do not force identical screen-space size under perspective or foreshortening.
3. Separate reusable parts and prepare overlapping joints, hidden surfaces, alternate hand grips, face/eye variants and clothing folds. Separate props (seat, book, cup, food, weapons), shadow and effects. Never enlarge a seated or lying body to fill the frame. No new full-body redraws as animation frames; exceptions for genuinely new view or deformable parts must be compared against the master and approved.
4. Define hierarchy, joint pivots, bone lengths, relative rotation limits, layer order and optional pose-specific occlusion. Reuse skeletal motion by race only where proportions and contacts match. Keep anatomical scale fixed. Use offline rigging; export flattened PNG spritesheets for the ESP32.
5. Pose library: neutral, idle, walk, sit down, seated idle, stand up, lie down, sleep, read, write, listen, meditate, eat, drink, run, attack, defend, cast, impact, recover, celebrate. Add contacts: soles and ground, hips and seat, hands and props, cup and mouth. Separate transitions from loops. Do not assume a reversed clip is always natural. Check cloth and hair motion.
6. Validate every frame before requesting approval or publishing as production. Numeric checks: source version/hash, canvas, transparency, no clipping, fixed link lengths, no scale/shear, neutral reconstruction, stable stationary contacts, valid order and duration. Visual checks: same person, head/face, torso/limb lengths, costume, number of hands/feet, joints without gaps, no unnatural bends, correct props, smooth motion, consistent lighting and silhouette; compare at equal render scale and in 410×502 preview. A numeric pass alone does not validate artwork. Record actual measurements and limitations; never fabricate pass flags. If a check fails, repair or block. Keep rejected art out of active delivery folders.
7. Review only coherent candidates with the owner. After approval, export PNG, GIF, source, JSON, hashes and QA; store in Drive matching repo paths and update GitHub. A technical rig experiment belongs in rig/ and is not a production sprite. Verify remote writes by listing; remote hash verification is separate. Preserve approved assets until replacements pass.

## First pilot
See design/characters/ursak/bambu/tovan/rig/v019/README.md. The ZIP in the matching Drive folder contains 15 raster pieces, rig.json, build_rig.py, pose_rig.py, two pose examples and a test gesture. Hidden surfaces and alternate grips are incomplete; do not use it as a finished seated/combat rig. No firmware work authorized.

## Mandatory RB01 intake gate
Read docs/CHARACTER_CREATION_STANDARD.md before any new character art or rig intake. Use actual approved master files, not generated comparison art as measurement. Check five actual turnaround views, full eight-direction coverage when required, and asymmetric details. Verify neutral pose, landmarks, scale, costume and props; record view provenance and gaps. Do not promote a concept to rig-ready solely from its appearance. Reject and repair inconsistent art before review. The three official Ursak turnarounds have eight observed orientations and are art-approved, not technical rigs; validate landmarks, asymmetric details and scale before rigging. Tovan v0.14 remains the technical reference.

Do not reintroduce retired v0.13 packages or superseded turnaround sheets. See design/characters/ursak/ACTIVE_ASSETS.md; preserve rig v0.19 until a verified replacement exists.

## Character intake
Read [RIG_LAB_HANDOFF.md](../../../design/characters/RIG_LAB_HANDOFF.md) first. Resolve approved binary sources, technical base, active manifest and existing reproducible rig. Follow per-movement GIF approval and QA gates; never import retired assets.
