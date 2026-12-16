/* RB06: generated inspector async identity/revision boundary regression.
 * Run: node tools/rb06/check_inspector_binding.cjs <staging-dir>
 * DOM and network are simulated; this is not a browser/HTTP test.
 */
"use strict";
async function probe(source){
 const checks={};
 function make(){
  class Node{
   constructor(tag){this.tag=tag;this.children=[];this.handlers={};this.open=false;this.isConnected=true;this.textContent="";this.className="";this.ownerDocument=doc;}
   append(...nodes){this.children.push(...nodes);}
   replaceChildren(...nodes){for(const n of this.children)n.isConnected=false;this.children=nodes;}
   querySelector(tag){return this.children.find(n=>n.tag===tag)||null;}
   closest(){return null;}
   addEventListener(event,fn){(this.handlers[event]??=[]).push(fn);}
   async toggle(value){this.open=value;await Promise.all((this.handlers.toggle||[]).map(fn=>fn()));}
   get text(){return this.textContent+" "+this.children.map(n=>n.text).join(" ");}
  }
  const doc={createElement:tag=>new Node(tag)},mount=new Node("div"),win={};
  Function("window",source)(win);
  let current=true,requests=[],pending=[];
  const sessionId="a".repeat(40),revision=1;
  const options={sessionId,revision,isCurrent:(id,r)=>current&&id===sessionId&&r===revision,
   request:(...args)=>{requests.push(args);return new Promise((resolve,reject)=>pending.push({resolve,reject}));}};
  const attach=()=>win.NexusA01InspectorCandidate.attach(mount,options);
  return {mount,attach,requests,pending,leave(){current=false},sessionId,revision};
 }
 const dimensions=Object.fromEntries(["wisdom","bonds","legacy","personality","gift_mastery","weapon_mastery","techniques","guide"].map(k=>[k,{evaluation:"not_evaluated",before:null,after:null}]));
 const good={status:"verified",namespace:"a01",scope:"local_lab_only",campaign_write:false,revision:1,summary:{knowledge:["Cartas de otros inviernos"],memory:null,chronicle:[]},dimensions,events:[{revision:1,receipt_valid:true,requested_action:"ask_private",delta:{facts:["letters_maela_testimony"]}}]};
 const visible=m=>m.mount.text.includes("Revisión confirmada 1");
 const unconfirmed=m=>m.mount.text.includes("No verificable")&&!m.mount.text.includes("Revisión confirmada");
 let m=make(),panel=m.attach();
 checks.closed_initial_no_request=!panel.open&&m.requests.length===0;
 let p=panel.toggle(true);checks.get_only=m.requests.length===1&&m.requests[0].length===1&&m.requests[0][0]==="/a01/sessions/"+m.sessionId+"/inspector?revision=1";
 m.pending[0].resolve({session_id:m.sessionId,inspector:good});await p;
 checks.valid_same_session_and_revision=visible(m)&&m.mount.querySelector("details").open;
 await m.mount.querySelector("details").toggle(false);
 checks.close_rearms_without_network=m.requests.length===1&&!m.mount.querySelector("details").open;
 p=m.mount.querySelector("details").toggle(true);m.pending[1].resolve({session_id:m.sessionId,inspector:good});await p;
 checks.reopen_reads_again=m.requests.length===2&&visible(m);
 m=make();panel=m.attach();p=panel.toggle(true);m.pending[0].resolve({session_id:"b".repeat(40),inspector:good});await p;
 checks.other_session_rejected=unconfirmed(m);
 m=make();panel=m.attach();p=panel.toggle(true);m.pending[0].resolve({session_id:m.sessionId,inspector:{...good,revision:2}});await p;
 checks.other_revision_rejected=unconfirmed(m);
 m=make();panel=m.attach();p=panel.toggle(true);m.leave();m.pending[0].resolve({session_id:m.sessionId,inspector:good});await p;
 checks.navigation_discards_inflight=!visible(m);
 m=make();panel=m.attach();p=panel.toggle(true);m.mount.isConnected=false;m.pending[0].resolve({session_id:m.sessionId,inspector:good});await p;
 checks.detached_mount_discards_inflight=!visible(m);
 m=make();panel=m.attach();p=panel.toggle(true);await panel.toggle(false);m.pending[0].resolve({session_id:m.sessionId,inspector:good});await p;
 checks.close_discards_inflight=!visible(m)&&!panel.open;
 m=make();panel=m.attach();p=panel.toggle(true);await panel.toggle(false);let p2=panel.toggle(true);
 m.pending[0].resolve({session_id:m.sessionId,inspector:good});await p;
 checks.old_request_cannot_overwrite_reopened=!visible(m);
 m.pending[1].resolve({session_id:m.sessionId,inspector:good});await p2;
 checks.latest_request_visible=visible(m);
 m=make();panel=m.attach();p=panel.toggle(true);m.pending[0].reject(Error("offline"));await p;
 checks.offline_no_asserted_gains=unconfirmed(m);
 m=make();panel=m.attach();p=panel.toggle(true);m.pending[0].resolve({session_id:m.sessionId,inspector:{...good,events:[{revision:1,receipt_valid:false}]}});await p;
 checks.invalid_receipt_no_asserted_gains=unconfirmed(m);
 return checks;
}
module.exports={probe};
if(typeof require!=="undefined"&&require.main===module){
 const fs=require("node:fs"),path=require("node:path");
 const source=fs.readFileSync(path.join(process.argv[2],"tools/nexus-studio/static/a01-inspector.js"),"utf8");
 probe(source).then(checks=>{const passed=Object.values(checks).filter(Boolean).length;console.log(JSON.stringify({checks,passed,total:Object.keys(checks).length},null,2));process.exitCode=passed===Object.keys(checks).length?0:1;}).catch(e=>{console.error(e);process.exitCode=1;});
}
