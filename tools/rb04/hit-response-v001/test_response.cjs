/* Run from root: node tools/rb04/hit-response-v001/test_response.cjs
 * Real shared timing helper and real manifest; persisted receipt fixtures.
 * Separate from runtime until RB11 adopts it; no new mechanics. */
'use strict';
const api=require('./hit_response.js');
const timing=require('../../../tools/nexus-studio/static/a20-timing.js');
const {assets}=require('../../../prototype/runemotion-m01/manifest-mvp-a20-v001.json');
let checks=0;function eq(a,b,label){if(JSON.stringify(a)!==JSON.stringify(b))throw Error(label+': '+JSON.stringify(a)+' != '+JSON.stringify(b));checks++;}
const phases=['embestida','barrido de hilos','zarpazo lateral','golpe a la columna','embestida final'];
function receipt(n,nested){
 const event={revision:n,persisted:true,storage_receipt_valid:true,campaign_write:false,raider_action:'strike',enemy_attack:phases[n-1],body_cues:['TOVAN_ATTACK','HILANDERA_ATTACK'],effect_cues:['VFX_STRIKE','VFX_ENEMY_STRIKE'],damage_to_hilandera:18,damage_to_tovan:12};
 return {status:'ok',trace:['commit_ok','readback_ok'],snapshot:{revision:n},event:nested?{...event,battle_event:{...event}}:event};
}
for(let n=1;n<=5;n++)for(const nested of [false,true]){
 const r=receipt(n,nested);
 for(const [actor,clip,start,end,target] of [['tovan',assets.tovanBattleAttack,260,460,'hilandera'],['hilandera',assets.hilanderaBattleSequenceV002,280,420,'tovan']]){
  eq(api.responsePhase(timing,r,actor,clip,start-1,true),null,'before');
  eq(api.responsePhase(timing,r,actor,clip,start,true)?.target,target,'target');
  eq(api.responsePhase(timing,r,actor,clip,start,true)?.opacity,.86,'peak');
  eq(api.responsePhase(timing,r,actor,clip,end-1,true)?.target,target,'last');
  eq(api.responsePhase(timing,r,actor,clip,end,true),null,'end');
  eq(api.responsePhase(timing,r,actor,clip,start,false),null,'pose missing');
  eq(api.responsePhase(timing,r,actor,clip,start,true,true),null,'reduced');
  eq(api.responsePhase(timing,r,actor,{...clip,sha256:'wrong'},start,true),null,'changed source');
  eq(api.responsePhase(timing,r,actor,{...clip,frame_durations_ms:clip.frame_durations_ms.map(x=>x+1)},start,true),null,'changed timing');
  for(const change of [x=>x.status='replay',x=>x.trace=['readback_ok'],x=>x.event.storage_receipt_valid=false,x=>x.event.revision=-1,x=>x.event.campaign_write=true,x=>{const e=x.event.battle_event||x.event;e[actor==='tovan'?'damage_to_hilandera':'damage_to_tovan']=0},x=>{(x.event.battle_event||x.event).effect_cues=[]}]){
   const bad=JSON.parse(JSON.stringify(r));change(bad);eq(api.responsePhase(timing,bad,actor,clip,start,true),null,'invalid outcome');
  }
 }
 const guard=receipt(n,nested),e=guard.event.battle_event||guard.event;e.raider_action='defend';e.body_cues=['TOVAN_DEFEND','TOVAN_COUNTER','HILANDERA_ATTACK'];eq(api.responsePhase(timing,guard,'tovan',assets.tovanBattleAttack,260,true),null,'counter no authored pose');
}
// Synthetic mask stress: a single partially opaque other-actor pixel must be untouched.
const a=new Uint8ClampedArray(9*9*4),b=new Uint8ClampedArray(a.length),idx=(x,y)=>(y*9+x)*4+3;
a[idx(4,4)]=127;b[idx(5,4)]=1;
const z=api.outlineRGBA(a,b,9,9,[2,2,7,7],[255,132,99]);
eq(z[idx(4,4)],0,'target unchanged');eq(z[idx(5,4)],0,'other unchanged');eq(z[idx(4,5)],235,'edge');eq(z[idx(4,6)],105,'second edge');eq(z[idx(4,7)],0,'outside');
console.log(JSON.stringify({checks,scope:'actual timing and manifest + synthetic receipt/mask fixtures'}));
