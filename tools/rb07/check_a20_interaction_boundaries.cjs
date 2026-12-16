/* RB07 #100/#103/#102: run from root with node tools/rb07/check_a20_interaction_boundaries.cjs [--preview-fix].
 * Actual state functions, synthetic receipts, simulated DOM and requests.
 * Preview-fix applies exact substitutions in memory only; never edits runtime. */
"use strict";
const fs=require("node:fs"),path=require("node:path");
const read=p=>fs.readFileSync(path.resolve(__dirname,"../..",p),"utf8");
const Q="tools/nexus-studio/static/a20-quest.js",B="tools/nexus-studio/static/a20-battle.js";
const tm={exports:{}};Function("module",read("tools/nexus-studio/static/a20-timing.js"))(tm);
const api=tm.exports,pm=JSON.parse(read("prototype/runemotion-m01/manifest-character-review-v001.json"));
function candidate(q,b){
 const edits=[];
 function e(which,old,next,label){let s=which==="q"?q:b;if(s.split(old).length!==2)throw Error("Rebase: "+label);s=s.replace(old,next);if(which==="q")q=s;else b=s;edits.push(label);}
 e("b",'state.step=r.snapshot.finished?"finished":animate&&r.event?"result":"decision";','state.step=animate&&r.status==="ok"&&r.trace?.includes("commit_ok")&&r.event?.persisted===true&&r.event?.storage_receipt_valid===true&&r.event?.campaign_write===false&&r.event?.revision===r.snapshot.revision?"result":r.snapshot.finished?"finished":"decision";',"Final pulse result");
 e("b",'state.resultAt=animate&&r.status==="ok"&&r.event?.persisted&&r.event?.storage_receipt_valid?performance.now():0;','state.resultAt=state.step==="result"?performance.now():0;',"Validated result clock");
 e("b",'const pose=reducedMotion?window.NexusA20Timing?.representativeActionFrame(action,spec?.sequence):','const pose=reducedMotion&&state.step==="result"&&state.resultAt?window.NexusA20Timing?.representativeActionFrame(action,spec?.sequence):',"No stale reduced-motion pose");
 e("b",'if(state.healDuration&&performance.now()-state.resultAt<state.healDuration)return;','if(state.step!=="result")return;',"Explicit Continue skips");
 e("b",'if(next)next.disabled=rawElapsed<state.healDuration;','if(next)next.disabled=false;',"No forced heal wait");
 e("q",'state.showResult=transientBattle;','state.showResult=animate&&transientBattle;',"Readback is not result replay");
 e("q",'if(state.showResult){state.effectStartedAt=performance.now();state.frame=0;}','if(state.showResult){state.effectStartedAt=performance.now();state.frame=0;}else{state.effectStartedAt=0;}if(!animate)state.sceneTransition=null;',"Clear stale clock");
 e("q",'state.motion=result?.event?.action==="RETREAT"&&next?.stage==="CHECKPOINT"?','state.motion=animate&&result?.status==="ok"&&result?.event?.persisted===true&&result?.event?.storage_receipt_valid===true&&result?.event?.action==="RETREAT"&&next?.stage==="CHECKPOINT"?',"No retreat replay");
 e("q",'state.presentationReady=!state.showResult||matchMedia("(prefers-reduced-motion: reduce)").matches||state.resultDuration<=0;','state.presentationReady=true;',"Optional skip");
 e("q",'state.presentationReady=matchMedia("(prefers-reduced-motion: reduce)").matches||performance.now()-state.effectStartedAt>=state.resultDuration;','state.presentationReady=true;',"Continue stays enabled");
 e("q",'if(!state.presentationReady)return;state.showResult=false;state.page=0;renderGame();','if(!state.showResult)return;state.showResult=false;state.effectStartedAt=0;state.healOffset=0;state.resultDuration=0;state.page=0;renderGame();',"Clear clock on Continue");
 e("q",'const entry=previewScenes.find(item=>item.id===sceneId);if(!entry)return;','const entry=previewScenes.find(item=>item.id===sceneId);if(!entry||state.busy||state.unconfirmed||state.sceneTransition||state.showResult)return;',"Preview isolation");
 e("q",'choicePage:state.choicePage};','choicePage:state.choicePage,revealPhase:state.revealPhase,revealSceneKey:state.revealSceneKey,dialogueAdvancedKey:state.dialogueAdvancedKey};',"Backup reader");
 e("q",'state.choicePage=saved.choicePage;state.revealPhase=null;state.revealSceneKey=null;','state.choicePage=saved.choicePage;state.revealPhase=saved.revealPhase;state.revealSceneKey=saved.revealSceneKey;state.dialogueAdvancedKey=saved.dialogueAdvancedKey;',"Restore reader");
 e("q",'async function resume(){const id=','async function resume(){if(state.busy)return;const id=',"Single resume");
 e("q",'state.session=id;setResponse(d.result);}catch(e){state.error=','state.preview=null;state.previewBackup=null;state.session=id;setResponse(d.result);}catch(e){state.error=',"Resume exits preview");
 e("q",'if(state.busy||state.unconfirmed||!state.session||!state.choice)return;','if(state.busy||state.unconfirmed||state.preview||state.showResult||state.sceneTransition||!state.session||!state.choice||(state.choice==="close_epilogue"?state.snapshot?.stage!=="END"||state.snapshot?.finished:!possible().includes(state.choice)))return;',"Reject stale or preview mutation");
 for(const k of ["tovan_condition","hilandera_condition","reserve"])e("q","Number.isFinite(Number(s?."+k+"))","Number.isFinite(s?."+k+")","Unknown "+k+" is not zero");
 e("q",'function playerSheetMarkup(s){','function playerSheetMarkup(s){if(state.preview)return \'<div class="a20-sheet-backdrop" data-a20-sheet hidden><section class="a20-player-sheet" role="dialog" aria-label="Vista rápida"><button class="a20-sheet-close" data-a20-close-sheet>Cerrar</button><p>Vista rápida no persistida. Vuelve a tu partida para consultar su estado.</p></section></div>\';',"No synthetic saved profile");
 e("q",'if(state.manifest&&state.story)return;const [manifest,story,portraits]=await Promise.all([state.ctx.request("/mvp/manifest"),state.ctx.request("/a20/quest/text"),state.ctx.request("/character-review/manifest").catch(()=>null)]);','const [manifest,story,portraits]=await Promise.all([state.manifest||state.ctx.request("/mvp/manifest"),state.story||state.ctx.request("/a20/quest/text"),state.portraits||state.ctx.request("/character-review/manifest").catch(()=>null)]);',"Retry portraits");
 e("q",'const item=state.manifest?.assets?.[key]||state.manifest?.action_candidates?.assets?.[key]||state.portraits?.assets?.[key]','const portraitKey=({tovanDialoguePortrait:"tovan-dialogue-neutral-alpha-v001",edrisDialoguePortrait:"edris-dialogue-neutral-alpha-v001",fenDialoguePortrait:"fen-dialogue-neutral-alpha-v001"})[key];const item=(portraitKey?state.portraits?.assets?.[portraitKey]:null)||state.manifest?.assets?.[key]||state.manifest?.action_candidates?.assets?.[key]||state.portraits?.assets?.[key]',"Exact displayed portrait binding");
 e("q",'if(state.images[key])return state.images[key];const image=new Image();','if(state.images[key]&&state.imageSources?.[key]===item.url)return state.images[key];delete state.images[key];const image=new Image();',"Invalidate obsolete decode");
 e("q",'state.images[key]=image;return image;','state.images[key]=image;(state.imageSources||(state.imageSources={}))[key]=item.url;return image;',"Record decoded URL");
 return {q,b,edits};
}
function receipt(mode,finished=false){
 const body={scene_id:"A20.S04",pulse:1,raider_action:"strike",body_cues:["TOVAN_ATTACK"],effect_cues:["VFX_STRIKE"]};
 return {status:"ok",trace:["commit_ok","readback_ok"],snapshot:{experience:mode==="q"?"a20_full_quest":"a20_battle_lab",campaign_write:false,revision:2,scene_id:"A20.S05",stage:"COMBAT",location:"C",finished,facts:[],tovan_condition:80,hilandera_condition:70,reserve:2},event:{...body,revision:2,persisted:true,storage_receipt_valid:true,campaign_write:false,...(mode==="q"?{battle_event:body}:{})},presentation:{choices:["ATTACK","G01","HEAL"]}};
}
function setup(mode,src){
 const win={NexusA20Timing:api,addEventListener(){}},writes=[],storage=new Map();
 const local={getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v)};win.localStorage=win.sessionStorage=local;
 const doc={createElement:()=>({getContext:()=>({drawImage(){}})}),querySelector:()=>null};
 const ctx={main:{querySelector:()=>null},request:async(u,opt)=>{if(opt?.method==="POST")writes.push(u);return {result:receipt(mode)};}};
 class Img{async decode(){if(this.src==="broken")throw Error("decode failure");}}
 const token=mode==="q"?"window.NexusA20Quest={render,stop};":"window.NexusA20Battle={render,stop};";
 const exp=mode==="q"?"state,setResponse,previewScene,returnFromPreview,resume,submit,playerSheetMarkup,load,img":"state,accept";
 if(src.split(token).length!==2)throw Error("Export changed");
 // Stub DOM construction, not handlers or state transitions.
 if(mode==="q")src=src.replace("function renderGame(){","function renderGame(){return;");
 src=src.replace(token,token+"window.qa={"+exp+"};");
 Function("window","document","performance","matchMedia","localStorage","Image","setTimeout","clearTimeout","setInterval","clearInterval",src)(win,doc,{now:()=>10000},()=>({matches:false}),local,Img,()=>1,()=>{},()=>1,()=>{});
 const x=win.qa;x.state.ctx=ctx;x.state.session="qa";x.state.snapshot={...receipt(mode).snapshot,revision:1,scene_id:"A20.S04"};x.state.result={presentation:{choices:["ATTACK"]}};x.state.manifest={assets:{}};x.state.story={scenes:{}};return {...x,ctx,writes};
}
async function probe(q,b){
 const checks=[],c=(name,pass,observed)=>checks.push({name,pass:!!pass,observed}),Q=()=>setup("q",q),B=()=>setup("b",b);
 {const x=B();x.accept(receipt("b",true),{animate:true});c("Final result before end",x.state.step==="result",x.state.step);}
 {const x=B(),r=receipt("b");r.event.revision=1;x.accept(r,{animate:true});c("Invalid receipt cannot animate",x.state.resultAt===0,x.state.resultAt);}
 {const x=Q();x.setResponse(receipt("q"),false);c("Readback does not replay battle",!x.state.showResult,x.state.showResult);}
 {const x=Q();x.setResponse(receipt("q"),true);c("Fresh result can be skipped",x.state.presentationReady,x.state.presentationReady);}
 {const x=Q(),r=receipt("q");r.event.action="RETREAT";r.snapshot.stage="CHECKPOINT";delete r.event.battle_event;x.setResponse(r,false);c("Readback does not replay retreat",!x.state.motion,x.state.motion?.type);}
 {const x=Q();x.state.busy=true;x.previewScene("A20.S02");c("Preview cannot interrupt save",!x.state.preview,x.state.preview);}
 {const x=Q();x.state.showResult=true;x.previewScene("A20.S02");c("Preview cannot interrupt result",!x.state.preview,x.state.preview);}
 {const x=Q();Object.assign(x.state,{revealPhase:"full",revealSceneKey:"qa.reveal",dialogueAdvancedKey:"read"});x.previewScene("A20.S02");x.returnFromPreview();c("Preview restores reader",x.state.revealPhase==="full"&&x.state.revealSceneKey==="qa.reveal"&&x.state.dialogueAdvancedKey==="read",[x.state.revealPhase,x.state.revealSceneKey,x.state.dialogueAdvancedKey]);}
 {const x=Q();x.previewScene("A20.S02");await x.resume();c("Resume leaves preview",!x.state.preview&&!x.state.previewBackup,x.state.preview);}
 {const x=Q();x.previewScene("A20.S02");x.state.choice="ATTACK";await x.submit();c("Preview cannot POST stale action",x.writes.length===0,x.writes.length);}
 {const x=Q();x.state.choice="HEAL";await x.submit();c("Ineligible power cannot POST",x.writes.length===0,x.writes.length);}
 {const x=Q(),s={...x.state.snapshot,tovan_condition:null,hilandera_condition:null,reserve:null},m=x.playerSheetMarkup(s);c("Unknown stats not zero",m.includes("sin dato")&&!m.includes("0/100")&&m.includes("—"),{zeros:m.includes("0/100"),unknown:m.includes("sin dato"),dash:m.includes("—")});}
 {const x=Q(),m=x.playerSheetMarkup({...x.state.snapshot,tovan_condition:0,reserve:0});c("True zero preserved",m.includes("0/100")&&m.includes("<strong>0</strong>"),"zero");}
 {const x=Q();x.previewScene("A20.S05");const m=x.playerSheetMarkup(x.state.snapshot);c("Preview profile labeled nonpersisted",m.includes("no persistida")&&!m.includes("Solo muestra valores persistidos"),m.includes("Solo muestra valores persistidos"));}
 {const x=Q();let n=0;const assets=Object.fromEntries(Object.entries(pm.assets).map(([k,v])=>[k,{...v,available:true,url:"/asset/"+k}]));x.state.manifest=null;x.state.story=null;x.ctx.request=async u=>u==="/mvp/manifest"?{assets:{}}:u==="/a20/quest/text"?{scenes:{}}:(++n===1?Promise.reject(Error("temporary")):{assets});await x.load();await x.load();c("Portrait manifest recovers after outage",n===2&&!!x.state.portraits&&["tovanDialoguePortrait","edrisDialoguePortrait","fenDialoguePortrait"].every(k=>x.state.images[k]),{requests:n,decoded:Object.keys(x.state.images)});}
 {const x=Q();x.state.portraits={assets:{"tovan-dialogue-neutral-alpha-v001":{available:true,url:"/new"}}};x.state.manifest.assets.tovanDialoguePortrait={available:true,url:"/old"};await x.img("tovanDialoguePortrait");c("Decode exact displayed portrait",x.state.images.tovanDialoguePortrait?.src==="/new",x.state.images.tovanDialoguePortrait?.src);}
 return {checks,passed:checks.filter(x=>x.pass).length,total:checks.length};
}
async function main(){const q=read(Q),b=read(B),input=process.argv.includes("--preview-fix")?candidate(q,b):{q,b,edits:[]};const result=await probe(input.q,input.b);console.log(JSON.stringify({...result,edits:input.edits},null,2));if(result.passed!==result.total)process.exitCode=1;}

main().catch(e=>{console.error(e);process.exitCode=2;});
