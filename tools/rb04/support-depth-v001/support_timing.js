/* RB04 support timing proposal. Presentation only; no activation or game state.
 * Caller must supply an exact verified asset + authorized presentation binding.
 * Default = sequential fallback, NOT a permission to overlap physical contact. */
(function(root){
  'use strict';
  const SOURCES={
    G01:{sha:'f5aecc8d1ebfb999f636bb906bb69b93367842acb26338fc3d374f01f3ce1407',cue:'VFX_G01'},
    G02:{sha:'13c7d090726f9a96a5448b031d8f95f6111a86104e04f74ecd650cbdd6f00f92',cue:'VFX_HEAL'}
  };
  function supportPlan(result, asset, eligible, reduced=false){
    const e=result?.event,b=e?.battle_event||e;
    const none={kind:null,bodyStartMs:0,times:[]};
    if(reduced||eligible!==true||result?.status!=='ok'||!result?.trace?.includes('commit_ok')||
       !result?.trace?.includes('readback_ok')||e?.persisted!==true||e?.storage_receipt_valid!==true||
       e?.campaign_write!==false||!Number.isInteger(e?.revision)||e.revision!==result?.snapshot?.revision) return none;
    const cues=b?.effect_cues||[], g=cues.includes(SOURCES.G01.cue),h=cues.includes(SOURCES.G02.cue);
    // RM09 current prototype does not authorize two Guide interventions in one pulse.
    if(g===h) return none;
    const kind=g?'G01':'G02';
    if(g&&(b.guide_intervention!=='G01'||b.barrier_applied!==true||b.cost_applied!==1)) return none;
    if(h&&(b.guide_intervention!=='HEAL'||!(Number.isFinite(b.healing_applied)&&b.healing_applied>0)||b.cost_applied!==2)) return none;
    const times=asset?.frame_durations_ms;
    if(asset?.sha256!==SOURCES[kind].sha||!Array.isArray(times)||times.length!==18||
       times.some(t=>!Number.isInteger(t)||t<=0)) return none;
    const total=times.reduce((a,b)=>a+b,0);
    // No arbitrary overlap, no fixed global 2000-ms timeout, no clipping the last frame.
    if(total!==asset.duration_ms) return none;
    return {kind,bodyStartMs:total,times:[...times]};
  }
  function sample(plan,elapsed){
    if(!Number.isFinite(elapsed)||elapsed<0) return {supportFrame:-1,bodyElapsed:null};
    if(!plan.kind||elapsed>=plan.bodyStartMs) return {supportFrame:-1,bodyElapsed:elapsed-plan.bodyStartMs};
    let t=elapsed;
    for(let i=0;i<plan.times.length;i++){
      if(t<plan.times[i])return {supportFrame:i,bodyElapsed:null};
      t-=plan.times[i];
    }
    return {supportFrame:-1,bodyElapsed:null};
  }
  const api={supportPlan,sample};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.RB04SupportTiming=api;
})(typeof globalThis!=='undefined'?globalThis:this);
