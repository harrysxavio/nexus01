/* RB07 #105/#106: run against candidate #328 source checkout:
 * node tools/rb07/check_fxp04_exact_geometry.cjs /path/to/checkout [--preview-fix]
 * Synthetic draw descriptors, real helper and manifests. No live canvas, no
 * game writes, no installation. --preview-fix changes source in memory only. */
"use strict";
const fs=require("node:fs"),path=require("node:path");
const root=process.argv[2]&&!process.argv[2].startsWith("--")?path.resolve(process.argv[2]):path.resolve(__dirname,"../..");
const read=p=>fs.readFileSync(path.join(root,p),"utf8");
const load=s=>{const m={exports:{}};Function("module",s)(m);return m.exports;};
const timing=load(read("tools/nexus-studio/static/a20-timing.js"));
let src=read("tools/nexus-studio/static/a20-hit-response.js");
if(process.argv.includes("--preview-fix")){
 const old="if(!t||!enemy||JSON.stringify(clip.pivot)";
 const next='if(!t||!enemy||JSON.stringify(t.source)!=="[192,0,192,224]"||JSON.stringify(t.dest)!=="[8,54,192,224]"||enemy.source[2]!==224||enemy.source[3]!==192||enemy.dest[2]!==224||enemy.dest[3]!==192||JSON.stringify(fx.pivot)!=="[96,56]"||a.cameraC?.available!==true||!a.cameraC?.url||JSON.stringify(clip.pivot)';
 // The exact guard may already have landed via RB04; do not apply it twice.
 if(src.includes(next)){ /* Already integrated: exercise the real helper unchanged. */ }
 else if(src.split(old).length===2)src=src.replace(old,next);
 else throw Error("Rebase candidate to new FXP04 code");
}
const hit=load(src);
if(!hit.strikeMotionFrame)throw Error("Use source checkout containing FXP04 #328");
const m=JSON.parse(read("prototype/runemotion-m01/manifest-mvp-a20-v001.json"));
m.action_candidates=JSON.parse(read("prototype/runemotion-m01/manifest-mvp-a20-action-candidates-v001.json"));
const im={};
for(const [k,v] of Object.entries({...m.assets,...m.action_candidates.assets})){v.available=true;v.url="/qa/"+k;im[k]={naturalWidth:v.dimensions[0],naturalHeight:v.dimensions[1]};}
const b={raider_action:"strike",tovan_attack:"golpe_desarmado",body_cues:["TOVAN_ATTACK"],effect_cues:["VFX_STRIKE"],persisted:true,storage_receipt_valid:true,campaign_write:false,revision:2};
const receipt={status:"ok",trace:["commit_ok","readback_ok"],snapshot:{experience:"a20_battle_lab",revision:2},event:b};
// Enemy can move; only fix actual source cell and scale, not its x coordinate.
const cases=[["exact",()=>{},true],["wrong source cell",d=>d.tovan.cell=[96,112],false],["wrong destination scale",d=>Object.assign(d.tovan,{x:56,y:164,w:96,h:112}),false],["wrong effect pivot",(d,m)=>m.assets.fxStrikeMotion.pivot=[0,0],false],["camera unavailable",(d,m)=>m.assets.cameraC.available=false,false],["wrong enemy geometry",d=>Object.assign(d.hilandera,{x:0,y:0,w:112,h:96}),false]];
const checks=cases.map(([name,mutate,expected])=>{const m2=JSON.parse(JSON.stringify(m)),d={tovan:{assetKey:"tovanBattleAttack",image:im.tovanBattleAttack,frame:1,cell:[192,224],x:8,y:54,w:192,h:224},hilandera:{assetKey:"hilanderaK0",image:im.hilanderaK0,frame:0,cell:[224,192],x:182,y:80,w:224,h:192}};mutate(d,m2);const got=!!hit.strikeMotionFrame(timing,receipt,m2,380,false,d,im.fxStrikeMotion);return {name,expected,got,pass:got===expected};});
console.log(JSON.stringify({checks,passed:checks.filter(c=>c.pass).length,total:checks.length},null,2));
if(checks.some(c=>!c.pass))process.exitCode=1;
