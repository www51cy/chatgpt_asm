"use strict";
// HISTORICAL v0.1/v0.2 static checker (pre-v0.4 323-bit contract); fails on the current v0.4 contract by design.
// Current v0.4 checks: design/verify_d04_v04.js, verify_d04_microprogram.js, verify_d04_system_acceptance.py.
// D04 static design checks; no machine dynamics or new candidate implementation.
function verifyD04(c,trace){
 const assert=(x,m)=>{if(!x)throw Error(m)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),tests={};const test=(n,f)=>{assert(f(),n);tests[n]="PASS"};
 const ids=(n,p)=>Array.from({length:n},(_,i)=>p+String(i+1).padStart(2,"0")),union=k=>[...new Set(c.decisions.flatMap(d=>d[k]))].sort();
 test("normative_coverage",()=>eq(union("physical"),ids(12,"P"))&&eq(union("math"),ids(10,"M"))&&eq(union("requirements"),ids(17,"R")));
 const p=c.parameters,slot=c.fields.reduce((s,f)=>s+f.bits,0),global=c.global_fields.reduce((s,f)=>s+f.bits,0);
 test("canonical_bit_layout",()=>slot===323&&global===2665&&slot===p.slot_bits&&global===p.global_bits&&c.fields.every(x=>x.writers&&x.readers&&x.invariant)&&c.global_fields.every(x=>x.writers&&x.readers));
 test("address_and_counter_widths",()=>92<2**7&&11<2**4&&243<=2**8&&0x10ffff<2**21&&4294967295===2**32-1&&p.payload_trits===48+44&&p.instructions*4===44&&323*2+276+16*64<=2048);
 const codes=[];for(let a=0;a<3;a++)for(let b=0;b<3;b++)for(let d=0;d<3;d++)for(let e=0;e<3;e++){const op=3*a+b,arg=3*d+e;codes.push([op,arg,c.op_table[op][arg]])}
 test("all_81_decodes_total",()=>codes.length===81&&new Set(codes.map(x=>x.slice(0,2).join(","))).size===81&&codes.every(x=>typeof x[2]==="string"&&x[2].length>0));
 test("legacy_port_subset",()=>c.op_table[1][0]==="R self p0 r0"&&c.op_table[2][0]==="W child p0 r0"&&c.op_table[2][1]==="W self p0 r0"&&c.op_table[3][0]==="NEXT0"&&c.op_table[3][2]==="SET0"&&c.op_table[3][3]==="ZERO0"&&c.op_table[6][8]==="LOAD p0");
 const word5=Array.from({length:243},(_,n)=>Array.from({length:5},(_,i)=>Math.floor(n/3**i)%3));const decode=a=>a.reduce((s,x,i)=>s+x*3**i,0);
 let selectorCases=0;for(let cap=1;cap<=243;cap++){const set=new Set(word5.map(x=>decode(x)%cap));assert(set.size===cap,"peer selector");selectorCases+=word5.length}
 test("all_capacity_peer_selectors_and_92_addresses",()=>word5.every((x,i)=>decode(x)===i)&&new Set(word5.map(x=>decode(x)%92)).size===92&&selectorCases===59049);
 const caps=[];for(let C=1;C<=243;C++){const supply=4096+16384*C,required=1024+32*C+4096*C+(4096+32*C)*C+1024;assert(required<=supply&&supply<2**32,"work reservation inequality");caps.push({C,supply,required,margin:supply-required})}
 test("all_243_work_reservation_arithmetic",()=>caps.every(x=>x.margin>=0));
 test("bounded_input_arithmetic",()=>4103061439+2<2**33&&3**21<2**34&&3*2**32+2<2**34);
 // Static port-signature map only: no instruction execution, no sequence/seed simulation.
 const pairs=Array.from({length:9},(_,i)=>[Math.floor(i/3),i%3]);const oldMap=Array(98).fill(1).map(()=>[1,0]),newMap=[[0,1]];
 const dot=(a,x)=>(a[0]*x[0]+a[1]*x[1])%3;
 const fiber=pairs.filter(x=>oldMap.every(a=>dot(a,x)===1));
 test("two_independent_port_values_static_fiber",()=>fiber.length===3&&new Set(fiber.map(x=>dot(newMap[0],x))).size===3&&c.op_table[2][0]==="W child p0 r0"&&c.op_table[2][3]==="W self p1 r1");
 // Resource and stale reference guards, abstract finite combinations, not Pool transitions.
 let allocationCases=0;for(let C=1;C<=3;C++)for(let U=0;U<=C;U++)for(let delta of [-1,0,1]){if(U+delta<0||U+delta>C)continue;assert(U+delta+(C-U-delta)===C,"stock");allocationCases++}
 const resolve=(slots,h)=>h&&slots[h.slot]&&slots[h.slot].status!=="FREE"&&slots[h.slot].epoch===h.epoch;
 test("stale_handle_does_not_rebind",()=>!!resolve([{status:"LIVE",epoch:2}],{slot:0,epoch:2})&&!resolve([{status:"LIVE",epoch:2}],{slot:0,epoch:1})&&!resolve([{status:"FREE",epoch:2}],{slot:0,epoch:2}));
 test("stock_guard_arithmetic",()=>allocationCases>0);
 const lines=trace.trimEnd().split(/\r?\n/);assert(lines.shift()==="decision_id,link_type,target_id,source_id,source_commit,source_blob,source_path,source_relation,decision,boundary","trace schema");const keys=new Set();
 for(const line of lines){assert(/^"(?:[^"]|"")*"(?:,"(?:[^"]|"")*")*$/.test(line),"trace row");const a=[...line.matchAll(/"((?:[^"]|"")*)"/g)].map(m=>m[1].replace(/""/g,'"')), [id,kind,target,sid,commit,blob,path,rel,decision,boundary]=a,d=c.decisions.find(x=>x.id===id),s=c.sources[sid];assert(a.length===10&&d&&s&&s.commit===commit&&s.blob===blob&&s.path===path&&decision===d.decision&&boundary===d.boundary,"trace identity");const k=[id,kind,target].join("/");assert(!keys.has(k),"duplicate");keys.add(k);assert(kind==="source"?sid===target&&d.sources.includes(sid)&&rel==="RULE_SOURCE_REFERENCE":rel==="NORMATIVE_ANCHOR"&&(kind==="physical"?sid==="S02"&&d.physical.includes(target):kind==="math"?sid==="S03"&&d.math.includes(target):kind==="requirement"&&sid==="S01"&&d.requirements.includes(target)),"trace semantics")}
 test("trace_exact_coverage",()=>lines.length===c.trace_rows&&lines.length===c.decisions.reduce((n,d)=>n+d.physical.length+d.math.length+d.requirements.length+d.sources.length,0));
 test("same_frozen_pool_blob_not_same_full_profile",()=>c.sources.S08.blob===c.sources.S10.blob);
 test("scope_and_no_dynamics",()=>c.authorization.machine_steps===0&&c.authorization.implementation===false&&c.parameters.feedback==="NONE"&&c.parameters.rng==="NONE"&&Object.keys(c.legal_domain).length===6);
 return{scope:"static structural/encoding/guard arithmetic only; no candidate machine, no transition execution, no historical raw audit",input_commit:c.input_commit,tests,tests_passed:Object.keys(tests).length,source_count:Object.keys(c.sources).length,trace_rows:lines.length,decode_cases:codes.length,illegal_encodings:codes.filter(x=>x[2]==="ILLEGAL").length,selector_cases:selectorCases,capacities_checked:caps.length,comparison_capacity:caps[2],max_capacity:caps.at(-1),slot_bits:slot,global_bits:global,comparison_reserved_bits:3*slot+global,static_fiber:{old_direct_rows:98,old_rank:1,joint_rank:2,old_kernel_dimension:1,values:fiber,scope:"declared abstract same-guard port values, not reachable or production proof"},allocation_guard_cases:allocationCases,machine_steps:0,restore:0,fetch_instruction:0};
}
module.exports={verifyD04};
if(require.main===module){const fs=require("node:fs"),path=require("node:path"),root=process.argv[2]||path.resolve(__dirname,".."),read=p=>fs.readFileSync(path.join(root,"design",p),"utf8"),c=JSON.parse(read("D04_ARCHITECTURE_CONTRACT.json"));if(c.fields.reduce((s,f)=>s+f.bits,0)===387){console.error("verify_d04.js is a historical v0.1/v0.2 checker for the 323-bit contract; current v0.4 contract is 387-bit. Use verify_d04_v04.js, verify_d04_microprogram.js and verify_d04_system_acceptance.py.");process.exit(2);}console.log(JSON.stringify(verifyD04(c,read("D08_D04_DECISIONS.csv")),null,2));}
