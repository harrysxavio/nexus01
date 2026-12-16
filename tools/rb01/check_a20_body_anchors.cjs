#!/usr/bin/env node
"use strict";
// RB01 / #104: regression of body-placement math in the two real render adapters.
// No browser, game state, artwork, or runtime files are modified. Canvas is a recorder.
// Run from the repo root: node tools/rb01/check_a20_body_anchors.cjs
// --preview-fix executes a proposed correction in memory, never writes runtime.
const fs = require("node:fs");
const path = require("node:path");
const root = path.resolve(__dirname, "../..");
const read = rel => fs.readFileSync(path.join(root, rel), "utf8");
const json = rel => JSON.parse(read(rel));
const main = json("prototype/runemotion-m01/manifest-mvp-a20-v001.json");
const actions = json("prototype/runemotion-m01/manifest-mvp-a20-action-candidates-v001.json");
const quest = read("tools/nexus-studio/static/a20-quest.js");
const lab = read("tools/nexus-studio/static/a20-battle.js");

function extract(quest, lab) {
  const q = quest.split("\n").filter(x=>x.trim().startsWith("if(tovan){const a=walking?"));
  const b = lab.split("\n").filter(x=>x.trim().startsWith("if(body){actorSprite=")||x.trim().startsWith("else if(images.tovanT01){const m=a.tovanT01"));
  if(q.length!==1||b.length!==2) throw Error("Renderer shape changed; review extractor, do not silently pass.");
  return [q[0], b.join("\n")];
}

// Compute the destination anchor using the manifest pivot and the actual draw rectangle.
function audit(main, actions, qb, bb) {
  const manifest={...main,action_candidates:actions}, rows=[];
  const anchor=actions.actions.evade.anchor;
  if(JSON.stringify(anchor)!=="[104,274]"||JSON.stringify(actions.actions.defend.anchor)!=="[104,274]") throw Error("Contract anchor changed; review required");
  for(const action of ["idle","strike","defend","evade"]){
    const active=action!=="idle";
    const key={idle:"tovanT01",strike:"tovanBattleAttack",defend:"tovanDefendAction",evade:"tovanEvadeAction"}[action];
    const spec=action==="idle"||action==="strike"?main.assets[key]:actions.actions[action];
    const cell=spec.cell,pivot=spec.pivot;
    if(!cell||!pivot||!spec.sequence?.length)throw Error("Missing sprite metadata: "+action);
    for(const frame of new Set(spec.sequence)){
      const im={id:key},state={manifest,frame:0,idleStartedAt:1,images:{[key]:im}},canvas={dataset:{}};
      const out=[],c={drawImage:(...v)=>out.push(v)},actionTiming={frame};
      new Function("state","canvas","c","actionTiming","walking","actionActive","actionKey","tovan","performance","matchMedia","loopedSequenceFrame","actionMeta","let actor=null;"+qb)(state,canvas,c,actionTiming,false,active,key,im,{now:()=>1},()=>({matches:false}),()=>frame,active?spec:undefined);
      const lout=[],blit=(...v)=>lout.push(v),images={tovanT01:im},body=active?{im,frame,cell}:null;
      const now=spec.frame_durations_ms?.slice(0,spec.sequence.indexOf(frame)).reduce((x,y)=>x+y,0)||0;
      new Function("body","images","a","canvas","blit","attackCue","action","now","spec","let actorSprite;"+bb)(body,images,main.assets,canvas,blit,action==="strike",action,now,spec);
      for(const [view, calls] of [["quest",out],["lab",lout]]){
        if(calls.length!==1)throw Error("Expected exactly one body draw: "+view+" "+action);
        const v=calls[0],source=v.slice(1,5),dest=v.slice(5);
        const foot=[dest[0]+pivot[0]*dest[2]/cell[0],dest[1]+pivot[1]*dest[3]/cell[1]];
        const sourceOK=source[0]===frame*cell[0]&&source[1]===0&&source[2]===cell[0]&&source[3]===cell[1];
        rows.push({view,action,frame,source,dest,foot,sourceOK,pass:sourceOK&&foot.every((x,i)=>x===anchor[i])});
      }
    }
  }
  return rows;
}

function preview(q,b){
  // Exact known source fragments only; abort rather than patch unfamiliar code.
  const replaceOnce=(s,old,next)=>{
    if(s.split(old).length!==2)throw Error("Preview patch context changed: "+old);
    return s.replace(old,next);
  };
  q=replaceOnce(q,"(actionActive?8:6)","(104-(actionMeta?.pivot?.[0]??a.pivot?.[0]??48)*(sw>96?1:2))");
  q=replaceOnce(q,":58,scale=walking?",":(274-(actionMeta?.pivot?.[1]??a.pivot?.[1]??108)*(sw>96?1:2)),scale=walking?");
  b=replaceOnce(b,"x:8,y:58,w:192,h:224};canvas.dataset.tovanPose="+String.fromCharCode(96)+"\${attackCue?\"strike\":action}:\${body.frame}"+String.fromCharCode(96)+";blit(body.im,body.frame*body.cell[0],0,body.cell[0],body.cell[1],8,58,192,224);","x:104-spec.pivot[0]*192/body.cell[0],y:274-spec.pivot[1]*224/body.cell[1],w:192,h:224};canvas.dataset.tovanPose="+String.fromCharCode(96)+"\${attackCue?\"strike\":action}:\${body.frame}"+String.fromCharCode(96)+";blit(body.im,body.frame*body.cell[0],0,body.cell[0],body.cell[1],actorSprite.x,actorSprite.y,192,224);");
  return [q,b];
}
const [qb,bb]=extract(quest,lab);
const baseline=audit(main,actions,qb,bb);
const summary=rows=>({passed:rows.filter(r=>r.pass).length,total:rows.length,failures:rows.filter(r=>!r.pass)});
const output={scope:"draw-coordinate and atlas-cell regression only; no binary, timing, anatomy or device acceptance",baseline:summary(baseline)};
let ok=baseline.every(r=>r.pass);
if(process.argv.includes("--preview-fix")){
  const candidate=audit(main,actions,...preview(qb,bb));
  output.preview=summary(candidate);
  output.unchangedSources=baseline.every((r,i)=>JSON.stringify(r.source)===JSON.stringify(candidate[i].source)&&JSON.stringify(r.dest.slice(2))===JSON.stringify(candidate[i].dest.slice(2)));
  ok=candidate.every(r=>r.pass)&&output.unchangedSources;
}
console.log(JSON.stringify(output,null,2));
process.exitCode=ok?0:1;
