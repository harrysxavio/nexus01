/* Run from repo root: node tools/rb04/support-depth-v001/test_support_timing.cjs
 * Exact authored metadata, contract fixtures. No live RM09, browser or hardware. */
'use strict';
const {supportPlan,sample}=require('./support_timing.js');
const assets=require('../../../prototype/runemotion-m01/manifest-mvp-a20-v001.json').assets;
let checks=0;
function eq(actual,expected,label){if(JSON.stringify(actual)!==JSON.stringify(expected))throw Error(label+' '+JSON.stringify(actual));checks++}
const fixture=(kind)=>{
 const b=kind==='G01'?{guide_intervention:'G01',barrier_applied:true,cost_applied:1,healing_applied:0,effect_cues:['VFX_G01']}:{guide_intervention:'HEAL',barrier_applied:false,cost_applied:2,healing_applied:12,effect_cues:['VFX_HEAL']};
 return {status:'ok',trace:['commit_ok','readback_ok'],snapshot:{revision:2},event:{revision:2,persisted:true,storage_receipt_valid:true,campaign_write:false,battle_event:b}};
};
for(const [kind,asset] of [['G01',assets.g01],['G02',assets.g02Heal]]){
 const r=fixture(kind),p=supportPlan(r,asset,true);
 eq(p.kind,kind,'kind');eq(p.bodyStartMs,asset.duration_ms,'duration');
 let start=0;
 for(let i=0;i<18;i++){
  eq(sample(p,start),{supportFrame:i,bodyElapsed:null},kind+' start '+i);
  eq(sample(p,start+p.times[i]-1),{supportFrame:i,bodyElapsed:null},kind+' end '+i);
  start+=p.times[i];
 }
 eq(sample(p,start),{supportFrame:-1,bodyElapsed:0},'exact end');
 eq(sample(p,start+280),{supportFrame:-1,bodyElapsed:280},'body clock');
 for(const [label,modify] of [
  ['replay',x=>x.status='replay'],['resume',x=>x.trace=['readback_ok']],['receipt',x=>x.event.storage_receipt_valid=false],
  ['revision',x=>x.event.revision=1],['dual cue',x=>x.event.battle_event.effect_cues=['VFX_G01','VFX_HEAL']],
  ['wrong cost',x=>x.event.battle_event.cost_applied=0],
  ['unconfirmed',x=>{x.event.battle_event.barrier_applied=false;x.event.battle_event.healing_applied=0}]
 ]){
  const bad=fixture(kind);modify(bad);eq(supportPlan(bad,asset,true).kind,null,label);
 }
 eq(supportPlan(r,asset,false).kind,null,'missing binding');eq(supportPlan(r,asset,true,true).kind,null,'reduced');
 eq(supportPlan(r,{...asset,sha256:'wrong'},true).kind,null,'SHA');
 eq(supportPlan(r,{...asset,duration_ms:asset.duration_ms+1},true).kind,null,'duration mismatch');
 eq(sample(supportPlan(r,asset,false),280),{supportFrame:-1,bodyElapsed:280},'fallback no delay');
}
console.log(JSON.stringify({checks,scope:'actual manifest timing, synthetic receipt fixtures; candidate only'}));
