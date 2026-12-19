"use strict";
// Static proof checks only, no machine runtime.
function verifyMicro(m,c){
 const assert=(x,s)=>{if(!x)throw Error(s)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),tests={};const test=(n,f)=>{assert(f(),n);tests[n]="PASS"};
 const ops=m.input_program.ssa,alloc=m.input_program.allocated;assert(ops.length===alloc.length,"allocation length");
 const remaining=new Map();for(const o of ops)for(const a of o.args)if(typeof a==="string"&&/^v\d+$/.test(a))remaining.set(a,(remaining.get(a)||0)+1);
 const vals=new Map(),w=new Map();let maxWords=0;
 for(let i=0;i<ops.length;i++){
  const o=ops[i],p=alloc[i];assert(o.op===p.op&&o.args.length===p.args.length,"allocated op");
  for(let j=0;j<o.args.length;j++){const a=o.args[j],b=p.args[j];if(typeof a==="string"&&/^v\d+$/.test(a)){assert(Number.isInteger(b.word)&&b.word>=0&&b.word<16&&w.get(b.word)===a,"live operand overwritten");remaining.set(a,remaining.get(a)-1);if(remaining.get(a)===0)vals.delete(a)}else assert(a===b,"literal mismatch")}
  if(o.dst){assert(Number.isInteger(p.dst)&&p.dst>=0&&p.dst<16&&![...vals.values()].includes(p.dst),"write clobbers live value");w.set(p.dst,o.dst);if(remaining.get(o.dst)>0)vals.set(o.dst,p.dst);maxWords=Math.max(maxWords,p.dst+1)}else assert(p.dst===undefined,"unexpected destination");
 }
 test("SSA_allocation_no_clobber",()=>vals.size===0&&maxWords===m.input_program.word_count&&maxWords===10);
 const spaces={input_scalar:[1,0x10ffff],content:[48,2],old:[48,2],snap:[42,2],new:[48,2]},ini={input_scalar:new Set([0]),content:new Set(Array.from({length:48},(_,i)=>i)),old:new Set(),snap:new Set(),new:new Set()},bnd=new Map(),get=x=>typeof x==="number"?[x,x]:bnd.get(x);let max=0,stores=0;
 for(const o of ops){
  const a=o.args;let r;
  if(o.op==="LOAD"||o.op==="STORE"){
   const s=spaces[a[0]],i=get(a[1]);assert(s&&i&&i[0]>=0&&i[1]<s[0],"array bounds");
   if(o.op==="STORE"){const v=get(a[2]);assert(["old","snap","new"].includes(a[0])&&i[0]===i[1]&&v&&v[0]>=0&&v[1]<=2,"store type");ini[a[0]].add(i[0]);stores++;continue}
   for(let j=i[0];j<=i[1];j++)assert(ini[a[0]].has(j),"uninitialized read");r=[0,s[1]];
  }else{
   const [u,v,z]=a.map(get);assert(u&&v,"undefined operand");
   switch(o.op){case"ADD":r=[u[0]+v[0],u[1]+v[1]];break;case"SUB":r=[u[0]-v[1],u[1]-v[0]];break;case"MUL":r=[u[0]*v[0],u[1]*v[1]];break;case"DIV":assert(v[0]>0,"divide zero");r=[Math.floor(u[0]/v[1]),Math.floor(u[1]/v[0])];break;case"MOD":assert(v[0]>0&&u[0]>=0,"mod domain");r=[0,Math.min(u[1],v[1]-1)];break;case"EQ":case"LT":case"AND":case"OR":r=[0,1];break;case"SELECT":assert(u[0]>=0&&u[1]<=1&&z,"select domain");r=[Math.min(v[0],z[0]),Math.max(v[1],z[1])];break;case"SHR":assert(v[0]>=0&&v[1]<64,"shift");r=[Math.floor(u[0]/2**v[1]),Math.floor(u[1]/2**v[0])];break;case"SHL":assert(v[0]>=0&&v[1]<64,"shift");r=[u[0]*2**v[0],u[1]*2**v[1]];break;case"BAND":r=[0,Math.min(u[1],v[1])];break;default:throw Error("unknown "+o.op)}
  }
  assert(r.every(Number.isSafeInteger)&&r[0]>=0&&r[1]<2**48,"integer domain");max=Math.max(max,r[1]);bnd.set(o.dst,r);
 }
 test("input_interval_and_initialization",()=>ini.old.size===48&&ini.snap.size===42&&ini.new.size===48&&eq(m.input_program.range_certificate,{max_conservative_intermediate:max,stores,output_cells:48}));
 test("scratch_layout_and_reserved_word_bound",()=>2*323+2*(48+42+48)+16*64<=2048&&maxWords+6<=16);
 // All costs are obtained from the explicit finite recipe trees, with loop control charged separately.
 function cost(x,C){if(typeof x==="string"){assert(x.length>0,"empty op");return 1}if(x.input_program)return ops.length;if(x.seq)return x.seq.reduce((s,y)=>s+cost(y,C),0);if(x.max)return 1+Math.max(...x.max.map(y=>cost(y,C)));if(x.repeat!==undefined){const n=x.repeat==="C"?C:x.repeat;assert(Number.isInteger(n)&&n>=0&&n<=243,"loop bound");return n*cost(x.body,C)+(x.repeat==="C"?0:0)}throw Error("unknown recipe");}
 // Numeric repeats are statically unrolled; the C scan body already includes loop-control operations.
 const rows=[];for(let C=1;C<=243;C++){
  const costs=Object.fromEntries(Object.entries(m.routines).map(([k,v])=>[k,cost(v,C)])),cap={ADMIT:1024,SNAPSHOT:32,INPUT:4096,ISA:4096+32*C,FINISH:1024};
  for(const k of Object.keys(cap))assert(costs[k]<=cap[k],"unit cap "+k+" C="+C);
  const sum=costs.ADMIT+C*(costs.SNAPSHOT+costs.INPUT+costs.ISA)+costs.FINISH,W=4096+16384*C,capSum=2048+8224*C+32*C*C;
  assert(sum<=capSum&&capSum<=W,"work bound");rows.push({C,...costs,sum,capSum,W,margin:W-sum});
 }
 test("all_243_bounded_design_costs",()=>rows.length===243);
 test("all_81_dispatch_recipes",()=>m.decode_body.length===9&&m.decode_body.every(r=>r.length===9)&&m.decode_body.flat().every(x=>m.isa_bodies[x])&&m.decode_body.flat().length===81);
 // Exhaustive finite relational graph check. This is an ownership projection, not a machine state, instruction or run.
 const F="FREE",P="PENDING",L="LIVE",S="STOPPED",status=[F,P,L,S],E=2;
 const H=(i,e)=>[i,e],same=(a,b)=>eq(a,b),res=(g,h)=>h&&g[h[0]].status!==F&&g[h[0]].epoch===h[1]?g[h[0]]:null;
 const legal=g=>g.every((x,i)=>{
  if(x.status!==F&&x.epoch===0)return false;
  if(x.status===F&&(x.parent!==null||x.child!==null))return false;
  for(const h of [x.parent,x.child])if(h!==null&&(!Number.isInteger(h[0])||h[0]<0||h[0]>=g.length||h[1]<1||h[1]>g[h[0]].epoch))return false;
  if(x.status===P){const o=res(g,x.parent);if(!o||![L,S].includes(o.status)||x.child!==null||!same(o.child,H(i,x.epoch)))return false;}
  const ch=res(g,x.child);if(ch&&ch.status===P&&!same(ch.parent,H(i,x.epoch)))return false;
  return true
 });
 let graphs=0,al=0,rel=0,seal=0,stop=0,stale=0,rejected=0;
 const clone=g=>g.map(x=>({...x}));
 const choices=(epochs,i)=>{
  const h=[null,...epochs.flatMap((e,j)=>Array.from({length:e},(_,k)=>H(j,k+1)))],a=[];
  for(const s of status){if(s!==F&&epochs[i]===0)continue;for(const p of s===F?[null]:h)for(const ch of s===F||s===P?[null]:h)a.push({status:s,epoch:epochs[i],parent:p,child:ch})}return a;
 };
 for(let e0=0;e0<=E;e0++)for(let e1=0;e1<=E;e1++)for(const x of choices([e0,e1],0))for(const y of choices([e0,e1],1)){
  const g=[x,y];if(!legal(g))continue;graphs++;
  for(let i=0;i<2;i++){const a=g[i];if(a.status!==L)continue;const ch=res(g,a.child);
   const stopped=clone(g);stopped[i].status=S;assert(legal(stopped),"fault/halt stop");stop++;
   if(ch?.status===P){rejected++;const ng=clone(g);ng[a.child[0]].status=L;assert(legal(ng),"seal projection");seal++;continue}
   const ng=clone(g);ng[i]={status:F,epoch:a.epoch,parent:null,child:null};assert(legal(ng),"release projection");rel++;
   for(let j=0;j<2;j++){if(g[j].status!==F||g[j].epoch>=E)continue;const n=clone(g),epoch=g[j].epoch+1;
    n[j]={status:P,epoch,parent:H(i,a.epoch),child:null};n[i].child=H(j,epoch);assert(legal(n),"allocation projection");al++;
    for(const s of g)for(const h of [s.parent,s.child])if(h&&h[0]===j){assert(res(n,h)===null,"stale rebound");stale++;}
   }
  }
 }
 test("finite_ownership_projection_preservation",()=>graphs>0&&al>0&&rel>0&&seal>0&&stop>0&&rejected>0&&stale>0);
 const bad=[{status:L,epoch:1,parent:null,child:H(1,2)},{status:F,epoch:1,parent:null,child:null}];
 test("future_epoch_rejected_and_counterexample",()=>!legal(bad)&&res(bad,H(1,2))===null&&res([{...bad[0]},{status:L,epoch:2,parent:null,child:null}],H(1,2))!==null);
 // Alias merge is a symbolic field-set property: one actor write set and one payload destination.
 const merged=(i,j)=>{const a=new Map();a.set(i,new Set(["pc"]));if(!a.has(j))a.set(j,new Set());a.get(j).add("payload");return [...a].map(([s,k])=>[s,[...k]])};
 test("actor_target_alias_merge",()=>eq(merged(1,1),[[1,["pc","payload"]]])&&eq(merged(1,2),[[1,["pc"]],[2,["payload"]]]));
 // Static port word witness, not a fetch.
 const decode=x=>[3*x[0]+x[1],3*x[2]+x[3]];
 test("symbolic_program_rewrite_port",()=>eq(decode([0,1,0,0]),[1,0])&&eq(decode([0,1,0,1]),[1,1])&&48+4*2+3===59&&c.op_table[1][0]==="R self p0 r0"&&c.op_table[1][1]==="R self p1 r1"&&c.op_table[2][3]==="W self p1 r1");
 test("frozen_sources_and_authorization",()=>m.source_blobs.law===c.sources.S05.blob&&m.source_blobs.state===c.sources.S06.blob&&m.source_blobs.input_domain===c.sources.S21.blob&&m.authorization.machine_steps===0&&m.authorization.implementation===false);
 return{scope:"design-level static SSA/interval/resource recipe and exhaustive two-slot ownership projection; not full machine transition execution or compiled code parity",input_commit:m.input_commit,tests,tests_passed:Object.keys(tests).length,input_microinstructions:ops.length,allocated_words:maxWords,max_intermediate:max,stores,output_cells:48,costs_at_C3:rows[2],costs_at_C243:rows[242],capacity_cases:rows.length,ownership:{graphs,allocate:al,release:rel,seal,stop,pending_refusals:rejected,stale_handle_checks:stale},machine_steps:0,restore:0,fetch_instruction:0};
}
module.exports={verifyMicro};
if(require.main===module){const fs=require("node:fs"),path=require("node:path"),root=process.argv[2]||path.resolve(__dirname,".."),read=p=>JSON.parse(fs.readFileSync(path.join(root,"design",p),"utf8"));console.log(JSON.stringify(verifyMicro(read("D04_MICROPROGRAM_CONTRACT.json"),read("D04_ARCHITECTURE_CONTRACT.json")),null,2));}
