const assert = require("node:assert/strict");
const { test } = require("node:test");
const fs = require("node:fs");
const path = require("node:path");
const { frameAt, presentsTransientBattle } = require("../../tools/nexus-studio/static/a20-timing.js");

const root = path.resolve(__dirname, "../..");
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
  const event = { battle_event: { raider_action: "strike" } };
  assert.equal(presentsTransientBattle({ status: "ok", event }), true);
  assert.equal(presentsTransientBattle({ status: "replay", event }), false);
  assert.equal(presentsTransientBattle({ status: "ok", event: {} }), false);
});


// RB07 #35/#38/#41: exercise the actual full-quest UI with a minimal fake
// browser clock. This is a lifecycle regression, not a visual/Chromium test.
// No real endpoint, campaign, storage, network, or image is accessed.
async function exerciseQuestLifecycle(source) {
  let seq=0, draws=0, canvas=null, markup="", handlers=new Map();
  const timers=new Map(), storage=new Map(), window={};
  const context={clearRect(){draws++},fillRect(){},drawImage(){},measureText(s){return {width:s.length*8}}};
  const element=selector=>({addEventListener:(event,fn)=>handlers.set(selector+":"+event,fn)});
  const main={
    set innerHTML(value){
      if(canvas)canvas.isConnected=false;
      markup=value;handlers=new Map();
      canvas={isConnected:true,dataset:{},getContext:()=>context};
    },
    get innerHTML(){return markup;},
    querySelector(selector){
      if(selector===".a20-canvas")return canvas;
      if(selector==="[data-a20-new]"&&markup.includes("data-a20-new"))return element(selector);
      if(selector==="[data-a20-read-next]"&&markup.includes("data-a20-read-next"))return element(selector);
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
  Function("window","document","localStorage","setInterval","clearInterval","matchMedia","performance","Image",source)(
    window,document,localStorage,fakeSet,fakeClear,()=>({matches:false}),{now:()=>0},class {}
  );
  await window.NexusA20Quest.render({main,request,pageHead:()=>"",renderNav(){},isCurrent:()=>true});
  const initial=[...timers.keys()];
  await handlers.get("[data-a20-new]:click")();
  const afterStart=[...timers.keys()];
  // If the old interval survives replacement, let its callback run, as a browser would.
  const oldTick=timers.get(initial[0]);if(oldTick)oldTick();
  const afterOldTick=[...timers.keys()];
  const beforeDraw=draws;
  for(const fn of [...timers.values()])fn();
  const drawsOnCurrentTick=draws-beforeDraw;
  const readNext=handlers.get("[data-a20-read-next]:click");
  assert.ok(readNext,"Expected next narrative page in fixture");
  readNext();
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
  const win={NexusA20Timing:{frameAt,presentsTransientBattle}};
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
  Function("window","document","performance",instrumented)(win,document,{now:()=>now});
  const {state,draw}=win.__probe;
  const depth=JSON.parse(fs.readFileSync(path.join(root,"design/effects/g01-depth-binding-v003.json"),"utf8"));
  state.manifest={...battleManifest,g01_depth:{state:"candidate_verified",binding:depth.binding}};
  const keys=["cameraC","g01","g02Heal","tovanT01","hilanderaK0"];
  state.images=Object.fromEntries(keys.map(key=>[key,{
    key,width:battleManifest.assets[key].dimensions[0],height:battleManifest.assets[key].dimensions[1]
  }]));
  // The frontal layer shares G01's clock. No pixel-approval inference from this stub.
  state.images.g01Front={key:"g01Front",width:960,height:480};
  state.snapshot={location:"C",scene_id:"A20.S04",stage:"COMBAT",tovan_condition:70,hilandera_condition:100,facts:[]};
  state.showResult=true;
  state.effectStartedAt=0;
  state.result={event:{battle_event:{raider_action:"defend",body_cues:[]},effect_cues:[effect]}};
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
