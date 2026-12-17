/* Shared, presentation-only combat renderer for the A20 quest and isolated lab.
 * RM09 remains the sole authority for receipts, actions, costs and consequences. */
(() => {
  "use strict";
  const ACTION_ASSET = { strike: "tovanBattleAttack", evade: "tovanEvadeAction", defend: "tovanDefendAction" };
  const unique = values => [...new Set(Array.isArray(values) ? values : [])];
  function receiptParts(result) {
    const event = result?.event || {}, battle = event.battle_event || event;
    return { event, battle, bodyCues: unique([...(event.body_cues || []), ...(battle.body_cues || [])]), effectCues: unique([...(event.effect_cues || []), ...(battle.effect_cues || [])]) };
  }
  function confirmed(result, snapshot) {
    const { event, battle } = receiptParts(result);
    return result?.status === "ok" && result.trace?.includes("commit_ok") && result.trace?.includes("readback_ok") &&
      event.persisted === true && event.storage_receipt_valid === true && event.campaign_write === false &&
      Number.isInteger(event.revision) && event.revision === snapshot?.revision && !!(event.battle_event || battle?.scene_id || battle?.raider_action);
  }
  function imageOf(images, key) {
    if (!key) return null;
    const lookupKey = key === "g01Front" ? (images instanceof Map && !images.has("g01Front") ? "front" : key) : key;
    const value = images instanceof Map ? images.get(lookupKey)?.value : images?.[lookupKey];
    const width = value?.naturalWidth ?? value?.width;
    return value?.complete === false || (width !== undefined && Number(width) <= 0) ? null : value;
  }
  function frameAt(sequence, delays, elapsed, timing) {
    if (timing?.frameAt) return timing.frameAt(sequence, delays, elapsed);
    if (!Array.isArray(sequence) || !sequence.length) return null;
    let t = Math.max(0, Number(elapsed) || 0);
    for (let index = 0; index < sequence.length; index++) {
      const duration = Number(delays?.[index]) > 0 ? Number(delays[index]) : 100;
      if (t < duration) return { frame: sequence[index], index, done: false };
      t -= duration;
    }
    return { frame: sequence.at(-1), index: sequence.length - 1, done: true };
  }
  function loopFrame(meta, elapsed, fallbackSequence, fallbackDelays) {
    const sequence = meta?.sequence || fallbackSequence, delays = meta?.frame_durations_ms || fallbackDelays;
    if (!sequence?.length) return 0;
    const total = delays.reduce((sum, value) => sum + (Number(value) || 100), 0) || 100;
    return frameAt(sequence, delays, Math.max(0, elapsed) % total, null)?.frame ?? sequence[0];
  }
  function resolveRaider({ result, snapshot, manifest, images, elapsed, idleElapsed, reducedMotion, timing, decision }) {
    const { battle, bodyCues } = receiptParts(result), live = confirmed(result, snapshot);
    const action = live ? battle.raider_action : null, assetKey = ACTION_ASSET[action];
    const spec = action === "strike" ? manifest?.assets?.tovanBattleAttack : manifest?.action_candidates?.actions?.[action];
    const actionImage = live && assetKey && (action !== "strike" || bodyCues.includes("TOVAN_ATTACK")) ? imageOf(images, assetKey) : null;
    const sequence = spec?.sequence || [0, 1, 2, 1, 0];
    let pose = null;
    if (actionImage && spec) pose = reducedMotion ? timing?.representativeActionFrame?.(action, sequence) : frameAt(sequence, spec.frame_durations_ms, elapsed, timing);
    if (actionImage && pose && !pose.done) {
      const cell = spec.cell || [192, 224], pivot = spec.pivot || [48, 108], width = 192, height = 224;
      return { image: actionImage, assetKey: spec.asset || assetKey, frame: pose.frame, cell, x: 104 - pivot[0] * width / cell[0], y: 274 - pivot[1] * height / cell[1], w: width, h: height, action: `${action}:${pose.frame}` };
    }
    const idleKey = timing?.combatIdleKey?.(manifest, imageOf(images, "tovanIdleV014"), decision) || "tovanT01", meta = manifest?.assets?.[idleKey] || manifest?.assets?.tovanT01;
    const idle = imageOf(images, idleKey) || imageOf(images, "tovanT01");
    if (!idle || !meta) return null;
    const frame = reducedMotion ? (meta.sequence?.[0] ?? 0) : loopFrame(meta, idleElapsed, [0, 1, 2, 3, 2, 1], [560, 240, 240, 480, 320, 320]);
    return { image: idle, assetKey: imageOf(images, idleKey) ? idleKey : "tovanT01", frame, cell: meta.cell || [96, 112], x: 8, y: 58, w: 192, h: 224, action: `idle:${frame}` };
  }
  function resolveEnemy({ result, snapshot, manifest, images, elapsed, now, timing }) {
    const { bodyCues } = receiptParts(result), live = confirmed(result, snapshot), attacking = live && bodyCues.includes("HILANDERA_ATTACK");
    const sequenceMeta = manifest?.assets?.hilanderaBattleSequenceV002, sequenceImage = imageOf(images, "hilanderaBattleSequenceV002");
    if (attacking && sequenceImage && sequenceMeta?.status?.includes("candidate")) {
      const pose = frameAt(sequenceMeta.sequence, sequenceMeta.frame_durations_ms, elapsed, timing);
      if (pose) { const frame = pose.done ? 0 : pose.frame; return { image: sequenceImage, assetKey: "hilanderaBattleSequenceV002", frame, cell: sequenceMeta.cell || [224, 192], x: 182, y: 80, w: 224, h: 192, action: `candidate-attack:${frame}` }; }
    }
    const lunge = imageOf(images, "hilanderaBattleLunge");
    if (attacking && elapsed < 900 && lunge) {
      const base = imageOf(images, "hilanderaH01"), frame = elapsed < 110 ? 1 : elapsed >= 520 ? 2 : 0;
      if (base && (elapsed < 110 || elapsed >= 520)) return { image: base, assetKey: "hilanderaH01", frame, cell: [224, 192], x: 182, y: 80, w: 224, h: 192, action: `lunge:${frame}` };
      const advance = elapsed < 320 ? Math.max(0, Math.min(1, (elapsed - 110) / 210)) : 1 - Math.max(0, Math.min(1, (elapsed - 320) / 200));
      const smooth = advance * advance * (3 - 2 * advance), x = 182 - 52 * smooth;
      return { image: lunge, assetKey: "hilanderaBattleLunge", frame: 0, cell: [224, 192], x, y: 80, w: 224, h: 192, action: "lunge:0" };
    }
    const key = imageOf(images, "hilanderaH01") ? "hilanderaH01" : "hilanderaK0", image = imageOf(images, key), meta = manifest?.assets?.[key];
    if (!image) return null;
    const frame = key === "hilanderaH01" ? loopFrame(meta, now, [0, 1, 2, 1], [720, 360, 560, 360]) : 0;
    return { image, assetKey: key, frame, cell: meta?.cell || [224, 192], x: 182, y: 80, w: 224, h: 192, action: "idle" };
  }
  function paintSprite(ctx, sprite) {
    if (!sprite?.image || !sprite?.cell) return;
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(sprite.image, sprite.frame * sprite.cell[0], 0, sprite.cell[0], sprite.cell[1], sprite.x, sprite.y, sprite.w, sprite.h);
  }
  function effectFrame(delays, elapsed) {
    let t = Math.max(0, Number(elapsed) || 0), frame = 0;
    // Advance both time and atlas index; otherwise G01 stays on frame zero.
    while (frame < delays.length - 1 && t >= (Number(delays[frame]) || 100)) {
      t -= Number(delays[frame]) || 100;
      frame++;
    }
    return frame;
  }
  function paintG01(ctx, { result, snapshot, manifest, images, effectElapsed, reducedMotion, actor, enemy, buffers }) {
    const timing = window.NexusA20Timing, depth = manifest?.g01_depth, binding = depth?.binding || {}, meta = manifest?.assets?.g01;
    const duration = (binding.timing?.effect_frame_delays_ms || meta?.frame_durations_ms || Array(18).fill(100)).reduce((sum, n) => sum + (Number(n) || 0), 0);
    const live = confirmed(result, snapshot), active = live && Number.isFinite(effectElapsed) && effectElapsed >= 0 && effectElapsed < duration && timing?.confirmedGuide?.(result, "G01") && depth?.state === "candidate_verified" && imageOf(images, "g01");
    if (!active) return { active: false, front: false };
    const delays = binding.timing?.effect_frame_delays_ms || meta?.frame_durations_ms || Array(18).fill(100), cell = binding.effect_cell || meta?.cell || [160, 160], origin = binding.origin_at_current_anchor || [4, 93], scale = Number(binding.effect_scale || 1.25), clip = binding.viewport_xyxy_exclusive || [24, 50, 386, 278], frame = effectFrame(delays, effectElapsed), image = imageOf(images, "g01"),
      grid = meta?.grid || [6, 3], back = image, frontImage = imageOf(images, "g01Front");
    ctx.save(); ctx.beginPath(); ctx.rect(clip[0], clip[1], clip[2] - clip[0], clip[3] - clip[1]); ctx.clip();
    ctx.drawImage(back, (frame % grid[0]) * cell[0], Math.floor(frame / grid[0]) * cell[1], cell[0], cell[1], origin[0], origin[1], cell[0] * scale, cell[1] * scale); ctx.restore();
    if (!frontImage || !actor?.image || !enemy?.image) return { active: true, front: false, frame };
    const front = buffers?.front || document.createElement("canvas"), mask = buffers?.mask || document.createElement("canvas"); front.width = mask.width = 410; front.height = mask.height = 502;
    const f = front.getContext("2d"), m = mask.getContext("2d"); f.clearRect(0, 0, 410, 502); f.save(); f.beginPath(); f.rect(clip[0], clip[1], clip[2] - clip[0], clip[3] - clip[1]); f.clip();
    f.drawImage(frontImage, (frame % grid[0]) * cell[0], Math.floor(frame / grid[0]) * cell[1], cell[0], cell[1], origin[0], origin[1], cell[0] * scale, cell[1] * scale); f.restore();
    m.clearRect(0, 0, 410, 502); paintSprite(m, actor); m.globalCompositeOperation = "destination-in";
    const head = m.createLinearGradient(0, actor.y + 88, 0, actor.y + 100); head.addColorStop(0, "rgba(255,255,255,0)"); head.addColorStop(1, "rgba(255,255,255,1)"); m.fillStyle = head; m.fillRect(0, 0, 410, 502);
    m.globalCompositeOperation = "destination-out"; paintSprite(m, enemy); m.globalCompositeOperation = "source-over"; f.globalCompositeOperation = "destination-in"; f.drawImage(mask, 0, 0); f.globalCompositeOperation = "source-over";
    // The caller draws the clipped front layer after both actors, not here.
    return { active: true, front: true, frame, frontCanvas: front };
  }
  function paintHud(ctx, snapshot) {
    const bar = (x, value, color, label) => {
      ctx.fillStyle = "#0a1114dd"; ctx.fillRect(x, 52, 176, 30); ctx.fillStyle = "#fff4df"; ctx.font = "bold 12px system-ui"; ctx.fillText(`${label} · ${value ?? 0}`, x + 8, 64);
      ctx.fillStyle = "#283536"; ctx.fillRect(x + 8, 70, 160, 6); ctx.fillStyle = color; ctx.fillRect(x + 8, 70, 160 * Math.max(0, Math.min(1, (value || 0) / 100)), 6);
    };
    bar(12, snapshot?.tovan_condition, "#75c89c", "Tovan"); bar(222, snapshot?.hilandera_condition, "#d96762", "Hilandera");
  }
  function paintHudAndThreat(ctx, { snapshot, result, images, manifest, timing = window.NexusA20Timing, session, threatClock = {}, decision = false, now = performance.now(), reducedMotion = false }) {
    paintHud(ctx, snapshot);
    const marker = timing?.threatFrame?.(result, decision, session, threatClock, now, reducedMotion);
    return !!timing?.paintThreatMarker?.(ctx, imageOf(images, "fxThreatWarning"), manifest?.assets?.fxThreatWarning, marker);
  }
  function render(ctx, options) {
    const { snapshot, manifest, images, elapsed, effectElapsed = elapsed, idleElapsed = 0, now = performance.now(), reducedMotion = false, timing = window.NexusA20Timing } = options;
    const result = options.presenting === false ? null : options.result;
    const { bodyCues, effectCues } = receiptParts(result), live = confirmed(result, snapshot), actor = resolveRaider({ ...options, result, snapshot, manifest, images, elapsed, idleElapsed, reducedMotion, timing, decision: options.decision === true }), enemy = resolveEnemy({ result, snapshot, manifest, images, elapsed, now, timing });
    const guide = paintG01(ctx, { result: live ? result : null, snapshot, manifest, images, effectElapsed, reducedMotion, actor, enemy, buffers: options.g01Buffers });
    paintSprite(ctx, enemy); paintSprite(ctx, actor);
    if (guide.frontCanvas) ctx.drawImage(guide.frontCanvas, 0, 0);
    const hit = window.RB04HitResponse, receivers = live && hit ? hit.paintCombatResponses(ctx, timing, result, manifest, elapsed, reducedMotion, { tovan: actor, hilandera: enemy }, options.hitCache || {}, () => document.createElement("canvas")) : [];
    const strikeMotion = live && hit ? !!hit.paintStrikeMotion(ctx, timing, result, manifest, elapsed, reducedMotion, { tovan: actor, hilandera: enemy }, imageOf(images, "fxStrikeMotion"), options.strikeCache || {}, () => document.createElement("canvas"), imageOf(images, "cameraC")) : false;
    return { actor, enemy, bodyCues, effectCues, guide, receivers, strikeMotion, confirmed: live };
  }
  window.NexusA20CombatPresentation = { receiptParts, confirmed, resolveRaider, resolveEnemy, paintSprite, paintHud, paintHudAndThreat, paintG01, render };
})();
