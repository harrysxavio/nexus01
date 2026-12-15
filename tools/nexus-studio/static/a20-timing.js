/* Deterministic presentation timing for authored A20 sprite sequences. */
(() => {
  "use strict";
  function frameAt(sequence, durations, elapsed) {
    if (!Array.isArray(sequence) || sequence.length === 0) return null;
    const times = sequence.map((_, index) => {
      const value = Number(durations?.[index]);
      return Number.isFinite(value) && value > 0 ? value : 100;
    });
    const duration = times.reduce((sum, value) => sum + value, 0);
    const time = Math.max(0, Number(elapsed) || 0);
    if (time >= duration) {
      return { frame: sequence[sequence.length - 1], index: sequence.length - 1, done: true, duration };
    }
    let remaining = time;
    for (let index = 0; index < times.length; index++) {
      if (remaining < times[index]) {
        return { frame: sequence[index], index, done: false, duration };
      }
      remaining -= times[index];
    }
    return { frame: sequence[sequence.length - 1], index: sequence.length - 1, done: true, duration };
  }
  function presentsTransientBattle(result) {
    const event=result?.event;
    return result?.status === "ok" && result?.trace?.includes("commit_ok") && result?.trace?.includes("readback_ok") &&
      event?.persisted === true && event?.storage_receipt_valid === true && event?.campaign_write === false &&
      Number.isInteger(event?.revision) && event.revision === result?.snapshot?.revision && !!event?.battle_event || false;
  }
  function battlePresentationDuration(result, manifest) {
    if (!presentsTransientBattle(result)) return 0;
    const event=result.event, battle=event.battle_event, cues=battle.body_cues||[], effects=event.effect_cues||[];
    const durations=[];
    const action=battle.raider_action;
    const actionMeta=action==="strike"?manifest?.assets?.tovanBattleAttack:manifest?.action_candidates?.actions?.[action];
    if (actionMeta?.frame_durations_ms?.length) durations.push(actionMeta.frame_durations_ms.reduce((a,b)=>a+(Number(b)||0),0));
    if (cues.includes("HILANDERA_ATTACK")) {
      const enemy=manifest?.assets?.hilanderaBattleSequenceV002;
      if(enemy?.frame_durations_ms?.length) durations.push(enemy.frame_durations_ms.reduce((a,b)=>a+(Number(b)||0),0));
    }
    if (effects.includes("VFX_G01")) {
      const binding=manifest?.g01_depth?.binding?.timing?.effect_frame_delays_ms;
      const g01=binding||manifest?.assets?.g01?.frame_durations_ms;
      if(g01?.length) durations.push(g01.reduce((a,b)=>a+(Number(b)||0),0));
    }
    if (effects.includes("VFX_HEAL")) {
      const heal=manifest?.assets?.g02Heal;
      const duration=Number(heal?.duration_ms)||heal?.frame_durations_ms?.reduce((a,b)=>a+(Number(b)||0),0);
      if(duration)durations.push(duration);
    }
    if (effects.includes("VFX_STRIKE")||effects.includes("VFX_ENEMY_STRIKE")) durations.push(420);
    return Math.max(0,...durations);
  }
  function representativeActionFrame(action, sequence) {
    if (!Array.isArray(sequence)||!sequence.length) return null;
    const index=action==="strike"?Math.min(1,sequence.length-1):["evade","defend"].includes(action)?Math.min(2,sequence.length-1):Math.floor(sequence.length/2);
    return {frame:sequence[index],index};
  }
  // Presentation-only phase window: NOT an anatomical contact/collision event.
  // Require a fresh committed result and the exact authored pose actually available.
  function impactPhase(result, actor, clip, elapsed, poseAvailable, reduced=false) {
    const e=result?.event, b=e?.battle_event||e;
    if (reduced || !poseAvailable || result?.status!=="ok" ||
        !result?.trace?.includes("commit_ok") || !result?.trace?.includes("readback_ok") ||
        e?.persisted!==true || e?.storage_receipt_valid!==true || e?.campaign_write!==false ||
        !Number.isInteger(e?.revision) || e.revision!==result?.snapshot?.revision ||
        !Number.isFinite(elapsed) || elapsed<0) return false;
    const strike=actor==="tovan", enemy=actor==="hilandera";
    if (!strike && !enemy) return false;
    // A counter has no dedicated authorized pose in this manifest. Keep the saved result,
    // but do not show a strike flash over a guard or idle body.
    if (strike && (b.raider_action!=="strike" || !b.body_cues?.includes("TOVAN_ATTACK") ||
        !b.effect_cues?.includes("VFX_STRIKE") || !(b.damage_to_hilandera>0))) return false;
    if (enemy && (!b.enemy_attack || !b.body_cues?.includes("HILANDERA_ATTACK") ||
        !b.effect_cues?.includes("VFX_ENEMY_STRIKE") || !(b.damage_to_tovan>0))) return false;
    const expected=strike?[0,1,2]:[0,1,2,1,0], peak=strike?1:2;
    if (!Array.isArray(clip?.sequence) || clip.sequence.length!==expected.length ||
        clip.sequence.some((v,i)=>v!==expected[i]) ||
        !Array.isArray(clip.frame_durations_ms) || clip.frame_durations_ms.length!==expected.length ||
        clip.frame_durations_ms.some(v=>!Number.isFinite(v)||v<=0)) return false;
    const timing=frameAt(clip.sequence,clip.frame_durations_ms,elapsed);
    return !!timing && !timing.done && timing.index===peak;
  }
  const api = { frameAt, presentsTransientBattle, battlePresentationDuration, representativeActionFrame, impactPhase };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  if (typeof window !== "undefined") window.NexusA20Timing = api;
})();
