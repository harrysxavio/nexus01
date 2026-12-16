/* RB07 Watch-First lab paging candidate. Run: node tools/rb07/check_watch_lab_pages.cjs [--preview-fix].
 * Actual adapter control code; DOM simulated, CSS math only. No writes to runtime. */
"use strict";
const fs=require("node:fs"),path=require("node:path");
const read=p=>fs.readFileSync(path.resolve(__dirname,"../..",p),"utf8");
function candidate(src,css){
 // Keep a single page state in the actual laboratory adapter; no resolver changes.
 function replace(old,next){if(src.split(old).length!==2)throw Error("Rebase needed: "+old);src=src.replace(old,next);}
 replace("choice:null,busy:false,step:","choice:null,choicePage:0,busy:false,step:");
 replace('state.message="";state.choice=null;','state.message="";state.choice=null;state.choicePage=0;');
 replace('const shell=document.querySelector(".battle-screen");if(!shell)return;','const shell=state.ctx?.main?.querySelector(".battle-screen");if(!shell)return;shell.dataset.step=state.step;');
 const start=src.indexOf("    if(actions){const choices="),end=src.indexOf('\n    shell.querySelector(".battle-error")',start);
 if(start<0||end<0)throw Error("Choice block changed");
 const newBlock=function renderChoices(){
  if(actions){
   const choices=(state.result?.presentation?.choices||[]).filter(x=>LABEL[x]);
   const pages=Math.max(1,Math.ceil(choices.length/2));
   state.choicePage=Math.max(0,Math.min(state.choicePage||0,pages-1));
   const visible=choices.slice(state.choicePage*2,state.choicePage*2+2);
   if(!visible.includes(state.choice))state.choice=null;
   actions.innerHTML=visible.map(x=>'<button type="button" class="battle-action'+(state.choice===x?' selected':'')+'" data-battle-choice="'+x+'" '+(state.busy?"disabled":"")+'>'+escape(window.NexusA20Timing?.guideActionLabel(x,LABEL[x])||LABEL[x])+'</button>').join("")+(pages>1?'<button type="button" class="battle-page" data-battle-page="1" '+(state.busy?"disabled":"")+'>Más '+(state.choicePage+1)+'/'+pages+'</button>':"");
   actions.hidden=state.step!=="decision";
   actions.querySelectorAll("[data-battle-choice]").forEach(button=>button.addEventListener("click",()=>{if(state.busy||state.step!=="decision")return;state.choice=button.dataset.battleChoice;paintControls();}));
   actions.querySelector("[data-battle-page]")?.addEventListener("click",()=>{if(state.busy||state.step!=="decision")return;state.choicePage=(state.choicePage+1)%pages;state.choice=null;paintControls();});
  }
 };
 const body=newBlock.toString().slice(newBlock.toString().indexOf("{")+1,newBlock.toString().lastIndexOf("}"));
 src=src.slice(0,start)+body+src.slice(end);
 const tick=String.fromCharCode(96);
 replace('confirm.textContent=state.busy?"Resolviendo…":'+tick+'Confirmar · ${LABEL[state.choice]||"elige acción"}'+tick+';','confirm.textContent=state.busy?"Guardando…":"Confirmar";confirm.setAttribute("aria-label",state.choice?"Confirmar "+LABEL[state.choice]:"Elige acción");');
 // The native contract protects y50..278. Percentage positions scale with preview.
 const s=".battle-screen[data-step=decision]";
 const add=[
 s+"{container-type:inline-size}",
 s+" .battle-actions-panel{position:absolute;left:5.853659%;right:5.853659%;top:57.768924%;bottom:4.780876%;min-height:0;padding:0;border:0;background:none;box-shadow:none}",
 s+" .battle-prompt{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}",
 s+" .battle-action-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));grid-template-rows:repeat(2,minmax(0,1fr));gap:2.926829cqw;height:100%;margin:0}",
 s+" .battle-action,"+s+" .battle-page,"+s+" .battle-confirm:not([data-battle-next]){box-sizing:border-box;min-height:0;min-width:0;height:100%;padding:4px 6px;font:700 clamp(18px,6.829268cqw,28px)/1.08 system-ui;overflow-wrap:anywhere}",
 s+" .battle-page{grid-column:1;grid-row:2;border:1px solid #beaa72;border-radius:9px;background:#212b29;color:#fff3d6}",
 s+" .battle-confirm:not([data-battle-next]){position:absolute;right:0;bottom:0;width:calc((100% - 2.926829cqw)/2);height:calc((100% - 2.926829cqw)/2)}",
 s+" .battle-error:empty{display:none}",
 s+" .battle-error:not(:empty){position:absolute;bottom:100%;left:0;right:0;z-index:8;background:#251c1a;color:#fff4df;padding:6px}"
 ].join("\n");
 return {src,css:css+"\n/* RB07 native decision candidate */\n"+add+"\n"};
}
function probe(src,css,ux){
 const checks=[],check=(name,pass,observed)=>checks.push({name,pass:!!pass,observed});
 function create(choices){
  const handlers={},nodes={};
  function node(){return {innerHTML:"",textContent:"",hidden:false,disabled:false,dataset:{},setAttribute(){},querySelectorAll(){return [...this.innerHTML.matchAll(/data-battle-choice="([^"]+)"/g)].map(m=>({dataset:{battleChoice:m[1]},addEventListener:(n,f)=>handlers[m[1]]=f}));},querySelector(s){if(s==="[data-battle-page]"&&this.innerHTML.includes("data-battle-page"))return {addEventListener:(n,f)=>handlers.page=f};return null;}};}
  const shell=node();shell.querySelector=k=>nodes[k]||(nodes[k]=node());
  const doc={querySelector:()=>shell},win={addEventListener(){}},token="window.NexusA20Battle={render,stop};";
  Function("window","document",src.replace(token,token+"window.qa={state,paintControls};"))(win,doc);
  const x=win.qa;Object.assign(x.state,{step:"decision",ctx:{main:{querySelector:()=>shell}},snapshot:{scene_id:"A20.S04",pulse:1,reserve:3},result:{presentation:{choices}},choicePage:0});
  x.paintControls();return {...x,handlers,nodes,shell};
 }
 const actions=["ATTACK","EVADE","DEFEND","OBSERVE","G01","HEAL","RETREAT"],x=create(actions),grid=x.nodes[".battle-action-grid"],seen=new Set(),pages=[];let clear=true;
 for(let i=0;i<4;i++){
  const ids=[...grid.innerHTML.matchAll(/data-battle-choice="([^"]+)"/g)].map(m=>m[1]);pages.push(ids);ids.forEach(k=>seen.add(k));
  x.handlers[ids[0]]?.();
  if(x.handlers.page){x.handlers.page();clear=clear&&x.state.choice===null;}else clear=false;
 }
 check("Two choices maximum per page",pages.every(p=>p.length<=2),pages);
 check("All 7 server-offered actions reachable",seen.size===7,[...seen]);
 check("Changing page clears selection",clear,clear);
 const y=create(["DEFEND"]);check("Never invent a power",y.nodes[".battle-action-grid"].innerHTML.includes('data-battle-choice="DEFEND"')&&!y.nodes[".battle-action-grid"].innerHTML.includes("G01"),y.nodes[".battle-action-grid"].innerHTML);
 x.state.busy=true;const old=x.state.choicePage;x.handlers.page?.();check("Busy blocks paging",old===x.state.choicePage,old);
 const zones=ux.layouts.decision_combat.zones.filter(z=>z.kind==="control");
 check("Contract 88px controls, 12px gaps",zones.every(z=>z.rect[2]-z.rect[0]>=88&&z.rect[3]-z.rect[1]>=88)&&zones.every((z,i)=>zones.slice(i+1).every(w=>Math.max(w.rect[0]-z.rect[2],z.rect[0]-w.rect[2],w.rect[1]-z.rect[3],z.rect[1]-w.rect[3])>=12)),zones);
 check("Candidate CSS maps contract rectangle",css.includes("top:57.768924%;bottom:4.780876%")&&css.includes("gap:2.926829cqw"),"Native geometry formula; no raster");
 return {checks,passed:checks.filter(c=>c.pass).length,total:checks.length};
}
let src=read("tools/nexus-studio/static/a20-battle.js"),css=read("tools/nexus-studio/static/app.css");
const ux=JSON.parse(read("design/ux/watch-first-v001.json"));
if(process.argv.includes("--preview-fix"))({src,css}=candidate(src,css));
const result=probe(src,css,ux);console.log(JSON.stringify(result,null,2));if(result.passed!==result.total)process.exitCode=1;