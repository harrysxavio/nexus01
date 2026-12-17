const assert = require("node:assert/strict");
const { test } = require("node:test");
const fs = require("node:fs");
const path = require("node:path");
const { frameAt, presentsTransientBattle, battlePresentationDuration, representativeActionFrame } = require("../../tools/nexus-studio/static/a20-timing.js");

const root = path.resolve(__dirname, "../..");
const combatPresentationSource = fs.readFileSync(path.join(root, "tools/nexus-studio/static/a20-combat-presentation.js"), "utf8");
function installCombatPresentation(win, document) { Function("window", "document", combatPresentationSource)(win, document); }
const battleManifest = JSON.parse(fs.readFileSync(path.join(root, "prototype/runemotion-m01/manifest-mvp-a20-v001.json"), "utf8"));
const actionManifest = JSON.parse(fs.readFileSync(path.join(root, "prototype/runemotion-m01/manifest-mvp-a20-action-candidates-v001.json"), "utf8"));

test("Tovan strike follows the atlas-authored anticipation, action and recovery timing", () => {
  const { sequence, frame_durations_ms } = battleManifest.assets.tovanBattleAttack;
  assert.deepEqual([0, 259, 260, 959, 960, 1459, 1460].map(t => frameAt(sequence, frame_durations_ms, t)), [
    { frame: 0, index: 0, done: false, duration: 1460 },
    { frame: 0, index: 0, done: false, duration: 1460 },
    { frame: 1, index: 1, done: false, duration: 1460 },
    { frame: 1, index: 1, done: false, duration: 1460 },
    { frame: 2, index: 2, done: false, duration: 1460 },
    { frame: 2, index: 2, done: false, duration: 1460 },
    { frame: 2, index: 2, done: true, duration: 1460 },
  ]);
});

test("evade and defend use their own complete return-to-support timing", () => {
  for (const action of ["evade", "defend"]) {
    const cue = actionManifest.actions[action];
    assert.equal(frameAt(cue.sequence, cue.frame_durations_ms, cue.duration_ms - 1).done, false);
    assert.equal(frameAt(cue.sequence, cue.frame_durations_ms, cue.duration_ms).done, true);
    assert.equal(frameAt(cue.sequence, cue.frame_durations_ms, cue.duration_ms).frame, cue.sequence.at(-1));
  }
});

test("idempotent readback does not replay transient combat animation", () => {
  const event = { revision: 4, persisted:true, storage_receipt_valid:true, campaign_write:false,
    battle_event: { raider_action: "strike" } };
  const committed={status:"ok",trace:["commit_ok","readback_ok"],snapshot:{revision:4},event};
  assert.equal(presentsTransientBattle(committed), true);
  assert.equal(presentsTransientBattle({...committed,status:"replay"}), false);
  assert.equal(presentsTransientBattle({...committed,event:{...event,storage_receipt_valid:false}}), false);
  assert.equal(presentsTransientBattle({...committed,snapshot:{revision:3}}), false);
  assert.equal(presentsTransientBattle({ status: "ok", event: {} }), false);
});

test("confirmed battle result waits for every applicable authored action and effect",()=>{
  const result={status:"ok",trace:["commit_ok","readback_ok"],snapshot:{revision:4},event:{revision:4,persisted:true,storage_receipt_valid:true,campaign_write:false,effect_cues:["VFX_G01"],battle_event:{raider_action:"defend",body_cues:["HILANDERA_ATTACK"]}}};
  const manifest={...battleManifest,action_candidates:actionManifest,g01_depth:{binding:{timing:{effect_frame_delays_ms:Array(18).fill(100)}}}};
  assert.equal(battlePresentationDuration(result,manifest),1800);
  assert.equal(battlePresentationDuration({...result,status:"replay"},manifest),0);
});

test("reduced-motion fallback selects a meaningful authored body pose",()=>{
  assert.deepEqual(representativeActionFrame("evade",actionManifest.actions.evade.sequence),{frame:2,index:2});
  assert.deepEqual(representativeActionFrame("defend",actionManifest.actions.defend.sequence),{frame:2,index:2});
  assert.deepEqual(representativeActionFrame("strike",battleManifest.assets.tovanBattleAttack.sequence),{frame:1,index:1});
  assert.equal(representativeActionFrame("observe",null),null);
});


// RB07 #35/#38/#41: exercise the actual full-quest UI with a minimal fake
// browser clock. This is a lifecycle regression, not a visual/Chromium test.
// No real endpoint, campaign, storage, network, or image is accessed.
async function exerciseQuestLifecycle(source) {
  let seq=0, draws=0, canvas=null, markup="", handlers=new Map(), deviceHandler=null;
  const timers=new Map(), storage=new Map(), window={addEventListener(){}};
  const context={clearRect(){draws++},fillRect(){},drawImage(){},measureText(s){return {width:s.length*8}}};
  const element=selector=>({addEventListener:(event,fn)=>handlers.set(selector+":"+event,fn)});
  const main={
    set innerHTML(value){
      if(canvas)canvas.isConnected=false;
      markup=value;handlers=new Map();
      canvas={isConnected:true,dataset:{},getContext:()=>context,addEventListener(){}};
    },
    get innerHTML(){return markup;},
    querySelector(selector){
      if(selector===".a20-canvas")return canvas;
      if(selector===".a20-device")return {addEventListener:(event,fn)=>{if(event==="click")deviceHandler=fn;}};
      if(selector==="[data-a20-new]"&&markup.includes("data-a20-new"))return element(selector);
      return null;
    },
    querySelectorAll(){return [];}
  };
  const snapshot={experience:"a20_full_quest",campaign_write:false,scene_id:"A20.S01",location:"E",stage:"EXPLORE",revision:0,facts:[]};
  const story={scenes:{"A20.S01":"Una frase en la primera página.\n\nOtra frase en la segunda página.\n\nUna tercera frase."}};
  const request=async endpoint=>{
    if(endpoint==="/mvp/manifest")return {assets:{}};
    if(endpoint==="/a20/quest/text")return story;
    if(endpoint==="/a20/quest/start")return {session_id:"isolated",result:{status:"ok",snapshot,presentation:{choices:[]}}};
    throw Error("Unexpected mocked endpoint "+endpoint);
  };
  const fakeSet=fn=>{const id=++seq;timers.set(id,fn);return id;};
  const fakeClear=id=>timers.delete(id);
  const localStorage={getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v)};
  const document={createElement:()=>({getContext:()=>context})};
  // Execute only the inspected local adapter, with browser globals replaced.
  installCombatPresentation(window,document);
  Function("window","document","localStorage","setInterval","clearInterval","matchMedia","performance","Image",source)(
    window,document,localStorage,fakeSet,fakeClear,()=>({matches:false}),{now:()=>0},class {}
  );
  await window.NexusA20Quest.render({main,request,pageHead:()=>"",renderNav(){},isCurrent:()=>true});
  const initial=[...timers.keys()];
  assert.ok(handlers.get("[data-a20-new]:click"),`New game button handler missing; markup=${markup}; handlers=${[...handlers.keys()]}`);
  await handlers.get("[data-a20-new]:click")();
  const afterStart=[...timers.keys()];
  // If the old interval survives replacement, let its callback run, as a browser would.
  const oldTick=timers.get(initial[0]);if(oldTick)oldTick();
  const afterOldTick=[...timers.keys()];
  const beforeDraw=draws;
  for(const fn of [...timers.values()])fn();
  const drawsOnCurrentTick=draws-beforeDraw;
  assert.match(markup,/data-a20-tap-advance="true"/);
  assert.doesNotMatch(markup,/data-a20-read-next|Leer siguiente/);
  assert.ok(deviceHandler,"Game surface tap handler missing");
  deviceHandler({target:{closest:()=>null}});
  const afterPage=[...timers.keys()];
  window.NexusA20Quest.stop();
  return {initial,afterStart,afterOldTick,drawsOnCurrentTick,afterPage,afterStop:[...timers.keys()]};
}

test("full A20 quest retains one live animation clock across start and reading, and releases it on exit",async()=>{
  const source=fs.readFileSync(path.join(root,"tools/nexus-studio/static/a20-quest.js"),"utf8");
  const seen=await exerciseQuestLifecycle(source);
  assert.equal(seen.initial.length,1,JSON.stringify(seen));
  assert.equal(seen.afterStart.length,1,JSON.stringify(seen));
  assert.equal(seen.afterOldTick.length,1,JSON.stringify(seen));
  assert.equal(seen.drawsOnCurrentTick,1,JSON.stringify(seen));
  assert.equal(seen.afterPage.length,1,JSON.stringify(seen));
  assert.equal(seen.afterStop.length,0,JSON.stringify(seen));
});


// RB07 #27/#33: test actual canvas dispatch, independent of the DOM clock
// regression above. Stub images expose their source rectangles; no private
// pixels, network, campaign state or production decisions are accessed.
function probeEffectLifetime(source, effect, assetKey, times) {
  const timing=require("../../tools/nexus-studio/static/a20-timing.js");
  const win={NexusA20Timing:timing,addEventListener(){}};
  let now=0, calls=[];
  const ctx=()=>({
    clearRect(){}, fillRect(){}, drawImage(im,...args){calls.push({key:im.key,args});},
    save(){}, restore(){}, beginPath(){}, rect(){}, clip(){}, fillText(){},
    createLinearGradient(){return {addColorStop(){}}}
  });
  const document={createElement(){return {key:"buffer",getContext:ctx};}};
  const canvas={dataset:{},getContext:ctx};
  // Expose the private adapter's existing draw/state only in this isolated test.
  // Fail explicitly if the adapter changes its export rather than testing a copy.
  const instrumented=source.replace("window.NexusA20Quest={render,stop};",
    "window.NexusA20Quest={render,stop}; window.__probe={state,draw};");
  assert.notEqual(instrumented,source,"Quest adapter export changed; update probe");
  installCombatPresentation(win,document);
  Function("window","document","performance","matchMedia",instrumented)(win,document,{now:()=>now},()=>({matches:false}));
  const {state,draw}=win.__probe;
  const depth=JSON.parse(fs.readFileSync(path.join(root,"design/effects/g01-depth-binding-v003.json"),"utf8"));
  state.manifest={...battleManifest,g01_depth:{state:"candidate_verified",binding:depth.binding}};
  const keys=["cameraC","g01","g02Heal","g02HealFront","g02ReferenceTovan","tovanT01","hilanderaK0"];
  state.images=Object.fromEntries(keys.map(key=>[key,{
    key,width:battleManifest.assets[key].dimensions[0],height:battleManifest.assets[key].dimensions[1]
  }]));
  // The frontal layer shares G01's clock. No pixel-approval inference from this stub.
  state.images.g01Front={key:"g01Front",width:960,height:480};
  state.snapshot={experience:"a20_full_quest",revision:7,location:"C",scene_id:"A20.S04",stage:"COMBAT",tovan_condition:70,hilandera_condition:100,facts:[]};
  state.showResult=true;
  state.effectStartedAt=0;
  state.healOffset=effect==="VFX_HEAL"?1900:0;
  state.result={status:"ok",trace:["commit_ok","readback_ok"],snapshot:state.snapshot,event:{revision:7,persisted:true,storage_receipt_valid:true,campaign_write:false,battle_event:{scene_id:"A20.S04",raider_action:"defend",body_cues:[],guide_intervention:effect==="VFX_HEAL"?"HEAL":"G01",barrier_applied:effect==="VFX_G01",healing_applied:effect==="VFX_HEAL"?8:0,cost_applied:effect==="VFX_HEAL"?2:1,effect_cues:[effect]}}};
  return times.map(t=>{
    now=t;calls=[];draw(canvas);
    return {
      painted:calls.some(x=>x.key===assetKey),
      frontal:calls.some(x=>x.key==="g01Front"),
      flag:canvas.dataset[effect==="VFX_G01"?"g01Active":"g02HealActive"],
      resultVisible:state.showResult
    };
  });
}

test("G01 effect lifetime ends both layers at 1790ms without dismissing the result",()=>{
  const source=fs.readFileSync(path.join(root,"tools/nexus-studio/static/a20-quest.js"),"utf8");
  const {duration_ms:duration}=battleManifest.assets.g01;
  assert.equal(duration,1790);
  const actual=probeEffectLifetime(source,"VFX_G01","g01",[0,630,duration-1,duration,5000]);
  const expected=[true,true,true,false,false].map(active=>({
    painted:active,frontal:active,flag:String(active),resultVisible:true
  }));
  assert.deepEqual(actual,expected);
});

test("G02 effect lifetime ends at 1900ms without dismissing the result",()=>{
  const source=fs.readFileSync(path.join(root,"tools/nexus-studio/static/a20-quest.js"),"utf8");
  const {duration_ms:duration}=battleManifest.assets.g02Heal;
  assert.equal(duration,1900);
  const actual=probeEffectLifetime(source,"VFX_HEAL","g02Heal",[0,1000,duration-1,duration,5000]);
  const expected=[true,true,true,false,false].map(active=>({
    painted:active,frontal:false,flag:String(active),resultVisible:true
  }));
  assert.deepEqual(actual,expected);
});




// RB07 #56: a persisted terminal result must present its last body action
// before the ending. This isolates draw dispatch, not the engine or pixels.
function probeTerminalAction(source, intervention, raider, key, cue, terminal, replay=false, sampleTimes=null, cuePlacement="top") {
  const win={NexusA20Timing:{frameAt,presentsTransientBattle},addEventListener(){}};
  let now=0,calls=[];
  const ctx={clearRect(){},fillRect(){},fillText(){},
    drawImage(im,...args){calls.push({key:im.key,args});},
    save(){},restore(){},beginPath(){},rect(){},clip(){}};
  const canvas={dataset:{},getContext:()=>ctx};
  const instrumented=source.replace("window.NexusA20Quest={render,stop};",
    "window.NexusA20Quest={render,stop};window.probe={state,draw};");
  assert.notEqual(instrumented,source,"Adapter export changed; update the probe");
  const document={createElement:()=>({getContext:()=>ctx})};installCombatPresentation(win,document);
  Function("window","document","performance","matchMedia",instrumented)(
    win,document,{now:()=>now},()=>({matches:false}));
  const {state,draw}=win.probe;
  state.manifest={...battleManifest,action_candidates:actionManifest};
  state.images=Object.fromEntries(["cameraC","sceneE","tovanT01","hilanderaK0",
    "hilanderaBattleSequenceV002","tovanEvadeAction","tovanDefendAction","tovanBattleAttack"].map(key=>[key,{key}]));
  const meta=raider==="strike"?battleManifest.assets[key]:actionManifest.actions[raider];
  const duration=meta.frame_durations_ms.reduce((a,b)=>a+b,0);
  const before={location:"C",scene_id:"A20.S08",stage:"COMBAT",revision:8,
    tovan_condition:70,hilandera_condition:45};
  const next=terminal?{...before,location:raider==="evade"?"E":"C",
    scene_id:raider==="evade"?"A20.S09C":"A20.S09B",stage:"ENDING",revision:9}:
    {...before,revision:9};
  const battle={pulse:5,scene_id:"A20.S08",guide_intervention:intervention,
    raider_action:raider,body_cues:[cue],enemy_attack:cue==="HILANDERA_ATTACK",damage_to_tovan:0,damage_to_hilandera:0};
  const result={status:replay?"replay":"ok",trace:replay?["readback_ok"]:["commit_ok","readback_ok"],
    snapshot:next,event:{action:intervention,scene_before:before.scene_id,scene_after:next.scene_id,
      stage_after:next.stage,revision:9,persisted:true,storage_receipt_valid:true,campaign_write:false,
      // The production RM09 receipt stores cues beside battle_event. Keep an
      // empty nested list to catch renderers that only inspect the child object.
      body_cues:cuePlacement!=="nested"?[cue]:[],battle_event:{...battle,body_cues:cuePlacement!=="top"?[cue]:[]},effect_cues:[]}};
  state.snapshot=next;state.result=result;state.showResult=presentsTransientBattle(result);
  state.effectStartedAt=0;state.sceneTransition=null;state.motion=null;
  const saved=JSON.stringify(next);
  const times=sampleTimes||[0,meta.frame_durations_ms[0],meta.frame_durations_ms[0]+meta.frame_durations_ms[1],duration-1,duration];
  const samples=times.map(ms=>{now=ms;calls=[];draw(canvas);return {
    frame:calls.find(x=>x.key===key)?.args[0]??null,
    // A missing draw is not frame zero: this detects static fallbacks.
    enemyFrame:(()=>{const draw=calls.find(x=>x.key==="hilanderaBattleSequenceV002");return draw?draw.args[0]/224:null;})(),
    background:calls[0]?.key};});
  state.showResult=false;now=duration+100;calls=[];draw(canvas);
  assert.equal(JSON.stringify(state.snapshot),saved,"Presentation mutated the persisted result");
  return {samples,enemyAfter:calls.some(x=>x.key==="hilanderaBattleSequenceV002"),after:{background:calls[0]?.key,actionDrawn:calls.some(x=>x.key===key)}};
}

test("full A20 quest renders Hilandera's confirmed attack cue from the persisted top-level RM09 receipt",()=>{
  const source=fs.readFileSync(path.join(root,"tools/nexus-studio/static/a20-quest.js"),"utf8");
  for(const placement of ["top","nested","both"]){
    const result=probeTerminalAction(source,"OBSERVE","strike","tovanBattleAttack","HILANDERA_ATTACK",false,false,[0,300,760],placement);
    assert.deepEqual(result.samples.map(sample=>sample.enemyFrame),[0,2,0],
      `A20 must render the Hilandera sequence when RM09 persists cues ${placement===`top`?`beside battle_event`:`inside battle_event`}`);
    assert.ok(result.samples.every(sample=>sample.background==="cameraC"));
    assert.equal(result.enemyAfter,false,"Decision phase must not replay the attack");
    const replay=probeTerminalAction(source,"OBSERVE","strike","tovanBattleAttack","HILANDERA_ATTACK",false,true,[0,300,760],placement);
    assert.ok(replay.samples.every(sample=>sample.enemyFrame===null),"Replayed receipts must not animate the attack");
  }
});
for(const [intervention,raider,key,cue,frames] of [
  ["EVADE","evade","tovanEvadeAction","TOVAN_EVADE",[0,96,192,0,null]],
  ["DEFEND","defend","tovanDefendAction","TOVAN_DEFEND",[0,96,192,0,null]],
  ["OBSERVE","strike","tovanBattleAttack","TOVAN_ATTACK",[0,192,384,384,null]]
]){
  test("final "+intervention+" presents the confirmed autonomous body cue before the ending",()=>{
    const source=fs.readFileSync(path.join(root,"tools/nexus-studio/static/a20-quest.js"),"utf8");
    const normal=probeTerminalAction(source,intervention,raider,key,cue,false);
    const terminal=probeTerminalAction(source,intervention,raider,key,cue,true);
    assert.deepEqual(normal.samples.map(s=>s.frame),frames,"Ordinary combat fixture");
    assert.deepEqual(terminal.samples.map(s=>s.frame),frames,"Last pulse lost the body action");
    assert.ok(terminal.samples.every(s=>s.background==="cameraC"),"Combat scene must remain during result");
    assert.deepEqual(terminal.after,{background:raider==="evade"?"sceneE":"cameraC",actionDrawn:false});
    const replay=probeTerminalAction(source,intervention,raider,key,cue,true,true);
    assert.ok(replay.samples.every(s=>s.frame===null),"Replay repeated transient action");
  });
}

// RB06 #59: options known by RM09 are not visible choices while reading.
// Exercise the actual adapter with fixture endpoints and a deterministic DOM;
// no private art, server, browser pixels or saved player session are used.
function probeStoryReadMode(source, width) {
  let html="", handlers=new Map(), seq=0, deviceHandler=null;
  const context={clearRect(){},fillRect(){},drawImage(){},fillText(){},
    measureText(s){return {width:s.length*8}},save(){},restore(){},beginPath(){},rect(){},clip(){}};
  let canvas={dataset:{},isConnected:true,getContext:()=>context,addEventListener(){}};
  const win={innerWidth:width,addEventListener(){}};
  const doc={createElement:()=>({getContext:()=>context})};
  const main={
    set innerHTML(v){html=v;handlers=new Map();canvas={dataset:{},isConnected:true,getContext:()=>context,addEventListener(){}};},
    get innerHTML(){return html;},
    querySelector(sel){
      if(sel===".a20-canvas")return canvas;
      if(sel===".a20-device")return {addEventListener:(event,fn)=>{if(event==="click")deviceHandler=fn;}};
      if(/^\[data-a20-[a-z-]+\]$/.test(sel)&&html.includes(sel.slice(1,-1)))
        return {addEventListener:(_event,fn)=>handlers.set(sel,fn)};
      return null;
    },
    querySelectorAll(){return [];}
  };
  const instrumented=source.replace("window.NexusA20Quest={render,stop};",
    "window.NexusA20Quest={render,stop};window.__qa={state,renderGame,paragraphs};");
  assert.notEqual(instrumented,source,"Adapter export changed; update the probe.");
  installCombatPresentation(win,doc);
  Function("window","document","localStorage","performance","matchMedia",
    "setInterval","clearInterval","setTimeout","clearTimeout",instrumented)(
    win,doc,{getItem:()=>null,setItem(){}},{now:()=>0},()=>({matches:false}),
    ()=>++seq,()=>{},()=>++seq,()=>{});
  const {state,renderGame,paragraphs}=win.__qa;
  state.ctx={main,pageHead:()=>"",isCurrent:()=>true};
  state.manifest={assets:{}};
  state.story={scenes:{"A20.S01":"Una entrada del bosque.\n\nUna segunda página del sendero.\n\nUna última página antes de elegir."},
    dialogue_cues:{a20_cues:{lines:[]}}};
  state.snapshot={experience:"a20_full_quest",revision:1,scene_id:"A20.S01",
    location:"E",stage:"STORY",facts:[],campaign_write:false};
  state.result={status:"replay",snapshot:state.snapshot,
    presentation:{choices:["inspect_thread","ask_edris","enter_gallery","defer_entry"]}};
  state.session="qa";
  const before=JSON.stringify(state.snapshot), seen=[];
  for(let i=0;i<paragraphs().length;i++){
    renderGame();
    seen.push({mode:html.match(/data-mode="([^"]+)"/)?.[1],
      read:html.includes('data-a20-tap-advance="true"'),button:html.includes("data-a20-read-next"),choice:html.includes("data-a20-choice="),
      sameSnapshot:before===JSON.stringify(state.snapshot)});
    if(i<paragraphs().length-1){
      assert.ok(deviceHandler,"Tap handler missing.");deviceHandler({target:{closest:()=>null}});
    }
  }
  win.NexusA20Quest.stop();
  return seen;
}

test("A20 reading pages retain scene composition until actual choices are displayed (#59)",()=>{
  const source=fs.readFileSync(path.join(root,"tools/nexus-studio/static/a20-quest.js"),"utf8");
  for(const width of [360,390,442,1366]){
    assert.deepEqual(probeStoryReadMode(source,width),[
      {mode:"read",read:true,button:false,choice:false,sameSnapshot:true},
      {mode:"read",read:true,button:false,choice:false,sameSnapshot:true},
      {mode:"decision",read:false,button:false,choice:true,sameSnapshot:true}
    ],"viewport "+width);
  }
});


// RB07 #91: compare the actual lab renderer with the same authored timing
// used by the quest. Canvas recording checks dispatch, not perceptual quality.
function probeLabBodyTiming(source, action, key, times) {
  const timing=require("../../tools/nexus-studio/static/a20-timing.js");
  const win={NexusA20Timing:timing};
  let now=10000, calls=[];
  const ctx={clearRect(){},fillRect(){},fillText(){},drawImage(im,...args){calls.push({key:im.key,args});},
    save(){},restore(){},beginPath(){},rect(){},clip(){}};
  const canvas={dataset:{},getContext:()=>ctx};
  const instrumented=source.replace("window.NexusA20Battle={render,stop};",
    "window.NexusA20Battle={render,stop};window.probe={state,draw};");
  assert.notEqual(instrumented,source,"Lab export changed; update probe");
  const document={createElement:()=>({getContext:()=>ctx})};installCombatPresentation(win,document);
  Function("window","document","performance","matchMedia","setTimeout",instrumented)(
    win,document, {now:()=>now},()=>({matches:false}),()=>1);
  const {state,draw}=win.probe;
  state.ctx={isCurrent:()=>true};
  state.manifest={...battleManifest,action_candidates:actionManifest};
  state.images=new Map(["cameraC","tovanT01","hilanderaK0",key].map(k=>[k,{value:{key:k,complete:true,naturalWidth:1}}]));
  state.snapshot={experience:"a20_battle_lab",revision:1,tovan_condition:70,hilandera_condition:45};
  state.result={status:"ok",trace:["commit_ok","readback_ok"],snapshot:state.snapshot,
    event:{revision:1,persisted:true,storage_receipt_valid:true,campaign_write:false,
      raider_action:action,body_cues:[action==="strike"?"TOVAN_ATTACK":action==="evade"?"TOVAN_EVADE":"TOVAN_DEFEND"],effect_cues:[]}};
  state.step="result";state.resultAt=10000;
  return times.map(t=>{now=10000+t;calls=[];draw(canvas,state.epoch);
    return {frame:calls.find(x=>x.key===key)?.args[0]??null,
      idle:calls.some(x=>x.key==="tovanT01")};});
}
for(const [action,key] of [["strike","tovanBattleAttack"],["evade","tovanEvadeAction"],["defend","tovanDefendAction"]]){
  test("lab "+action+" respects the quest's exact sprite lifetime (#91)",()=>{
    const source=fs.readFileSync(path.join(root,"tools/nexus-studio/static/a20-battle.js"),"utf8");
    const meta=action==="strike"?battleManifest.assets[key]:actionManifest.actions[action];
    const duration=meta.frame_durations_ms.reduce((a,b)=>a+b,0),width=meta.cell[0];
    const times=[0,meta.frame_durations_ms[0],duration-1,duration,duration+100];
    const expected=times.map(t=>{const pose=frameAt(meta.sequence,meta.frame_durations_ms,t);
      return {frame:pose.done?null:pose.frame*width,idle:pose.done};});
    assert.deepEqual(probeLabBodyTiming(source,action,key,times),expected);
  });
}

// RB07 #100: the laboratory must present a confirmed final pulse, and
// continuing/skipping must retire its transient clock before the next state.
// Uses the actual mounted adapter with inert DOM/network primitives.
async function probeLabResultBoundary(source, {finished=false,replay=false}={}) {
  const timing=require("../../tools/nexus-studio/static/a20-timing.js");
  const win={NexusA20Timing:timing};
  const nextHandlers=[];
  const node=()=>({hidden:false,disabled:false,textContent:"",innerHTML:"",
    querySelector(){return node();},querySelectorAll(){return [];},
    setAttribute(name,value){this[name]=value;},
    addEventListener(type,fn){if(type==="click")this.click=fn;}});
  const controls=Object.fromEntries([".battle-topline",".battle-prompt",".battle-action-grid",
    ".battle-confirm",".battle-result",".battle-end",".battle-error"].map(key=>[key,node()]));
  const shell={dataset:{},querySelector:key=>controls[key]||null};
  const document={querySelector:key=>key===".battle-screen"?shell:null,getElementById:()=>null};
  const main={innerHTML:"",querySelector(selector){
    if(selector===".battle-screen")return shell;
    const el=node();if(selector==="[data-battle-next]"){
      el.addEventListener=(type,fn)=>{if(type==="click")nextHandlers.push(fn);};
    }return el;
  },querySelectorAll(){return [];}};
  const ctx={main,isCurrent:()=>true,pageHead:()=>"",renderNav(){},
    request:async()=>{throw Error("Unexpected network in isolated presentation probe");}};
  const instrumented=source.replace("window.NexusA20Battle={render,stop};",
    "window.NexusA20Battle={render,stop};window.probe={state,accept};");
  assert.notEqual(instrumented,source,"Lab export changed; update probe");
  installCombatPresentation(win,document);
  Function("window","document","performance","matchMedia","setTimeout","clearTimeout","localStorage",instrumented)(
    win,document,{now:()=>10000},()=>({matches:false}),()=>1,()=>{}, {getItem:()=>null,setItem(){},removeItem(){}});
  const {state,accept}=win.probe;
  // No assets are decoded. This tests presentation state, not drawing or storage.
  state.manifest={assets:{},action_candidates:{assets:{},actions:{}}};
  state.snapshot={experience:"a20_battle_lab",campaign_write:false,revision:4,scene_id:"A20.S08",pulse:5};
  state.session="isolated";
  const snapshot={...state.snapshot,revision:5,finished,scene_id:finished?"A20.S09B":"A20.S05",
    outcome:finished?"victory_test":null};
  const event={revision:5,persisted:true,storage_receipt_valid:true,campaign_write:false,
    scene_id:"A20.S08",pulse:5,raider_action:"strike",body_cues:["TOVAN_ATTACK"],
    effect_cues:[],narrative:"Resultado confirmado."};
  accept({status:replay?"replay":"ok",trace:replay?["readback_ok"]:["commit_ok","readback_ok"],
    snapshot,event},{animate:!replay});
  const saved=JSON.stringify(state.snapshot);
  await win.NexusA20Battle.render(ctx);
  const before={step:state.step,clock:state.resultAt,resultVisible:!controls[".battle-result"].hidden,
    endingVisible:!controls[".battle-end"].hidden};
  assert.equal(nextHandlers.length,1,"Expected actual mounted Continue handler; rendered="+main.innerHTML);
  if(!replay)nextHandlers[0]();
  const after={step:state.step,clock:state.resultAt,resultVisible:!controls[".battle-result"].hidden,
    endingVisible:!controls[".battle-end"].hidden};
  assert.equal(JSON.stringify(state.snapshot),saved,"Presentation mutated saved result");
  win.NexusA20Battle.stop();
  return {before,after};
}
test("lab Continue retires the previous pulse before the next decision (#100)",async()=>{
  const source=fs.readFileSync(path.join(root,"tools/nexus-studio/static/a20-battle.js"),"utf8");
  const actual=await probeLabResultBoundary(source);
  assert.deepEqual(actual,{
    before:{step:"result",clock:10000,resultVisible:true,endingVisible:false},
    after:{step:"decision",clock:0,resultVisible:false,endingVisible:false}
  });
});
test("lab final pulse remains readable before ending; Continue retires its clock (#100)",async()=>{
  const source=fs.readFileSync(path.join(root,"tools/nexus-studio/static/a20-battle.js"),"utf8");
  const actual=await probeLabResultBoundary(source,{finished:true});
  assert.deepEqual(actual,{
    before:{step:"result",clock:10000,resultVisible:true,endingVisible:false},
    after:{step:"finished",clock:0,resultVisible:false,endingVisible:true}
  });
});
test("lab resumed final receipt does not replay the transient result (#100)",async()=>{
  const source=fs.readFileSync(path.join(root,"tools/nexus-studio/static/a20-battle.js"),"utf8");
  const actual=await probeLabResultBoundary(source,{finished:true,replay:true});
  assert.deepEqual(actual.before,{step:"finished",clock:0,resultVisible:false,endingVisible:true});
  assert.deepEqual(actual.after,actual.before);
});
