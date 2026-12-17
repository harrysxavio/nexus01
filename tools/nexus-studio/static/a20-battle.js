/* Visual adapter for the existing RM09 A20 battle lab. It contains no rules. */
(() => {
  "use strict";
  const LABEL={ATTACK:"Atacar",EVADE:"Esquivar",DEFEND:"Defender",OBSERVE:"Observar",G01:"Barrera",HEAL:"Hilo de vida",RETREAT:"Retirarse"};
  const PHASE={"A20.S04":"Embestida","A20.S05":"Barrido de hilos","A20.S06":"Zarpazo lateral","A20.S07":"Golpe a la columna","A20.S08":"Embestida final"};
  const state={session:null,snapshot:null,result:null,manifest:null,images:new Map(),choice:null,choicePage:0,busy:false,step:"",message:"",epoch:0,timer:null,resultAt:0,ctx:null};
  const escape=value=>String(value??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  function stop(){state.epoch++;if(state.timer){clearTimeout(state.timer);state.timer=null;}}
  function accept(data,{animate=false}={}){
    const r=data?.result||data;
    if(!r?.snapshot||r.snapshot.experience!=="a20_battle_lab"||r.snapshot.campaign_write!==false||!r.trace?.includes("readback_ok"))throw new Error("El motor no confirmó lectura del estado del combate.");
    state.result=r;state.snapshot=r.snapshot;state.message="";state.choice=null;state.choicePage=0;
    const fresh=animate===true&&window.NexusA20Timing?.freshCombat?.(r)===true;
    state.step=fresh?"result":r.snapshot.finished?"finished":"decision";
    state.resultAt=fresh?performance.now():0;
    state.healOffset=state.resultAt?(window.NexusA20Timing?.healOffset?.(r,state.manifest,key=>state.images.get(key)?.value,matchMedia("(prefers-reduced-motion: reduce)").matches)||0):0;
    state.healDuration=fresh?(window.NexusA20Timing?.battlePresentationDuration?.(r,state.manifest,state.healOffset)||0):0;
    if(state.healOffset)state.step="result";
  }
  async function imageFor(key){
    if(state.images.has(key)){const cached=state.images.get(key);return cached.pending||Promise.resolve(cached.value||null);}
    const asset=state.manifest?.assets?.[key]||state.manifest?.action_candidates?.assets?.[key]||state.manifest?.g01_depth?.artifacts?.[key];if(!asset?.available||!asset.url)return null;
    const image=new Image();image.src=asset.url;const pending=image.decode().then(()=>{state.images.set(key,{value:image});return image;}).catch(()=>{state.images.delete(key);return null;});state.images.set(key,{pending});return pending;
  }
  async function start(){
    if(state.busy)return;state.busy=true;state.message="";paintControls();
    try{const d=await state.ctx.request("/battle/start",{method:"POST",body:JSON.stringify({})});if(d.result?.status!=="ok"||d.result.snapshot?.revision!==0)throw new Error("No se confirmó el inicio.");state.session=d.session_id;localStorage.setItem("nexusStudio.a20battle.session",d.session_id);accept(d);await render(state.ctx);}
    catch(e){state.message=e.message||"No se pudo iniciar el combate.";state.step="unconfirmed";paintControls();}
    finally{state.busy=false;paintControls();}
  }
  async function resume(){
    const saved=localStorage.getItem("nexusStudio.a20battle.session");if(!saved)return false;
    const d=await state.ctx.request(`/battle/sessions/${encodeURIComponent(saved)}`);if(d.result?.status==="rejected")throw new Error("La partida guardada no pasó la verificación.");state.session=saved;accept(d);return true;
  }
  function draw(canvas,epoch){
    const ctx=canvas?.getContext("2d");if(!ctx||epoch!==state.epoch||state.ctx?.isCurrent()===false)return;
    const a=state.manifest?.assets||{},event=state.result?.event||{},snap=state.snapshot||{},now=performance.now(),reducedMotion=matchMedia("(prefers-reduced-motion: reduce)").matches,rawElapsed=state.resultAt&&state.step!=="decision"?now-state.resultAt:1e9,elapsed=rawElapsed-(state.healOffset||0);
    const img=key=>{const promise=state.images.get(key);return promise?.value||null;};
    const images={};for(const key of ["cameraC","tovanT01","hilanderaH01","hilanderaK0","tovanBattleAttack","hilanderaBattleLunge","a20BattleImpact","g01","g02Heal","front"])images[key]=null;
    // Cached decode promises are read without awaiting in the frame loop.
    for(const [key,cached] of state.images){if(cached?.value)images[key]=cached.value;}
    ctx.clearRect(0,0,410,502);ctx.imageSmoothingEnabled=false;const blit=(im,sx,sy,sw,sh,x,y,w,h,alpha=1)=>{if(!im?.complete||!im.naturalWidth)return;ctx.globalAlpha=alpha;ctx.drawImage(im,sx,sy,sw,sh,x,y,w,h);ctx.globalAlpha=1;};
    blit(images.cameraC,0,0,410,502,0,0,410,502);
    const timing=window.NexusA20Timing,healFrame=timing?.healFrame?.(state.healOffset,rawElapsed)??-1;
    canvas.dataset.hitReceivers="";canvas.dataset.threatMarker="false";canvas.dataset.strikeMotion="false";canvas.dataset.g02HealActive=String(healFrame>=0);canvas.dataset.g02DepthMode=healFrame>=0?"reference-sequential":"off";
    if(healFrame>=0){state.healBuffers=timing.healBuffers(state.healBuffers,()=>document.createElement("canvas"));timing.paintHealReference(ctx,healFrame,key=>images[key],state.healBuffers);canvas.dataset.tovanPose="support";}
    else {
      const shared=window.NexusA20CombatPresentation,liveElapsed=state.step==="result"?Math.max(0,elapsed):1e9,effectElapsed=reducedMotion?Math.min(900,Math.max(0,state.healDuration/2)):elapsed;
      const rendered=shared?.render(ctx,{result:state.result,presenting:state.step==="result"&&state.resultAt>0,snapshot:snap,manifest:state.manifest,images:state.images,elapsed:liveElapsed,effectElapsed,idleElapsed:now,reducedMotion,decision:state.step==="decision"&&!state.busy,session:state.session,threatClock:state.threatClock||(state.threatClock={}),g01Buffers:state.g01Buffers||(state.g01Buffers={front:document.createElement("canvas"),mask:document.createElement("canvas")}),hitCache:state.hitCache||(state.hitCache={}),strikeCache:state.strikeCache||(state.strikeCache={})});
      canvas.dataset.tovanPose=rendered?.actor?.action||"idle";canvas.dataset.enemyAction=rendered?.enemy?.action||"idle";canvas.dataset.g01Active=String(!!rendered?.guide?.active);canvas.dataset.g01Front=String(!!rendered?.guide?.front);canvas.dataset.strikeMotion=String(!!rendered?.strikeMotion);canvas.dataset.hitReceivers=(rendered?.receivers||[]).join(",");
    }
    canvas.dataset.threatMarker=String(!!window.NexusA20CombatPresentation?.paintHudAndThreat?.(ctx,{snapshot:snap,result:state.result,images:state.images,manifest:state.manifest,session:state.session,threatClock:state.threatClock||(state.threatClock={}),decision:state.step==="decision"&&!state.busy,now,reducedMotion}));
    if(state.step==="result"){const next=state.ctx?.main?.querySelector("[data-battle-next]");if(next){next.disabled=false;next.textContent=state.healDuration&&rawElapsed<state.healDuration?"Omitir animación":"Continuar";}}
    const bar=(x,y,w,v,color,label)=>{ctx.fillStyle="#0a1114dd";ctx.fillRect(x,y,w,30);ctx.fillStyle="#fff4df";ctx.font="bold 12px system-ui";ctx.fillText(label,x+8,y+12);ctx.fillStyle="#283536";ctx.fillRect(x+8,y+18,w-16,6);ctx.fillStyle=color;ctx.fillRect(x+8,y+18,(w-16)*Math.max(0,Math.min(1,v/100)),6);};/* Keep both health meters above the actors and outside the decision dock, as in A20 quest. */bar(12,52,176,snap.tovan_condition||0,"#75c89c",`Tovan · ${snap.tovan_condition??0}`);bar(222,52,176,snap.hilandera_condition||0,"#d96762",`Hilandera · ${snap.hilandera_condition??0}`);
    const marker=timing?.threatFrame?.(state.result,state.step==="decision"&&!state.busy,state.session,state.threatClock||(state.threatClock={}),now,reducedMotion);
    canvas.dataset.threatMarker=String(!!timing?.paintThreatMarker?.(ctx,images.fxThreatWarning,a.fxThreatWarning,marker));
    state.timer=setTimeout(()=>{state.timer=null;draw(canvas,epoch);},80);
  }
  function dismissResult(){if(state.step!=="result")return false;state.step=state.snapshot?.finished?"finished":"decision";state.choice=null;state.resultAt=0;state.healOffset=0;state.healDuration=0;return true;}
  function paintControls(){
    const shell=state.ctx?.main?.querySelector(".battle-screen");if(!shell)return;shell.dataset.step=state.step;const s=state.snapshot||{},event=state.result?.event||{},shownScene=state.step==="result"?event.scene_id:s.scene_id,shownPulse=state.step==="result"?event.pulse:s.pulse,phase=PHASE[shownScene]||"Encuentro",top=shell.querySelector(".battle-topline"),prompt=shell.querySelector(".battle-prompt"),actions=shell.querySelector(".battle-action-grid"),confirm=shell.querySelector(".battle-confirm"),result=shell.querySelector(".battle-result"),end=shell.querySelector(".battle-end");
    if(top)top.innerHTML=`<span>PULSO ${Math.min(shownPulse||1,5)} / 5</span><b>${escape(phase)}</b><small>Reserva ${Number(s.reserve||0)}</small>`;
    if(prompt)prompt.textContent=state.step==="result"?"Resultado del pulso":state.step==="finished"?"Encuentro terminado":state.step==="unconfirmed"?(state.message||"El estado todavía no está confirmado."):`La Hilandera prepara ${state.result?.presentation?.phase?.enemy_attack||phase.toLowerCase()}. ¿Qué sugieres?`;

  if(actions){
   const choices=(state.result?.presentation?.choices||[]).filter(x=>LABEL[x]);
   const pages=Math.max(1,Math.ceil(choices.length/2));
   state.choicePage=Math.max(0,Math.min(state.choicePage||0,pages-1));
   const visible=choices.slice(state.choicePage*2,state.choicePage*2+2);
   if(!visible.includes(state.choice))state.choice=null;
   actions.innerHTML=visible.map(x=>'<button type="button" class="battle-action'+(state.choice===x?' selected':'')+'" data-battle-choice="'+x+'" '+(state.busy?"disabled":"")+'>'+escape(LABEL[x])+(Number.isFinite(window.NexusA20Timing?.guideCost?.(x))?'<span class="battle-action-cost"> '+window.NexusA20Timing.guideCost(x)+' reserva'+(window.NexusA20Timing.guideCost(x)===1?'':'s')+'</span>':'')+'</button>').join("")+(pages>1?'<button type="button" class="battle-page" data-battle-page="1" '+(state.busy?"disabled":"")+'>Más '+(state.choicePage+1)+'/'+pages+'</button>':"");
   actions.hidden=state.step!=="decision";
   actions.querySelectorAll("[data-battle-choice]").forEach(button=>button.addEventListener("click",()=>{if(state.busy||state.step!=="decision")return;state.choice=button.dataset.battleChoice;paintControls();}));
   actions.querySelector("[data-battle-page]")?.addEventListener("click",()=>{if(state.busy||state.step!=="decision")return;state.choicePage=(state.choicePage+1)%pages;state.choice=null;paintControls();});
  }

    shell.querySelector(".battle-error").textContent=state.message||"";
    if(confirm){confirm.hidden=state.step!=="decision";confirm.disabled=!state.choice||state.busy;confirm.textContent=state.busy?"Guardando…":"Confirmar";confirm.setAttribute("aria-label",state.choice?"Confirmar "+LABEL[state.choice]:"Elige acción");}
    if(result){result.hidden=state.step!=="result";const text=result.querySelector("span");if(text)text.textContent=window.NexusA20Timing?.combatResultSummary?.(state.result)||event.narrative||"Pulso guardado.";}if(end){end.hidden=!(state.step==="finished"||state.step==="unconfirmed");const title=end.querySelector("strong"),text=end.querySelector("span");if(title)title.textContent=s.outcome==="victory_test"?"Victoria de prueba":state.step==="unconfirmed"?"Partida sin confirmar":"Combate cerrado";if(text)text.textContent=s.outcome==="victory_test"?"La Hilandera ha caído.":state.message||"Estado guardado en el checkpoint.";const resume=end.querySelector("[data-battle-resume]");if(resume)resume.hidden=state.step!=="unconfirmed";}
  }
  async function submit(){if(state.busy||!state.choice||state.step!=="decision"||!state.result?.presentation?.choices?.includes(state.choice))return;state.busy=true;paintControls();const choice=state.choice,revision=state.snapshot.revision,session=state.session;try{const d=await state.ctx.request(`/battle/sessions/${encodeURIComponent(session)}/act`,{method:"POST",body:JSON.stringify({action:choice,expected_revision:revision})}),r=d.result;if(!["ok","replay"].includes(r?.status)||!r.trace?.includes("readback_ok")||(r.status==="ok"&&!r.trace?.includes("commit_ok"))||r.event?.persisted!==true||r.event?.storage_receipt_valid!==true||r.event?.campaign_write!==false||r.snapshot?.revision!==revision+1)throw new Error("El pulso no quedó confirmado por RM09.");accept(d,{animate:r.status==="ok"});paintControls();}
    catch(e){state.message=`Sin confirmación: ${e.message||"error de guardado"}`;state.step="unconfirmed";paintControls();}finally{state.busy=false;paintControls();}}
  async function render(ctx){stop();state.ctx=ctx;const epoch=state.epoch;ctx.renderNav?.();try{if(!state.manifest){const d=await ctx.request("/mvp/manifest");state.manifest=d;if(!d.assets?.cameraC?.available||!d.assets?.tovanBattleAttack?.available||!d.assets?.hilanderaBattleLunge?.available)throw new Error("Faltan recursos fijados del combate en el espejo privado.");}if(!state.snapshot){if(!await resume()){const d=await ctx.request("/battle/start",{method:"POST",body:JSON.stringify({})});if(d.result?.status!=="ok"||d.result.snapshot?.revision!==0)throw new Error("Inicio de combate no confirmado.");state.session=d.session_id;localStorage.setItem("nexusStudio.a20battle.session",d.session_id);accept(d);}}
      if(epoch!==state.epoch||ctx.isCurrent?.()===false)return;const s=state.snapshot||{},phase=PHASE[s.scene_id]||"Encuentro";ctx.main.innerHTML=`${ctx.pageHead("Batalla · La reina de los hilos negros","Prototipo de combate multipulso · reglas de laboratorio")}
        <section class="battle-shell"><div class="battle-screen" aria-label="Pantalla de combate 410 por 502"><canvas id="a20-battle-canvas" width="410" height="502" aria-label="Tovan y la Hilandera en Cámara C"></canvas>
          <div class="battle-topline"><span>PULSO ${Math.min(s.pulse||1,5)} / 5</span><b>${escape(phase)}</b><small>Reserva ${Number(s.reserve||0)}</small></div>
          <div class="battle-actions-panel"><div class="battle-prompt">${escape(state.message||`La Hilandera prepara ${state.result?.presentation?.phase?.enemy_attack||phase.toLowerCase()}. ¿Qué sugieres?`)}</div><div class="battle-error" role="status"></div>
            <div class="battle-action-grid"></div><button type="button" class="battle-confirm">Confirmar acción</button>
            <div class="battle-result" hidden><span>${escape(state.result?.event?.narrative||"Pulso guardado.")}</span><button type="button" class="battle-confirm" data-battle-next>Continuar</button></div>
            <div class="battle-end" hidden><strong>${s.outcome==="victory_test"?"Victoria de prueba":"Combate cerrado"}</strong><span>${s.outcome==="victory_test"?"La Hilandera ha caído.":escape(state.message||"Estado guardado en el checkpoint.")}</span><button type="button" class="battle-confirm" data-battle-resume hidden>Reanudar guardado</button><button type="button" class="battle-confirm" data-battle-new>Jugar de nuevo</button><button type="button" class="battle-return" data-battle-home>Volver al inicio</button></div>
          </div></div><div class="battle-footer"><span>El Guía sugiere · Tovan conserva su autonomía</span><div class="battle-footer-actions"><button type="button" class="button small" data-battle-new>Reiniciar prueba</button><button class="button ghost" data-battle-feedback>Enviar observación</button></div></div></section>`;
      const keys=["cameraC","tovanT01","tovanIdleV014","hilanderaH01","hilanderaK0","tovanBattleAttack","hilanderaBattleLunge","hilanderaBattleSequenceV002","a20BattleImpact","g01","g02Heal","g02HealFront","g02ReferenceTovan","fxThreatWarning","fxStrikeMotion","front"];for(let i=0;i<keys.length;i+=3)await Promise.all(keys.slice(i,i+3).map(key=>imageFor(key)));for(const key of Object.keys(state.manifest.action_candidates?.assets||{})){const asset=state.manifest.action_candidates.assets[key];if(!asset.available||state.images.has(key))continue;const image=new Image();image.src=asset.url;try{const promise=image.decode().then(()=>{state.images.set(key,{value:image});return image;});state.images.set(key,{pending:promise});await promise;}catch{}}
      if(epoch!==state.epoch||ctx.isCurrent?.()===false)return;const canvas=document.getElementById("a20-battle-canvas");if(canvas)draw(canvas,epoch);paintControls();ctx.main.querySelector(".battle-confirm:not([data-battle-next]):not([data-battle-new]):not([data-battle-resume])")?.addEventListener("click",submit);ctx.main.querySelector("[data-battle-next]")?.addEventListener("click",()=>{if(dismissResult())paintControls();});ctx.main.querySelector("[data-battle-resume]")?.addEventListener("click",async()=>{try{await resume();state.message="";await render(ctx);}catch(e){state.message=e.message||"No se pudo reanudar.";state.step="unconfirmed";paintControls();}});ctx.main.querySelectorAll("[data-battle-new]").forEach(button=>button.addEventListener("click",async()=>{state.session=null;state.snapshot=null;state.result=null;state.step="";state.message="";localStorage.removeItem("nexusStudio.a20battle.session");await render(ctx);}));ctx.main.querySelector("[data-battle-home]")?.addEventListener("click",()=>ctx.navigate("dashboard"));ctx.main.querySelector("[data-battle-feedback]")?.addEventListener("click",async()=>{try{const build=await ctx.request("/build");const value=window.prompt("¿Qué observaste en este combate?","");if(value?.trim())await ctx.request("/corrections",{method:"POST",body:JSON.stringify({request_type:"general",category:"gameplay",value:`${value.trim()}\n\nContexto Studio: combate A20; sesión ${state.session}; escena ${state.snapshot?.scene_id}; pulso ${state.snapshot?.pulse}; build ${build.build_id}.`})});}catch(e){state.message=e.message;paintControls();}});
    }catch(e){if(epoch!==state.epoch||ctx.isCurrent?.()===false)return;ctx.main.innerHTML=`${ctx.pageHead("Batalla no disponible","")}<section class="surface pad"><p>${escape(e.message||"No se pudo recuperar el combate.")}</p><button class="button primary" data-battle-retry>Reintentar</button><button class="button" data-battle-home>Volver al inicio</button></section>`;ctx.main.querySelector("[data-battle-retry]")?.addEventListener("click",()=>{state.snapshot=null;state.session=null;render(ctx);});ctx.main.querySelector("[data-battle-home]")?.addEventListener("click",()=>ctx.navigate("dashboard"));}}
  window.NexusA20Battle={render,stop};
})();
