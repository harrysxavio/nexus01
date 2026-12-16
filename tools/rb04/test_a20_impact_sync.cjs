/* Regression against the exact quest/lab renderers, using recording canvas calls.
 * Run: node tools/rb04/test_a20_impact_sync.cjs
 * No network, browser, raster claims or RM09 writes. Events are contract fixtures. */
'use strict';
const fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'../..');
const read=p=>fs.readFileSync(path.join(root,p),'utf8');
const files=['a20-timing.js','a20-quest.js','a20-battle.js'].map(n=>read('tools/nexus-studio/static/'+n));
const manifest=JSON.parse(read('prototype/runemotion-m01/manifest-mvp-a20-v001.json'));
manifest.action_candidates=JSON.parse(read('prototype/runemotion-m01/manifest-mvp-a20-action-candidates-v001.json'));
let checks=0;
function eq(got,expected,label){if(JSON.stringify(got)!==JSON.stringify(expected))throw Error(label+': '+JSON.stringify(got)+' != '+JSON.stringify(expected));checks++}
function timing(){const module={exports:{}};new Function('module','window',files[0])(module,{});return module.exports;}
const base={status:'ok',trace:['commit_ok','readback_ok'],snapshot:{revision:3,stage:'COMBAT',location:'C',tovan_condition:80,hilandera_condition:70,reserve:2},event:{revision:3,persisted:true,storage_receipt_valid:true,campaign_write:false,raider_action:'strike',enemy_attack:'embestida',body_cues:['TOVAN_ATTACK','HILANDERA_ATTACK'],effect_cues:['VFX_STRIKE','VFX_ENEMY_STRIKE'],damage_to_hilandera:18,damage_to_tovan:12}};
function simulate(mode,time,modifier={},missing=[],reduced=false,stage='COMBAT'){
 const res=JSON.parse(JSON.stringify(base));Object.assign(res,modifier.top||{});Object.assign(res.event,modifier.event||{});res.snapshot.stage=stage;
 if(mode==='quest'){res.snapshot.experience='a20_full_quest';res.event.battle_event={...res.event};}else res.snapshot.experience='a20_battle_lab';
 const calls=[],ctx=new Proxy({drawImage:(im,...args)=>calls.push({id:im?.id,args}),createLinearGradient:()=>({addColorStop(){}})},{get:(t,k)=>k in t?t[k]:()=>{},set:(t,k,v)=>(t[k]=v,true)});
 const canvas={dataset:{},getContext:()=>ctx},w={NexusA20Timing:timing(),addEventListener(){},removeEventListener(){}},storage={getItem:()=>null,setItem:()=>{}};
 let code=files[mode==='quest'?1:2],line=mode==='quest'?'window.NexusA20Quest={render,stop};':code.match(/window\.NexusA20Battle\s*=\s*\{[^}]+\};/)?.[0];
 if(!line||code.split(line).length!==2)throw Error('Renderer export changed; inspect harness.');
 code=code.replace(line,line+'\nwindow.__qa={state,draw};');
 new Function('window','performance','matchMedia','localStorage','setTimeout','clearTimeout','setInterval','clearInterval','document',code)(w,{now:()=>1000+time},()=>({matches:reduced}),storage,()=>0,()=>{},()=>0,()=>{},{createElement:()=>canvas});
 const st=w.__qa.state;Object.assign(st,{manifest,snapshot:res.snapshot,result:res,showResult:true,step:"result",effectStartedAt:1000,resultAt:1000,ctx:{isCurrent:()=>true},frame:0,epoch:0});
 const imgs={};for(const [k,v] of Object.entries({...manifest.assets,...manifest.action_candidates.assets}))if(!missing.includes(k))imgs[k]={id:k,width:v.dimensions?.[0]||410,height:v.dimensions?.[1]||502,complete:true,naturalWidth:v.dimensions?.[0]||410};
 st.images=mode==='quest'?imgs:new Map(Object.entries(imgs).map(([k,v])=>[k,{value:v}]));
 if(mode==='quest')w.__qa.draw(canvas);else w.__qa.draw(canvas,0);
 return calls.filter(x=>x.id==='a20BattleImpact').map(x=>x.args[4]>=200?'tovan':'hilandera').sort();
}
for(const mode of ['quest','battle']){
 for(const [t,wanted] of [[0,[]],[259,[]],[260,['tovan']],[279,['tovan']],[280,['hilandera','tovan']],[419,['hilandera','tovan']],[420,['tovan']],[959,['tovan']],[960,[]],[1800,[]]])eq(simulate(mode,t),wanted,mode+' phase '+t);
 eq(simulate(mode,300,{top:{status:'replay'}}),[],mode+' replay');
 eq(simulate(mode,300,{top:{trace:['readback_ok']}}),[],mode+' resume');
 eq(simulate(mode,300,{event:{storage_receipt_valid:false}}),[],mode+' receipt false');
 eq(simulate(mode,300,{event:{revision:2}}),[],mode+' stale revision');
 eq(simulate(mode,300,{event:{damage_to_hilandera:0,damage_to_tovan:0}}),[],mode+' zero damage');
 eq(simulate(mode,300,{event:{raider_action:'defend',body_cues:['TOVAN_DEFEND','TOVAN_COUNTER','HILANDERA_ATTACK']}}),['hilandera'],mode+' counter without authored pose');
 eq(simulate(mode,300,{},['hilanderaBattleSequenceV002']),['tovan'],mode+' missing enemy pose');
 eq(simulate(mode,300,{},['tovanBattleAttack']),['hilandera'],mode+' missing raider pose');
 eq(simulate(mode,300,{},[],true),[],mode+' reduced motion');
}
eq(simulate('quest',300,{},[],false,'ENDING'),['hilandera','tovan'],'fresh terminal pulse retains combat presentation');
console.log(JSON.stringify({checks,scope:'actual renderer JS, recording canvas; fixture events; browser/raster/runtime/hardware NOT_VERIFIED'}));
