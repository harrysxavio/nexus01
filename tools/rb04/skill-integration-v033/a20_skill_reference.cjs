/* RB04 reference adapter, NOT resolver or active UI. No inferred skills from art. */
'use strict';
const KNOWN=Object.freeze({G01:Object.freeze({skill_id:'G01',label:'Barrera del Guía',cost:1,cue:'VFX_G01'}),HEAL:Object.freeze({skill_id:'G02',label:'Hilo de Vida',cost:2,cue:'VFX_HEAL'})});
function skillChoices(result, canChoose){
  // The caller owns presentation lock, recovery and UI state. No calculation of eligibility here.
  const choices=result?.presentation?.choices;
  if(canChoose!==true||!['ok','replay'].includes(result?.status)||!result?.trace?.includes('readback_ok')||!Array.isArray(choices))return [];
  const s=result.snapshot;
  if(!s||s.finished===true||!((s.experience==='a20_full_quest'&&s.stage==='COMBAT')||(s.experience==='a20_battle_lab'&&s.stage==='PRE_DECISION')))return [];
  return [...new Set(choices)].filter(a=>Object.hasOwn(KNOWN,a)).map(action_id=>({action_id,...KNOWN[action_id]}));
}
function confirmedSupport(result){
  const e=result?.event,b=e?.battle_event||e;
  // Renderer must additionally verify binding, asset SHA and actual pose; a cue is not authority.
  if(result?.status!=='ok'||!result?.trace?.includes('commit_ok')||!result?.trace?.includes('readback_ok')||e?.persisted!==true||e?.storage_receipt_valid!==true||e?.campaign_write!==false||!Number.isInteger(e?.revision)||e.revision!==result?.snapshot?.revision)return null;
  const a=b?.guide_intervention,s=Object.hasOwn(KNOWN,a)?KNOWN[a]:null;
  if(!s||b.cost_applied!==s.cost||!Array.isArray(b.effect_cues)||!b.effect_cues.includes(s.cue)||b.effect_cues.includes(a==='G01'?'VFX_HEAL':'VFX_G01'))return null;
  if(a==='G01'&&b.barrier_applied!==true)return null;
  if(a==='HEAL'&&!(Number.isFinite(b.healing_applied)&&b.healing_applied>0&&b.healing_applied<=15))return null;
  return {action_id:a,...s,revision:e.revision};
}
module.exports={skillChoices,confirmedSupport};
