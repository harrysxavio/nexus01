/* RB07: non-mutating acceptance probe for merged A20 adapters.
 * Run from the repository root: node tools/rb07/check_a20_presentation.cjs
 * Synthetic committed receipts; real adapter and manifest metadata; recording
 * canvas and controlled clock, no network, storage, raster or hardware.
 * Exit 1 if a regression is found. Never edits runtime or campaign. */
"use strict";
const fs=require("node:fs"),path=require("node:path");
const root=path.resolve(__dirname,"../..");
const read=p=>fs.readFileSync(path.join(root,p),"utf8");
const lab=read("tools/nexus-studio/static/a20-battle.js");
const quest=read("tools/nexus-studio/static/a20-quest.js");
const timing=read("tools/nexus-studio/static/a20-timing.js");
const manifest=JSON.parse(read("prototype/runemotion-m01/manifest-mvp-a20-v001.json"));
manifest.action_candidates=JSON.parse(read("prototype/runemotion-m01/manifest-mvp-a20-action-candidates-v001.json"));
const mod={exports:{}};Function("module",timing)(mod);const api=mod.exports;
const images=Object.fromEntries(Object.entries({...manifest.assets,...manifest.action_candidates.assets}).map(([k,v])=>[k,{id:k,width:v.dimensions?.[0]||410,height:v.dimensions?.[1]||502,naturalWidth:v.dimensions?.[0]||410,naturalHeight:v.dimensions?.[1]||502,complete:true}]));
const makeReceipt=(mode,heal=false)=>{const b={scene_id:"A20.S04",pulse:1,raider_action:"strike",enemy_attack:"embestida",body_cues:["TOVAN_ATTACK","HILANDERA_ATTACK"],effect_cues:["VFX_STRIKE","VFX_ENEMY_STRIKE"],damage_to_hilandera:18,damage_to_tovan:12};if(heal)Object.assign(b,{guide_intervention:"HEAL",healing_applied:15,cost_applied:2,effect_cues:[...b.effect_cues,"VFX_HEAL"]});return {status:"ok",trace:["commit_ok","readback_ok"],snapshot:{revision:2,experience:mode==="quest"?"a20_full_quest":"a20_battle_lab",stage:"COMBAT",location:"C",scene_id:"A20.S05",pulse:2,tovan_condition:80,hilandera_condition:70,reserve:1,campaign_write:false},event:{revision:2,persisted:true,storage_receipt_valid:true,campaign_write:false,...b,...(mode==="quest"?{battle_event:b}:{})}};};
function setup(mode,src,reduced=false){
 let now=10000,seq=0;const calls=[];
 function canvas(id){const c=new Proxy({globalAlpha:1,drawImage(im,...args){calls.push({dest:id,id:im?.id,alpha:c.globalAlpha,args});},createLinearGradient:()=>({addColorStop(){}}),save(){},restore(){}},{get:(t,k)=>k in t?t[k]:()=>{},set:(t,k,v)=>(t[k]=v,true)});return {id,dataset:{},getContext:()=>c};}
 const win={NexusA20Timing:api,addEventListener(){},removeEventListener(){}};
 const doc={createElement:()=>canvas("previous-"+(++seq)),querySelector:()=>null};
 const storage={getItem:()=>null,setItem(){},removeItem(){}};
 const token=mode==="quest"?"window.NexusA20Quest={render,stop};":"window.NexusA20Battle={render,stop};";
 if(src.split(token).length!==2)throw Error("Adapter export changed; update probe");
 Function("window","document","performance","matchMedia","localStorage","setTimeout","clearTimeout","setInterval","clearInterval",src.replace(token,token+"window.__qa={state,draw,"+(mode==="quest"?"setResponse":"accept")+"};"))(win,doc,{now:()=>now},()=>({matches:reduced}),storage,()=>1,()=>{},()=>1,()=>{});
 const {state,draw}=win.__qa,can=canvas("screen");
 Object.assign(state,{manifest,images:mode==="quest"?images:new Map(Object.entries(images).map(([k,v])=>[k,{value:v}])),snapshot:{experience:mode==="quest"?"a20_full_quest":"a20_battle_lab",revision:1,stage:"COMBAT",scene_id:"A20.S04",location:"C",facts:[],campaign_write:false},ctx:{isCurrent:()=>true},canvas:can,story:{scenes:{}},session:"qa"});
 return {state,win,calls,can,at(t){now=10000+t;calls.length=0;mode==="quest"?draw(can):draw(can,state.epoch);return calls.slice();}};
}
function probe(labSrc,questSrc){
 const checks=[];
 const check=(name,pass,observed)=>checks.push({name,pass:!!pass,observed});
 // Scene-to-scene crossfade must not cover a fresh confirmed combat result.
 for(const heal of [false,true]){
  const x=setup("quest",questSrc),receipt=makeReceipt("quest",heal);
  x.win.__qa.setResponse(receipt,true);
  const t=heal?0:manifest.assets.tovanBattleAttack.frame_durations_ms[0];
  const oldSceneId=x.state.sceneTransition?.image?.id;
  const calls=x.at(t),cover=calls.filter(c=>oldSceneId&&c.dest==="screen"&&c.id===oldSceneId&&c.alpha>0);
  check(heal?"G02 first support frame not covered by old scene":"Strike peak not covered by old scene",cover.length===0,{elapsed_ms:t,cover:cover.map(c=>({alpha:c.alpha})),body:x.can.dataset.raiderAction});
 }
 // Reduced motion: same representative pose for the confirmed strike in
 // laboratory and quest, without animated cycling through body cells.
 const l=setup("battle",labSrc,true),q=setup("quest",questSrc,true);
 l.win.__qa.accept(makeReceipt("battle"),{animate:true});q.win.__qa.setResponse(makeReceipt("quest"),true);
 const times=[0,300,1000,1500];
 const sample=x=>times.map(t=>x.at(t).find(c=>c.dest==="screen"&&c.id==="tovanBattleAttack")?.args[0]??null);
 const lp=sample(l),qp=sample(q);
 check("Reduced motion body pose stable and shared",lp.every((v,i)=>v===qp[i])&&new Set(lp).size===1&&lp[0]!==null,{times,lab:lp,quest:qp});
 // The lab must not animate a rejected or replayed effect.
 const z=setup("battle",labSrc),rr=makeReceipt("battle",true);rr.status="replay";z.win.__qa.accept(rr,{animate:false});
 const replay=z.at(0).some(c=>c.id==="g02Heal"||c.id==="g02HealFront"||c.id==="tovanBattleAttack");
 check("Replay does not paint transient body or support",!replay,{replay});
 return checks;
}

// #104: inspect real sprite dispatch for each named engine threat.
// Synthetic confirmed receipts deliberately isolate rendering from rules.
// This is candidate clip coverage, never an owner-art approval.
function coverage(labSrc,questSrc){
 const phases=[...read("prototype/runemotion-m01/engine.py").matchAll(/\{"scene": "(A20\.S0[4-8])", "enemy_attack": "([^"]+)", "incoming": (\d+), "strike": (\d+)\}/g)].map(m=>({scene:m[1],attack:m[2]}));
 if(phases.length!==5)throw Error("Engine phase contract changed");
 const rows=[],checks=[],times=[0,180,300,420,760];
 const actorKeys={strike:"tovanBattleAttack",evade:"tovanEvadeAction",defend:"tovanDefendAction"};
 const cue={strike:"TOVAN_ATTACK",evade:"TOVAN_EVADE",defend:"TOVAN_DEFEND"};
 const check=(name,pass,observed)=>checks.push({name,pass:!!pass,observed});
 const build=(mode,phase,pulse,action,guide)=>{
  const r=makeReceipt(mode);
  const b={...r.event,...(r.event.battle_event||{}),scene_id:phase.scene,pulse,raider_action:action,guide_intervention:guide,enemy_attack:phase.attack,body_cues:[cue[action],"HILANDERA_ATTACK"],effect_cues:[],damage_to_tovan:0,damage_to_hilandera:0};
  delete b.battle_event;r.event={...b,...(mode==="quest"?{battle_event:b}:{})};
  r.snapshot.scene_id=pulse===5?"A20.S08":"A20.S0"+(pulse+4);r.snapshot.pulse=Math.min(5,pulse+1);
  return r;
 };
 const create=(mode,reduced=false)=>setup(mode,mode==="quest"?questSrc:labSrc,reduced);
 const accept=(x,mode,r,animate=true)=>mode==="quest"?x.win.__qa.setResponse(r,animate):x.win.__qa.accept(r,{animate});
 const draws=(x,t)=>x.at(t).filter(c=>c.dest==="screen"&&/^(tovan|hilandera)/.test(c.id||"")).map(c=>({key:c.id,src:c.args.slice(0,4),xy:c.args.slice(4,6)}));
 // Compare source rectangles through time, not destination translations.
 // Distinct subclips in a shared atlas qualify; moving the same pixels does not.
 for(const [i,phase] of phases.entries())for(const mode of ["battle","quest"])for(const action of ["strike","evade","defend"]){
  const x=create(mode);accept(x,mode,build(mode,phase,i+1,action,{strike:"ATTACK",evade:"EVADE",defend:"DEFEND"}[action]));
  const trace=times.map(t=>({t,frames:draws(x,t)}));
  const frames=trace.find(f=>f.t===300).frames;
  rows.push({scene:phase.scene,attack:phase.attack,mode,action,actor:frames.find(f=>f.key===actorKeys[action])||null,enemyTrace:trace.map(f=>f.frames.filter(x=>x.key.startsWith("hilandera")).map(x=>[x.key,...x.src]))});
 }
 check("Every sampled Raider action dispatches its named candidate atlas",rows.every(r=>r.actor),{total:rows.length,missing:rows.filter(r=>!r.actor)});
 for(const mode of ["battle","quest"]){
  const five=rows.filter(r=>r.mode===mode&&r.action==="strike");
  const signatures=[...new Set(five.map(r=>JSON.stringify(r.enemyTrace)))];
  check(mode+" distinguishes four named threat families",signatures.length>=4,{distinct:signatures.length,phases:five.map(r=>({scene:r.scene,attack:r.attack,trace:r.enemyTrace}))});
 }
 // OBSERVE remains a Guide choice, not an invented physical action.
 for(const mode of ["battle","quest"])for(const [i,action] of [[0,"strike"],[1,"defend"]]){
  const x=create(mode);accept(x,mode,build(mode,phases[i],i+1,action,"OBSERVE"));
  const frames=draws(x,300);check(mode+" OBSERVE dispatches "+action,frames.some(f=>f.key===actorKeys[action]),frames);
 }
 // Current counter cue is confirmed in RM09, not covered by the guard clip.
 for(const mode of ["battle","quest"]){
  const x=create(mode),r=build(mode,phases[0],1,"defend","DEFEND");
  const b=r.event.battle_event||r.event;b.body_cues.push("TOVAN_COUNTER");b.effect_cues.push("VFX_STRIKE");b.damage_to_hilandera=14;
  accept(x,mode,r);
  const frames=times.flatMap(t=>draws(x,t));
  check(mode+" counter has a dedicated body clip",frames.some(f=>/counter/i.test(f.key)),[...new Set(frames.map(f=>f.key))]);
 }
 // Reduced motion must never retain an old result pose after replay.
 for(const mode of ["battle","quest"]){
  const x=create(mode,true),r=build(mode,phases[0],1,"strike","ATTACK");
  r.status="replay";r.trace=["readback_ok"];accept(x,mode,r,false);
  const frames=draws(x,300);check(mode+" reduced-motion replay is idle",!frames.some(f=>Object.values(actorKeys).includes(f.key)),frames);
 }
 const refs=Object.fromEntries([...Object.entries(manifest.assets),...Object.entries(manifest.action_candidates.assets)].filter(([k])=>["tovanBattleAttack","tovanEvadeAction","tovanDefendAction","hilanderaBattleSequenceV002"].includes(k)).map(([k,v])=>[k,{path:v.path,sha256:v.sha256,status:v.status}]));
 return {refs,rows,checks,passed:checks.filter(c=>c.pass).length,total:checks.length};
}

const checks=probe(lab,quest);
console.log(JSON.stringify({checks,passed:checks.filter(c=>c.pass).length,total:checks.length},null,2));
if(checks.some(c=>!c.pass))process.exitCode=1;
if(process.argv?.includes("--coverage")){const report=coverage(lab,quest);console.log(JSON.stringify(report,null,2));if(report.checks.some(c=>!c.pass))process.exitCode=1;}
