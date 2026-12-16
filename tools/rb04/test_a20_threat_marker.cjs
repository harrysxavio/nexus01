/* Run: node tools/rb04/test_a20_threat_marker.cjs.
 * Actual renderer code, manifest, synthetic readback and recording canvas.
 * No mutation of RM09 or claim of end-to-end browser/hardware validation. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),root=path.resolve(__dirname,'../..');
const read=p=>fs.readFileSync(path.join(root,p),'utf8');
const src=['a20-timing.js','a20-quest.js','a20-battle.js'].map(p=>read('tools/nexus-studio/static/'+p));
const manifest=JSON.parse(read('prototype/runemotion-m01/manifest-mvp-a20-v001.json'));
manifest.action_candidates=JSON.parse(read('prototype/runemotion-m01/manifest-mvp-a20-action-candidates-v001.json'));
const mod={exports:{}};new Function('module',src[0])(mod);const api=mod.exports;
const names=['embestida','barrido de hilos','zarpazo lateral','golpe a la columna','embestida final'];
let checks=0;const eq=(a,b,label)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error(label+': '+JSON.stringify(a)+' != '+JSON.stringify(b));checks++};
function receipt(mode,pulse){
 const scene_id='A20.S0'+(pulse+3),battle={experience:'a20_battle_lab',stage:'PRE_DECISION',scene_id,pulse,revision:pulse,finished:false,campaign_write:false,hilandera_condition:80,tovan_condition:75,reserve:1};
 const quest=mode==='quest',snapshot=quest?{...battle,experience:'a20_full_quest',stage:'COMBAT',location:'C',battle}:battle;
 return {status:'ok',trace:['commit_ok','readback_ok'],snapshot,presentation:quest?{mode:'a20_full_quest',scene_id,stage:'COMBAT',choices:['OBSERVE','G01','RETREAT']}:{mode:'a20_battle_lab',phase:{scene:scene_id,enemy_attack:names[pulse-1]},choices:['OBSERVE','G01','RETREAT']}};
}
for(const mode of ['quest','battle'])for(let pulse=1;pulse<=5;pulse++){
 const r=receipt(mode,pulse),clock={};
 eq(api.threatFrame(r,true,'session',clock,1000),{frame:0,threat:names[pulse-1],pulse},'start');
 for(let i=0;i<12;i++){eq(api.threatFrame(r,true,'session',clock,1000+i*100).frame,i,'frame start');eq(api.threatFrame(r,true,'session',clock,1099+i*100).frame,i,'frame end');}
 eq(api.threatFrame(r,true,'session',clock,2200).frame,5,'hold peak');
 eq(api.threatFrame(r,true,'session',clock,999999).frame,5,'indefinite decision no deadline');
 eq(api.threatFrame(r,false,'session',clock,1000),null,'decision closed');
 eq(api.threatFrame(r,true,'session',{},1000,true).frame,5,'reduced static');
 eq(api.threatFrame({...r,status:'replay'},true,'session',{},1000).frame,5,'replay static next threat');
 eq(api.threatFrame({...r,trace:['readback_ok']},true,'session',{},1000).frame,5,'resume static');
 eq(api.threatFrame(r,true,'newsession',clock,5000).frame,0,'different session');
 for(const mutate of [x=>x.status='unconfirmed',x=>x.trace=[],x=>x.snapshot.finished=true,x=>x.snapshot.campaign_write=true,x=>x.presentation.choices=[],x=>x.snapshot.scene_id='A20.S03',x=>x.snapshot.stage='ENDING',x=>{(x.snapshot.battle||x.snapshot).hilandera_condition=0}]){const bad=JSON.parse(JSON.stringify(r));mutate(bad);eq(api.threatFrame(bad,true,'session',{},1000),null,'invalid state');}
}
function draw(mode,open,opts={}){
 const result=receipt(mode,3);if(opts.change)opts.change(result);
 const calls=[],canvas={dataset:{},getContext:()=>ctx};const ctx=new Proxy({drawImage:(im,...args)=>calls.push({id:im?.id,args}),createLinearGradient:()=>({addColorStop(){}})},{get:(t,k)=>k in t?t[k]:()=>{},set:(t,k,v)=>(t[k]=v,true)});
 const w={NexusA20Timing:api,addEventListener(){},removeEventListener(){}},ex=mode==='quest'?'window.NexusA20Quest={render,stop};':'window.NexusA20Battle={render,stop};',code=src[mode==='quest'?1:2];
 new Function('window','performance','matchMedia','localStorage','setTimeout','clearTimeout','setInterval','clearInterval','document',code.replace(ex,ex+'\nwindow.__qa={state,draw};'))(w,{now:()=>2000},()=>({matches:!!opts.reduced}),{getItem:()=>null,setItem:()=>{}},()=>0,()=>{},()=>0,()=>{},{createElement:()=>canvas,querySelector:()=>null});
 const st=w.__qa.state,images={};for(const [k,v] of Object.entries({...manifest.assets,...manifest.action_candidates.assets}))if(k!==opts.missing)images[k]={id:k,width:v.dimensions?.[0]||410,height:v.dimensions?.[1]||502,naturalWidth:v.dimensions?.[0]||410,naturalHeight:v.dimensions?.[1]||502,complete:true};
 Object.assign(st,{manifest,result,snapshot:result.snapshot,session:'session',mode:open?'decision':'read',step:open?'decision':'result',showResult:false,busy:!!opts.busy,frame:0,epoch:0,resultAt:0,ctx:{isCurrent:()=>true}});
 st.images=mode==='quest'?images:new Map(Object.entries(images).map(([k,v])=>[k,{value:v}]));
 if(mode==='quest')w.__qa.draw(canvas);else w.__qa.draw(canvas,0);
 return calls.filter(x=>x.id==='fxThreatWarning').map(x=>x.args);
}
for(const mode of ['quest','battle']){
 eq(draw(mode,true,{reduced:true}),[[80,48,80,48,185,52,40,24]],mode+' actual adapter static');
 eq(draw(mode,false),[],mode+' closed');eq(draw(mode,true,{busy:true}),[],mode+' busy');eq(draw(mode,true,{missing:'fxThreatWarning'}),[],mode+' missing');eq(draw(mode,true,{change:r=>r.snapshot.finished=true}),[],mode+' terminal');
}
console.log(JSON.stringify({checks,scope:'actual adapters/manifest + fixtures; no real engine/browser/hardware'}));
