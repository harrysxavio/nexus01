/* Run: node tools/rb04/test_a20_combat_integration_v034.cjs
 * Exact repository adapters, real manifest, synthetic receipts and synthetic projected masks.
 * No live Studio, real RM09 DB, active sprite pixels or hardware claim. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),root=path.resolve(__dirname,'../..');
const read=p=>fs.readFileSync(path.join(root,p),'utf8');
const sources=['a20-timing.js','a20-quest.js','a20-battle.js','a20-hit-response.js'].map(p=>read('tools/nexus-studio/static/'+p));
const load=code=>{const module={exports:{}};new Function('module',code)(module);return module.exports};
const timing=load(sources[0]),hit=load(sources[3]),oldHit=load(read('tools/rb04/hit-response-v001/hit_response.js'));
const manifest=JSON.parse(read('prototype/runemotion-m01/manifest-mvp-a20-v001.json'));
manifest.action_candidates=JSON.parse(read('prototype/runemotion-m01/manifest-mvp-a20-action-candidates-v001.json'));
const assets={...manifest.assets,...manifest.action_candidates.assets},images={};
for(const [k,a] of Object.entries(assets)){a.available=true;a.url='/api/v1/game-assets/'+k;images[k]={id:k,complete:true,naturalWidth:a.dimensions[0],naturalHeight:a.dimensions[1],width:a.dimensions[0],height:a.dimensions[1]};}
let checks=0;function eq(a,b,label){if(JSON.stringify(a)!==JSON.stringify(b))throw Error(label+': '+JSON.stringify(a)+' != '+JSON.stringify(b));checks++}
const names=['embestida','barrido de hilos','zarpazo lateral','golpe a la columna','embestida final'];
function receipt(mode,pulse=1,opts={}){
 const scene='A20.S0'+(pulse+3),battle={experience:'a20_battle_lab',ruleset:'A20_BATTLE_PROTOTYPE_002',revision:3,stage:opts.terminal?'DONE':'PRE_DECISION',scene_id:scene,pulse,tovan_condition:73,hilandera_condition:opts.terminal?0:62,reserve:1,campaign_write:false,finished:!!opts.terminal};
 const b={ruleset:'A20_BATTLE_PROTOTYPE_002',guide_intervention:'ATTACK',raider_action:'strike',tovan_attack:'golpe_desarmado',enemy_attack:names[pulse-1],scene_id:scene,pulse,revision:3,persisted:true,storage_receipt_valid:true,campaign_write:false,cost_applied:0,healing_applied:0,barrier_applied:false,damage_to_hilandera:18,damage_to_tovan:12,body_cues:['TOVAN_ATTACK','HILANDERA_ATTACK'],effect_cues:['VFX_STRIKE','VFX_ENEMY_STRIKE']};
 if(opts.heal){b.guide_intervention='HEAL';b.cost_applied=2;b.healing_applied=15;b.effect_cues.push('VFX_HEAL');}
 if(opts.guard){b.guide_intervention='G01';b.barrier_applied=true;b.cost_applied=1;b.effect_cues.push('VFX_G01');}
 if(opts.counter){b.guide_intervention='DEFEND';b.raider_action='defend';b.tovan_attack='contraataque';b.body_cues=['TOVAN_DEFEND','TOVAN_COUNTER','HILANDERA_ATTACK'];}
 if(opts.zero){b.damage_to_hilandera=0;b.damage_to_tovan=0;}
 if(opts.terminal){b.enemy_attack=null;b.body_cues=b.body_cues.filter(c=>c!=='HILANDERA_ATTACK');b.effect_cues=b.effect_cues.filter(c=>c!=='VFX_ENEMY_STRIKE');b.damage_to_tovan=0;}
 const quest=mode==='quest',snapshot=quest?{...battle,experience:'a20_full_quest',ruleset:'A20_QUEST_PROTOTYPE_002',stage:opts.terminal?'ENDING':'COMBAT',location:'C',finished:false,battle}:battle;
 const event=quest?{...b,ruleset:'A20_QUEST_PROTOTYPE_002',battle_event:b,action:b.guide_intervention}:b;
 const choices=opts.terminal?[]:['ATTACK','EVADE','DEFEND','OBSERVE','G01','HEAL','RETREAT'];
 return {status:'ok',trace:['commit_ok','readback_ok'],snapshot,event,presentation:quest?{mode:'a20_full_quest',scene_id:scene,stage:snapshot.stage,choices}:{mode:'a20_battle_lab',phase:{scene,enemy_attack:names[pulse-1]},choices}};
}
// Sparse synthetic canvas records real adapter draw calls and runs the real outline on masks.
function harness(mode,time,opts={}){
 let r=receipt(mode,opts.pulse||1,opts);if(opts.change)opts.change(r);
 let seq=0,calls=[];
 function canvas(id){
  let pixels=new Uint8ClampedArray(410*502*4);
  const ctx=new Proxy({
   drawImage:(im,...args)=>{calls.push({dest:id,id:im?.id,args});if(id!=='main'&&args.length===8){const [,,,,x,y,w,h]=args,cx=Math.floor(x+w/2),cy=Math.floor(y+h/2);for(let yy=cy-1;yy<=cy+1;yy++)for(let xx=cx-1;xx<=cx+1;xx++)if(xx>=0&&xx<410&&yy>=0&&yy<502)pixels[(yy*410+xx)*4+3]=255;}},
   clearRect:()=>pixels.fill(0),getImageData:()=>({data:pixels.slice()}),createImageData:(w,h)=>({data:new Uint8ClampedArray(w*h*4)}),putImageData:im=>{pixels=im.data.slice()},createLinearGradient:()=>({addColorStop(){}})
  },{get:(o,k)=>k in o?o[k]:()=>{},set:(o,k,v)=>(o[k]=v,true)});
  return {id,dataset:{},getContext:()=>ctx};
 }
 const can=canvas('main'),w={NexusA20Timing:timing,RB04HitResponse:hit,addEventListener(){},removeEventListener(){}},storage={getItem:()=>null,setItem:()=>{}};
 const ex=mode==='quest'?'window.NexusA20Quest={render,stop};':'window.NexusA20Battle={render,stop};',code=sources[mode==='quest'?1:2];
 if(code.split(ex).length!==2)throw Error('adapter export changed');
 const helpers=mode==='quest'?'state,draw,setResponse,dismissResult,choicesMarkup,resultCopy':'state,draw,accept,dismissResult';
 new Function('window','performance','matchMedia','localStorage','setTimeout','clearTimeout','setInterval','clearInterval','document',code.replace(ex,ex+'\nwindow.__qa={'+helpers+'};'))(w,{now:()=>1000+time},()=>({matches:!!opts.reduced}),storage,()=>0,()=>{},()=>0,()=>{},{createElement:()=>canvas('buffer'+seq++),querySelector:()=>null});
 const st=w.__qa.state,localImages={...images},localManifest=JSON.parse(JSON.stringify(manifest));
 for(const key of opts.missing||[])delete localImages[key];
 for(const key of opts.unverified||[]){const a=localManifest.assets[key]||localManifest.action_candidates.assets[key];a.available=false;}
 Object.assign(st,{manifest:localManifest,result:r,snapshot:r.snapshot,session:'session',mode:opts.decision?'decision':'result',step:opts.decision?'decision':'result',showResult:!opts.decision,frame:0,epoch:0,resultAt:1000,effectStartedAt:1000,healOffset:opts.heal?1900:0,resultDuration:opts.heal?3360:1790,healDuration:opts.heal?3360:1790,ctx:{isCurrent:()=>true}});
 st.images=mode==='quest'?localImages:new Map(Object.entries(localImages).map(([k,v])=>[k,{value:v}]));
 if(opts.accept){if(mode==='quest')w.__qa.setResponse(r,opts.animate!==false);else w.__qa.accept(r,{animate:opts.animate!==false});}
 if(!opts.skipDraw){if(mode==='quest')w.__qa.draw(can);else w.__qa.draw(can,0);}
 return {r,st,qa:w.__qa,can,calls};
}
for(const mode of ['quest','battle']){
 for(let pulse=1;pulse<=5;pulse++){
  for(const [t,wanted] of [[259,''],[260,'hilandera'],[279,'hilandera'],[280,'hilandera,tovan'],[419,'hilandera,tovan'],[420,'hilandera'],[459,'hilandera'],[460,'']]){
   const x=harness(mode,t,{pulse});eq(x.can.dataset.hitReceivers,wanted,mode+' pulse '+pulse+' at '+t);
   eq(x.calls.some(c=>c.id==='a20BattleImpact'),false,'no duplicate generic flash');
  }
  const no=harness(mode,300,{pulse,zero:true});eq(no.can.dataset.hitReceivers,'','zero damage');
 }
 eq(harness(mode,300,{counter:true}).can.dataset.hitReceivers,'tovan','no invented counter strike');
 eq(harness(mode,300,{missing:['tovanBattleAttack']}).can.dataset.hitReceivers,'tovan','missing attack only');
 eq(harness(mode,300,{unverified:['hilanderaBattleSequenceV002']}).can.dataset.hitReceivers,'','unverified rendered pose');
 eq(harness(mode,300,{reduced:true}).can.dataset.hitReceivers,'','reduced no flash');
 eq(harness(mode,300,{change:r=>r.status='replay'}).can.dataset.hitReceivers,'','replay no flash');
 eq(harness(mode,300,{change:r=>r.event.storage_receipt_valid=false}).can.dataset.hitReceivers,'','bad receipt');
 eq(harness(mode,300,{heal:true}).can.dataset.hitReceivers,'','heal support not impact');
 eq(harness(mode,2180,{heal:true}).can.dataset.hitReceivers,'hilandera,tovan','shifted body timing');
 eq(harness(mode,280,{terminal:true}).can.dataset.hitReceivers,'hilandera','terminal result visible');
 const d=harness(mode,300,{decision:true,reduced:true});eq(d.can.dataset.hitReceivers,'','decision no hit');eq(d.can.dataset.threatMarker,'true','decision warning');
 const x=harness(mode,0,{terminal:true,accept:true,skipDraw:true,reduced:true});
 eq(mode==='quest'?x.st.showResult:x.st.step,true=== (mode==='quest')?true:'result','terminal kept');
 eq(x.qa.dismissResult(),true,'explicit continue');eq(mode==='quest'?x.st.showResult:x.st.step,mode==='quest'?false:'finished','terminal continue');
 eq(x.qa.dismissResult(),false,'no double continue');eq(x.st.healOffset,0,'clear heal clock');
 const y=harness(mode,0,{accept:true,animate:false,skipDraw:true});
 eq(mode==='quest'?y.st.showResult:y.st.step,mode==='quest'?false:'decision','readback not transient');
}
const q=harness('quest',0,{decision:true,skipDraw:true});q.st.choicePage=2;
const markup=q.qa.choicesMarkup();eq(markup.includes('Barrera del Guía · 1 reserva'),true,'G01 label');eq(markup.includes('Hilo de Vida · 2 reservas'),true,'G02 label');
q.st.result.presentation.choices=['ATTACK','R01'];q.st.choicePage=0;eq(q.qa.choicesMarkup().includes('R01'),false,'unknown skill not executable');
eq(timing.guideActionLabel('ATTACK','Atacar'),'Atacar','ordinary cost unchanged');
eq(timing.combatResultSummary(receipt('battle',2,{counter:true})).includes('contraataca'),true,'counter text');
eq(timing.combatResultSummary(receipt('quest',3,{heal:true})).includes('Vida +15 · 2 reservas'),true,'heal confirmed');
eq(timing.combatResultSummary(receipt('quest',2,{guard:true})).includes('Barrera · 1 reserva'),true,'guard confirmed');
eq(timing.combatResultSummary(receipt('battle',4)).includes('golpe a la columna'),true,'specific threat');
let legacy=receipt('battle',5);legacy.event.ruleset='A20_BATTLE_PROTOTYPE_001';eq(timing.combatResultSummary(legacy).includes('Daño:'),false,'legacy nominal not applied');
let wrong=receipt('quest');wrong.event.revision=2;eq(timing.combatResultSummary(wrong),'','stale summary');
let seed=42,rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
for(let k=0;k<160;k++){const w=7+Math.floor(rand()*38),h=7+Math.floor(rand()*38),a=new Uint8ClampedArray(w*h*4),b=new Uint8ClampedArray(a.length);for(let i=3;i<a.length;i+=4){a[i]=rand()<.24?1+Math.floor(rand()*255):0;b[i]=rand()<.11?1+Math.floor(rand()*255):0;}const rect=[1,1,w-1,h-1],x=oldHit.outlineRGBA(a,b,w,h,rect,[255,132,99]),y=hit.outlineRGBA(a,b,w,h,rect,[255,132,99]);eq(x.every((v,i)=>v===y[i]),true,'mask parity '+k);}
console.log(JSON.stringify({checks,scope:'actual adapters and component with synthetic masks/receipts; not live Studio or physical hardware'}));
