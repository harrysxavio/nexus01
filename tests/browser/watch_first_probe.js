/* RB07: read-only Watch-First acceptance helper; consumes #73, does not implement UI/gameplay.
 * In existing Playwright runner: page.add_script_tag(path="tests/browser/watch_first_probe.js");
 * page.evaluate on mounted stage, using the actual deployed selectors:
 * const snapshot = RB07WatchFirst.collectStage(document.querySelector(stageSelector),
 *   {layout: layoutId, choiceSelector: actualChoiceSelector, copySelector: actualBodySelector});
 * RB07WatchFirst.auditStage(snapshot, contractFromRepo);
 * Supply explicit selectors even if no eligible choices/body (a selector matching none).
 * Reinject after navigation/reload. For text/controls nested in clipped ancestors,
 * also check actual screenshots and DOM clipping/contrast manually; this probe is not perceptual QA.
 * compareReading takes authorized ordered [{speaker,text}] rows and captured pages.
 * auditTapPath uses observed presses from the existing runner, not synthetic clicks.
 * No network, persistence or new dependencies. Do not run against production campaign data.
 */
"use strict";
function intersects(a,b){return Math.max(a[0],b[0])<Math.min(a[2],b[2])&&Math.max(a[1],b[1])<Math.min(a[3],b[3]);}

function auditStage(s,c){
  const failures=[],notes=[],t=c.tokens,l=c.layouts[s.layout],tol=0.6;
  const fail=(id,detail)=>failures.push({id,detail});
  if(!l){fail("WF01","Unknown layout");return {failures,notes};}
  if(!s.canvas||s.canvas[0]!==c.device.canvas[0]||s.canvas[1]!==c.device.canvas[1]||s.inner[0]!==410||s.inner[1]!==502)fail("WF01","Native stage/content must both be 410×502");
  if(!s.controls.length)notes.push("No visible controls: valid only during explicitly locked presentation; inspect state.");
  if(s.choices===null)fail("WF01","Choice selector not supplied; max visible interventions not verified");
  else if(s.choices>t.visible_intervention_max)fail("WF01",`${s.choices} simultaneous interventions`);
  for(const a of s.controls){
    const [x,y,X,Y]=a.rect, [L,T,R,B]=t.safe_rect;
    if(x<L-tol||y<T-tol||X>R+tol||Y>B+tol)fail("WF01",`${a.label}: unsafe bounds`);
    if(X-x<t.button_min_px[0]-tol||Y-y<t.button_min_px[1]-tol||Y-y>t.button_preferred_height_px[1]+tol)fail("WF01",`${a.label}: target ${Math.round(X-x)}×${Math.round(Y-y)}`);
    if(a.font<t.button_font_px-tol)fail("WF02",`${a.label}: font ${a.font}px`);
    if(a.clipped)fail("WF02",`${a.label}: content overflow`);
    if(l.protected_scene&&intersects(a.rect,l.protected_scene))fail("WF04",`${a.label}: overlaps protected scene`);
  }
  for(let i=0;i<s.controls.length;i++)for(let k=i+1;k<s.controls.length;k++){
    const a=s.controls[i],b=s.controls[k],r=a.rect,q=b.rect;
    const gap=Math.max(q[0]-r[2],r[0]-q[2],q[1]-r[3],r[1]-q[3]);
    if(gap<t.min_gap_px-tol)fail("WF01",`${a.label} / ${b.label}: gap ${Math.round(gap)}px`);
  }
  if(s.copy===null)fail("WF02","Copy selector not supplied; text not verified");
  else {
    if(["reading","conversation","discovery_learning"].includes(s.layout)&&!s.copy.length)fail("WF02","Expected visible copy absent");
    for(const a of s.copy){
      if(a.font<t.body_allowed_px[0]-tol||a.font>t.body_allowed_px[1]+tol)fail("WF02",`${a.label}: body font ${a.font}px`);
      if(a.clipped)fail("WF02",`${a.label}: scroll/clip`);
      if(a.rect[0]<t.safe_rect[0]-tol||a.rect[1]<t.safe_rect[1]-tol||a.rect[2]>t.safe_rect[2]+tol||a.rect[3]>t.safe_rect[3]+tol)fail("WF02",`${a.label}: copy outside safe area`);
      if(l.protected_scene&&intersects(a.rect,l.protected_scene))fail("WF04",`${a.label}: copy overlaps protected scene`);
      if(s.controls.some(b=>intersects(a.rect,b.rect)))fail("WF02",`${a.label}: copy overlaps control`);
    }
  }
  if(s.diagnostics.length)fail("WF06","Technical diagnostics visible in player stage: "+s.diagnostics.join(", "));
  return {failures,notes};
}

function collectStage(stage,{layout,choiceSelector,copySelector}){
  // Read only the actual DOM. Selectors identify existing player elements, not new runtime IDs.
  if(!stage)throw Error("Stage not mounted");
  const box=stage.getBoundingClientRect(),sx=box.width/stage.offsetWidth,sy=box.height/stage.offsetHeight;
  if(!(sx>0&&sy>0))throw Error("Hidden stage");
  const visible=e=>{const b=e.getBoundingClientRect();return b.width>0&&b.height>0&&!e.closest("[hidden],[aria-hidden=true]")&&getComputedStyle(e).visibility!=="hidden"&&getComputedStyle(e).display!=="none"&&getComputedStyle(e).opacity!=="0";};
  const inspect=e=>{const b=e.getBoundingClientRect(),css=getComputedStyle(e);return {label:(e.getAttribute("aria-label")||e.innerText||e.tagName).trim().slice(0,80),rect:[(b.left-box.left)/sx,(b.top-box.top)/sy,(b.right-box.left)/sx,(b.bottom-box.top)/sy],font:parseFloat(css.fontSize),clipped:e.scrollHeight>e.clientHeight+1||e.scrollWidth>e.clientWidth+1};};
  const read=selector=>selector===undefined?null:Array.from(stage.querySelectorAll(selector)).filter(visible);
  const controls=Array.from(stage.querySelectorAll('button,[role="button"],a[href],input,select,textarea')).filter(visible);
  const choices=read(choiceSelector),copy=read(copySelector);
  const diagnosticPattern=/\b(?:RM09|TECH_CHECKPOINT|BARRIER confirmado|readback_ok|commit_ok|LABORATORIO|HOLD|CONTEXTO v004|revisión \d+)\b/gi;
  return {layout,canvas:[stage.offsetWidth,stage.offsetHeight],inner:[stage.clientWidth,stage.clientHeight],scale:[sx,sy],controls:controls.map(inspect),choices:choices===null?null:choices.length,copy:copy===null?null:copy.map(inspect),diagnostics:[...new Set(stage.innerText.match(diagnosticPattern)||[])]};
}

function compareReading(source,pages){
  // Merge adjacent turns of the same speaker; preserve literal characters and source order.
  const norm=x=>String(x).replace(/\s+/g," ").trim();
  const runs=rows=>rows.reduce((out,row)=>{const s=String(row.speaker),v=norm(row.text);if(!v)return out;if(out.length&&out[out.length-1].speaker===s)out[out.length-1].text+=" "+v;else out.push({speaker:s,text:v});return out;},[]);
  const expected=runs(source),actual=runs(pages);
  return {equal:JSON.stringify(expected)===JSON.stringify(actual),pages:pages.length,sourceTurns:source.length,expected,actual};
}

function auditTapPath(taps,{pages,secondary=false,decision=true,ordinary=0}){
  // Count only observed intentional player input. Backtracking, errors and optional rereads are reported separately by the runner.
  const expected=pages+ordinary+(decision?(secondary?3:2):0);
  return {observed:taps,expected,excess:Math.max(0,taps-expected),note:"Budget for this scripted route, not a new universal gameplay limit. Count real taps; investigate excess rather than remove necessary confirmation."};
}

function auditCalibration(measured,contract){const target=contract.calibration.reference_line_mm,tolerance=contract.calibration.tolerance_mm;return {measured,target,pass:Number.isFinite(measured)&&Math.abs(measured-target)<=tolerance};}

const RB07WatchFirst = {collectStage,auditStage,compareReading,auditTapPath,auditCalibration};
if(typeof module!=="undefined")module.exports=RB07WatchFirst;
else window.RB07WatchFirst=RB07WatchFirst;
