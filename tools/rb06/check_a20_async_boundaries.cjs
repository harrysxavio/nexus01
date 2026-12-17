/* RB06: exact adapter boundary regression, no runtime writes.
 * node tools/rb06/check_a20_async_boundaries.cjs [checkout] [--preview-fix]
 * DOM/transport fixtures, actual pinned adapter functions.
 */
"use strict";
const paths={quest:"tools/nexus-studio/static/a20-quest.js",battle:"tools/nexus-studio/static/a20-battle.js"};
function once(s,a,b){if(s.split(a).length!==2)throw Error("Changed anchor: "+a.slice(0,100));return s.replace(a,()=>b);}
function block(s,a,b,value){const i=s.indexOf(a),j=s.indexOf(b,i+a.length);if(i<0||j<0||s.indexOf(a,i+1)>=0)throw Error("Changed block: "+a);return s.slice(0,i)+value+"\n  "+s.slice(j);}
const common='  function current(ctx,epoch){return state.ctx===ctx&&state.epoch===epoch&&ctx?.isCurrent?.()!==false;}\n  function validSession(id){return typeof id==="string"&&/^[A-Za-z0-9_-]{32,64}$/.test(id);}\n';
const check=(kind,action)=>'d.session_id!==session||r.snapshot?.experience!=="'+(kind==="quest"?"a20_full_quest":"a20_battle_lab")+'"||r.snapshot?.campaign_write!==false||r.event?.revision!==revision+1||r.event?.'+(kind==="quest"?"action":"guide_intervention")+'!=='+action;
function candidate(s,kind){
 if(kind==="quest"){
  s=once(s,'  function stop(){state.epoch++;state.clockEpoch++;if(state.timer){clearInterval(state.timer);state.timer=null;}state.battleLabOpen=false;state.preview=null;state.previewBackup=null;window.NexusA20Battle?.stop();}',common+'  function stop(){state.epoch++;state.clockEpoch++;if(state.timer){clearInterval(state.timer);state.timer=null;}if(state.previewBackup){state.snapshot=state.previewBackup.snapshot;state.result=state.previewBackup.result;}state.busy=false;state.showResult=false;state.sceneTransition=null;state.motion=null;state.canvas=null;state.battleLabOpen=false;state.preview=null;state.previewBackup=null;window.NexusA20Battle?.stop();}');
  s=block(s,'async function start(){','async function resume(){',
   'async function start(){if(state.busy)return;const ctx=state.ctx,epoch=state.epoch;state.busy=true;state.error="";try{const d=await ctx.request("/a20/quest/start",{method:"POST",body:JSON.stringify({})});if(!current(ctx,epoch))return;if(!validSession(d.session_id)||d.result?.status!=="ok"||d.result.snapshot?.revision!==0||d.result.snapshot?.experience!=="a20_full_quest"||d.result.snapshot?.campaign_write!==false||!d.result.trace?.includes("readback_ok"))throw new Error("No se confirmó el inicio guardado.");state.preview=null;state.previewBackup=null;state.session=d.session_id;state.sceneTransition=null;setResponse(d.result);}catch(e){if(current(ctx,epoch))state.error="No se pudo iniciar la partida: "+e.message;}finally{if(current(ctx,epoch)){state.busy=false;renderGame();}}}');
  s=block(s,'async function resume(){','async function submit(){',
   'async function resume(){if(state.busy)return;const id=state.session||localStorage.getItem(savedKey);if(!validSession(id))return;const ctx=state.ctx,epoch=state.epoch;state.busy=true;state.error="";try{const d=await ctx.request("/a20/quest/sessions/"+encodeURIComponent(id));if(!current(ctx,epoch))return;if(d.session_id!==id||!["ok","replay"].includes(d.result?.status)||!d.result.trace?.includes("readback_ok")||d.result.snapshot?.experience!=="a20_full_quest"||d.result.snapshot?.campaign_write!==false||!Number.isInteger(d.result.snapshot?.revision))throw new Error("No se pudo recuperar la partida guardada.");state.preview=null;state.previewBackup=null;state.session=id;state.sceneTransition=null;setResponse(d.result);}catch(e){if(current(ctx,epoch)){state.unconfirmed=true;state.showResult=false;state.error="No se pudo reanudar: "+e.message;}}finally{if(current(ctx,epoch)){state.busy=false;renderGame();}}}');
  s=once(s,'state.busy=true;state.error="";const revision=state.snapshot.revision,action=state.choice;try{const d=await state.ctx.request(', 'state.busy=true;state.error="";const ctx=state.ctx,epoch=state.epoch,session=state.session,revision=state.snapshot.revision,action=state.choice;try{const d=await ctx.request(');
  s=once(s,'}),r=d.result;if(!["ok","replay"].includes(r?.status)', '}),r=d.result;if(!current(ctx,epoch))return;if('+check(kind,"action")+'||!["ok","replay"].includes(r?.status)');
  s=once(s,'}catch(e){state.result={status:"unconfirmed",snapshot:state.snapshot};','}catch(e){if(!current(ctx,epoch))return;state.result={status:"unconfirmed",snapshot:state.snapshot};');
  s=once(s,'finally{state.busy=false;renderGame();}}\n  async function feedback()', 'finally{if(current(ctx,epoch)){state.busy=false;renderGame();}}}\n  async function feedback()');
  s=once(s,'if(["ok","replay"].includes(d.result?.status))setResponse(d.result);else{state.snapshot=null;state.result=null;}}catch{state.snapshot=null;state.result=null;}}renderGame();}', 'if(!current(ctx,epoch))return;if(d.session_id===id&&["ok","replay"].includes(d.result?.status)&&d.result.trace?.includes("readback_ok")&&d.result.snapshot?.experience==="a20_full_quest"&&d.result.snapshot?.campaign_write===false)setResponse(d.result);else{state.unconfirmed=true;state.error="Partida sin confirmar. Reanuda el estado guardado.";}}catch{if(!current(ctx,epoch))return;state.unconfirmed=true;state.error="Partida sin confirmar. Reanuda el estado guardado.";}}if(current(ctx,epoch))renderGame();}');
  s=once(s,'}catch(e){if(ctx.isCurrent?.()===false)return;ctx.main.innerHTML=', '}catch(e){if(!current(ctx,epoch))return;ctx.main.innerHTML=');
 }else{
  s=once(s,'  function stop(){state.epoch++;if(state.timer){clearTimeout(state.timer);state.timer=null;}}',common+'  function stop(){state.epoch++;state.busy=false;state.resultAt=0;state.healOffset=0;state.healDuration=0;if(state.timer){clearTimeout(state.timer);state.timer=null;}}');
  s=block(s,'async function start(){','async function resume(){',
   'async function start(){if(state.busy)return;const ctx=state.ctx,epoch=state.epoch;state.busy=true;state.message="";paintControls();try{const d=await ctx.request("/battle/start",{method:"POST",body:JSON.stringify({})});if(!current(ctx,epoch))return;if(!validSession(d.session_id)||d.result?.status!=="ok"||d.result.snapshot?.revision!==0)throw new Error("No se confirmó el inicio.");accept(d);state.session=d.session_id;localStorage.setItem("nexusStudio.a20battle.session",d.session_id);await render(ctx);}catch(e){if(current(ctx,epoch)){state.message=e.message||"No se pudo iniciar el combate.";state.step="unconfirmed";paintControls();}}finally{if(current(ctx,epoch)){state.busy=false;paintControls();}}}');
  s=block(s,'async function resume(){','function draw(canvas,epoch){',
   'async function resume(){const saved=state.session||localStorage.getItem("nexusStudio.a20battle.session");if(!saved)return false;if(!validSession(saved))throw new Error("Identidad de partida inválida.");const ctx=state.ctx,epoch=state.epoch;const d=await ctx.request("/battle/sessions/"+encodeURIComponent(saved));if(!current(ctx,epoch))return false;if(d.session_id!==saved||!["ok","replay"].includes(d.result?.status)||!Number.isInteger(d.result.snapshot?.revision))throw new Error("La partida guardada no pasó la verificación.");accept(d);state.session=saved;return true;}');
  s=once(s,'if(state.busy||!state.choice||state.step!=="decision")return;state.busy=true;paintControls();const choice=state.choice,revision=state.snapshot.revision,session=state.session;try{const d=await state.ctx.request(', 'if(state.busy||!state.choice||state.step!=="decision"||!validSession(state.session)||!(state.result?.presentation?.choices||[]).includes(state.choice))return;const ctx=state.ctx,epoch=state.epoch;state.busy=true;const choice=state.choice,revision=state.snapshot.revision,session=state.session;paintControls();try{const d=await ctx.request(');
  s=once(s,'}),r=d.result;if(!["ok","replay"].includes(r?.status)', '}),r=d.result;if(!current(ctx,epoch))return;if('+check(kind,"choice")+'||!["ok","replay"].includes(r?.status)');
  s=once(s,'catch(e){state.message='+String.fromCharCode(96)+'Sin confirmación:', 'catch(e){if(!current(ctx,epoch))return;state.message='+String.fromCharCode(96)+'Sin confirmación:');
  s=once(s,'finally{state.busy=false;paintControls();}}\n  async function render(ctx)', 'finally{if(current(ctx,epoch)){state.busy=false;paintControls();}}}\n  async function render(ctx)');
  s=once(s,'}if(!state.snapshot){if(!await resume()){const d=await ctx.request("/battle/start",{method:"POST",body:JSON.stringify({})});if(d.result?.status!=="ok"||d.result.snapshot?.revision!==0)throw new Error("Inicio de combate no confirmado.");state.session=d.session_id;localStorage.setItem("nexusStudio.a20battle.session",d.session_id);accept(d);}}', '}if(!current(ctx,epoch))return;const restored=await resume();if(!current(ctx,epoch))return;if(!restored){const d=await ctx.request("/battle/start",{method:"POST",body:JSON.stringify({})});if(!current(ctx,epoch))return;if(!validSession(d.session_id)||d.result?.status!=="ok"||d.result.snapshot?.revision!==0)throw new Error("Inicio de combate no confirmado.");accept(d);state.session=d.session_id;localStorage.setItem("nexusStudio.a20battle.session",d.session_id);}');
  s=once(s,'async()=>{try{await resume();state.message="";await render(ctx);}catch(e){state.message=e.message||"No se pudo reanudar.";state.step="unconfirmed";paintControls();}}','async()=>{if(state.busy)return;await render(ctx);}');
  s=once(s,'async()=>{state.session=null;state.snapshot=null;state.result=null;state.step="";state.message="";localStorage.removeItem("nexusStudio.a20battle.session");await render(ctx);}','async()=>{if(!state.busy)await start();}');
 }
 return s;
}
async function probe(source,kind){
 const quest=kind==="quest",experience=quest?"a20_full_quest":"a20_battle_lab",sid="a".repeat(40),other="b".repeat(40),saveKey=quest?"nexusStudio.a20quest.session":"nexusStudio.a20battle.session",checks={};
 const snapshot=(revision)=>({experience,revision,campaign_write:false,stage:quest?"COMBAT":"PRE_DECISION",scene_id:"A20.S04",location:"C",finished:false,pulse:1,reserve:3,tovan_condition:100,hilandera_condition:100});
 const response=(revision,opts={})=>({session_id:opts.session??sid,result:{status:revision?"ok":"ok",trace:revision?["commit_ok","readback_ok"]:["readback_ok"],snapshot:snapshot(revision),event:revision?{revision,persisted:true,storage_receipt_valid:true,campaign_write:false,action:opts.action??"ATTACK",guide_intervention:opts.action??"ATTACK"}:null,presentation:{choices:["ATTACK","DEFEND"]}}});
 function make(){
  let requests=[],pending=[],current=true,store=new Map([[saveKey,sid]]);
  const win={__writes:0,addEventListener(){},innerWidth:390},doc={getElementById:()=>null,createElement:()=>({getContext:()=>({drawImage(){}})})};
  const main={set innerHTML(v){win.__writes++;},querySelector:()=>null,querySelectorAll:()=>[]};
  const ctx={main,isCurrent:()=>current,pageHead:()=>"",request:(...args)=>{requests.push(args);return new Promise((resolve,reject)=>pending.push({resolve,reject}));}};
  let src=once(source,quest?"window.NexusA20Quest={render,stop};":"window.NexusA20Battle={render,stop};","window.__qa={state,start,resume,submit,render,stop};");
  src=once(src,quest?"function renderGame(){":"function paintControls(){",(quest?"function renderGame(){":"function paintControls(){")+"window.__writes++;return;");
  if(quest)src=once(src,"async function load(){","async function load(){return;");
  Function("window","document","localStorage","performance","matchMedia","clearInterval","clearTimeout","setTimeout","setInterval",src)(win,doc,{getItem:k=>store.get(k)||null,setItem:(k,v)=>store.set(k,v),removeItem:k=>store.delete(k)},{now:()=>1000},()=>({matches:false}),()=>{},()=>{},()=>0,()=>0);
  const api=win.__qa,state=api.state;
  Object.assign(state,{ctx,session:sid,snapshot:snapshot(0),result:response(0).result,choice:"ATTACK",manifest:{assets:{}},step:"decision"});
  return {api,state,win,requests,pending,store,ctx,leave(){current=false;api.stop();},reenter(){current=true;}};
 }
 let m=make(),p=m.api.submit();const writes=m.win.__writes;m.leave();checks.stop_releases_busy=m.state.busy===false;m.pending[0].resolve(response(1));await p;
 checks.late_submit_no_render=m.win.__writes===writes;
 checks.late_submit_no_state_change=m.state.snapshot.revision===0;
 m=make();p=m.api.submit();m.pending[0].resolve(response(1,{session:other}));await p;
 checks.wrong_session_rejected=m.state.snapshot.revision===0&&(quest?m.state.unconfirmed:m.state.step==="unconfirmed");
 m=make();p=m.api.submit();m.pending[0].resolve(response(1,{action:"DEFEND"}));await p;
 checks.wrong_action_rejected=m.state.snapshot.revision===0&&(quest?m.state.unconfirmed:m.state.step==="unconfirmed");
 m=make();p=m.api.submit();let r=response(1);r.result.event.revision=2;m.pending[0].resolve(r);await p;
 checks.wrong_receipt_revision_rejected=m.state.snapshot.revision===0&&(quest?m.state.unconfirmed:m.state.step==="unconfirmed");
 m=make();p=m.api.submit();m.pending[0].resolve(response(1));await p;
 checks.valid_commit_accepted=m.state.snapshot.revision===1;
 m=make();p=m.api.submit();m.leave();m.reenter();m.state.busy=true;m.pending[0].resolve(response(1));await p;
 checks.old_finally_preserves_new_busy=m.state.busy===true;
 m=make();p=m.api.resume();m.leave();const before=m.win.__writes;m.pending[0].resolve(response(1));await p;
 checks.late_resume_no_state_change=m.state.snapshot.revision===0&&m.win.__writes===before;
 m=make();p=m.api.start();m.leave();const initialWrites=m.win.__writes;m.pending[0].resolve(response(0,{session:other}));if(!quest){await Promise.resolve();if(m.pending[1])m.pending[1].resolve(response(0,{session:other}));}await p;
 checks.late_start_keeps_previous_saved_session=m.store.get(saveKey)===sid&&m.win.__writes===initialWrites;
 m=make();m.state.choice="HEAL";p=m.api.submit();await Promise.resolve();if(m.pending[0])m.pending[0].resolve(response(1,{action:"HEAL"}));await p;
 checks.ineligible_no_post=m.requests.length===0;
 m=make();p=m.api.submit();m.leave();const errWrites=m.win.__writes;m.pending[0].reject(Error("network"));await p;
 checks.late_failure_no_render=m.win.__writes===errWrites;
 m=make();p=m.api.resume();m.pending[0].resolve(response(1,{session:other}));try{await p;}catch{}
 checks.resume_wrong_session_rejected=m.state.snapshot.revision===0;
 m=make();p=m.api.render(m.ctx);await Promise.resolve();await Promise.resolve();
 const hadGET=m.requests.length>0&&m.requests[0][0].includes("/sessions/");
 if(m.pending[0])m.pending[0].resolve(response(1));await p;
 checks.reentry_reads_current_revision=hadGET&&m.state.snapshot.revision===1;
 m=make();p=m.api.render(m.ctx);await Promise.resolve();await Promise.resolve();m.leave();const lateRenderWrites=m.win.__writes;
 if(m.pending[0])m.pending[0].resolve(response(1));await p;
 checks.late_render_cannot_mutate=m.state.snapshot.revision===0&&m.win.__writes===lateRenderWrites;
 if(quest){
   m=make();const actual=m.state.snapshot,actualResult=m.state.result;
   m.state.preview="A20.S09A";m.state.previewBackup={snapshot:actual,result:actualResult};
   m.state.snapshot={...actual,scene_id:"A20.S09A",stage:"ENDING"};m.state.result={status:"preview"};
   m.leave();
   checks.stop_restores_saved_before_discarding_preview=m.state.snapshot===actual&&m.state.result===actualResult&&!m.state.preview;
 }
 return checks;
}
module.exports={paths,candidate,probe};
if(typeof require!=="undefined"&&require.main===module){
 const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),args=process.argv.slice(2);
 const stageAt=args.indexOf("--stage"),stageArg=stageAt<0?null:args[stageAt+1];
 if(stageAt>=0&&!stageArg)throw Error("--stage requires an empty directory outside the checkout");
 const positional=args.filter((x,i)=>!x.startsWith("--")&&(stageAt<0||i!==stageAt+1));
 const root=fs.realpathSync(positional[0]||process.cwd()),fix=args.includes("--preview-fix");
 if(stageArg&&!fix)throw Error("--stage requires --preview-fix");
 (async()=>{
  const results={},files={},sha=s=>crypto.createHash("sha256").update(s).digest("hex");
  for(const [kind,file] of Object.entries(paths)){
   const before=fs.readFileSync(path.join(root,file),"utf8"),after=fix?candidate(before,kind):before;
   new Function(after);
   results[kind]=await probe(after,kind);files[file]={before:sha(before),after:sha(after),source:after};
  }
  const all=Object.values(results).flatMap(Object.values),passed=all.filter(Boolean).length;
  let staged=null;
  if(stageArg&&passed===all.length){
   const dest=path.resolve(stageArg);let ancestor=dest;
   while(!fs.existsSync(ancestor)){const parent=path.dirname(ancestor);if(parent===ancestor)throw Error("No destination ancestor");ancestor=parent;}
   const real=path.resolve(fs.realpathSync(ancestor),path.relative(ancestor,dest));
   if([dest,real].some(p=>p===root||p.startsWith(root+path.sep)))throw Error("Staging inside checkout prohibited");
   if(fs.existsSync(dest)&&fs.readdirSync(dest).length)throw Error("Staging not empty");
   fs.mkdirSync(dest,{recursive:true});
   for(const [file,item] of Object.entries(files)){const target=path.join(dest,file);fs.mkdirSync(path.dirname(target),{recursive:true});fs.writeFileSync(target,item.source,{flag:"wx"});}
   const manifest={checks:results,files:Object.entries(files).map(([file,item])=>({file,before_sha256:item.before,after_sha256:item.after}))};
   fs.writeFileSync(path.join(dest,"rb06-a20-async-manifest.json"),JSON.stringify(manifest,null,2)+"\n",{flag:"wx"});staged=Object.keys(files).length;
  }
  console.log(JSON.stringify({fix,results,passed,total:all.length,staged},null,2));process.exitCode=passed===all.length?0:1;
 })().catch(e=>{console.error(e);process.exitCode=1;});
}
