"use strict";
/* RB07 candidate: native combat controls and final authored page. */
function applyQuestWatch(q,css){
 // All changes confined to presentation, preserve engine choices and story.
 const edits=[];
 function edit(old,next,label){if(q.split(old).length!==2)throw Error("Quest Watch rebase: "+label);q=q.replace(old,next);edits.push(label);}
 edit("  function choicesMarkup(){",'  function combatReadKey(s){return JSON.stringify([state.session,s?.revision,s?.scene_id,s?.text_id]);}\n  function combatReadingPending(s,stage,lastPage,revealCard){return !!s&&stage==="COMBAT"&&!state.preview&&!state.showResult&&!state.unconfirmed&&!revealCard&&lastPage&&possible().length>0&&state.combatReadKey!==combatReadKey(s);}\n  function choicesMarkup(){',"Read gate per confirmed revision");
 edit('state.choicePage=Math.min(state.choicePage,lastPage);const visible=','state.choicePage=Math.max(0,Math.min(state.choicePage||0,lastPage));const visible=',"Clamp choice page");
 edit('disabled=state.busy||!!state.sceneTransition;return','disabled=state.busy||!!state.sceneTransition,combat=state.snapshot?.stage==="COMBAT";if(combat&&!visible.includes(state.choice))state.choice=null;return',"No stale hidden selection");
 edit('escape(window.NexusA20Timing?.guideActionLabel(a,names[a])||names[a])','combat?escape(names[a])+(Number.isFinite(window.NexusA20Timing?.guideCost?.(a))?\'<span class="a20-action-cost"> \'+window.NexusA20Timing.guideCost(a)+\' reserva\'+(window.NexusA20Timing.guideCost(a)===1?\'\':\'s\')+\'</span>\':\'\'):escape(window.NexusA20Timing?.guideActionLabel(a,names[a])||names[a])',"Two-line skill cost");
 edit('state.choicePage<lastPage?"Más opciones":"Opciones anteriores"','combat?"Más "+(state.choicePage+1)+"/"+(lastPage+1):state.choicePage<lastPage?"Más opciones":"Opciones anteriores"',"Compact navigation");
 // Profile skill selection remains; paging can reach all legal choices.
 edit('skillPage>=0&&state.snapshot?.stage==="COMBAT"?','skillPage>=0&&!combat&&state.snapshot?.stage==="COMBAT"?',"Remove redundant combat shortcut");
 edit('dialoguePause=!!dialogue&&lastPage&&!state.showResult&&possible().length>0,focusCue=','dialoguePause=!!dialogue&&lastPage&&!state.showResult&&possible().length>0,combatReadPending=combatReadingPending(s,stage,lastPage,revealCard),focusCue=',"Read final page before choice");
 edit('    else if(dialoguePause){}','    else if(dialoguePause||combatReadPending){}',"No buttons over final page");
 edit('!dialoguePause&&lastPage&&stage!=="END"','!dialoguePause&&!combatReadPending&&lastPage&&stage!=="END"',"Actual decision only after reading");
 edit('((parts.length&&!lastPage)||dialoguePause);state.mode=mode;','((parts.length&&!lastPage)||dialoguePause||combatReadPending);state.mode=mode;',"Allow tap or keyboard on final page");
 edit('else if(dialoguePause)state.dialogueAdvancedKey=dialogueKey;else return;renderGame();','else if(dialoguePause||combatReadPending){if(dialoguePause)state.dialogueAdvancedKey=dialogueKey;if(combatReadPending)state.combatReadKey=combatReadKey(s);}else return;renderGame();',"Acknowledge without posting");
 edit('const storyPanel=revealCard?', 'const nativeCombat=decisionScreen&&stage==="COMBAT"&&!state.preview;const storyPanel=revealCard?', "Scope native choice mode");
 edit('data-mode="${mode}" data-stage="${escape(stage)}"','data-mode="${mode}" data-stage="${escape(stage)}" data-native-combat="${nativeCombat}"',"Native mode attribute");
 edit('${portraitLayout?`<div class="a20-dialogue-layer','${portraitLayout&&!nativeCombat?`<div class="a20-dialogue-layer',"No portrait over battle body");
 edit('if(state.session)localStorage.setItem(savedKey,state.session);','if(animate||before?.revision!==state.snapshot?.revision||before?.scene_id!==state.snapshot?.scene_id)state.combatReadKey=null;if(state.session)localStorage.setItem(savedKey,state.session);',"Reset reading on fresh result");
 edit('state.choice?`<button class="a20-primary" data-a20-confirm ${state.busy?"disabled":""}>${state.busy?"Guardando…":`Confirmar sugerencia · ${escape(names[state.choice])}`}</button>`:""','(state.choice||stage==="COMBAT")?`<button class="a20-primary" data-a20-confirm aria-label="${state.choice?escape("Confirmar "+names[state.choice]):"Elige acción"}" ${state.busy||!state.choice?"disabled":""}>${state.busy?"Guardando…":stage==="COMBAT"?"Confirmar":`Confirmar sugerencia · ${escape(names[state.choice])}`}</button>`:""',"Fixed confirm slot");
 edit('canvas.dataset.portraitReplacesBody=String(!!portraitLayout?.actors?.some','canvas.dataset.portraitReplacesBody=String(!nativeCombat&&!!portraitLayout?.actors?.some',"Body stays visible");
 // Hint is noninteractive; the canvas already has keyboard activation.
 edit('${parts.length>1&&!state.showResult?`<small>${state.page+1} / ${parts.length}</small>`:""}','${parts.length>1&&!state.showResult?`<small>${state.page+1} / ${parts.length}${combatReadPending?" · Toca para decidir":""}</small>`:combatReadPending?\'<small>Toca para decidir</small>\':""}',"Explicit final read hint");
 const sel='.a20-device[data-native-combat="true"]';
 css+="\n/* RB07 native decision controls: separate authored reading from choice. */\n"+[
 sel+"{container-type:inline-size;border:0;outline:1px solid #b89a5e;outline-offset:-1px}",
 sel+" .a20-story-panel{position:absolute;left:5.853659%;right:5.853659%;top:57.768924%;bottom:4.780876%;padding:0;border:0;box-shadow:none;background:none;overflow:visible}",
 sel+" .a20-story-panel>h2,"+sel+" .a20-story-panel>p:not(.a20-error),"+sel+" .a20-story-panel>small,"+sel+" .a20-suggestion-label{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}",
 sel+" .a20-control-stack{position:relative;display:block;height:100%;max-height:none;overflow:visible;margin:0}",
 sel+" .a20-options{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));grid-template-rows:repeat(2,minmax(0,1fr));gap:2.926829cqw;height:100%;margin:0}",
 sel+" .a20-choice,"+sel+" [data-a20-page],"+sel+" [data-a20-confirm]{box-sizing:border-box;min-height:0;min-width:0;height:100%;padding:4px 6px;font:700 clamp(18px,6.829268cqw,28px)/1.08 system-ui;overflow-wrap:anywhere}",
 sel+" .a20-choice{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px}",
 sel+" .a20-choice:has(.a20-action-cost){font-size:clamp(18px,6.097561cqw,25px)}",
 sel+" .a20-action-cost{display:block;font:600 clamp(16px,5.853659cqw,24px)/1.05 system-ui}",
 sel+" [data-a20-page]{grid-column:1;grid-row:2}",
 sel+" [data-a20-confirm]{position:absolute;right:0;bottom:0;width:calc((100% - 2.926829cqw)/2);height:calc((100% - 2.926829cqw)/2)}",
 sel+" .a20-error{position:absolute;bottom:100%;left:0;right:0;background:#251c1a;color:#fff4df;padding:6px;z-index:8}"
 ].join("\n")+"\n";
 new Function(q);return {q,css,edits};
}
module.exports={applyQuestWatch};
