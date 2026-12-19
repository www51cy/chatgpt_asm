"use strict";
// D03 audit regression; pure finite fixtures, no ASM machine imports.
function verifyD03Revision(c,doc,csv){
 const eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y),assert=(ok,m)=>{if(!ok)throw Error(m)},tests={};
 const test=(id,f)=>{assert(f(),id);tests[id]="PASS"};
 const mod=x=>((x%3)+3)%3,trits=a=>Array.isArray(a)&&a.every(x=>Number.isInteger(x)&&x>=0&&x<3);
 // AUD-01. Exact neighborhood part of frozen widened law.py, with integer arithmetic.
 function window(n,k){return Array.from({length:7},(_,i)=>Math.floor(n/3**(i+7*k))%3)}
 function nw(c,w,n,b,k){assert(c.length===7&&w.length===7&&trits(c)&&trits(w),"local legal trits");let carry=0;const q=c[c[0]%7],mode=(c[1]+w[1])%3,out=[];for(let i=0;i<7;i++){const digit=Math.floor((n+q)/3**(i+7*k))%3;const x=2**b*w[i]+digit+carry;out.push(x%3);carry=Math.floor(x/3);if(i===0&&mode===1||i===1&&mode===2)carry=0;}return out}
 const zero=Array(7).fill(0),inputs=[[0,8],[65,8],[127,8],[0xc280,16],[0xdfbf,16],[0xe0a080,24],[0xed9fbf,24],[0xee8080,24],[0xf0908080,32],[4103061439,32]];
 const zeroRecovered=inputs.map(([n,b])=>[0,1,2].flatMap(k=>nw(zero,zero,n,b,k)).reduce((s,d,j)=>s+d*3**j,0));
 test("AUD01_full_zero_inverse_boundary",()=>eq(zeroRecovered,inputs.map(x=>x[0]))&&c.revision_contract["D03-AUD-01"].prestate==="48_TRIT_ALL_ZERO_ALGEBRAIC"&&doc.includes("全部c,w,T,r=0"));
 const nonzero=nw(zero,[1,0,0,0,0,0,0],65,8,0);
 test("AUD01_q_zero_alone_counterexample",()=>eq(window(65,0),[2,0,1,2,0,0,0])&&eq(nonzero,[0,2,2,2,0,1,0])&&!eq(nonzero,window(65,0)));
 // AUD-02. Exact finite check of deterministic factorization, including missing action/termination.
 function factor(states,actions,project,terminal,step){
  const ix=new Map(states.map(s=>[s.id,s]));
  for(const a of states)for(const b of states)if(eq(project(a),project(b))){
   if(!eq(terminal(a),terminal(b)))return false;
   for(const u of actions){const x=step(a,u),y=step(b,u);if(x===null&&y===null)continue;if(x===null||y===null||!ix.has(x.next)||!ix.has(y.next)||!eq(x.out,y.out)||!eq(project(ix.get(x.next)),project(ix.get(y.next))))return false}
  }return true
 }
 const xs=[{id:0,x:0},{id:1,x:1}];
 test("AUD02_clamped_common_input_passes",()=>factor(xs,[0,1],s=>0,s=>false,(s,u)=>({next:s.id,out:u})));
 test("AUD02_hidden_efflux_invalidates_quotient",()=>!factor(xs,[0,1],s=>0,s=>false,(s,u)=>({next:s.id,out:[u,s.x]}))&&!factor(xs,[0],s=>0,s=>false,(s,v)=>({next:s.id,out:s.x})));
 const es=Array.from({length:8},(_,id)=>({id,x:(id>>2)&1,e:(id>>1)&1,log:id&1}));
 const closed=(s,v)=>{if(v===1&&s.e===1)return null;const u=s.x^s.e^v,ne=s.e^v;return{next:4*s.x+2*ne+(1-s.log),out:u}};
 test("AUD02_composed_projection_passes_with_efflux_and_environment",()=>factor(es,[0,1],s=>[s.x,s.e],s=>s.e===1,closed));
 test("AUD02_omitted_environment_or_termination_rejected",()=>!factor(es,[0,1],s=>s.x,s=>s.e===1,closed)&&!factor(es,[0,1],s=>s.x,s=>false,closed)&&!factor(xs,[0],s=>0,s=>s.x===1,(s,u)=>({next:s.id,out:0})));
 // AUD-03. External monitor for a finite certificate fixture, not a physical or causal engine.
 // Each record is one micro-event boundary. Fixture certificates are given, not discovered.
 function prefix(events,word){let k=0;for(const e of events)if(e.kind===word[k])k++;return k===word.length}
 function monitor(start,events,rounds){
  let required=new Set(start),last=new Map(),pending=null,round=0,txn=null,consumed=new Set();
  const usedReceipts=new Set(),roleKey=(role,version,carrier)=>JSON.stringify([role,version,carrier]);
  const status=(state,why)=>({state,why,accepted_rounds:round});
  const key=x=>typeof x==="string"&&x.trim().length>0;
  if(!required.size||required.size!==start.length||!start.every(key)||events[0]?.kind!=="init"||events[0].complete!==true)
   return status("OPEN","missing initial coverage");
  function liveAt(e){
   if(!Array.isArray(e.live))return {error:"OPEN"};
   const live=new Map(),carriers=new Set(),lost=new Set();
   for(const x of e.live){
    if(!x||x.known!==true||typeof x.effective!=="boolean"||![x.role,x.version,x.carrier].every(key)
       ||live.has(x.role)||lost.has(x.role))return {error:"OPEN"};
    if(!x.effective){lost.add(x.role);continue}
    if(carriers.has(x.carrier))return {error:"FAIL"};
    live.set(x.role,x);carriers.add(x.carrier)
   }
   return {live,lost}
  }
  for(const [i,e] of events.entries()){
   if(!e||!["init","form","consume","produce","replace","observe","gap"].includes(e.kind)||(i&&e.kind==="init"))
    return status("OPEN","unknown boundary");
   const f=liveAt(e);if(f.error)return status(f.error,"unverified/ambiguous live witness");
   const live=f.live,keep=new Set(required);if(pending)keep.add(pending);
   for(const role of keep){
    const x=live.get(role),p=last.get(role);
    if(!x)return status(i&&(f.lost.has(role)||e.complete===true)?"FAIL":"OPEN","lost or unverified role "+role);
    if(p&&(p.version!==x.version||p.carrier!==x.carrier)){
     if(!e.replacements?.some(r=>r.role===role&&r.from===p.version&&r.to===x.version&&r.fromCarrier===p.carrier&&r.toCarrier===x.carrier&&r.equivalent===true&&r.endogenous===true))return status("OPEN","replacement not certified "+role)
    }
   }
   if(e.kind==="form"){
    if(round>=rounds.length||pending||e.role!==rounds[round]||required.has(e.role))return status("FAIL","not a strict planned extension");
    if(!live.has(e.role)||e.endogenous!==true||e.sourceCertified!==true||e.formationCause!==true)return status("OPEN","new formation unverified");
    // Certified source list must contain all required roles for this fixture.
    if(last.has(e.role)||!Array.isArray(e.sources)||e.sources.length!==required.size||
       ![...required].every(r=>last.has(r)&&e.sources.some(x=>x?.role===r&&x.version===last.get(r).version&&
         x.carrier===last.get(r).carrier&&x.certified===true)))return status("OPEN","formation sources not bound");
    pending=e.role;txn=e.txn;consumed=new Set();if(!txn)return status("OPEN","missing transaction")
   }else if(e.kind==="consume"){
    if(!pending||e.txn!==txn)return status("FAIL","wrong transaction");
    const roles=new Set([...required,pending]);const seenReceipts=new Set();
    if(!Array.isArray(e.receipts)||!e.receipts.length)return status("OPEN","missing receipts");
    for(const r of e.receipts){
     if(!roles.has(r.role)||r.version!==live.get(r.role)?.version||r.carrier!==live.get(r.role)?.carrier||r.actual!==true||r.dependent!==true||typeof r.id!=="string"||!r.id||seenReceipts.has(r.id)||usedReceipts.has(r.id))return status("OPEN","unbound or duplicate consumption");
     seenReceipts.add(r.id);usedReceipts.add(r.id);
     // Keep a role-version proof; an equivalent replacement before output must be reconsumed
     // or supported by an explicit bridge; fixture takes the stronger reconsumption rule.
     consumed.add(roleKey(r.role,r.version,r.carrier));
    }
   }else if(e.kind==="produce"){
    if(!pending||e.txn!==txn||e.productive!==true||e.dependencyCertified!==true)return status("OPEN","unverified production");
    if(![...required,pending].every(r=>consumed.has(roleKey(r,live.get(r)?.version,live.get(r)?.carrier))))return status("OPEN","not all roles consumed with live version");
    required.add(pending);pending=null;txn=null;round++;
   }
   last=live;
  }
  return pending||round!==rounds.length?status("OPEN","incomplete extensions"):status("PASS","terminal required set retained");
 }
 const role=(r,v=r+"1")=>({role:r,version:v,carrier:"cell-"+v,known:true,effective:true});
 const A=role("A"),B=role("B"),C=role("C"),A2=role("A","A2");
 const receipt=(r,i)=>({role:r.role,version:r.version,carrier:r.carrier,id:i,actual:true,dependent:true});
 const form=(r,live,old,txn)=>({kind:"form",role:r.role,live,txn,endogenous:true,sourceCertified:true,formationCause:true,sources:old.map(x=>({role:x.role,version:x.version,carrier:x.carrier,certified:true}))});
 const consume=(live,txn,pre)=>({kind:"consume",live,txn,receipts:live.map((x,i)=>receipt(x,pre+i))});
 const produce=(live,txn)=>({kind:"produce",live,txn,productive:true,dependencyCertified:true});
 const init={kind:"init",complete:true,live:[A]},swap=[init,{kind:"observe",complete:true,live:[B]}];
 test("AUD03_ordered_word_not_coexistence",()=>prefix(swap,["init","observe"])&&monitor(["A"],swap,["B"]).state==="FAIL");
 const r1=[init,form(B,[A,B],[A],"T1"),consume([A,B],"T1","r1-"),produce([A,B],"T1")];
 const r2=[...r1,form(C,[A,B,C],[A,B],"T2"),consume([A,B,C],"T2","r2-"),produce([A,B,C],"T2")];
 test("AUD03_two_certified_extensions_fixture",()=>eq(monitor(["A"],r2,["B","C"]),{state:"PASS",why:"terminal required set retained",accepted_rounds:2}));
 test("AUD03_loss_after_production_cannot_be_repaired",()=>monitor(["A"],[...r1,{kind:"gap",complete:true,live:[B]},...r2.slice(4)],["B","C"]).state==="FAIL"&&monitor(["A"],[...r1,{kind:"gap",complete:true,live:[A]}],["B"]).state==="FAIL");
 const repl={kind:"replace",live:[A2,B],replacements:[{role:"A",from:A.version,to:A2.version,fromCarrier:A.carrier,toCarrier:A2.carrier,equivalent:true,endogenous:true}]};
 const rrep=[...r1.slice(0,2),repl,consume([A2,B],"T1","rr-"),produce([A2,B],"T1")];
 test("AUD03_certified_equivalent_replacement_retains_role",()=>monitor(["A"],rrep,["B"]).state==="PASS"&&monitor(["A"],rrep.map(e=>e.kind==="replace"?{...e,replacements:[]}:e),["B"]).state==="OPEN");
 test("AUD03_wrong_transaction_or_duplicate_receipt_rejected",()=>monitor(["A"],[...r1.slice(0,2),consume([A,B],"bad","r-"),r1[3]],["B"]).state==="FAIL"&&monitor(["A"],[...r1.slice(0,2),{...r1[2],receipts:[receipt(A,"same"),receipt(B,"same")]},r1[3]],["B"]).state==="OPEN");
 test("AUD03_missing_cause_and_stale_version_are_open",()=>monitor(["A"],[init,{...r1[1],formationCause:false},...r1.slice(2)],["B"]).state==="OPEN"&&monitor(["A"],[...r1.slice(0,3),repl,produce([A2,B],"T1")],["B"]).state==="OPEN");
 test("AUD03_unknown_witness_not_pass",()=>monitor(["A"],[...r1,{kind:"observe",live:[A,{...B,known:false}]}],["B"]).state==="OPEN");
 // G2/G5 boundary: receipt identity and role-version proof use disjoint namespaces.
 test("AUD03_receipt_id_cannot_forge_other_role",()=>monitor(["A"],[...r1.slice(0,2),{...r1[2],receipts:[receipt(A,"role:B:B1:cell-B1")]},r1[3]],["B"]).state==="OPEN");
 test("AUD03_receipt_replay_across_extensions_rejected",()=>monitor(["A"],[...r2.slice(0,5),{...r2[5],receipts:[receipt(A,"r1-0"),receipt(B,"r2-1"),receipt(C,"r2-2")]},r2[6]],["B","C"]).state==="OPEN");
 test("AUD03_no_anchor_no_source",()=>{const e=structuredClone(r2.slice(1));delete e[0].sources[0].version;
  const z=monitor(["A"],e,["B","C"]);return z.state==="OPEN"&&z.accepted_rounds===0});
 test("AUD03_source_tuple_required",()=>["version","carrier","certified","role"].every(k=>{
  const e=structuredClone(r2);delete e[1].sources[0][k];return monitor(["A"],e,["B","C"]).state==="OPEN"}));
 test("AUD03_incomplete_is_not_loss",()=>monitor(["A"],[...r1,{kind:"observe",live:[B]}],["B"]).state==="OPEN");
 test("AUD03_explicit_loss",()=>monitor(["A"],[...r1,{kind:"observe",live:[{...A,effective:false},B]}],["B"]).state==="FAIL");
 // AUD-04. Distinguish within-fiber variation, reference-set difference, and unproved nature.
 function novelty(domain,k0,ref){
  const fiber=domain.filter(x=>eq(x.K,k0));if(!fiber.length)return{within:"EMPTY",cross:"OPEN",endogenous:"UNPROVED"};
  const values=[...new Set(fiber.map(x=>JSON.stringify(x.N)))];
  const outside=ref?.compatible===true&&Array.isArray(ref.values)&&ref.values.length?values.filter(v=>!ref.values.some(x=>JSON.stringify(x)===v)):null;
  return {within:values.length>1?"VARIES":"CONSTANT",cross:outside===null?"OPEN":outside.length?(ref.complete===true?"NEW_OUTPUT_IN_DOMAIN":"SAMPLE_DIFFERENCE"):ref.complete===true?"NO_NEW_OUTPUT_IN_DOMAIN":"OPEN",endogenous:"UNPROVED"};
 }
 const cand=[{K:1,N:2}];
 test("AUD04_constant_fiber_can_have_cross_machine_new_output",()=>eq(novelty(cand,1,{compatible:true,complete:true,values:[0]}),{within:"CONSTANT",cross:"NEW_OUTPUT_IN_DOMAIN",endogenous:"UNPROVED"}));
 test("AUD04_reference_coverage_and_domain",()=>novelty(cand,1,{compatible:true,complete:false,values:[0]}).cross==="SAMPLE_DIFFERENCE"&&novelty(cand,1,{compatible:false,complete:true,values:[0]}).cross==="OPEN"&&novelty(cand,3,{compatible:true,complete:true,values:[0]}).within==="EMPTY"&&novelty(cand,1,{compatible:true,complete:true,values:[2]}).cross==="NO_NEW_OUTPUT_IN_DOMAIN"&&novelty([...cand,{K:1,N:0}],1,null).within==="VARIES");
 // AUD-05. Typed pairwise observation; audit versions and absent values are categorical.
 function difference(a,b){
  if(!a.legal||!b.legal||a.profile!==b.profile||!eq(a.input,b.input))return null;
  const nums=[],categories=[],names=new Set([...Object.keys(a.values),...Object.keys(b.values)]);
  for(const k of names){
   const x=a.values[k],y=b.values[k];
   if(!x||!y||!x.present||!y.present||x.type!==y.type||x.unit!==y.unit||x.identity!==y.identity){categories.push(k);continue}
   if(x.type==="trit"){if(!trits([x.value,y.value]))return null;nums.push([k,mod(y.value-x.value)])}
   else if(x.type==="stock"){if(![x.value,y.value].every(v=>Number.isSafeInteger(v)&&v>=0))return null;nums.push([k,y.value-x.value])}
   else if(!eq(x.value,y.value))categories.push(k);
  }return {nums,categories}
 }
 const item=(type,value,unit,identity)=>({type,value,unit,identity,present:true});
 const s0={legal:true,profile:"widened",input:"A",values:{cell:item("trit",2,"F3","slot1"),stock:item("stock",2,"cells","pool"),audit:item("audit","w1","id","slot1"),hole:item("trit",0,"F3","slot2")}};
 const s1={...s0,values:{...s0.values,cell:item("trit",0,"F3","slot1"),stock:item("stock",1,"cells","pool"),audit:item("audit","w2","id","slot1"),hole:{...s0.values.hole,present:false}}};
 test("AUD05_typed_difference_and_version",()=>eq(difference(s0,s1),{nums:[["cell",1],["stock",-1]],categories:["audit","hole"]}));
 test("AUD05_unaligned_profile_input_and_units",()=>difference(s0,{...s1,profile:"historical"})===null&&difference(s0,{...s1,input:"B"})===null&&difference(s0,{...s1,legal:false})===null&&difference(s0,{...s1,values:{...s1.values,stock:{...s1.values.stock,unit:"work"}}}).categories.includes("stock"));
 // AUD-06. Exact typed trace schema and membership checks, not causal proof.
 const lines=csv.trimEnd().split(/\r?\n/);const header=lines.shift();
 assert(header==="math_id,link_type,target_id,source_id,source_commit,source_blob,source_path,d04_obligation,source_relation,in_rule_sources","trace header");
 const rows=lines.map((l,i)=>{assert(/^"(?:[^"]|"")*"(?:,"(?:[^"]|"")*")*$/.test(l),"trace line "+i);return [...l.matchAll(/"((?:[^"]|"")*)"/g)].map(m=>m[1].replace(/""/g,'"'))});
 const keys=new Set();let normative=0,sourceRefs=0,outside=0;
 for(const row of rows){
  assert(row.length===10,"row width");const [mid,kind,target,sid,commit,blob,path,ob,relation,member]=row,r=c.rules.find(x=>x.id===mid),s=c.source_identities[sid];
  assert(r&&s&&s.commit===commit&&s.blob===blob&&s.path===path&&r.d04_obligation===ob,"row identity");
  assert(!keys.has([mid,kind,target].join("/")),"duplicate");keys.add([mid,kind,target].join("/"));
  assert(member===(r.sources.includes(sid)?"YES":"NO"),"membership flag");
  if(kind==="evidence"){assert(sid===target&&r.sources.includes(target)&&relation==="RULE_SOURCE_REFERENCE","source reference");sourceRefs++}
  else {assert(relation==="NORMATIVE_ANCHOR"&&(kind==="physical"?sid==="S02"&&r.physical.includes(target):kind==="requirement"&&sid==="S01"&&r.requirements.includes(target)),"normative anchor");normative++;if(member==="NO")outside++}
 }
 test("AUD06_trace_coverage_and_explicit_membership",()=>rows.length===c.traceability.rows&&rows.length===c.rules.reduce((n,r)=>n+r.physical.length+r.requirements.length+r.sources.length,0)&&eq({normative,rule_sources:sourceRefs,normative_outside_sources:outside},c.traceability.counts)&&normative===113&&outside===86);
 test("all_six_revision_obligations_and_scope",()=>Object.keys(c.revision_contract).length===6&&c.authorization.machine_steps===0&&c.authorization.restore===0&&c.authorization.fetch_instruction===0&&c.independent_audit.d01_d02.status.startsWith("PASS_DESIGN_BASELINE_ONLY")&&c.independent_audit.d03.status.includes("D re-review pending"));
 return {scope:"A finite mathematical regression fixtures and contract/trace checks; not natural dynamics, independent review or raw archive audit",input_commit:c.input_commit,tests,tests_passed:Object.keys(tests).length,unicode_zero_prestate_boundary_cases:inputs.length,q_zero_counterexample:{input_digits:window(65,0),neighborhood:nonzero},feedback_counterexample:{clamped:[0,0],closed_loop:[0,1]},monitor:{ordered_replacement_accepted_by_prefix:prefix(swap,["init","observe"]),ordered_replacement_rejected:monitor(["A"],swap,["B"]),two_extensions:monitor(["A"],r2,["B","C"]),equivalent_replacement:monitor(["A"],rrep,["B"])},constant_fiber_new_output:novelty(cand,1,{compatible:true,complete:true,values:[0]}),traceability:{rows:rows.length,normative,sourceRefs,outside},machine_steps:0,restore:0,fetch_instruction:0}
}
module.exports={verifyD03Revision};
if(require.main===module){const fs=require("node:fs"),path=require("node:path"),root=process.argv[2]||path.resolve(__dirname,".."),read=p=>fs.readFileSync(path.join(root,"design",p),"utf8");console.log(JSON.stringify(verifyD03Revision(JSON.parse(read("D03_MATHEMATICS_CONTRACT.json")),read("D03_MATHEMATICS.md"),read("D08_D03_DECISIONS.csv")),null,2));}
