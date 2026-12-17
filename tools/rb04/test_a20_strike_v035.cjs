/* Run: node tools/rb04/test_a20_strike_v035.cjs.
 * Exact repository JS + metadata, synthetic event/sprite descriptors. No live pose claim. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),root=path.resolve(__dirname,'../..');
const read=p=>fs.readFileSync(path.join(root,p),'utf8'),load=code=>{const module={exports:{}};new Function('module',code)(module);return module.exports};
const sources=['a20-timing.js','a20-hit-response.js','a20-combat-presentation.js','a20-quest.js','a20-battle.js','app.js'].map(p=>read('tools/nexus-studio/static/'+p));
const timing=load(sources[0]),hit=load(sources[1]),manifest=JSON.parse(read('prototype/runemotion-m01/manifest-mvp-a20-v001.json'));
manifest.action_candidates=JSON.parse(read('prototype/runemotion-m01/manifest-mvp-a20-action-candidates-v001.json'));
const assets={...manifest.assets,...manifest.action_candidates.assets},images={};
for(const [k,a] of Object.entries(assets)){a.available=true;a.url='/api/v1/game-assets/'+k;images[k]={id:k,complete:true,naturalWidth:a.dimensions[0],naturalHeight:a.dimensions[1],width:a.dimensions[0],height:a.dimensions[1]};}
let checks=0;function eq(a,b,label){if(JSON.stringify(a)!==JSON.stringify(b))throw Error(label+': '+JSON.stringify(a)+' != '+JSON.stringify(b));checks++}
const names=['embestida','barrido de hilos','zarpazo lateral','golpe a la columna','embestida final'];
function receipt(mode,pulse,damage=18){const scene='A20.S0'+(pulse+3),b={ruleset:'A20_BATTLE_PROTOTYPE_002',guide_intervention:'ATTACK',raider_action:'strike',tovan_attack:'golpe_desarmado',enemy_attack:names[pulse-1],scene_id:scene,pulse,revision:3,persisted:true,storage_receipt_valid:true,campaign_write:false,cost_applied:0,damage_to_hilandera:damage,damage_to_tovan:12,body_cues:['TOVAN_ATTACK','HILANDERA_ATTACK'],effect_cues:['VFX_STRIKE','VFX_ENEMY_STRIKE']};const quest=mode==='quest';return {status:'ok',trace:['commit_ok','readback_ok'],snapshot:{revision:3,experience:quest?'a20_full_quest':'a20_battle_lab',scene_id:scene,stage:quest?'COMBAT':'PRE_DECISION',location:'C',pulse,tovan_condition:73,hilandera_condition:62,reserve:1,campaign_write:false,finished:false},event:quest?{...b,battle_event:b}:b};}
const drawn={tovan:{assetKey:'tovanBattleAttack',image:images.tovanBattleAttack,frame:1,cell:[192,224],x:8,y:54,w:192,h:224},hilandera:{assetKey:'hilanderaK0',image:images.hilanderaK0,frame:0,cell:[224,192],x:182,y:80,w:224,h:192}};
for(const mode of ['quest','battle'])for(let pulse=1;pulse<=5;pulse++)for(const damage of [0,18]){
 const r=receipt(mode,pulse,damage),f=t=>hit.strikeMotionFrame(timing,r,manifest,t,false,drawn,images.fxStrikeMotion)?.frame??null;
 eq(f(259),null,'before');for(let i=0;i<8;i++){eq(f(260+i*60),i,'start');eq(f(319+i*60),i,'end');}eq(f(740),null,'after');
}
const good=receipt('quest',2);
for(const change of [r=>r.status='replay',r=>r.trace=['readback_ok'],r=>r.event.revision=2,r=>r.event.storage_receipt_valid=false,r=>r.event.campaign_write=true,r=>r.event.battle_event.raider_action='defend',r=>r.event.battle_event.tovan_attack='contraataque',r=>r.event.battle_event.body_cues=['TOVAN_COUNTER'],r=>r.event.battle_event.effect_cues=[]]){let x=JSON.parse(JSON.stringify(good));change(x);eq(hit.strikeMotionFrame(timing,x,manifest,380,false,drawn,images.fxStrikeMotion),null,'invalid receipt/pose');}
for(const change of [d=>d.tovan.frame=0,d=>d.tovan.x=9,d=>d.tovan.assetKey='tovanDefendAction',d=>d.hilandera=null]){let d={tovan:{...drawn.tovan},hilandera:{...drawn.hilandera}};change(d);eq(hit.strikeMotionFrame(timing,good,manifest,380,false,d,images.fxStrikeMotion),null,'pose mismatch');}
eq(hit.strikeMotionFrame(timing,good,manifest,380,true,drawn,images.fxStrikeMotion),null,'reduced');
eq(hit.strikeMotionFrame(timing,good,manifest,380,false,drawn,null),null,'missing atlas');
for(const change of [a=>a.fxStrikeMotion.sha256='wrong',a=>a.fxStrikeMotion.available=false,a=>a.fxStrikeMotion.frame_durations_ms[0]++,a=>a.cameraC.sha256='wrong']){let m=JSON.parse(JSON.stringify(manifest));change(m.assets);eq(hit.strikeMotionFrame(timing,good,m,380,false,drawn,images.fxStrikeMotion),null,'bad binding');}
// Exercise actual adapter calls and ROI compositor with a small synthetic canvas.
function run(mode,ms,opts={}){
 const r=receipt(mode,2,opts.damage??18);if(opts.change)opts.change(r);
 let calls=[],idx=0;
 function canvas(id){const ctx=new Proxy({drawImage:(im,...args)=>calls.push({dest:id,id:im?.id,args}),getImageData:(x,y,w,h)=>({data:new Uint8ClampedArray(w*h*4)}),createImageData:(w,h)=>({data:new Uint8ClampedArray(w*h*4)}),createLinearGradient:()=>({addColorStop(){}})},{get:(o,k)=>k in o?o[k]:()=>{},set:(o,k,v)=>(o[k]=v,true)});return {id,dataset:{},getContext:()=>ctx}}
 const can=canvas('main'),doc={createElement:()=>canvas('buf'+idx++),querySelector:()=>null},w={NexusA20Timing:timing,RB04HitResponse:hit,addEventListener(){},removeEventListener(){}},ex=mode==='quest'?'window.NexusA20Quest={render,stop};':'window.NexusA20Battle={render,stop};';
 new Function('window','document',sources[2])(w,doc);
 const code=sources[mode==='quest'?3:4];
 new Function('window','performance','matchMedia','localStorage','setTimeout','clearTimeout','setInterval','clearInterval','document',code.replace(ex,ex+'\nwindow.__qa={state,draw};'))(w,{now:()=>1000+ms},()=>({matches:!!opts.reduced}),{getItem:()=>null,setItem:()=>{}},()=>0,()=>{},()=>0,()=>{},doc);
 const st=w.__qa.state,ims={...images};if(opts.missing)delete ims.fxStrikeMotion;if(opts.noCamera)delete ims.cameraC;if(opts.badCamera)ims.cameraC={...ims.cameraC,naturalWidth:409};
 Object.assign(st,{manifest,result:r,snapshot:r.snapshot,session:'test',mode:opts.decision?'decision':'result',step:opts.decision?'decision':'result',showResult:!opts.decision,frame:0,epoch:0,resultAt:1000,effectStartedAt:1000,healOffset:opts.heal?1900:0,resultDuration:3360,healDuration:3360,ctx:{isCurrent:()=>true}});
 st.images=mode==='quest'?ims:new Map(Object.entries(ims).map(([k,v])=>[k,{value:v}]));
 if(mode==='quest')w.__qa.draw(can);else w.__qa.draw(can,0);
 return {active:can.dataset.strikeMotion,receiver:can.dataset.hitReceivers,calls};
}
for(const mode of ['quest','battle']){
 for(const [ms,active] of [[259,false],[260,true],[380,true],[739,true],[740,false]])eq(run(mode,ms).active,String(active),mode+' time');
 let zero=run(mode,380,{damage:0});eq(zero.active,'true','motion without damage');eq(zero.receiver.includes('hilandera'),false,'no false damage');
 eq(run(mode,380,{decision:true}).active,'false','decision');eq(run(mode,380,{reduced:true}).active,'false','reduced');eq(run(mode,380,{missing:true}).active,'false','missing');eq(run(mode,380,{noCamera:true}).active,'false','missing decoded camera');eq(run(mode,380,{badCamera:true}).active,'false','wrong decoded camera size');
 eq(run(mode,380,{change:r=>r.status='replay'}).active,'false','replay');eq(run(mode,2280,{heal:true}).active,'true','body clock after heal');
}
const library=Object.values(manifest.assets).filter(a=>a.physical_library);
eq(library.length,13,'13 nonmagical resources');eq(new Set(library.map(a=>a.physical_library.id)).size,13,'distinct IDs');
for(const a of library){eq(a.frames,a.frame_durations_ms.length,'frame count');eq(a.duration_ms,a.frame_durations_ms.reduce((x,y)=>x+y,0),'timing');eq(a.dimensions,[a.cell[0]*a.grid[0],a.cell[1]*a.grid[1]],'atlas geometry');eq(a.physical_library.peak>=0&&a.physical_library.peak<a.frames,true,'valid preview');eq(/^[a-f0-9]{64}$/.test(a.sha256),true,'SHA');eq(!!a.physical_library.use,true,'context');}
const app=sources[5],part=app.slice(app.indexOf('  function physicalEffectBook(){'),app.indexOf('  function bindPhysicalEffectBook(){'));const html=new Function('effectsLab','esc',part+'\nreturn physicalEffectBook();')({mvp:manifest},String);
eq((html.match(/<option value=/g)||[]).length,13,'book exposes all');eq(html.includes('no concede poderes'),true,'library not skill');
const selection=receipt('quest',2);selection.event.action='ATTACK';
eq(timing.confirmedSelection(selection,{revision:2},true),true,'fresh selection');
eq(timing.confirmedSelection(selection,{revision:3},true),false,'same revision');
eq(timing.confirmedSelection(selection,{revision:2},false),false,'resume');
eq(timing.confirmedSelection(selection,{revision:2},true,true),false,'reduced selection');
for(const mutate of [r=>r.status='replay',r=>r.trace=[],r=>r.event.revision=2,r=>r.event.campaign_write=true,r=>r.event.storage_receipt_valid=false,r=>delete r.event.action]){
 const x=JSON.parse(JSON.stringify(selection));mutate(x);eq(timing.confirmedSelection(x,{revision:2},true),false,'no false confirmation');
}
console.log(JSON.stringify({checks,scope:'real adapters/helper/book markup; synthetic readback and pose masks; no live browser or active atlas verification'}));
