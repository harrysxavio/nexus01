# RB04 — FXP04 geometry and pose compatibility v036

#328 is merged. #329 independent RB07 QA found five missing geometry checks. This candidate adopts the proposed strict gate without editing RB07's original checker: exact strike cell/source and destination, effect pivot, camera available, native enemy cell/scale. Both adapters pass the actual drawn decoded camera; if missing, incomplete, or wrong dimensions, effect is omitted. The original camera SHA, effect SHA, fresh receipt, action, frame, cues, body clock and actor masks remain required. The opponent can move; do not fix its x position. No gameplay rules or art are changed. Baseline independent test 1/6, candidate 6/6; 1518 reference checks pass including four added missing/wrong camera cases.

## Material compatibility review

Recovered eight exact source files from #332, original FXP04 and references. Rendered original FXP04 on four actual static poses: base v014, preparation and extension of RB08 study, alternative RB08 key. 32 compositions, 96 pixel checks: zero nontransparent actor pixels changed, zero changes outside lane and at x>=134. Peak 846/1056/953/749 changed pixels respectively. The trail reads behind the shoulder/cape; it does not indicate fist contact. The comparison is a cropped native-resolution diagnostic sheet, not full-screen gameplay. No image or atlas of the body is modified.

The actual #332 study has 1000 ms, sequence [0,1,2,1,0], delays [160,300,140,180,220]. Its extension lasts 140 ms; FXP04 480 ms would overrun by 340 ms. The diagnostic GIF retains the 1000 ms study timing, samples the first three FX frames for 140 ms only, does not stretch the extension or claim recovery. It is not a finished clip or a runtime asset. Do not promote #332, mix alternate keys with RB01 #326, or bind the old 260–740 window to the new study. RB01/RB08 select one production line, register fist per frame and approved recovery; RB07 validates column depth and visibility; RB04 adapts exact VFX timing and binding afterwards. This work does not replace the required complete body sprites.

## Physical contact correction

FXP01 is specifically H04 / ground_contact with dusty material and verified ground anchor. The #320 column reference [180,205] is not a ground contact. Do not use FXP01 as column dust without separately authored and accepted vertical-contact presentation. FXP02 requires persisted physical deflection/contact, compatible material pair and verified anchor, not generic hit or barrier. The Library descriptions now match these original gates. No effect or new rule authorized merely from attack name. FXS01/02/03/05 remain dependent on actual silk facts and anchors.

## Evidence and delivery

4/4 new Drive files verified by SHA256, bytes, title and folder. No duplicate master assets. Manifest design/effects/rb04-fxp04-geometry-v036.json, QA tools/rb04/a20-geometry-v036-qa.json. Regression tests on real source and synthetic receipt/recording canvas; independent raster QA on exact static poses. No active private strike raster, live DB/browser/device or perceptual acceptance. Current published Studio sync state failed, at 2026-12-16T03:06:47+00:00; RB11 to verify receipt and actual build. No new skill or automatic approval. #105/#106/#104 remain open until playable verification.
