/* Run from root: node tools/rb04/test_a20_heal_phase.cjs
 * Actual renderer source + actual manifest metadata, synthetic committed receipt and recording canvas.
 * No live Studio, pixel raster or hardware claim. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),root=path.resolve(__dirname,'../..');
const read=p=>fs.readFileSync(path.join(root,p),'utf8');
const sources=['a20-timing.js','a20-quest.js','a20-battle.js'].map(p=>read('tools/nexus-studio/static/'+p));
const manifest=JSON.parse(read('prototype/runemotion-m01/manifest-mvp-a20-v001.json'));
manifest.action_candidates=JSON.parse(read('prototype/runemotion-m01/manifest-mvp-a20-action-candidates-v001.json'));
const mod={exports:{}};new Function('module',sources[0])(mod);const api=mod.exports;
let checks=0;const eq=(a,b,label)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error(label+' '+JSON.stringify(a)+' != '+JSON.stringify(b));checks++};
const imgs={};for(const [k,v] of Object.entries({...manifest.assets,...manifest.action_candidates.assets}))imgs[k]={id:k,width:v.dimensions?.[0]||410,height:v.dimensions?.[1]||502,naturalWidth:v.dimensions?.[0]||410,naturalHeight:v.dimensions?.[1]||502,complete:true};
const receipt={status:'ok',trace:['commit_ok','readback_ok'],snapshot:{revision:3,experience:'a20_full_quest',stage:'COMBAT',location:'C',tovan_condition:80,hilandera_condition:70,reserve:1},event:{revision:3,persisted:true,storage_receipt_valid:true,campaign_write:false,guide_intervention:'HEAL',healing_applied:15,cost_applied:2,raider_action:'strike',enemy_attack:'embestida',body_cues:['TOVAN_ATTACK','HILANDERA_ATTACK'],effect_cues:['VFX_HEAL','VFX_STRIKE','VFX_ENEMY_STRIKE'],damage_to_hilandera:18,damage_to_tovan:12}};
eq(api.healOffset(receipt,manifest,k=>imgs[k]),1900,'offset');
let elapsed=0;for(const [i,ms] of manifest.assets.g02Heal.frame_durations_ms.entries()){eq(api.healFrame(1900,elapsed),i,'start '+i);eq(api.healFrame(1900,elapsed+ms-1),i,'end '+i);elapsed+=ms;}
eq(api.healFrame(1900,1900),-1,'body starts at exact end');eq(api.healFrame(1900,-1),-1,'negative');
for(const key of ['cameraC','g02Heal','g02HealFront','g02ReferenceTovan','hilanderaK0'])eq(api.healOffset(receipt,manifest,k=>k===key?null:imgs[k]),0,'missing '+key);
eq(api.healOffset(receipt,manifest,k=>imgs[k],true),0,'reduced');
for(const change of [r=>r.status='replay',r=>r.trace=['readback_ok'],r=>r.event.storage_receipt_valid=false,r=>r.event.revision=2,r=>r.event.healing_applied=0,r=>r.event.healing_applied=16,r=>r.event.cost_applied=1,r=>r.event.effect_cues.push('VFX_G01')]){const r=JSON.parse(JSON.stringify(receipt));change(r);eq(api.healOffset(r,manifest,k=>imgs[k]),0,'reject invalid support');}
let bad=JSON.parse(JSON.stringify(manifest));bad.assets.g02HealFront.sha256='wrong';eq(api.healOffset(receipt,bad,k=>imgs[k]),0,'hash');
bad=JSON.parse(JSON.stringify(manifest));bad.assets.g02HealFront.frame_durations_ms[0]++;eq(api.healOffset(receipt,bad,k=>imgs[k]),0,'timeline');
function run(mode,time,opts={}){
 const r=JSON.parse(JSON.stringify(receipt));if(opts.change)opts.change(r);
 if(mode==='quest')r.event.battle_event={...r.event};else r.snapshot.experience='a20_battle_lab';
 if(opts.terminal){r.snapshot.stage=mode==='quest'?'ENDING':'DONE';r.snapshot.location='E';r.snapshot.finished=true;}
 const images={...imgs};for(const k of opts.missing||[])delete images[k];
 const off=api.healOffset(r,manifest,k=>images[k],!!opts.reduced);
 const duration=api.battlePresentationDuration(r,manifest,off);
 const calls=[];let idx=0;
 function canvas(id){const c=new Proxy({drawImage:(im,...args)=>calls.push({dest:id,id:im?.id||'',args}),createLinearGradient:()=>({addColorStop(){}})},{get:(t,k)=>k in t?t[k]:()=>{},set:(t,k,v)=>(t[k]=v,true)});return {id,dataset:{},getContext:()=>c}}
 const can=canvas('main'),w={NexusA20Timing:api,addEventListener(){},removeEventListener(){}},storage={getItem:()=>null,setItem:()=>{}};
 const ex=mode==='quest'?'window.NexusA20Quest={render,stop};':'window.NexusA20Battle={render,stop};';
 const src=sources[mode==='quest'?1:2];if(src.split(ex).length!==2)throw Error('renderer export changed');
 new Function('window','performance','matchMedia','localStorage','setTimeout','clearTimeout','setInterval','clearInterval','document',src.replace(ex,ex+'\nwindow.__qa={state,draw};'))(w,{now:()=>1000+time},()=>({matches:!!opts.reduced}),storage,()=>0,()=>{},()=>0,()=>{},{createElement:()=>canvas('buffer'+idx++),querySelector:()=>null});
 const st=w.__qa.state;Object.assign(st,{manifest,snapshot:r.snapshot,result:r,showResult:api.presentsTransientBattle(r),effectStartedAt:1000,resultAt:r.status==='ok'?1000:0,step:opts.step||'result',healOffset:off,healDuration:off?duration:0,resultDuration:duration,ctx:{isCurrent:()=>true},frame:0,epoch:0});
 st.images=mode==='quest'?images:new Map(Object.entries(images).map(([k,v])=>[k,{value:v}]));
 if(mode==='quest')w.__qa.draw(can);else w.__qa.draw(can,0);
 return {ids:calls.map(c=>c.id),calls,off,duration,dataset:can.dataset};
}
for(const mode of ['quest','battle']){
 for(const time of [0,1000,1899,1900,2159,2160,2180,2319,2320,3359,3360]){
  const x=run(mode,time),active=time<1900;
  eq(x.duration,3360,mode+' duration');eq(x.ids.filter(k=>k==='g02Heal').length,active?1:0,mode+' rear '+time);eq(x.ids.filter(k=>k==='g02HealFront').length,active?1:0,mode+' front '+time);
  eq(x.ids.includes('tovanBattleAttack'),!active&&time<3360,mode+' body '+time);
  if(active){eq(x.ids.includes('a20BattleImpact'),false,mode+' no early impact');eq(x.ids.includes('g02ReferenceTovan'),true,mode+' reference');}
 }
 const terminal=run(mode,1000,{terminal:true});eq(terminal.ids.includes('g02HealFront'),true,mode+' terminal support');
 const fallback=run(mode,300,{missing:['g02HealFront']});eq(fallback.ids.includes('g02Heal'),false,mode+' missing safe');eq(fallback.ids.includes('tovanBattleAttack'),true,mode+' fallback body not delayed');
 eq(run(mode,1000,{change:r=>r.status='replay'}).ids.includes('g02HealFront'),false,mode+' replay');
 eq(run(mode,1000,{reduced:true}).ids.includes('g02HealFront'),false,mode+' reduced');
}
eq(run('battle',1000,{step:'decision'}).ids.includes('g02HealFront'),false,'lab continue clears support');
console.log(JSON.stringify({checks,scope:'actual source, recorded canvas, manifest and receipt fixtures; not browser/runtime/hardware'}));
