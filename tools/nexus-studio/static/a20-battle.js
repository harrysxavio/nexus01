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
    // Keep complete body actions on screen long enough to read on the native watch-sized stage.
    const presenting=state.step==="result"&&state.resultAt>0&&timing?.freshCombat?.(state.result),authoredCues=presenting?(event.body_cues||[]):[],cues=elapsed<1800?authoredCues:[],fx=presenting&&elapsed<2000?(event.effect_cues||[]):[];
    const playAtlas=(key,cell,grid,delays,duration,rect,opacity=1)=>{const im=images[key];if(!im||!state.resultAt||elapsed>duration)return;let t=Math.max(0,elapsed),frame=0;while(frame<delays.length-1&&t>=delays[frame])t-=delays[frame++];const col=frame%grid[0],row=Math.floor(frame/grid[0]);blit(im,col*cell[0],row*cell[1],cell[0],cell[1],...rect,opacity);};
    const depth=state.manifest?.g01_depth,depthBinding=depth?.binding||{},g01Elapsed=reducedMotion?Math.min(900,Math.max(0,state.healDuration/2)):elapsed,g01Active=presenting&&g01Elapsed>=0&&g01Elapsed<(a.g01?.duration_ms||1790)&&window.NexusA20Timing?.confirmedGuide?.(state.result,"G01")&&depth?.state==="candidate_verified"&&images.g01;
    if(g01Active){const cell=depthBinding.effect_cell||[160,160],origin=depthBinding.origin_at_current_anchor||[4,93],scale=Number(depthBinding.effect_scale||1.25),delays=depthBinding.timing?.effect_frame_delays_ms||a.g01?.frame_durations_ms||Array(18).fill(100),clip=depthBinding.viewport_xyxy_exclusive||[24,50,386,278];let t=g01Elapsed,frame=0;while(frame<delays.length-1&&t>=delays[frame])t-=delays[frame++];ctx.save();ctx.beginPath();ctx.rect(clip[0],clip[1],clip[2]-clip[0],clip[3]-clip[1]);ctx.clip();blit(images.g01,(frame%6)*cell[0],Math.floor(frame/6)*cell[1],cell[0],cell[1],origin[0],origin[1],cell[0]*scale,cell[1]*scale);ctx.restore();}
    // G02 uses the common verified reference phase; no duplicate draw.
    const authoredEnemy=a.hilanderaBattleSequenceV002,enemyTiming=window.NexusA20Timing?.frameAt?.(authoredEnemy?.sequence,authoredEnemy?.frame_durations_ms,elapsed),authoredAvailable=!!images.hilanderaBattleSequenceV002&&!!enemyTiming;
    const enemyAttacking=cues.includes("HILANDERA_ATTACK")&&!authoredAvailable&&elapsed<850&&images.hilanderaBattleLunge;let enemySprite;
    if(cues.includes("HILANDERA_ATTACK")&&authoredAvailable&&!enemyTiming.done){enemySprite={im:images.hilanderaBattleSequenceV002,assetKey:"hilanderaBattleSequenceV002",frame:enemyTiming.frame,cell:[224,192],x:182,y:80};blit(enemySprite.im,enemySprite.frame*224,0,224,192,182,80,224,192);}
    else if(enemyAttacking&&elapsed<110&&images.hilanderaH01){enemySprite={im:images.hilanderaH01,assetKey:"hilanderaH01",frame:1,cell:[224,192],x:182,y:80};blit(enemySprite.im,224,0,224,192,182,80,224,192);}
    else if(enemyAttacking&&elapsed<520){const advance=elapsed<320?Math.max(0,Math.min(1,(elapsed-110)/210)):1-Math.max(0,Math.min(1,(elapsed-320)/200)),smooth=advance*advance*(3-2*advance),x=182-52*smooth;enemySprite={im:images.hilanderaBattleLunge,assetKey:"hilanderaBattleLunge",frame:0,cell:[224,192],x,y:80};blit(enemySprite.im,0,0,224,192,x,80,224,192);}
    else if(enemyAttacking&&images.hilanderaH01){enemySprite={im:images.hilanderaH01,assetKey:"hilanderaH01",frame:2,cell:[224,192],x:182,y:80};blit(enemySprite.im,448,0,224,192,182,80,224,192);}
    else if(images.hilanderaH01){const m=a.hilanderaH01||{},seq=m.sequence||[0,1,2,1],delays=m.frame_durations_ms||[720,360,560,360];let t=now%delays.reduce((x,y)=>x+y,0),i=0;while(i<delays.length-1&&t>=delays[i])t-=delays[i++];enemySprite={im:images.hilanderaH01,assetKey:"hilanderaH01",frame:seq[i],cell:[224,192],x:182,y:80};blit(enemySprite.im,enemySprite.frame*224,0,224,192,182,80,224,192);}
    else{enemySprite={im:images.hilanderaK0,assetKey:"hilanderaK0",frame:0,cell:[224,192],x:182,y:80};blit(enemySprite.im,0,0,224,192,182,80,224,192);}
    let body=null;const action=presenting?event.raider_action:null;
    // Use the same manifest-driven authored timing as the full quest renderer.
    const attackCue=authoredCues.includes("TOVAN_ATTACK"),spec=action==="strike"&&attackCue?a.tovanBattleAttack:state.manifest?.action_candidates?.actions?.[action];
    const key=action==="strike"?"tovanBattleAttack":spec?.asset,im=key?state.images.get(key)?.value:null;
    const pose=reducedMotion?window.NexusA20Timing?.representativeActionFrame?.(action,spec?.sequence):window.NexusA20Timing?.frameAt?.(spec?.sequence,spec?.frame_durations_ms,elapsed);
    if(im&&spec&&pose&&!pose.done)body={im,frame:pose.frame,cell:spec.cell||[192,224]};
    let actorSprite;
    if(body){actorSprite={im:body.im,assetKey:spec.asset||"tovanBattleAttack",frame:body.frame,cell:body.cell,x:104-(spec.pivot?.[0]??48)*192/body.cell[0],y:274-(spec.pivot?.[1]??108)*224/body.cell[1],w:192,h:224};canvas.dataset.tovanPose=`${attackCue?"strike":action}:${body.frame}`;blit(body.im,body.frame*body.cell[0],0,body.cell[0],body.cell[1],actorSprite.x,actorSprite.y,192,224);}
    else {const idleKey=timing?.combatIdleKey?.(state.manifest,images.tovanIdleV014,state.step==="decision"&&!state.busy)||"tovanT01",idle=images[idleKey];if(idle){const m=a[idleKey]||{},seq=m.sequence||[0,1,2,3,2,1],delays=m.frame_durations_ms||[560,240,240,480,320,320];let t=now%delays.reduce((x,y)=>x+y,0),i=0;if(!reducedMotion)while(i<delays.length-1&&t>=delays[i])t-=delays[i++];actorSprite={im:idle,assetKey:idleKey,frame:seq[i],cell:[96,112],x:8,y:58,w:192,h:224};canvas.dataset.tovanPose=`idle:${seq[i]}`;blit(idle,seq[i]*96,0,96,112,8,58,192,224);}}
    if(g01Active&&images.front&&actorSprite){
      const buffers=state.g01Buffers||(state.g01Buffers={front:document.createElement("canvas"),mask:document.createElement("canvas")});
      const fc=buffers.front,mc=buffers.mask;fc.width=mc.width=410;fc.height=mc.height=502;const f=fc.getContext("2d"),m=mc.getContext("2d"),cell=depthBinding.effect_cell||[160,160],origin=depthBinding.origin_at_current_anchor||[4,93],scale=Number(depthBinding.effect_scale||1.25),clip=depthBinding.viewport_xyxy_exclusive||[24,50,386,278];
      let t=g01Elapsed,frame=0;const delays=depthBinding.timing?.effect_frame_delays_ms||a.g01?.frame_durations_ms||Array(18).fill(100);while(frame<delays.length-1&&t>=delays[frame])t-=delays[frame++];
      f.imageSmoothingEnabled=false;f.save();f.beginPath();f.rect(clip[0],clip[1],clip[2]-clip[0],clip[3]-clip[1]);f.clip();f.drawImage(images.front,(frame%6)*cell[0],Math.floor(frame/6)*cell[1],cell[0],cell[1],origin[0],origin[1],cell[0]*scale,cell[1]*scale);f.restore();
      m.clearRect(0,0,410,502);m.imageSmoothingEnabled=false;m.drawImage(actorSprite.im,actorSprite.frame*actorSprite.cell[0],0,actorSprite.cell[0],actorSprite.cell[1],actorSprite.x,actorSprite.y,actorSprite.w,actorSprite.h);
      m.globalCompositeOperation="destination-in";const head=m.createLinearGradient(0,actorSprite.y+88,0,actorSprite.y+100);head.addColorStop(0,"rgba(255,255,255,0)");head.addColorStop(1,"rgba(255,255,255,1)");m.fillStyle=head;m.fillRect(0,0,410,502);
      m.globalCompositeOperation="destination-out";if(enemySprite?.im)m.drawImage(enemySprite.im,enemySprite.frame*enemySprite.cell[0],0,enemySprite.cell[0],enemySprite.cell[1],enemySprite.x,enemySprite.y,enemySprite.cell[0],enemySprite.cell[1]);m.globalCompositeOperation="source-over";f.globalCompositeOperation="destination-in";f.drawImage(mc,0,0);f.globalCompositeOperation="source-over";ctx.drawImage(fc,0,0);
    }
    // Same authored phase windows as the full quest. Never replay a saved flash.
    const impactTiming=window.NexusA20Timing,impactReduced=matchMedia("(prefers-reduced-motion: reduce)").matches;
    const hit=window.RB04HitResponse;
    canvas.dataset.strikeMotion=String(!!(presenting&&hit?.paintStrikeMotion?.(ctx,timing,state.result,state.manifest,elapsed,impactReduced,{tovan:actorSprite,hilandera:enemySprite},images.fxStrikeMotion,state.strikeCache||(state.strikeCache={}),()=>document.createElement("canvas"),images.cameraC)));
    canvas.dataset.hitReceivers=presenting&&hit?hit.paintCombatResponses(ctx,timing,state.result,state.manifest,elapsed,impactReduced,{tovan:actorSprite,hilandera:enemySprite},state.hitCache||(state.hitCache={}),()=>document.createElement("canvas")).join(","):"";
    if(!hit&&images.a20BattleImpact&&state.resultAt){
      if(impactTiming?.impactPhase?.(state.result,"tovan",a.tovanBattleAttack,elapsed,!!images.tovanBattleAttack,impactReduced))blit(images.a20BattleImpact,0,0,128,128,224,128,112,112,.8);
      if(impactTiming?.impactPhase?.(state.result,"hilandera",authoredEnemy,elapsed,authoredAvailable,impactReduced))blit(images.a20BattleImpact,0,0,128,128,42,132,112,112,.78);
    }
    }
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
