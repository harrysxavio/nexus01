/* Run: node tools/rb04/skill-integration-v033/test_contract.cjs
 * Real versioned catalogue, opportunity matrix and visual metadata; synthetic API receipts.
 * Not a test of the deployed runtime, engine, browser, or hardware. */
'use strict';
const {skillChoices,confirmedSupport}=require('./a20_skill_reference.cjs');
const c=require('../../../design/effects/skill-integration-v033.json');
const o=require('../../../design/effects/scene-opportunities-v031.json');
const s=require('../../../design/effects/skill-selection-v032.json');
const audit=require('../../../design/effects/rb04-vfx-intake-audit-v001.json');
let checks=0;
const eq=(a,b,label)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error(label+': '+JSON.stringify(a)+' != '+JSON.stringify(b));checks++};
eq(c.families.length,21,'families');eq(new Set(c.families.map(f=>f.skill_id)).size,21,'unique IDs');
eq(c.families.flatMap(f=>f.opportunity_ids).sort(),o.opportunities.map(x=>x.opportunity_id).sort(),'all existing opportunities exactly once');
for(const f of c.families){
 const a=audit.rows.find(x=>x.skill_id===f.skill_id),old=s.catalog.find(x=>x.id===f.skill_id);
 eq(f.channel,old.owner,f.skill_id+' agency');eq(f.art.anchor,a.anchor,f.skill_id+' anchor');eq(f.art.sha256,a.atlas.expected_sha256||a.atlas.receipt_sha256,f.skill_id+' SHA');eq(f.art.times_ms.reduce((x,y)=>x+y,0),f.art.duration_ms,f.skill_id+' timing');
 eq(f.runtime.campaign_authorized,false,f.skill_id+' not promoted');eq(f.opportunity_ids,o.opportunities.filter(x=>x.skill_id===f.skill_id).map(x=>x.opportunity_id),f.skill_id+' context references');
}
for(const x of o.opportunities){eq(x.runtime_authorized,false,x.opportunity_id+' source not enabled');eq(x.scene_binding_approved,false,x.opportunity_id+' source not bound');}
const fixture=(experience,stage,choices)=>({status:'ok',trace:['readback_ok'],snapshot:{experience,stage,revision:2,finished:false},presentation:{choices}});
for(const [experience,stage] of [['a20_full_quest','COMBAT'],['a20_battle_lab','PRE_DECISION']]){
 for(const [choices,expected] of [[['ATTACK','G01','HEAL','RETREAT'],['G01','HEAL']],[['OBSERVE','HEAL'],['HEAL']],[['DEFEND','G01','G01','G04','R01','D06'],['G01']],[['ATTACK','RETREAT'],[]],[[],[]]]){
 const r=fixture(experience,stage,choices);eq(skillChoices(r,true).map(x=>x.action_id),expected,'server list only');eq(skillChoices(r,false),[],'decision locked');
 }
 const r=fixture(experience,stage,['G01','HEAL']);eq(skillChoices({...r,status:'conflict'},true),[],'conflict');eq(skillChoices({...r,trace:[]},true),[],'no readback');eq(skillChoices({...r,snapshot:{...r.snapshot,finished:true}},true),[],'finished');
}
eq(skillChoices(fixture('a20_full_quest','STORY',['G01','HEAL']),true),[],'story no combat skills');
for(const action of ['G01','HEAL']){
 const e={guide_intervention:action,cost_applied:action==='G01'?1:2,effect_cues:[action==='G01'?'VFX_G01':'VFX_HEAL'],barrier_applied:action==='G01',healing_applied:action==='HEAL'?12:0};
 for(const nested of [true,false]){
 const receipt={revision:2,persisted:true,storage_receipt_valid:true,campaign_write:false};
 const r={status:'ok',trace:['commit_ok','readback_ok'],snapshot:{revision:2},event:nested?{...receipt,battle_event:e}:{...receipt,...e}};
 eq(confirmedSupport(r)?.action_id,action,'confirmed result');
 for(const mutate of [x=>x.status='replay',x=>x.trace=['readback_ok'],x=>x.event.storage_receipt_valid=false,x=>x.event.revision=1,x=>x.event.campaign_write=true,x=>{const b=x.event.battle_event||x.event;b.cost_applied=0},x=>{const b=x.event.battle_event||x.event;b.effect_cues.push(action==='G01'?'VFX_HEAL':'VFX_G01')},x=>{const b=x.event.battle_event||x.event;b.barrier_applied=false;b.healing_applied=0}]){
 const bad=JSON.parse(JSON.stringify(r));mutate(bad);eq(confirmedSupport(bad),null,'no false support');
 }
 }
}
console.log(JSON.stringify({checks,scope:'catalog/receipt fixtures; NOT runtime verification'}));
