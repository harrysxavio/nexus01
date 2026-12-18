---
name: rune-boy-pixelcore
description: Use Pixelcore 0.2.0 as an optional offline authoring and look-development tool for one NEXUS scene at a time. Adapt its pixel composition, layered depth, lighting and motion methods into existing 410×502 assets; never replace the RuneMotion runtime.
---

# NEXUS Pixelcore adapter

Upstream: [xikhar/pixelcore](https://github.com/xikhar/pixelcore), MIT, pinned commit `d6ed15e496217985402e6ef0f6c37bb6d35d7b42` (skill 0.2.0). This adapter is NEXUS-specific and does not copy upstream code. Read upstream LICENSE and skill from that pinned commit before use.

## Purpose

Use Pixelcore to improve the *visual staging* of a playable scene: depth planes, carefully clustered pixel forms, light/shadow, atmospheric motion and frame composition. It does not supply NEXUS characters, narrative, RM09 rules, persistence, touch controls or gameplay. A prettier scene is not acceptance of a playable build.

## NEXUS constraints

- Pixelcore's engine is an offline authoring/preview option only. Do not add its 146-module WebGL2 engine, Web Audio, 3D runtime, or new framework to Studio or ESP32 firmware.
- Keep RM09 authoritative; keep current input and navigation implementation. Never replace player movement/interactions with a recorded animation or scripted demo.
- Keep Sprite-First. Do not redraw Tovan, Hilandera, NPCs, approved props or approved VFX as procedural shapes. Composite their exact existing sprites on scene planes; preserve identity, master SHA, proportions, pivots and owner decisions. Pixelcore motion operators may move background/environment layers only.
- Use approved existing references and scene assets locally. Do not upload private NEXUS art, source, prompts or manifests to Pixelcore or other external services.
- Final exports must be baked PNG/WebP/atlas or a short deterministic sequence consumable by the current canvas renderer; nearest-neighbour, integer pixel scale, 410×502 composition, transparent actors kept on separate layers, and no WebGL2 requirement at playback.
- Preserve quiet silhouettes behind text and touch controls; respect the existing Watch-First layout, contrast, reduced-motion setting, and device performance.
- If Pixelcore cannot fit an already authorized scene in a focused pilot, stop the experiment. Do not hold the playable simulator for tooling, aesthetic polish, Node installation or a second renderer.

## One-scene pilot

RB11 owns execution in the private authoring workspace. Check Node >=22, Chromium/WebGL2 and available CPU/memory/disk first. Read the pinned upstream skill, commands and scripts before running. Never use `npx`, `curl | sh`, global package installs, or system-wide changes. If requirements are missing, use the current renderer and continue the game.

Pick one existing A20 background where the current scene demonstrably reads as a flat slide (prefer the gallery or chamber, not character redesign). Produce exactly one offline 410×502 candidate with a few intentional depth planes, controlled palette, floor/actor anchors, one readable light source and restrained environmental motion. Overlay unchanged approved character sprites and current UI in the existing renderer. Make the candidate available only as a private review artifact until the owner accepts its exact revision.

Record source hashes, upstream commit, commands, elapsed time, output dimensions/hash, device/browser used, and whether the render can be baked into the current canvas route. Compare it side by side with the current scene at 1× on 410×502. Reject if it changes character identity, adds visual noise, hurts text/touch readability, drops frames, or adds a runtime dependency.

## Decision

Adopt only if the owner can perceive a clear visual improvement in the same playable scene and RB11 confirms the baked asset runs in the existing Studio route with unchanged interactions. Otherwise retain only useful composition guidance and remove the tool from the production path. Do not claim Pixelcore makes the game playable.
