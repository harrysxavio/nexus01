/* RB07 full staged integration candidate. No runtime writes.
 * Usage: node tools/rb07/prepare_a20_integration.cjs <checkout> <empty-output-directory>
 * Consumes exact reviewed #312/#314 transforms, adds gallery and safety fixes.
 * RB11 applies staged files after hash check, real browser and Store acceptance.
 */
"use strict";
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto");
const Q="tools/nexus-studio/static/a20-quest.js",B="tools/nexus-studio/static/a20-battle.js",C="tools/nexus-studio/static/app.css";
function build(read){
 function defs(p,marker){const code=read(p),idx=code.indexOf(marker);if(idx<0)throw Error("Checker changed: "+p);return Function("require","__dirname",code.slice(0,idx)+"\nreturn {candidate,probe};")(n=>n==="node:fs"?{readFileSync:p=>read(p)}:n==="node:path"?{resolve:(...p)=>p.at(-1)}:require(n),"");}
 const qc=defs("tools/rb07/check_a20_interaction_boundaries.cjs","async function main("),bc=defs("tools/rb07/check_watch_lab_pages.cjs",'\nlet src=read("tools/nexus-studio/static/a20-battle.js")'),before={q:read(Q),b:read(B),css:read(C)},questAlready=before.q.includes("state.busy||state.unconfirmed||state.sceneTransition||state.showResult")&&before.q.includes("state.imageSources")&&before.q.includes("state.revealPhase=saved.revealPhase"),stage=questAlready?{q:before.q,b:before.b,edits:[]}:qc.candidate(before.q,before.b),labAlready=stage.b.includes("data-battle-page")&&before.css.includes("top:57.768924%;bottom:4.780876%"),lab=labAlready?{src:stage.b,css:before.css}:bc.candidate(stage.b,before.css);
 let q=stage.q,b=lab.src,css=lab.css,edits=stage.edits.slice();if(questAlready)edits.push("Retain already integrated quest #312");if(labAlready)edits.push("Retain already integrated lab #314");
 function e(which,old,next,label){const s=which==="q"?q:b,count=s.split(old).length-1;if(s.includes(next)){edits.push("Already applied: "+label);return;}if(count===1){if(which==="q")q=s.replace(old,next);else b=s.replace(old,next);edits.push(label);return;}throw Error("Rebase: "+label);}
 // RB02 #311: fade-in and settled body use one exact G registration.
 e("q",'if(entryToGallery&&state.images.sceneE&&state.images.sceneG&&state.images.tovanWalk){','if(entryToGallery&&state.images.sceneE&&state.images.sceneG&&state.images.tovanWalk&&state.images.tovanT01){',"Gallery requires arrival pose");
 e("q",'c.drawImage(state.images.sceneG,0,0,410,502);drawWalk(walkMs-1,226,417,fade);','c.drawImage(state.images.sceneG,0,0,410,502);const idle=state.manifest.assets.tovanT01,ic=idle.cell||[96,112],ip=idle.pivot||[48,108],is=1.25;c.drawImage(state.images.tovanT01,0,0,ic[0],ic[1],210-ip[0]*is,300-ip[1]*is,ic[0]*is,ic[1]*is);',"Arrival uses G floor");
 e("q",'x=s.location==="G"?109:110,y=s.location==="G"?36:65;c.drawImage(state.images.tovanT01,frame*sw,0,sw,sh,x,y,192,224);','scale=s.location==="G"?1.25:2,x=s.location==="G"?210-(a.pivot?.[0]??48)*scale:110,y=s.location==="G"?300-(a.pivot?.[1]??108)*scale:65;c.drawImage(state.images.tovanT01,frame*sw,0,sw,sh,x,y,sw*scale,sh*scale);',"Settled G matches arrival");
 e("q",'if(state.showResult){state.effectStartedAt=performance.now();state.frame=0;}state.motion=','if(state.showResult){state.effectStartedAt=performance.now();state.frame=0;}else{state.effectStartedAt=0;}if(!animate)state.sceneTransition=null;state.motion=',"Clear stale presentation");
 e("q",'    ctx.main.querySelector("[data-a20-resume]")?.addEventListener("click",resume);\n    const diag=','    const diag=',"Remove duplicate resume handler");
 e("b",'if(state.busy||!state.choice||state.step!=="decision")return;','if(state.busy||!state.choice||state.step!=="decision"||!state.result?.presentation?.choices?.includes(state.choice))return;',"Lab rejects stale choice");
 // New action controls start y290; move meters to existing upper HUD lane.
 const oldMeters='bar(12,289,176,snap.tovan_condition||0,"#75c89c","Tovan");bar(222,289,176,snap.hilandera_condition||0,"#d96762","Hilandera");';
 const recoveredMeters='bar(12,52,176,snap.tovan_condition||0,"#75c89c",`Tovan · ${snap.tovan_condition??0}`);bar(222,52,176,snap.hilandera_condition||0,"#d96762",`Hilandera · ${snap.hilandera_condition??0}`);';
 if(b.includes(oldMeters))e("b",oldMeters,'bar(12,52,176,snap.tovan_condition||0,"#75c89c","Tovan");bar(222,52,176,snap.hilandera_condition||0,"#d96762","Hilandera");',"Lab meters outside action zone");
 else if(b.includes(recoveredMeters)){edits.push("Retain live PR #347 meters and health values above the action dock");}
 else throw Error("Rebase: lab meters are neither overlapped nor verified in the top lane");
 // Chromium fixture found subpixel 87.66px buttons and long HEAL label overflow.
 // Draw the frame outline inside the screen without consuming the native area.
 const originalLabel="escape(window.NexusA20Timing?.guideActionLabel(x,LABEL[x])||LABEL[x])";
 const separatedLabel="escape(LABEL[x])+(Number.isFinite(window.NexusA20Timing?.guideCost?.(x))?'<span class=\"battle-action-cost\"> '+window.NexusA20Timing.guideCost(x)+' reserva'+(window.NexusA20Timing.guideCost(x)===1?'':'s')+'</span>':'')";
 e("b",originalLabel,separatedLabel,"Preserve full skill labels and render real cost on a separate line");
 const labCss=".battle-screen[data-step=decision]{border:0;outline:1px solid #67583d;outline-offset:-1px}\n"+
 ".battle-screen[data-step=decision] .battle-action{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px}\n"+
 ".battle-screen[data-step=decision] .battle-action:has(.battle-action-cost){font-size:clamp(18px,6.097561cqw,25px)}\n"+
 ".battle-screen[data-step=decision] .battle-action-cost{display:block;font:600 clamp(16px,5.853659cqw,24px)/1.05 system-ui}";
 if(!css.includes(labCss)){css+="\n"+labCss+"\n";edits.push("Restore actual 175x88 native control geometry and prevent HEAL overflow");}
 const questWatch={exports:{}};Function("module",read("tools/rb07/quest_watch_candidate.cjs"))(questWatch);const native=questWatch.exports.applyQuestWatch(q,css);q=native.q;css=native.css;edits.push(...native.edits);const timing={exports:{}};Function("module",read("tools/nexus-studio/static/a20-timing.js"))(timing);
 new Function(q);new Function(b);
 return {before,after:{q,b,css},edits,verify:async()=>({quest:await qc.probe(q,b),lab:bc.probe(b,css,JSON.parse(read("design/ux/watch-first-v001.json"))),questWatch:questWatch.exports.probeQuestWatch(q,timing.exports)})};
}
async function main(){
 const root=path.resolve(process.argv[2]||"."),out=path.resolve(process.argv[3]||"");
 if(!process.argv[3]||out===root||out.startsWith(root+path.sep))throw Error("Output must be outside checkout");
 if(fs.existsSync(out)&&fs.readdirSync(out).length)throw Error("Output must be empty");
 const read=p=>fs.readFileSync(path.join(root,p),"utf8"),c=build(read),tests=await c.verify();
 if(tests.quest.passed!==tests.quest.total||tests.lab.passed!==tests.lab.total||tests.questWatch.passed!==tests.questWatch.total)throw Error("Candidate QA failed");
 const sha=x=>crypto.createHash("sha256").update(x).digest("hex"),files={};
 for(const [key,p] of [["q",Q],["b",B],["css",C]]){
  const dest=path.join(out,p);fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,c.after[key]);files[p]={base_sha256:sha(c.before[key]),candidate_sha256:sha(c.after[key]),bytes:Buffer.byteLength(c.after[key])};
 }
 const report={schema:"rb07-a20-staged-integration-v001",status:"candidate_not_deployed",files,edits:c.edits,tests,limits:"Mock DOM/requests. Gallery anchor candidate #311. Verify real browser and store and source hashes before applying. Never copy over changed source."};
 fs.writeFileSync(path.join(out,"rb07-integration-report.json"),JSON.stringify(report,null,2)+"\n");console.log(JSON.stringify(report,null,2));
}
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1;});
module.exports={build};
