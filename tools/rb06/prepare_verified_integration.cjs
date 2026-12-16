/* RB06: material staging of merged #318/#327 into existing RM09 and Studio.
 * Run: node tools/rb06/prepare_verified_integration.cjs <checkout> <empty-dir-outside-checkout>
 * Produces complete files and SHA manifest. Never edits checkout or deploys.
 */
"use strict";
const P={
 engine:"prototype/runemotion-m01/engine.py",
 cli:"prototype/runemotion-m01/rm09_cli.py",
 bridge:"tools/nexus-studio/rm09_bridge.py",
 portal:"tools/nexus-studio/app.py",
 app:"tools/nexus-studio/static/app.js",
 index:"tools/nexus-studio/static/index.html",
 atomic:"tools/rb06/check_lab_atomic.py",
 inspector:"tools/rb06/a01_inspector_candidate.py",
 view:"tools/rb06/a01_inspector_view_candidate.js",
 css:"tools/rb06/a01_inspector_view_candidate.css"
};
function once(s,a,b,label){
 if(s.split(a).length!==2)throw Error("Anchor changed: "+label);
 return s.replace(a,()=>b);
}
function part(s,start,end,fn){
 const i=s.indexOf(start),j=s.indexOf(end,i+start.length);
 if(i<0||j<0)throw Error("Block missing: "+start);
 return s.slice(0,i)+fn(s.slice(i,j))+s.slice(j);
}
function literal(s,key){
 const m=s.match(new RegExp("(?:^|\\n)"+key+"='''([\\s\\S]*?)'''"));
 if(!m)throw Error("Candidate constant missing: "+key);
 return m[1];
}
function prepare(f){
 let out={},checks=[];
 const change=(s,a,b,label)=>{const v=once(s,a,b,label);checks.push(label);return v;};
 let e=f[P.engine],atomic=f[P.atomic],method=literal(atomic,"METHOD");
 e=change(e,"    def lab_latest_event(self, namespace: str) -> dict[str, Any] | None:",method+"    def lab_latest_event(self, namespace: str) -> dict[str, Any] | None:\n        if namespace in {\"a01\", \"a20_battle\", \"a20_quest\"}:\n            return self.lab_read_bundle(namespace)[1]","verified latest receipt");
 e=change(e,literal(atomic,"OLD"),literal(atomic,"NEW"),"exact post-commit receipt");
 const seedMethod='    @staticmethod\n    def _verified_initial_lab(namespace, snapshot):\n        """Require the canonical authored seed for known history namespaces."""\n        try:\n            if namespace == "a01":\n                seed = initial_a01_snapshot(namespace)\n            elif namespace == "a20_battle":\n                seed = initial_a20_battle_snapshot(namespace, ruleset=snapshot.get("ruleset"))\n            elif namespace == "a20_quest":\n                seed = initial_a20_quest_snapshot(namespace, ruleset=snapshot.get("ruleset"))\n            else:\n                return True\n            return canonical(seed) == canonical(snapshot)\n        except (ValueError, TypeError, KeyError):\n            return False\n\n';
 e=change(e,"    def lab_create(self, namespace: str, snapshot: dict[str, Any])",seedMethod+"    def lab_create(self, namespace: str, snapshot: dict[str, Any])","seed helper");
 e=change(e,'            raise ConflictError("lab namespace is invalid")\n        with self._connection() as db:', '            raise ConflictError("lab namespace is invalid")\n        if not self._verified_initial_lab(namespace, snapshot):\n            raise ConflictError("invalid authored lab seed")\n        with self._connection() as db:',"seed guard before insert");
 e=change(e,'        if revision == 0:\n            if events or snapshot.get("last_event_id") is not None:', '        if revision == 0:\n            if not self._verified_initial_lab(namespace, snapshot):\n                raise PersistenceError("invalid authored lab seed")\n            if events or snapshot.get("last_event_id") is not None:',"seed guard before mutation");
 out[P.engine]=e;
 let c=f[P.cli];
 c=change(c,'    sub.add_parser("a01-resume")','    sub.add_parser("a01-resume")\n    inspector = sub.add_parser("a01-inspect")\n    inspector.add_argument("--revision", type=int, required=True)',"CLI inspector arguments");
 c=change(c,'    try:\n        store = EventStore(args.db, fail_before_commit=(', '    # Read-only inspection must precede EventStore initialization.\n    if args.command == "a01-inspect":\n        from a01_inspector import inspect_a01\n        view = inspect_a01(args.db, expected_revision=args.revision)\n        emit({"status": "ok" if view["status"] == "verified" else "rejected",\n              "snapshot": None, "event": None, "trace": ["readback_ok"] if view["status"] == "verified" else [],\n              "presentation": {"choices": [], "played_cues": []}, "inspector": view})\n        return 0\n\n    try:\n        store = EventStore(args.db, fail_before_commit=(', "read-only CLI before DB creation");
 const eventExpr='({**latest["result"], "event_id": latest["request"]["event_id"], "revision": latest["request"]["revision"]} if latest else None)';
 for(const [prefix,next,init] of [["battle","quest","initial_a20_battle_snapshot"],["quest","a01","initial_a20_quest_snapshot"],["a01","sanctuary","initial_a01_snapshot"]]){
  c=part(c,'    if args.command.startswith("'+prefix+'-"):', '    if args.command.startswith("'+next+'-"):',s=>{
   const a='                snapshot, created = store.lab_create(namespace, '+init+'(namespace))';
   if(prefix==="a01"){
    s=change(s,a+'\n                event = store.lab_latest_event(namespace)',a+'\n                snapshot, event = store.lab_read_bundle(namespace)',prefix+" init bundle");
    s=change(s,'                snapshot = store.lab_state(namespace)\n                if snapshot is None:', '                snapshot, event = store.lab_read_bundle(namespace)\n                if snapshot is None:',prefix+" resume bundle");
    s=change(s,'                event = store.lab_latest_event(namespace)\n                if event and event.get("snapshot") != snapshot:', '                if event and event.get("snapshot") != snapshot:',prefix+" remove second read");
    // Identity is required by the bridge, including legacy events.
    s=s.split('"event": event["result"] if event else None').join('"event": ({**event["result"], "event_id": event["request"]["event_id"], "revision": event["request"]["revision"]} if event else None)');
    return s;
   }
   s=change(s,a+'\n                latest = store.lab_latest_event(namespace)\n                state = latest["snapshot"] if latest else snapshot',a+'\n                state, latest = store.lab_read_bundle(namespace)',prefix+" init bundle");
   s=change(s,'                snapshot = store.lab_state(namespace)\n                if snapshot is None:', '                snapshot, latest = store.lab_read_bundle(namespace)\n                if snapshot is None:',prefix+" resume bundle");
   s=change(s,'                latest = store.lab_latest_event(namespace)\n', '',prefix+" remove second read");
   if(prefix==="battle")s=change(s,'                event = latest["result"] if latest else None','                event = '+eventExpr,prefix+" init identity");
   else s=s.split('"event": latest["result"] if latest else None').join('"event": '+eventExpr);
   return s;
  });
 }
 out[P.cli]=c;
 let b=f[P.bridge];
 b=change(b,'"a01-init", "a01-resume", "a01-act",','"a01-init", "a01-resume", "a01-act", "a01-inspect",',"bridge allowlist");
 b=change(b,'    def a01_resume(self, session_id: str) -> dict[str, Any]:\n        return self.call(session_id, "a01-resume")','    def a01_resume(self, session_id: str) -> dict[str, Any]:\n        return self.call(session_id, "a01-resume")\n\n    def a01_inspect(self, session_id: str, expected_revision: int) -> dict[str, Any]:\n        if type(expected_revision) is not int or expected_revision < 0:\n            raise ValueError("invalid expected revision")\n        result = self.call(session_id, "a01-inspect", "--revision", str(expected_revision))\n        view = result.get("inspector")\n        if not isinstance(view, dict):\n            raise EngineError("invalid inspector response")\n        if view.get("status") == "verified" and (result.get("status") != "ok" or view.get("namespace") != "a01" or view.get("revision") != expected_revision or view.get("campaign_write") is not False):\n            raise EngineError("inspector revision or scope mismatch")\n        return view',"bridge inspector");
 // A missing/unconfirmed resume must not subtract from None or dispatch a write.
 for(const [name,next] of [["quest_action","battle_resume"],["battle_action",null]]){
  const fn=s=>change(s,'        revision = snapshot.get("revision")\n        if expected_revision == revision - 1:', '        revision = snapshot.get("revision")\n        if current.get("status") not in {"ok", "replay"} or type(revision) is not int:\n            return {**current, "status": "rejected", "event": None,\n                    "presentation": {**current.get("presentation", {}), "choices": [], "body_cues": [], "effect_cues": [], "fallback": True, "boundary": "TECH_CHECKPOINT"}}\n        if expected_revision == revision - 1:',name+" invalid resume guard");
  b=next?part(b,"    def "+name+"(","    def "+next+"(",fn):b.slice(0,b.indexOf("    def "+name+"("))+fn(b.slice(b.indexOf("    def "+name+"(")));
 }
 b=change(b,'        if (expected_revision != revision or snapshot.get("stage") != "PRE_DECISION"\n                or snapshot.get("finished") is not False):','        if (expected_revision != revision or snapshot.get("stage") != "PRE_DECISION"\n                or snapshot.get("finished") is not False or action not in current.get("presentation", {}).get("choices", [])):','battle eligibility before write');
 out[P.bridge]=b;
 let h=f[P.portal];
 h=change(h,'"/static/a20-hit-response.js"}:', '"/static/a20-hit-response.js", "/static/a01-inspector.js", "/static/a01-inspector.css"}:',"static allowlist");
 h=change(h,'STATIC_DIR / "a20-hit-response.js", DEFAULT_CLI,','STATIC_DIR / "a20-hit-response.js", STATIC_DIR / "a01-inspector.js", STATIC_DIR / "a01-inspector.css", STATIC_DIR / "index.html", REPO_ROOT / "prototype/runemotion-m01/a01_inspector.py", DEFAULT_CLI,',"inspector assets included in build identity");
 const route='        if path.startswith("/api/v1/a01/sessions/") and path.endswith("/inspector"):\n            parts = path.strip("/").split("/")\n            if len(parts) != 6 or parts[:4] != ["api", "v1", "a01", "sessions"]:\n                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Ruta no encontrada."})\n                return\n            session_id = parts[4]\n            query = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query, keep_blank_values=True)\n            values = query.get("revision", [])\n            if set(query) != {"revision"} or len(values) != 1 or not re.fullmatch(r"[0-9]{1,12}", values[0]):\n                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Revisión inválida."})\n                return\n            if not SESSION_RE.fullmatch(session_id):\n                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Partida A01 no encontrada."})\n                return\n            with self.app.session_lock(session_id):\n                if not self.app.a01_session_row(session_id):\n                    self.send_json(HTTPStatus.NOT_FOUND, {"error": "Partida A01 no encontrada."})\n                    return\n                try:\n                    view = self.app.bridge.a01_inspect(session_id, int(values[0]))\n                except (EngineError, ValueError, sqlite3.Error, OSError):\n                    view = {"status": "unconfirmed", "summary": None, "events": []}\n            # Unlike resume, inspection never updates the session registry.\n            self.send_json(HTTPStatus.OK, {"session_id": session_id, "inspector": view})\n            return\n';
 h=part(h,"    def do_GET(self)","    def do_POST(self)",s=>change(s,'        if path.startswith("/api/v1/a01/sessions/"):',route+'        if path.startswith("/api/v1/a01/sessions/"):',"authenticated inspector GET"));
 out[P.portal]=h;
 let index=f[P.index];
 index=change(index,'  <script defer src="./static/app.js?v=__BUILD_ID__"></script>','  <link rel="stylesheet" href="./static/a01-inspector.css?v=__BUILD_ID__">\n  <script defer src="./static/a01-inspector.js?v=__BUILD_ID__"></script>\n  <script defer src="./static/app.js?v=__BUILD_ID__"></script>',"versioned assets");
 out[P.index]=index;
 let app=f[P.app];
 // Append outside the a01-device and its layout; no change to native story markup.
 app=part(app,"  async function renderA01(){","  async function renderPortraitReview(){",s=>change(s,'    mountWatchDialogue(main);','    if(s && a01.sessionId && window.NexusA01InspectorCandidate?.attach){\n      const mount=document.createElement("div");main.append(mount);\n      window.NexusA01InspectorCandidate.attach(mount,{sessionId:a01.sessionId,revision:s.revision,request,isCurrent:(id,rev)=>route==="a01"&&epoch===viewEpoch&&a01.sessionId===id&&a01.snapshot?.revision===rev});\n    }\n    mountWatchDialogue(main);',"external inspector mount"));
 out[P.app]=app;
 out["prototype/runemotion-m01/a01_inspector.py"]=f[P.inspector];
 out["tools/nexus-studio/static/a01-inspector.css"]=f[P.css];
 const attach='  function attach(mount, options) {\n    const {sessionId,revision,request,isCurrent}=options;\n    const current=()=>mount.isConnected && isCurrent(sessionId,revision);\n    const d=mount.ownerDocument, panel=d.createElement("details"), heading=d.createElement("summary");\n    panel.className="rb06-inspector";heading.textContent="Evaluación de la interacción";panel.append(heading);mount.replaceChildren(panel);\n    let sequence=0;\n    panel.addEventListener("toggle",async()=>{\n      const token=++sequence;\n      if(!panel.open||!current())return;\n      let view;\n      try{\n        const response=await request("/a01/sessions/"+encodeURIComponent(sessionId)+"/inspector?revision="+encodeURIComponent(revision));\n        if(response?.session_id===sessionId&&response?.inspector?.revision===revision)view=response.inspector;\n      }catch{}\n      if(token!==sequence||!panel.open||!current())return;\n      render(mount,view,revision);\n      // render replaces the panel; attach a fresh loader for the next opening.\n      const rendered=mount.querySelector("details");\n      rendered?.addEventListener("toggle",()=>{if(!rendered.open&&current())attach(mount,options);});\n    });\n    return panel;\n  }\n';
 out["tools/nexus-studio/static/a01-inspector.js"]=change(f[P.view],"  window.NexusA01InspectorCandidate = {render};",attach+"  window.NexusA01InspectorCandidate = {render,attach};","session/revision-bound async view");
 return {out,checks};
}
module.exports={P,prepare};
if(typeof require!=="undefined"&&require.main===module){
 const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),cp=require("node:child_process");
 const [rootArg,destArg]=process.argv.slice(2);if(!rootArg||!destArg)throw Error("usage: checkout empty-outside-dir");
 const root=fs.realpathSync(rootArg),dest=path.resolve(destArg);
 let ancestor=dest;while(!fs.existsSync(ancestor)){const parent=path.dirname(ancestor);if(parent===ancestor)throw Error("No output ancestor");ancestor=parent;}
 const actual=path.resolve(fs.realpathSync(ancestor),path.relative(ancestor,dest));
 if([dest,actual].some(p=>p===root||p.startsWith(root+path.sep)))throw Error("Output must be outside checkout");
 if(fs.existsSync(dest)){const real=fs.realpathSync(dest);if(real===root||real.startsWith(root+path.sep)||fs.readdirSync(dest).length)throw Error("Unsafe or nonempty output");}
 const f=Object.fromEntries(Object.values(P).map(p=>[p,fs.readFileSync(path.join(root,p),"utf8")]));
 const {out,checks}=prepare(f);const sha=s=>crypto.createHash("sha256").update(s).digest("hex");
 // Check complete generated source syntax before writing staging files.
 for(const [p,s] of Object.entries(out)){
  if(p.endsWith(".py")){const x=cp.spawnSync("python3",["-c","import sys; compile(sys.stdin.read(),sys.argv[1],'exec')",p],{input:s,encoding:"utf8"});if(x.status!==0)throw Error(x.stderr||"Python compile failed: "+p);}
  if(p.endsWith(".js"))new Function(s);
 }
 fs.mkdirSync(dest,{recursive:true});
 for(const [p,s] of Object.entries(out)){const target=path.join(dest,p);fs.mkdirSync(path.dirname(target),{recursive:true});fs.writeFileSync(target,s,{flag:"wx"});}
 const manifest={checks,files:Object.entries(out).map(([p,s])=>({path:p,before:f[p]?sha(f[p]):null,after:sha(s)})),sourceInputs:Object.entries(f).map(([p,s])=>({path:p,sha256:sha(s)}))};
 fs.writeFileSync(path.join(dest,"rb06-integration-manifest.json"),JSON.stringify(manifest,null,2)+"\n",{flag:"wx"});console.log(JSON.stringify(manifest,null,2));
}
