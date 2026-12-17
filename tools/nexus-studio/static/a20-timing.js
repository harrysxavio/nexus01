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
  function battlePresentationDuration(result, manifest, supportOffset=null) {
    if (!presentsTransientBattle(result) && !freshCombat(result)) return 0;
    const event=result.event, battle=event.battle_event||event;
    // Older and current RM09 receipts can place presentation cues at either level.
    // Merge them so a persisted top-level effect cannot be omitted from playback.
    const cues=[...new Set([...(event.body_cues||[]),...(battle.body_cues||[])])];
    const effects=[...new Set([...(event.effect_cues||[]),...(battle.effect_cues||[])])];
    const durations=[];
    const action=battle.raider_action;
    const actionMeta=action==="strike"?manifest?.assets?.tovanBattleAttack:manifest?.action_candidates?.actions?.[action];
    if (actionMeta?.frame_durations_ms?.length) durations.push(actionMeta.frame_durations_ms.reduce((a,b)=>a+(Number(b)||0),0));
    if (cues.includes("HILANDERA_ATTACK")) {
      const enemy=manifest?.assets?.hilanderaBattleSequenceV002;
      // The legacy lunge renderer is a 900 ms sequence; do not truncate at a preceding impact effect.
      if(enemy?.frame_durations_ms?.length&&enemy.available===true) durations.push(enemy.frame_durations_ms.reduce((a,b)=>a+(Number(b)||0),0));
      else if(manifest?.assets?.hilanderaBattleLunge?.available===true) durations.push(900);
    }
    if (effects.includes("VFX_G01")) {
      const binding=manifest?.g01_depth?.binding?.timing?.effect_frame_delays_ms;
      const g01=binding||manifest?.assets?.g01?.frame_durations_ms;
      if(g01?.length) durations.push(g01.reduce((a,b)=>a+(Number(b)||0),0));
    }
    if (effects.includes("VFX_HEAL") && supportOffset===null) {
      const heal=manifest?.assets?.g02Heal;
      const duration=Number(heal?.duration_ms)||heal?.frame_durations_ms?.reduce((a,b)=>a+(Number(b)||0),0);
      if(duration)durations.push(duration);
    }
    if (effects.includes("VFX_STRIKE")||effects.includes("VFX_ENEMY_STRIKE")) durations.push(420);
    return Math.max(0,...durations)+(supportOffset||0);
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
    const bodyCues=[...new Set([...(e?.body_cues||[]),...(b?.body_cues||[])])];
    const effectCues=[...new Set([...(e?.effect_cues||[]),...(b?.effect_cues||[])])];
    if (reduced || !poseAvailable || result?.status!=="ok" ||
        !result?.trace?.includes("commit_ok") || !result?.trace?.includes("readback_ok") ||
        e?.persisted!==true || e?.storage_receipt_valid!==true || e?.campaign_write!==false ||
        !Number.isInteger(e?.revision) || e.revision!==result?.snapshot?.revision ||
        !Number.isFinite(elapsed) || elapsed<0) return false;
    const strike=actor==="tovan", enemy=actor==="hilandera";
    if (!strike && !enemy) return false;
    // A counter has no dedicated authorized pose in this manifest. Keep the saved result,
    // but do not show a strike flash over a guard or idle body.
    if (strike && (b.raider_action!=="strike" || !bodyCues.includes("TOVAN_ATTACK") ||
        !effectCues.includes("VFX_STRIKE") || !(b.damage_to_hilandera>0))) return false;
    if (enemy && (!b.enemy_attack || !bodyCues.includes("HILANDERA_ATTACK") ||
        !effectCues.includes("VFX_ENEMY_STRIKE") || !(b.damage_to_tovan>0))) return false;
    const expected=strike?[0,1,2]:[0,1,2,1,0], peak=strike?1:2;
    if (!Array.isArray(clip?.sequence) || clip.sequence.length!==expected.length ||
        clip.sequence.some((v,i)=>v!==expected[i]) ||
        !Array.isArray(clip.frame_durations_ms) || clip.frame_durations_ms.length!==expected.length ||
        clip.frame_durations_ms.some(v=>!Number.isFinite(v)||v<=0)) return false;
    const timing=frameAt(clip.sequence,clip.frame_durations_ms,elapsed);
    return !!timing && !timing.done && timing.index===peak;
  }
  // RB04 #256/#279: exact reference pose for a sequential, presentation-only heal.
  // Never apply this static body mask to an attack, evade or guard pose.
  const HEAL_REF={
    cameraC:["023249fe313d526406ce11180dd9e503e614f8aa3c2fef6b4145b0c1fe7b85bd",410,502],
    g02Heal:["13c7d090726f9a96a5448b031d8f95f6111a86104e04f74ecd650cbdd6f00f92",1152,576],
    g02HealFront:["c377ef0a9c37f12f9583d8cb71231b247f42338971f20914aff3f05c43c45b3e",1152,576],
    g02ReferenceTovan:["c30cf1ad89af3ac40840f33ed9e6998190f564789cedf879be9a54b96e0bf122",96,112],
    hilanderaK0:["2e8b595dcbabb8d3ebbe52d5e6e0610bd6ee803042877ef3c6554c2b473f04c1",224,192]
  };
  const HEAL_TIMES=[70,80,80,90,90,100,100,110,110,120,150,150,110,110,100,100,100,130];
  function confirmedGuide(result,action){
    const e=result?.event,b=e?.battle_event||e;
    const effectCues=[...new Set([...(e?.effect_cues||[]),...(b?.effect_cues||[])])];
    if(result?.status!=="ok"||!result?.trace?.includes("commit_ok")||!result?.trace?.includes("readback_ok")||
      e?.persisted!==true||e?.storage_receipt_valid!==true||e?.campaign_write!==false||
      !Number.isInteger(e?.revision)||e.revision!==result?.snapshot?.revision||b?.guide_intervention!==action||
      effectCues.length===0)return false;
    if(action==="G01")return b.barrier_applied===true&&b.cost_applied===1&&effectCues.includes("VFX_G01")&&!effectCues.includes("VFX_HEAL");
    if(action==="HEAL")return Number.isFinite(b.healing_applied)&&b.healing_applied>0&&b.healing_applied<=15&&b.cost_applied===2&&effectCues.includes("VFX_HEAL")&&!effectCues.includes("VFX_G01");
    return false;
  }
  function healOffset(result,manifest,getImage,reduced=false){
    if(reduced||!confirmedGuide(result,"HEAL"))return 0;
    const a=manifest?.assets||{};
    // Server mvp_source_path verifies actual SHA; also require decoded dimensions.
    for(const [key,[sha,w,h]] of Object.entries(HEAL_REF)){
      const im=getImage(key);
      if(a[key]?.sha256!==sha||!im||(im.naturalWidth||im.width)!==w||(im.naturalHeight||im.height)!==h)return 0;
    }
    for(const key of ["g02Heal","g02HealFront"]){
      const v=a[key];
      if(v.duration_ms!==1900||JSON.stringify(v.cell)!=="[192,192]"||JSON.stringify(v.grid)!=="[6,3]"||JSON.stringify(v.pivot)!=="[96,174]"||JSON.stringify(v.frame_durations_ms)!==JSON.stringify(HEAL_TIMES))return 0;
    }
    return 1900;
  }
  function healFrame(offset,elapsed){
    if(offset!==1900||!Number.isFinite(elapsed)||elapsed<0||elapsed>=offset)return -1;
    return frameAt(HEAL_TIMES.map((_,i)=>i),HEAL_TIMES,elapsed).frame;
  }
  function paintHealReference(ctx,frame,getImage,buffers){
    if(!Number.isInteger(frame)||frame<0||frame>=18)return false;
    const rear=getImage("g02Heal"),front=getImage("g02HealFront"),actor=getImage("g02ReferenceTovan"),enemy=getImage("hilanderaK0");
    if(!rear||!front||!actor||!enemy||!buffers?.front||!buffers?.mask)return false;
    const sx=(frame%6)*192,sy=Math.floor(frame/6)*192;
    const cell=(c,im)=>c.drawImage(im,sx,sy,192,192,8,100,192,192);
    const clip=c=>{c.beginPath();c.rect(24,50,362,228);c.clip();};
    ctx.save();ctx.imageSmoothingEnabled=false;ctx.globalCompositeOperation="source-over";
    ctx.save();clip(ctx);ctx.globalAlpha=.95;cell(ctx,rear);ctx.restore();
    ctx.globalAlpha=1;ctx.drawImage(enemy,0,0,224,192,182,80,224,192);
    ctx.drawImage(actor,0,0,96,112,8,58,192,224);
    const f=buffers.front.getContext("2d"),m=buffers.mask.getContext("2d");
    for(const c of [f,m]){c.globalCompositeOperation="source-over";c.globalAlpha=1;c.clearRect(0,0,410,502);c.imageSmoothingEnabled=false;}
    cell(f,front);m.drawImage(actor,0,0,96,112,8,58,192,224);
    // Exact base-v014 protection; no inferred anatomical contact.
    m.globalCompositeOperation="destination-out";m.fillStyle="#000";m.fillRect(0,58,410,100);
    m.drawImage(enemy,0,0,224,192,182,80,224,192);m.globalCompositeOperation="source-over";
    f.globalCompositeOperation="destination-in";f.drawImage(buffers.mask,0,0);f.globalCompositeOperation="source-over";
    ctx.save();clip(ctx);ctx.drawImage(buffers.front,0,0);ctx.restore();ctx.restore();
    return true;
  }
  function healBuffers(existing,create){
    if(existing)return existing;
    const make=()=>{const c=create();c.width=410;c.height=502;return c;};
    return {front:make(),mask:make()};
  }
  // RB04: telegraph of the server-confirmed next threat, not a success/attack cue.
  // Common center HUD lane (between the quest meters); no anatomical anchor.
  const THREAT_SHA="009a32f807d9306ab20de1637c543fb6325959b46eb22b9a041e45b009554084";
  const THREAT_PHASES=["A20.S04","A20.S05","A20.S06","A20.S07","A20.S08"];
  const THREAT_NAMES=["embestida","barrido de hilos","zarpazo lateral","golpe a la columna","embestida final"];
  function threatFrame(result, open, session, clock, now, reduced=false) {
    const s=result?.snapshot,p=result?.presentation;
    if(open!==true||!session||!clock||!Number.isFinite(now)||!["ok","replay"].includes(result?.status)||
      !result?.trace?.includes("readback_ok")||s?.campaign_write!==false||s?.finished!==false||
      !Number.isInteger(s?.revision)||s.revision<0||!Array.isArray(p?.choices)||!p.choices.includes("OBSERVE"))return null;
    const quest=s.experience==="a20_full_quest",lab=s.experience==="a20_battle_lab",battle=quest?s.battle:s;
    if((!quest&&!lab)||(quest&&(s.stage!=="COMBAT"||s.location!=="C"||p.stage!=="COMBAT"||p.scene_id!==s.scene_id))||
      (lab&&(s.stage!=="PRE_DECISION"||p.mode!=="a20_battle_lab")))return null;
    const pulse=battle?.pulse;
    if(!Number.isInteger(pulse)||pulse<1||pulse>5||battle.finished!==false||!(battle.hilandera_condition>0)||
      battle.scene_id!==THREAT_PHASES[pulse-1]||s.scene_id!==battle.scene_id||
      (lab&&(p.phase?.scene!==battle.scene_id||p.phase?.enemy_attack!==THREAT_NAMES[pulse-1])))return null;
    const key=JSON.stringify([session,s.experience,s.revision,pulse]);
    // A fresh decision starts once, after result presentation. Recovery shows a
    // static reminder, never a replay of the previous attack or a countdown.
    if(clock.key!==key){clock.key=key;clock.started=now;clock.static=reduced||result.status!=="ok"||!result.trace.includes("commit_ok");}
    const elapsed=Math.max(0,now-clock.started);
    const frame=reduced||clock.static||elapsed>=1200?5:Math.floor(elapsed/100);
    return {frame,threat:THREAT_NAMES[pulse-1],pulse};
  }
  function paintThreatMarker(ctx, image, meta, marker){
    if(!marker||!image||meta?.sha256!==THREAT_SHA||(image.naturalWidth||image.width)!==320||(image.naturalHeight||image.height)!==144||
      !Number.isInteger(marker.frame)||marker.frame<0||marker.frame>=12)return false;
    ctx.save();ctx.globalAlpha=1;ctx.globalCompositeOperation="source-over";ctx.imageSmoothingEnabled=false;
    ctx.beginPath();ctx.rect(188,52,34,26);ctx.clip();
    // Dark backing is confined to the existing meter gap; preserve contrast.
    ctx.fillStyle="#071015";ctx.fillRect(188,52,34,26);
    ctx.drawImage(image,(marker.frame%4)*80,Math.floor(marker.frame/4)*48,80,48,185,52,40,24);ctx.restore();
    return true;
  }
  // One fresh presentation gate for both experiences. Readback/replay is not an attack.
  function freshCombat(result){
    const e=result?.event,s=result?.snapshot,b=e?.battle_event||e;
    return result?.status==="ok"&&result?.trace?.includes("commit_ok")&&result?.trace?.includes("readback_ok")&&e?.persisted===true&&e?.storage_receipt_valid===true&&e?.campaign_write===false&&Number.isInteger(e?.revision)&&e.revision===s?.revision&&!!b&&((s?.experience==="a20_full_quest"&&!!e.battle_event)||(s?.experience==="a20_battle_lab"&&!e.battle_event))||false;
  }
  // Only describes currently authorized A20 actions. Eligibility remains server-owned.
  function guideCost(action){return action==="G01"?1:action==="HEAL"?2:null;}
  function guideActionLabel(action,label){const cost=guideCost(action);return cost===null?label:label+" · "+cost+" reserva"+(cost===1?"":"s");}
  // Describe persisted combat facts; avoid claiming damage applied from historical v1 nominal amounts.
  function combatResultSummary(result) {
    if(!freshCombat(result))return "";
    const e=result.event,b=e.battle_event||e;
    if(b.guide_intervention==="RETREAT")return "Tovan se retira. Resultado guardado.";
    const action=b.tovan_attack==="contraataque"?"Tovan contraataca":({strike:"Tovan ataca",defend:"Tovan se defiende",evade:"Tovan esquiva"})[b.raider_action]||"Tovan actúa";
    const enemy=THREAT_NAMES.includes(b.enemy_attack)?"Hilandera: "+b.enemy_attack:b.enemy_attack===null?"Hilandera sin respuesta":"";
    const exact=b.ruleset==="A20_BATTLE_PROTOTYPE_002"||e.ruleset==="A20_QUEST_PROTOTYPE_002";
    const out=e.battle_event?e.damage_to_hilandera:b.damage_to_hilandera,inc=e.battle_event?e.damage_to_tovan:b.damage_to_tovan;
    const damage=exact&&Number.isInteger(out)&&out>=0&&Number.isInteger(inc)&&inc>=0?"Daño: "+out+" infligido · "+inc+" recibido":"";
    const support=confirmedGuide(result,"G01")?"Barrera · 1 reserva":confirmedGuide(result,"HEAL")?"Vida +"+b.healing_applied+" · 2 reservas":"";
    const lead=b.guide_intervention==="OBSERVE"?"Guía observa. ":"";
    return lead+[action,enemy,damage,support].filter(Boolean).join(". ")+".";
  }
  // UI acknowledgement is not a physical or magical effect. Only a new committed selection.
  function confirmedSelection(result,before,animate,reduced=false){
    const e=result?.event,s=result?.snapshot;
    return animate===true&&!reduced&&result?.status==="ok"&&result?.trace?.includes("commit_ok")&&result?.trace?.includes("readback_ok")&&e?.persisted===true&&e?.storage_receipt_valid===true&&e?.campaign_write===false&&Number.isInteger(before?.revision)&&Number.isInteger(s?.revision)&&s.revision===before.revision+1&&e.revision===s.revision&&typeof e.action==="string"||false;
  }
  function combatIdleKey(manifest,image,eligible){
    const a=manifest?.assets?.tovanIdleV014;
    return eligible===true&&a?.available===true&&a?.owner_perceptual_approved===true&&a.sha256==="c2f3e88dd3968709f0f5aea92c1fe55751bff3706b12f9664778bce0b1650043"&&a.path==="design/characters/ursak/bambu/tovan/sprites/idle-v014.png"&&a.context_approval?.decision_id===33&&a.context_approval?.sha256==="3e63164c945ee2f1bcbb056aa762cfd99ca17818b1540856129e4da15e3b390c"&&JSON.stringify(a.dimensions)==="[768,112]"&&JSON.stringify(a.cell)==="[96,112]"&&JSON.stringify(a.pivot)==="[48,108]"&&a.scale===2&&JSON.stringify(a.sequence)==="[0,1,2,3,4,5,6,7]"&&JSON.stringify(a.frame_durations_ms)==="[240,240,240,240,240,240,240,240]"&&a.cycle_ms===1920&&image?.complete===true&&image.naturalWidth===768&&image.naturalHeight===112?"tovanIdleV014":"tovanT01";
  }
  const api = { combatIdleKey, frameAt, presentsTransientBattle, battlePresentationDuration, representativeActionFrame, impactPhase, confirmedGuide, healOffset, healFrame, paintHealReference, healBuffers, threatFrame, paintThreatMarker, freshCombat, guideCost, guideActionLabel, combatResultSummary, confirmedSelection };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  if (typeof window !== "undefined") window.NexusA20Timing = api;
})();
