# Ursak Animation Catalog and Review Policy

Status: approved catalog baseline for Tovan, Orven, and Rhydan. This document defines the shared movement inventory and review order; it does not approve any animation as a production asset.

## Shared scope

Each of the three Ursak receives the same 36 movement clips. Build and approve them for Tovan first. Once the Tovan catalog is visually approved, adapt every clip to Orven and Rhydan, validating each character independently. Reuse timing or rig elements only where the character's anatomy, proportions, contacts, clothing, and occlusion support it; never force identical proportions.

This catalog supplements the character rig and creation standards. Apply the adopted full-pose method for primary motion without modifying PR #1.

## Movement representation

- For primary motion that changes silhouette, weight/support, foreshortening, perspective, or occlusion, create complete poses guided by the approved character master. Do not simulate these changes by translating or rotating visible cutouts from the neutral pose.
- Use cutout-rig motion only for short-range secondary details (subtle breathing, blink, hair or cape) when hidden surfaces, overlaps, and masks keep the joints covered.
- A hybrid may combine complete key poses with reusable secondary layers. Preserve identity, anatomy, palette, costume, and scale.
- Keep props on independent anchors. Maintain planted-foot, seat, hand, and object contacts where applicable. Treat transitions and loops separately; do not assume reversing a clip creates a natural transition.
- Sleep uses closed eyes. Record the expression variant used by each clip in its metadata.

## Catalog

### Phase 1 — Locomotion (3 clips)
1. `standing_idle` — subtle breathing and natural balance; loop.
2. `walk` — alternating steps and weight transfer; loop.
3. `run` — clear running stride and weight transfer; loop.

### Phase 2 — Posture and rest (5 clips)
4. `sit_down` — transition from standing to seated.
5. `seated_idle` — stable seated breathing; loop.
6. `stand_up` — transition from seated to standing.
7. `lie_down` — transition from standing/seated to lying, with supported contact.
8. `sleep` — resting loop with closed eyes.

### Phase 3 — Activities (6 clips; review in two batches of three)
9. `read`
10. `write`
11. `listen`
12. `meditate`
13. `eat`
14. `drink`

### Phase 4 — Interactions by mood (5 clips)
15. `interact_gentle` — calm, warm response.
16. `interact_animated` — energetic, cheerful response.
17. `interact_doubtful` — hesitant or uncertain response.
18. `interact_annoyed` — irritated response.
19. `interact_sad` — subdued, sad response.

### Phase 5 — Physical attacks (4 clips)
20. `attack_horizontal`
21. `attack_vertical`
22. `attack_thrust`
23. `attack_heavy`

### Phase 6 — Magic (5 clips)
24. `cast_projectile` — quick projectile.
25. `cast_charged` — charged spell.
26. `cast_area` — area effect.
27. `cast_channel` — sustained beam/channel.
28. `cast_summon` — summoning motion.

### Phase 7 — Defense and impacts (5 clips)
29. `defend_block`
30. `defend_dodge`
31. `hit_light`
32. `hit_heavy`
33. `hit_knockdown`

### Phase 8 — Recovery and celebration (3 clips)
34. `recover`
35. `celebrate_joyful`
36. `celebrate_triumphant`

## Expression assets and mapping

Create and validate reusable face/eye variants as part of the character rig before relying on them in a clip. The initial expression set is: neutral, joyful/smiling, annoyed/angry, doubtful/uncertain, sad, focused/determined, surprised/pained, and closed eyes. Extend it only when a reviewed clip demonstrates a real need.

Map expressions to action intent per character. Initial guidance: gentle/joyful expressions for friendly interactions; doubtful for `interact_doubtful`; annoyed for `interact_annoyed`; sad for `interact_sad`; focused/determined for attacks, magic, and defense; surprised/pained for impacts; joyful or proud for celebrations; closed eyes for sleep. Keep facial features and expression shape consistent with the approved character master. Do not assume the variants already exist.

## Review groups and approval gates

Review batches stay small: 3–5 GIFs at a time. The phases above are split as needed to honor that batch size. Finish the full catalog for Tovan first, collecting the owner's observations and correcting each batch before moving on. Then apply the same catalog to Orven and Rhydan, again in small review batches. No character is skipped and no character-specific action is substituted for a catalog item.

For every clip and character, provide an actual review GIF, native-size frames (96×112 where applicable), and a 410×502 composition at integer scale with no smoothing. Validate head/face, anatomy, costume, pixel edges, continuity, transparency, clipping, contacts, timing, and loop seam where applicable. Numeric checks and visual approval are separate.

A GIF is a review preview, not approval or a production asset. Do not publish production spritesheets or metadata to Drive/GitHub until the owner visually approves the clip. Do not claim unobserved QA or hardware validation. No firmware/backend work is included.
