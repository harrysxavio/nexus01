// RB03 author-side regression. No writes to runtime, campaign or Studio.
// Run: node tools/rb03/a20_narrative_closure_check.cjs [--preview-fix]
// Baseline expected red until RB11 integrates; preview is not a deployment.
// Inputs observed: a20-quest.js b075eb3def819572dcde54fe0ecd393cc0c4bd96; manuscript defc32cb347affdcb800d1492ea61e343183ccf9; contract c943e51f75a74510117c350b558ab026535f649b.
const fs=require("node:fs"), path=require("node:path");
const root=path.resolve(__dirname,"../..");
const read=p=>fs.readFileSync(path.join(root,p),"utf8");
function audit(js,manuscript,contract,preview){
 // Extract the same authored scene sections used by app.py, for the selected cases.
 const scenes={}, matches=[...manuscript.matchAll(/^## (A20\.(?:S\d{2}[A-Z]?|END)) · .*?$/gm)];
 for(let i=0;i<matches.length;i++){
   const m=matches[i], sec=manuscript.slice(m.index+m[0].length,matches[i+1]?.index??manuscript.length);
   const body=sec.match(/\*\*Manuscrito(?: de entrada| con Fen)?:?\*\*:?(.*)/s);
   if(!body)continue;
   scenes[m[1]]=body[1].split(/\n\*\*(?:Control|Elecciones|Ramas|Sin Fen):?\*\*/)[0].trim().replaceAll("[R]","Tovan");
   if(m[1]==="A20.S06")scenes["A20.S06.withoutFen"]=sec.match(/\*\*Sin Fen:?\*\*\s*(.*?)(?=\n\*\*Control:?\*\*|$)/s)?.[1].split(/\nA\. /)[0].trim().replaceAll("[R]","Tovan");
 }
 const sub=(from,to)=>{const a=js.indexOf(from),b=js.indexOf(to,a+from.length);if(a<0||b<=a)throw Error("Adapter boundary changed; review before running");return js.slice(a,b);};
 let src=sub("  function cueProof","  function draw(canvas)")+sub("  function paragraphs","  function sceneTitle");
 // Preview is a narrow author-side proposal; no runtime or repository source is written.
 function selectClosure(s,text,scenes){
   const raw=scenes[s.scene_id]||"", facts=new Set(s.facts||[]);
   const fenVisible=s.fen_status==="localized"&&s.fen_visible_at_R===true;
   const fenAudible=s.fen_status==="localized"&&(s.fen_alive_audible===true||facts.has("a20_fen_audible_confirmed"));
   const outside=s.location==="E", safeFen=outside&&s.fen_status==="safe"&&facts.has("a20_fen_safe");
   switch(s.scene_id){
     case "A20.S03":
       // Localization is not line-of-sight. Remove the complete conditional sentence, never only the quote.
       return fenVisible?raw.replace("Fen, si localizado, estaba en una repisa lateral.","Fen estaba en una repisa lateral."):raw.replace(/Fen, si localizado, estaba en una repisa lateral\. «—¡Cuidado!», gritó\./g,"");
     case "A20.S06":
       // Apply after combat scene selection; do not resurrect gated dialogue.
       return fenAudible?raw:scenes["A20.S06.withoutFen"]||"";
     case "A20.S09A":
       // Current reducer has no proof of Edris's presence at reunion. Keep authored silence, not an invented meeting.
       return raw.split(/\n\s*\n/)[0];
     case "A20.S09B":
       if(s.ending!=="driven_off")return "";
       // C is not proven exterior; keep the authored account without claiming return.
       return outside?raw.split(/\nSi Edris presente/)[0]+"\n\nTovan conservó el estado de la criatura para comunicarlo más adelante.\n\n—Se ha apartado. No significa que no vaya a volver.":"Tovan conservó el estado de la criatura para comunicarlo más adelante.";
     case "A20.S09C":{
       if(!outside||s.ending!=="escaped")return "";
       const first=raw.split(/\nSi Fen llegó:/)[0];
       const fen=raw.match(/\nSi Fen llegó:\s*(.*?)(?=\nSi no:|$)/s);
       return safeFen?[first,fen?.[1]].filter(Boolean).join("\n\n"):first;
     }
     case "A20.S09D":{
       if(s.ending==="defer")return raw.match(/«(La abertura seguía allí[^»]+)»/)?.[1]||"";
       let selected=raw.split("; si Edris presente")[0]+".";
       if(["retreat_checkpoint","withdrawn_checkpoint","survived_checkpoint"].includes(s.battle?.outcome)){
         const stopped=raw.match(/Si combate interrumpido:\s*«([^»]+)»/);
         if(stopped)selected+="\n\n"+stopped[1];
       }
       return selected;
     }
     default:return text;
   }
 }
 if(preview){
   const anchor="    const measure=document.createElement(\"canvas\").getContext(\"2d\");";
   if(!src.includes("text=selectClosure(s,text,state.story.scenes)")){
     if(src.split(anchor).length!==2)throw Error("Pagination anchor changed");
     src=src.replace(anchor,"    text=selectClosure(s,text,state.story.scenes);\n"+anchor);
   }
   if(!src.includes('predicate==="fen_audible_confirmed"')){
     const cueAnchor='if(predicate==="fen_visible_at_R")return s?.fen_visible_at_R===true;return false;';
     if(src.split(cueAnchor).length!==2)throw Error("Cue proof anchor changed");
     src=src.replace(cueAnchor,`if(predicate==="fen_visible_at_R")return s?.fen_visible_at_R===true;if(predicate==="fen_audible_confirmed")return s?.fen_alive_audible===true||facts.has("a20_fen_audible_confirmed");if(predicate==="boss_driven_off_confirmed")return s?.ending==="driven_off";if(predicate==="safe_position_confirmed")return s?.location==="E";if(predicate==="escape_completed_confirmed")return s?.ending==="escaped"&&s?.location==="E";if(predicate==="fen_safe_at_E")return s?.location==="E"&&s?.fen_status==="safe"&&facts.has("a20_fen_safe");return false;`);
   }
 }
 const state={story:{scenes,dialogue_cues:contract.avanza_197_dialogue_cues},portraits:{assets:{}},showResult:false};
 const doc={createElement:()=>({getContext:()=>({measureText:t=>({width:t.length*8})})})};
 const win={innerWidth:442};
 const run=new Function("state","document","window","selectClosure",src+";return {paragraphs,dialogueFor}")(state,doc,win,selectClosure);
 const base={location:"C",fen_status:"unknown",facts:[],stage:"ENDING",campaign_write:false};
 const tests=[
   {id:"S03-no-visible-Fen",s:{scene_id:"A20.S03",stage:"REVEAL",fen_status:"localized",facts:["a20_fen_contact"]},yes:["Tovan vio primero las patas"],no:["Fen estaba","«»"]},
   {id:"S03-explicit-visible-Fen",s:{scene_id:"A20.S03",stage:"REVEAL",fen_status:"localized",fen_visible_at_R:true},yes:["Fen estaba en una repisa lateral","—¡Cuidado!"],speaker:"Fen"},
   {id:"S06-no-audible-Fen",s:{scene_id:"A20.S06",stage:"COMBAT",fen_status:"localized",battle:{scene_id:"A20.S06"}},yes:["Una de las telas cedió"],no:["¡Por aquí!","Su voz","el explorador"]},
   {id:"S06-explicit-audible-Fen",s:{scene_id:"A20.S06",stage:"COMBAT",fen_status:"localized",fen_alive_audible:true,battle:{scene_id:"A20.S06"}},yes:["—¡Por aquí! —llamó Fen."],speaker:"Fen"},
   {id:"S09A-rescue-pending-in-C",s:{scene_id:"A20.S09A",stage:"RESCUE",fen_status:"localized",ending:"boss_defeated"},yes:["La cámara quedó en silencio"],no:["Edris","Si Fen","«»"]},
   {id:"S09A-rescued-without-Edris-proof",s:{scene_id:"A20.S09A",location:"E",fen_status:"safe",facts:["a20_fen_safe"],ending:"boss_defeated"},yes:["La cámara quedó en silencio"],no:["Edris","Si Fen","«»"]},
   {id:"S09B-not-returned",s:{scene_id:"A20.S09B",ending:"driven_off"},yes:["Tovan conservó el estado"],no:["último lugar seguro","—Se ha apartado"]},
   {id:"S09B-confirmed-return",s:{scene_id:"A20.S09B",location:"E",ending:"driven_off"},yes:["—Se ha apartado. No significa que no vaya a volver."],speaker:"Tovan",no:["Si Edris"]},
   {id:"S09C-escape-without-NPC-proof",s:{scene_id:"A20.S09C",location:"E",ending:"escaped"},yes:["Tovan volvió a respirar el aire del bosque"],no:["Edris","Fen","«»","solo si"]},
   {id:"S09D-retreat",s:{scene_id:"A20.S09D",location:"E",ending:"retreat",battle:{outcome:"retreat_checkpoint"}},yes:["El polvo aún se desprendía"],no:["Si no entró","Si combate interrumpido","Si derrota","se los señaló","atención autorizadas"]},
   {id:"S09D-defer",s:{scene_id:"A20.S09D",location:"E",ending:"defer"},yes:["La abertura seguía allí"],no:["Edris","Si no entró","Si derrota"]}
 ];
 // Both simulated viewport widths exercise actual pagination logic, not real font metrics.
 const results=[];
 for(const width of [292,442]){
   win.innerWidth=width;
   for(const t of tests){
     state.snapshot={...base,...t.s};const pages=run.paragraphs(),text=pages.join(" ");
     const missing=(t.yes||[]).filter(q=>!text.includes(q)),leak=(t.no||[]).filter(q=>text.includes(q));
     const speakers=pages.map(p=>run.dialogueFor(state.snapshot,p)?.speaker).filter(Boolean);
     // Selector needs full paragraph before pagination; test exact full text independently of fragmentation.
     const fullSpeaker=run.dialogueFor(state.snapshot,text)?.speaker;
     const speakerOK=!t.speaker||speakers.includes(t.speaker)||fullSpeaker===t.speaker;
     results.push({id:t.id,width,pass:!missing.length&&!leak.length&&speakerOK,missing,leak,speakerOK});
   }
 }
 return results;
}
const results=audit(read("tools/nexus-studio/static/a20-quest.js"),read("docs/adventures/RB03/RB-A20-reina-hilos-negros.md"),JSON.parse(read("docs/adventures/RB03/A01_A20_INTERACCIONES_PROGRESION_V001.json")),process.argv.includes("--preview-fix"));
console.log(JSON.stringify({passed:results.filter(r=>r.pass).length,total:results.length,results},null,2));
process.exitCode=results.every(r=>r.pass)?0:1;
