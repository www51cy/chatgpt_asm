"use strict";
// Pure offline D03 design verifier; no ASM machine imports.
function verifyD03(c,d02,d01,routes,relations){
 const assert=(x,m)=>{if(!x)throw Error(m)},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),mod=x=>((x%3)+3)%3;
 const tests={};const test=(n,f)=>{assert(f(),n);tests[n]="PASS"};
 const ids=(n,p)=>Array.from({length:n},(_,i)=>p+String(i+1).padStart(2,"0")),union=k=>[...new Set(c.rules.flatMap(r=>r[k]))].sort();
 test("coverage",()=>same(union("physical"),d02.rules.map(r=>r.id).sort())&&same(union("requirements"),ids(17,"R"))&&ids(17,"R").every(x=>d01.includes("### "+x+" "))&&same(c.rules.map(r=>r.id),ids(10,"M"))&&c.rules.every(r=>r.sources.every(x=>c.source_identities[x])));
 function encode(cp){
  if(!Number.isInteger(cp)||cp<0||cp>0x10ffff||cp>=0xd800&&cp<=0xdfff)throw Error("invalid scalar");
  const b=cp<128?[cp]:cp<2048?[0xc0|(cp>>6),0x80|(cp&63)]:cp<65536?[0xe0|(cp>>12),0x80|((cp>>6)&63),0x80|(cp&63)]:[0xf0|(cp>>18),0x80|((cp>>12)&63),0x80|((cp>>6)&63),0x80|(cp&63)];
  return b.reduce((n,x)=>n*256+x,0);
 }
 const cps=[0,127,128,2047,2048,0xd7ff,0xe000,0xffff,0x10000,0x10ffff],u=c.reported_inputs.d02_unicode;
 test("unicode_window_inverse",()=>u.scalars===0x110000-0x800&&encode(0x10ffff)===u.max_utf8_integer&&3**20<=u.max_utf8_integer&&u.max_utf8_integer+2<3**21&&new Set(cps.map(encode)).size===cps.length&&cps.every(cp=>{const n=encode(cp);let z=0;for(let k=0;k<3;k++)for(let i=0;i<7;i++){const j=7*k+i;z+=(Math.floor(n/3**j)%3)*3**j}return z===n}));
 test("invalid_scalar",()=>{try{encode(0xd800);return false}catch(e){return true}});
 function quotient(states,alphabet,p,stop,step){
  const index=new Map(states.map(s=>[s.id,s]));
  for(const a of states)for(const b of states)if(same(p(a),p(b))){
   if(!same(stop(a),stop(b)))return false;
   for(const z of alphabet){const x=step(a,z),y=step(b,z);if(!x&&!y)continue;if(!x||!y||!index.has(x.next)||!index.has(y.next)||!same(x.out,y.out)||!same(p(index.get(x.next)),p(index.get(y.next))))return false}
  }return true;
 }
 const states=Array.from({length:6},(_,i)=>({id:i,h:Math.floor(i/2),audit:i%2})),step=(s,a)=>a==="read"?{out:s.h,next:s.audit}:null;
 test("history_reader_blocks_projection",()=>!quotient(states,["read"],s=>0,s=>false,step));
 test("unused_audit_projection_fixture",()=>quotient(states,["read"],s=>s.h,s=>false,step));
 const phases=[{id:0},{id:1}],next=(s,a)=>s.id===0?{out:"ok",next:1}:null;
 test("allowed_input_and_terminal_observable",()=>!quotient(phases,["a"],s=>0,s=>s.id===1?1:null,next)&&!quotient(phases,["a"],s=>0,s=>null,next));
 function resources(k,u,w,events){
  k=[...k];u=[...u];if(k.length!==u.length||k.some((x,i)=>!Number.isSafeInteger(x)||!Number.isSafeInteger(u[i])||u[i]<0||u[i]>x)||!Number.isSafeInteger(w)||w<0)return null;
  for(const e of events){if(!Number.isSafeInteger(e.cost)||e.cost<0||w<e.cost)return null;
   if(e.alloc.length!==k.length||e.release.length!==k.length||e.capacity.length!==k.length)return null;
   for(let j=0;j<k.length;j++){const a=e.alloc[j],l=e.release[j],d=e.capacity[j];if(![a,l,d].every(Number.isSafeInteger)||a<0||l<0||l>u[j])return null;u[j]-=l;k[j]+=d;if(k[j]<u[j]||a>k[j]-u[j])return null;u[j]+=a}w-=e.cost;
  }return{k,u,w};
 }
 const E=(a,l,cost)=>({alloc:[a],release:[l],capacity:[0],cost});
 test("prefix_overallocation",()=>resources([1],[1],2,[E(1,0,1),E(0,1,1)])===null);
 test("ordered_release_allocate",()=>same(resources([1],[1],2,[E(0,1,1),E(1,0,1)]),{k:[1],u:[1],w:0}));
 test("release_not_work_refund",()=>resources([1],[1],1,[E(0,1,1),E(1,0,1)])===null);
 function joint(edges,required,horizon,budget){
  let queue=[{node:"s",i:0,w:budget,d:0}],seen=new Set();
  while(queue.length){const x=queue.shift(),key=JSON.stringify(x);if(seen.has(key))continue;seen.add(key);if(x.i===required.length)return true;if(x.d>=horizon)continue;for(const e of edges)if(e.from===x.node&&e.cost<=x.w)queue.push({node:e.to,i:x.i+(required[x.i]===e.mark?1:0),w:x.w-e.cost,d:x.d+1})}return false;
 }
 const ab=[{from:"s",to:"a",mark:"A",cost:1},{from:"s",to:"b",mark:"B",cost:1}],abc=[...ab,{from:"a",to:"b",mark:"B",cost:1}];
 test("separate_not_joint",()=>joint(ab,["A"],2,2)&&joint(ab,["B"],2,2)&&!joint(ab,["A","B"],2,2));
 test("joint_order_budget_horizon",()=>joint(abc,["A","B"],2,2)&&!joint(abc,["A","B"],2,1)&&!joint(abc,["A","B"],1,2)&&!joint(abc,["B","A"],2,2));
 const fiber=(D,K,N,x0)=>new Set(D.filter(x=>same(K(x),K(x0))).map(x=>JSON.stringify(N(x)))).size>1,pairs=Array.from({length:9},(_,i)=>[Math.floor(i/3),i%3]);
 test("admissible_preservation_fiber",()=>!fiber([0,1,2],x=>x,x=>x,1)&&fiber(pairs,x=>x[0],x=>x[1],[1,0])&&!fiber(pairs.filter(x=>x[1]===0),x=>x[0],x=>x[1],[1,0]));
 const lines=routes.trim().split(/\r?\n/);assert(lines.shift()==="route_tick,donor,receiver,capture_tick,read_tick,read_ptr,read_value,addresses,before,after","route schema");const deltas=[];
 for(const line of lines){const m=line.match(/^(\d+(?:,\d+){6}),"(\[[^"]+\])","(\[[^"]+\])","(\[[^"]+\])"$/);assert(m,"route row");const [tick,donor,receiver,capture,read]=m[1].split(",").map(Number),[a,b,z]=m.slice(2).map(JSON.parse);assert(read<capture&&capture<tick&&donor===1&&receiver===2&&same(a,[6,42])&&b.length===2&&z.length===2&&[...b,...z].every(x=>[0,1,2].includes(x)),"route domain");const d=b.map((v,i)=>mod(z[i]-v));assert(d[0]!==0&&d[0]===d[1],"rank-one direction");deltas.push(d[0])}
 const rr=relations.trim().split(/\r?\n/);assert(rr.shift()==="uid,child,first,last,branches,native_landing_difference,distinct_pc_ptr_arg,delivery_advances","relation schema");const rows=rr.map(x=>x.split(",").map(Number));assert(rows.every(x=>x.length===8&&x.every(Number.isSafeInteger)&&x[5]<=x[4]),"relations rows");
 const branches=rows.reduce((s,x)=>s+x[4],0),landings=rows.reduce((s,x)=>s+x[5],0);
 test("derived_csv_rank_one_and_counts",()=>deltas.length===13&&branches===2133&&landings===1768);
 const w=c.reported_inputs.resource_matrix_227,cuts=w.map((r,i)=>r.reduce((s,x,j)=>s+(i===j?0:x+w[j][i]),0)),s=c.reported_inputs.shared_scalar_228;
 test("reported_resource_matrix_cut",()=>same(cuts,[710,1253,791])&&w.flat().reduce((a,b)=>a+b,0)===1377);
 test("reported_shared_scalar_fiber",()=>s.program+s.content===s.deliveries&&s.deliveries===98&&[0,2].every(q=>Array(s.deliveries).fill(q).filter(v=>v!==s.old).length===98));
 return{scope:"pure mathematical fixtures, sealed derived CSV, reported matrix/scalar arithmetic; no machine dynamics or raw audit",input_commit:c.input_commit,physical_coverage:union("physical"),requirement_coverage:union("requirements"),tests,tests_passed:Object.keys(tests).length,unicode_boundary_cases:cps.length,route_rows:deltas.length,route_direction_rank_gf3:1,route_delta_counts:{one:deltas.filter(x=>x===1).length,two:deltas.filter(x=>x===2).length},branches,landing_differences:landings,resource_cuts:cuts,shared_scalar_exact_rank:1,shared_scalar_kernel_dimension:0,machine_steps:0,restore:0,fetch_instruction:0};
}
module.exports={verifyD03};
if(require.main===module){const fs=require("node:fs"),path=require("node:path"),root=process.argv[2]||path.resolve(__dirname,".."),read=p=>fs.readFileSync(path.join(root,p),"utf8"),c=JSON.parse(read("design/D03_MATHEMATICS_CONTRACT.json"));console.log(JSON.stringify(verifyD03(c,JSON.parse(read("design/D02_PHYSICS_CONTRACT.json")),read("design/D01_REQUIREMENTS.md"),read(c.source_identities.S19.path),read(c.source_identities.S20.path)),null,2));}
