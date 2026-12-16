// RB08: candidate pure presentation planner. No state writes; not an automatic runtime patch.
const binding = require("./a20-body-presentation-bindings-v001.json");
const timing = require("../nexus-studio/static/a20-timing.js");
function plan(result, options, binding, timing) {
  // Always preserve the actual result. A lead is optional and only a rendering choice.
  const valid=timing.freshCombat(result), b=result?.event?.battle_event||result?.event;
  if(!valid)return {confirmed_action:null,lead_ms:0,sequence:[],delays:[]};
  const action=b.raider_action||null, counter=b.tovan_attack==="contraataque"||b.body_cues?.includes("TOVAN_COUNTER");
  const c=binding.observation,a=c.asset,o=c.approval;
  const meta=options?.asset, approval=options?.approval;
  const verified=options?.bytesVerified===true&&meta?.sha256===a.sha256&&meta?.path===a.path&&meta?.bytes===a.bytes&&JSON.stringify(meta?.dimensions)===JSON.stringify(a.dimensions)&&approval?.decision==="approved"&&approval?.id===o.decision_id&&approval?.asset_id===o.asset_id&&approval?.revision===o.revision&&approval?.artifact_sha256===o.sha256&&approval?.source_path===o.path;
  const lead=options?.enabled===true&&!options?.reduced&&!options?.skip&&verified&&b.guide_intervention==="OBSERVE"&&["strike","defend"].includes(action)&&!counter&&Array.isArray(b.effect_cues)&&!b.effect_cues.some(x=>x==="VFX_G01"||x==="VFX_HEAL")&&options?.boundaryAllowsLead===true;
  return {confirmed_action:action,lead_ms:lead?c.duration_ms:0,sequence:lead?c.sequence.slice():[],delays:lead?c.frame_durations_ms.slice():[]};
}
module.exports = { planObservation: (result, options) => plan(result, options, binding, timing), binding };
