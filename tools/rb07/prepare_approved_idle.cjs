/* RB07 #79: stage exact approved idle, no live writes. */
"use strict";
function build(read,base){
 // Exact #322 contract, current server verification and optional #333 overlay.
 const Q="tools/nexus-studio/static/a20-quest.js",B="tools/nexus-studio/static/a20-battle.js",T="tools/nexus-studio/static/a20-timing.js",P="tools/nexus-studio/app.py",M="prototype/runemotion-m01/manifest-mvp-a20-v001.json",C="tools/rb08/a20-body-presentation-bindings-v001.json";
 const binding=JSON.parse(read(C)),idle=binding.idle_review,approval=idle.context_approval;
 if(approval.decision_id!==33||idle.asset.sha256!=="c2f3e88dd3968709f0f5aea92c1fe55751bff3706b12f9664778bce0b1650043")throw Error("Exact contextual approval changed");
 let q=base?.q||read(Q),b=base?.b||read(B),t=read(T),p=read(P),m=JSON.parse(read(M));const edits=[];
 function replace(src,old,next,label){if(src.split(old).length!==2)throw Error("Rebase: "+label);edits.push(label);return src.replace(old,next);}
 if(m.assets.tovanIdleV014)throw Error("Idle already registered");
 m.assets.tovanIdleV014={...idle.asset,role:"contextual idle only, decision #33; no combat action or support substitution",cell:binding.cell,pivot:binding.pivot,scale:binding.scale,sequence:idle.sequence,frame_durations_ms:idle.frame_durations_ms,cycle_ms:idle.duration_ms,context_approval:approval};
 // Server validates asset PNG bytes through existing mvp_source_path, and
 // contextual GIF bytes and exact current decision via private ledger.
 p=replace(p,'        for key in ("tovanPortraitMaster", "tovanCuriosityCandidate"):',`        idle = manifest["assets"].get("tovanIdleV014", {})
        review = idle.get("context_approval", {})
        idle["owner_perceptual_approved"] = False
        if idle.get("available") and review.get("decision_id") == 33 and self.mvp_source_path(review):
            asset_id = review.get("asset_id")
            decisions = [item for item in self.decisions(asset_id=asset_id, limit=200)
                         if item.get("artifact_sha256") == review.get("sha256")
                         and item.get("revision") == review.get("revision")]
            corrections = [item for item in self.corrections(asset_id=asset_id, limit=200)
                           if item.get("artifact_sha256") == review.get("sha256")
                           and item.get("revision") == review.get("revision")]
            latest = max(decisions, key=lambda item: (item.get("created_at", ""), item.get("id", 0)), default=None)
            correction = max(corrections, key=lambda item: (item.get("created_at", ""), item.get("id", 0)), default=None)
            idle["owner_perceptual_approved"] = bool(
                latest and latest.get("id") == review["decision_id"] and latest.get("decision") == "approved"
                and latest.get("scope") == "perceptual" and latest.get("source_path") == review.get("path")
                and (not correction or latest.get("created_at", "") > correction.get("created_at", "")))
        for key in ("tovanPortraitMaster", "tovanCuriosityCandidate"):`, "Exact live decision gate");
 // Shared pure selector accepts only known metadata + decoded bytes served
 // by the existing SHA-verifying endpoint. Fallback always remains T01.
 const helper=`  function combatIdleKey(manifest,image,eligible){
    const a=manifest?.assets?.tovanIdleV014;
    return eligible===true&&a?.available===true&&a?.owner_perceptual_approved===true&&a.sha256===${JSON.stringify(idle.asset.sha256)}&&a.path===${JSON.stringify(idle.asset.path)}&&a.context_approval?.decision_id===33&&a.context_approval?.sha256===${JSON.stringify(approval.sha256)}&&JSON.stringify(a.dimensions)==="[768,112]"&&JSON.stringify(a.cell)==="[96,112]"&&JSON.stringify(a.pivot)==="[48,108]"&&a.scale===2&&JSON.stringify(a.sequence)==="[0,1,2,3,4,5,6,7]"&&JSON.stringify(a.frame_durations_ms)==="[240,240,240,240,240,240,240,240]"&&a.cycle_ms===1920&&image?.complete===true&&image.naturalWidth===768&&image.naturalHeight===112?"tovanIdleV014":"tovanT01";
  }
`;
 t=replace(t,"  const api = { frameAt,",helper+"  const api = { combatIdleKey, frameAt,","Shared idle selector");
 q=replace(q,'"ambientSilk","tovanT01","tovanDialoguePortrait"','"ambientSilk","tovanT01","tovanIdleV014","tovanDialoguePortrait"',"Quest preload exact idle");
 q=replace(q,'walking=!!state.motion&&!!state.images.tovanWalk,tovan=walking?state.images.tovanWalk:actionActive?actionImage:state.images.tovanT01','walking=!!state.motion&&!!state.images.tovanWalk,idleKey=window.NexusA20Timing?.combatIdleKey(state.manifest,state.images.tovanIdleV014,!state.showResult&&!state.preview&&!state.unconfirmed&&!state.busy&&!state.sceneTransition&&state.mode==="decision")||"tovanT01",tovan=walking?state.images.tovanWalk:actionActive?actionImage:state.images[idleKey]',"Quest only decision idle");
 q=replace(q,'state.manifest.assets[actionKey]):state.manifest.assets.tovanT01,sw=','state.manifest.assets[actionKey]):state.manifest.assets[idleKey],sw=',"Quest exact idle metadata");
 q=replace(q,'assetKey:walking?"tovanWalk":actionActive?actionKey:"tovanT01",frame','assetKey:walking?"tovanWalk":actionActive?actionKey:idleKey,frame',"Quest actual frame identity");
 b=replace(b,'const keys=["cameraC","tovanT01","hilanderaH01"','const keys=["cameraC","tovanT01","tovanIdleV014","hilanderaH01"',"Lab preload exact idle");
 b=replace(b,'    else if(images.tovanT01){const m=a.tovanT01||{},seq=m.sequence||[0,1,2,3,2,1],delays=m.frame_durations_ms||[560,240,240,480,320,320];let t=now%delays.reduce((x,y)=>x+y,0),i=0;while(i<delays.length-1&&t>=delays[i])t-=delays[i++];actorSprite={im:images.tovanT01,assetKey:"tovanT01",frame:seq[i],cell:[96,112],x:8,y:58,w:192,h:224};canvas.dataset.tovanPose=`idle:${seq[i]}`;blit(images.tovanT01,seq[i]*96,0,96,112,8,58,192,224);}',`    else {const idleKey=timing?.combatIdleKey(state.manifest,images.tovanIdleV014,state.step==="decision"&&!state.busy)||"tovanT01",idle=images[idleKey];if(idle){const m=a[idleKey]||{},seq=m.sequence||[0,1,2,3,2,1],delays=m.frame_durations_ms||[560,240,240,480,320,320];let t=now%delays.reduce((x,y)=>x+y,0),i=0;if(!reducedMotion)while(i<delays.length-1&&t>=delays[i])t-=delays[i++];actorSprite={im:idle,assetKey:idleKey,frame:seq[i],cell:[96,112],x:8,y:58,w:192,h:224};canvas.dataset.tovanPose=\`idle:\${seq[i]}\`;blit(idle,seq[i]*96,0,96,112,8,58,192,224);}}`,"Lab decision idle and reduced motion");
 new Function(q);new Function(b);new Function(t);
 return {files:{[Q]:q,[B]:b,[T]:t,[P]:p,[M]:JSON.stringify(m,null,2)+"\n"},edits};
}
function verify(read,c){
 const Q="tools/nexus-studio/static/a20-quest.js",B="tools/nexus-studio/static/a20-battle.js",T="tools/nexus-studio/static/a20-timing.js",M="prototype/runemotion-m01/manifest-mvp-a20-v001.json";
 const get=p=>c.files[p]||read(p),source=read("tools/rb07/check_a20_presentation.cjs"),marker="function probe(labSrc,questSrc)",i=source.indexOf(marker);
 if(i<0)throw Error("Draw probe changed");
 const qa=Function("require","__dirname",source.slice(0,i)+"\nreturn {setup,makeReceipt,manifest,images,api};")(n=>n==="node:fs"?{readFileSync:get}:n==="node:path"?{resolve:()=>"",join:(_,p)=>p}:null,"");
 const checks=[],check=(name,pass,observed)=>checks.push({name,pass:!!pass,observed});
 const meta=qa.manifest.assets.tovanIdleV014,im=qa.images.tovanIdleV014;meta.available=true;meta.owner_perceptual_approved=true;
 check("Exact gate",qa.api.combatIdleKey(qa.manifest,im,true)==="tovanIdleV014",qa.api.combatIdleKey(qa.manifest,im,true));
 for(const [name,change] of [["No owner approval",m=>m.owner_perceptual_approved=false],["No bytes",m=>m.available=false],["Wrong hash",m=>m.sha256="wrong"],["Wrong pivot",m=>m.pivot=[48,110]],["Wrong review",m=>m.context_approval.sha256="wrong"],["Wrong clock",m=>m.frame_durations_ms[0]=999]]){
  const clone=JSON.parse(JSON.stringify(qa.manifest));change(clone.assets.tovanIdleV014);check(name,qa.api.combatIdleKey(clone,im,true)==="tovanT01",null);
 }
 check("Wrong decode",qa.api.combatIdleKey(qa.manifest,{...im,naturalWidth:384},true)==="tovanT01",null);
 check("Nondecision",qa.api.combatIdleKey(qa.manifest,im,false)==="tovanT01",null);
 for(const mode of ["quest","battle"]){
  const src=mode==="quest"?get(Q):get(B),x=qa.setup(mode,src);
  x.state.mode="decision";x.state.step="decision";x.state.idleStartedAt=10000;
  let draws=x.at(240).filter(c=>c.dest==="screen"&&c.id==="tovanIdleV014");
  check(mode+" exact idle drawn",draws.length===1&&JSON.stringify(draws[0].args.slice(-4))==="[8,58,192,224]",draws.map(c=>c.args));
  const z=qa.setup(mode,src,true);z.state.mode="decision";z.state.step="decision";z.state.idleStartedAt=10000;
  const frames=[0,300,1100].map(t=>z.at(t).find(c=>c.dest==="screen"&&c.id==="tovanIdleV014")?.args[0]);check(mode+" reduced motion static",frames.every(x=>x===0),frames);
  const rec=qa.makeReceipt(mode);
  if(mode==="quest")x.win.__qa.setResponse(rec,true);else x.win.__qa.accept(rec,{animate:true});
  draws=x.at(300).filter(c=>c.dest==="screen");check(mode+" confirmed strike not replaced",draws.some(c=>c.id==="tovanBattleAttack")&&!draws.some(c=>c.id==="tovanIdleV014"),draws.map(c=>c.id));
  const no=qa.setup(mode,src);no.state.mode="decision";no.state.step="decision";meta.owner_perceptual_approved=false;
  draws=no.at(240).filter(c=>c.dest==="screen");check(mode+" fallback T01",draws.some(c=>c.id==="tovanT01")&&!draws.some(c=>c.id==="tovanIdleV014"),draws.map(c=>c.id));meta.owner_perceptual_approved=true;
 }
 return {checks,passed:checks.filter(x=>x.pass).length,total:checks.length};
}
async function main(){const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto");const root=path.resolve(process.argv[2]||"."),out=path.resolve(process.argv[3]||"");if(!process.argv[3]||out===root||out.startsWith(root+path.sep)||fs.existsSync(out)&&fs.readdirSync(out).length)throw Error("Use empty staging directory outside checkout");const read=p=>fs.readFileSync(path.join(root,p),"utf8");const prior=require(path.join(root,"tools/rb07/prepare_a20_integration.cjs")).build(read),pt=await prior.verify();if(Object.values(pt).some(t=>t.passed!==t.total))throw Error("Prior #333 failed");const c=build(read,prior.after),v=verify(read,c);if(v.passed!==v.total)throw Error("Idle QA failed");c.files["tools/nexus-studio/static/app.css"]=prior.after.css;const report={schema:"rb07-idle-integration-v001",tests:v,previous:pt,edits:[...prior.edits,...c.edits],files:{}};const hash=s=>crypto.createHash("sha256").update(s).digest("hex");for(const [p,s] of Object.entries(c.files)){const dest=path.join(out,p);fs.mkdirSync(path.dirname(dest),{recursive:true});fs.writeFileSync(dest,s);report.files[p]={before:hash(read(p)),after:hash(s),bytes:Buffer.byteLength(s)};}fs.writeFileSync(path.join(out,"rb07-idle-integration-report.json"),JSON.stringify(report,null,2)+"\n");console.log(JSON.stringify({idle:v.passed,previous:Object.values(pt).map(t=>t.passed),files:Object.keys(c.files)},null,2));}
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1;});module.exports={build,verify};
