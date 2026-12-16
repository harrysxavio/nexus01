// RB03: regression of narrative focus and dialogue across pages; no runtime or disk writes.
// Run: node tools/rb03/a20_reading_focus_check.cjs [--preview-fix]
// RB11 integration: use pageDialogueCues[page] instead of dialogueFor(s,story) in renderGame, preserve existing scene/reveal gates, and guard openingTovanLayout against explicit scene/reveal modes. The five literal scene cues are proposed additions to narrative_focus_212; use existing backgrounds only. Split only when focus changes; keep text exact. No new objects or authorizations.
// Source blobs: 922b4b993b9766172bc262c7980d1d04c66362d0 defc32cb347affdcb800d1492ea61e343183ccf9 c943e51f75a74510117c350b558ab026535f649b.
const fs=require("node:fs"),path=require("node:path");const root=path.resolve(__dirname,"../..");const read=p=>fs.readFileSync(path.join(root,p),"utf8");
function checkReading(js,manuscript,contract,preview){
  // The new environmental cues refer only to existing manuscript and scene assets, never a new prop or event.
  const details=[
    ["A20.S01","entrance_thread","Un hilo oscuro atravesaba la entrada de un lado al otro."],
    ["A20.S02","gallery_light","La luz de la entrada se hizo estrecha a su espalda."],
    ["A20.S02","chalk_mark","En una piedra se distinguía una marca trazada con tiza."],
    ["A20.S03","silk_column","En el centro, una columna de piedra se elevaba hasta perderse en el techo, y en torno a ella se extendían hilos que relucían cuando alcanzaban la luz."],
    ["A20.S07","gallery_opening","Algo cayó desde lo alto."]
  ];
  const cues=JSON.parse(JSON.stringify(contract.avanza_197_dialogue_cues));
  for(const [scene,id,span] of details){
    if(!manuscript.includes(span))throw Error("Missing literal manuscript span "+id);
    if(preview)cues.narrative_focus_212.a20_cues.push({scene,id,source_substring:span,mode:"scene",voice:"Narración",visual_focus:null,requires:[]});
  }
  const sub=(a,b)=>{const i=js.indexOf(a),j=js.indexOf(b,i+a.length);if(i<0||j<=i)throw Error("Source changed: "+a);return js.slice(i,j);};
  let src=sub("  function cueProof","  function draw(canvas)")+sub("  function paragraphs","  function sceneTitle");
  const rendering=sub("openingTovanLayout=","const choices=choicesMarkup()");
  const opening=rendering.slice("openingTovanLayout=".length,rendering.indexOf(",portraitLayout="));
  const state={snapshot:null,story:{scenes:{},dialogue_cues:cues},portraits:{assets:{"tovan-dialogue-neutral-alpha-v001":{available:true},"edris-dialogue-neutral-alpha-v001":{available:true}}},showResult:false,result:null};
  const doc={createElement:()=>({getContext:()=>({measureText:t=>({width:t.length*9})})})},win={innerWidth:292};
  // Separate only exact, eligible quote/object spans. All text stays in its original order.
  function readingBeats(s,paragraph,state){
    const matches=[];
    const dialogue=state.story.dialogue_cues.a20_cues.lines;
    const focus=state.story.dialogue_cues.narrative_focus_212.a20_cues;
    for(const item of [...dialogue,...focus.filter(x=>x.mode==="scene"&&["entrance_thread","gallery_light","chalk_mark","silk_column","gallery_opening"].includes(x.id))]){
      if(item.scene!==s.scene_id)continue;
      const phrase=item.source_substring.replace(/\[R\]/g,"Tovan");
      let at=paragraph.indexOf(phrase);
      if(at<0)continue;
      let end=at+phrase.length;
      // Retain surrounding authored quotation marks and trailing punctuation; no new punctuation.
      if(at>0&&paragraph[at-1]==="«")at--;
      while(end<paragraph.length&&/[».!?;,]/.test(paragraph[end]))end++;
      matches.push({at,end});
    }
    matches.sort((a,b)=>a.at-b.at||b.end-a.end);
    const out=[];let cursor=0;
    for(const hit of matches){if(hit.at<cursor)continue;const before=paragraph.slice(cursor,hit.at).trim();if(before)out.push(before);out.push(paragraph.slice(hit.at,hit.end).trim());cursor=hit.end;}
    const tail=paragraph.slice(cursor).trim();if(tail)out.push(tail);
    return out.length?out:[paragraph];
  }
  if(preview){
    const replacements=[
      ['const pages=[],pageFocusCues=[],deviceWidth','const pages=[],pageFocusCues=[],pageDialogueCues=[],deviceWidth'],
      ['.map(x=>x.trim()).filter(Boolean)){\n      const focusCue=focusCueForParagraph(s,paragraph);','.map(x=>x.trim()).filter(Boolean).flatMap(p=>readingBeats(s,p,state))){\n      const focusCue=focusCueForParagraph(s,paragraph),speakerCue=dialogueFor(s,paragraph);'],
      ['pageFocusCues.push(focusCue);','pageFocusCues.push(focusCue);pageDialogueCues.push(speakerCue);'],
      ['state.pageFocusCues=pageFocusCues;','state.pageFocusCues=pageFocusCues;state.pageDialogueCues=pageDialogueCues;']
    ];
    for(const [from,to] of replacements){if(src.split(from).length!==2)throw Error("Preview boundary changed "+from);src=src.replace(from,to);}
  }
  const api=new Function("state","document","window","readingBeats",src+";return {paragraphs,dialogueFor,narrativeFocusLayout};")(state,doc,win,readingBeats);
  const openingFn=new Function("state","s","dialogue","focusLayout","focusCue","return "+(preview?"(focusCue?.mode==='scene'||focusCue?.mode==='reveal')?null:("+opening+")":opening));
  const tests=[];
  const cases=[
    {id:"opening_forest",scene:"A20.S01",location:"E",text:"La Arboleda de las Costillas tenía sus propios sonidos.",sceneOnly:true},
    {id:"quiet_entrance",scene:"A20.S01",location:"E",text:"Pero junto a la grieta, no se oía nada.",sceneOnly:true},
    {id:"edris_warning",scene:"A20.S01",location:"E",text:"—Le dije que no bajara más allá de donde pudiera ver la luz.",speaker:"Edris"},
    {id:"edris_reply",scene:"A20.S01",location:"E",facts:["a20_exit_reference_known"],text:"—Si oyes mi voz, no sigas buscando otro camino sin avisar",speaker:"Edris"},
    {id:"tovan_reply",scene:"A20.S02",location:"G",facts:["a20_fen_contact"],text:"—Estoy aquí. No te muevas hasta que vea dónde estás",speaker:"Tovan"},
    {id:"tovan_chalk",scene:"A20.S02",location:"G",facts:["a20_gallery_reference_seen"],text:"Tovan comparó la marca con la entrada. Recordó el punto desde el que podría regresar",focus:"Tovan"},
    {id:"gallery_body",scene:"A20.S02",location:"G",text:"Tovan avanzó hasta una galería en la que el suelo estaba cubierto de envoltorios blancos.",sceneOnly:true},
    {id:"entrance_thread",scene:"A20.S01",location:"E",text:details[0][2],sceneOnly:true},
    {id:"gallery_light",scene:"A20.S02",location:"G",text:details[1][2],sceneOnly:true},
    {id:"chalk_mark",scene:"A20.S02",location:"G",text:details[2][2],sceneOnly:true},
    {id:"silk_column",scene:"A20.S03",location:"C",stage:"REVEAL",text:details[3][2],sceneOnly:true},
    {id:"gallery_opening",scene:"A20.S07",location:"C",stage:"COMBAT",text:details[4][2],sceneOnly:true},
    {id:"mixed_quote",scene:"A20.S01",location:"E",text:"Edris estaba arrodillada ante una cesta volcada. —Fen venía por aquí. Señaló una abertura entre las raíces.",mixed:true}
  ];
  for(const width of [260,292,442]){
    win.innerWidth=width;
    for(const t of cases){
      const s=state.snapshot={scene_id:t.scene,location:t.location,stage:t.stage||"STORY",facts:t.facts||[],fen_status:"unknown"};
      state.story.scenes={[t.scene]:t.text};state.pageDialogueCues=[];const pages=api.paragraphs();
      const rows=pages.map((page,i)=>{const cue=state.pageFocusCues[i],dialogue=preview?state.pageDialogueCues[i]:api.dialogueFor(s,page),focusLayout=api.narrativeFocusLayout(cue),opening=openingFn(state,s,dialogue,focusLayout,cue);return {page,mode:cue?.mode,speaker:dialogue?.speaker,focus:cue?.visual_focus,opening:!!opening};});
      const normalized=v=>v.replace(/\s+/g," ").trim();
      const intact=normalized(pages.join(" "))===normalized(t.text);
      let ok=intact;
      if(t.speaker)ok=ok&&rows.length>0&&rows.every(x=>x.speaker===t.speaker);
      if(t.sceneOnly)ok=ok&&rows.length>0&&rows.every(x=>x.mode==="scene"&&!x.opening&&!x.speaker);
      if(t.focus)ok=ok&&rows.every(x=>x.focus===t.focus);
      if(t.mixed)ok=ok&&rows.some(x=>x.speaker==="Edris"&&x.page.includes("Fen venía"))&&rows.some(x=>x.mode==="scene"&&!x.opening&&x.page.includes("Señaló"))&&rows.filter(x=>x.page.includes("Señaló")).every(x=>!x.speaker);
      tests.push({id:t.id,width,pass:!!ok,intact,rows});
    }
  }
  return tests;
}
const result=checkReading(read("tools/nexus-studio/static/a20-quest.js"),read("docs/adventures/RB03/RB-A20-reina-hilos-negros.md"),JSON.parse(read("docs/adventures/RB03/A01_A20_INTERACCIONES_PROGRESION_V001.json")),process.argv.includes("--preview-fix"));console.log(JSON.stringify({passed:result.filter(x=>x.pass).length,total:result.length,result},null,2));process.exitCode=result.every(x=>x.pass)?0:1;
