// §151 zero-step raw receipt and fixed-trace topology analysis. No ASM imports or machine ticks.
import {readFileSync,writeFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {createHash} from 'node:crypto';
import {join} from 'node:path';
function analyze(log,stateRows,csv){
 const assert=(v,msg)=>{if(!v)throw Error(msg)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 assert(stateRows.length===3680&&stateRows.every((r,i)=>r[0]===22566+i),"state domain");
 const states=new Map(stateRows),nodes=(t,u)=>states.get(t)?.find(n=>n[0]===u),val=(t,u,a)=>nodes(t,u)?.[3][a],traces=new Map();
 for(const e of log.trace){let k=e.uid+":"+e.tick;assert(!traces.has(k),"trace uniqueness "+k);traces.set(k,e)}
 const trace=(u,t)=>traces.get(u+":"+t),histories=[];
 for(const [p,c] of [[7,8],[8,9]]){
  const born=log.events.filter(e=>e[0]==="BIRTH"&&e[2]===p&&e[3]===c),alloc=log.events.filter(e=>e[0]==="ALLOC"&&e[2]===p&&e[3]===c);
  assert(born.length===1&&alloc.length===1,"birth/alloc uniqueness "+p);
  const birth=born[0][1],allocation=alloc[0][1],program=nodes(birth,c)[3].slice(48),receipts=log.copy_checks.filter(e=>e.writer===p&&e.recipient===c),prov=new Map(log.provenance.filter(e=>e.writer===p&&e.recipient===c).map(e=>[e.tick+":"+e.ptr,e]));
  assert(eq(program,born[0][5])&&nodes(allocation,c)[3].every(x=>x===null),"birth/alloc matrix "+p);
  assert(receipts.length===prov.size,"provenance domain "+p+" "+receipts.length+"/"+prov.size);
  const final=new Map(),all=[];
  for(const e of receipts){
   const s=e.source,r=trace(p,s.tick),w=trace(p,e.tick),v=prov.get(e.tick+":"+e.ptr),key=p+":"+e.tick;
   assert(allocation<s.tick&&s.tick<e.tick&&e.tick<=birth,"slot domain "+key);
   assert(r&&r.op===1&&r.pc===s.pc&&r.ptr===s.ptr&&s.value===val(s.tick,p,s.ptr),"READ receipt "+key);
   assert(w&&w.op===2&&w.arg===0&&w.pc===e.pc&&w.ptr===e.ptr&&w.reg===s.value&&w.child===c,"WRITE receipt "+key);
   assert(v&&v.new===s.value&&v.source_value===s.value&&v.instruction_pc===w.pc&&v.old===val(e.tick-1,c,e.ptr)&&v.new===val(e.tick,c,e.ptr),"provenance+matrix "+key);
   assert(e.actual_read===(s.ptr===e.ptr),"address flag "+key);
   for(let t=s.tick+1;t<e.tick;t++)assert(![1,6].includes(trace(p,t)?.op),"source refresh "+key);
   assert(!log.flow_events.some(f=>f.uid===p&&f.op===3&&f.arg===0&&s.tick<f.tick&&f.tick<e.tick),"source branch "+key);
   if(!e.actual_read){const prev=trace(p,e.tick-1),adv=log.coverage_events.find(a=>eq(a.pair,[p,c])&&a.kind==="advance"&&a.tick===e.tick-1);assert(prev&&adv&&prev.op===2&&prev.arg===0&&prev.pc===8&&prev.ptr===s.ptr&&prev.reg===s.value&&prev.child===c&&w.pc===9&&adv.address===s.ptr&&adv.target===e.ptr,"cross-address receipt "+key)}
   const row={dst:e.ptr,read_tick:s.tick,source_addr:s.ptr,value:s.value,read_pc:s.pc,write_tick:e.tick,write_pc:e.pc,actual_read:e.actual_read};all.push(row);final.set(e.ptr,row)
  }
  const rows=[...final.values()].sort((a,b)=>a.dst-b.dst);assert(rows.length===44&&rows.every((r,i)=>r.dst===48+i&&r.value===program[i]),"last-write completeness "+p);
  histories.push({p,c,birth,allocation,program,rows,checks:all.length,true_checks:all.filter(r=>r.actual_read).length,final_same:rows.filter(r=>r.actual_read).length})
 }
 const first=histories[0],second=histories[1];
 const lines=csv.trim().split(/\r?\n/),header=lines.shift().split(","),derived=lines.map(l=>Object.fromEntries(l.split(",").map((v,i)=>[header[i],v])));
 assert(derived.length===44&&derived.every((r,i)=>["dst","read_tick","source_addr","value","read_pc","write_tick","write_pc"].every(k=>Number(r[k])===second.rows[i][k])&&(r.kind==="same_address")===second.rows[i].actual_read),"CSV raw match");
 const keys=second.rows.map(r=>r.read_tick+":"+r.source_addr),ids=[...new Set(keys)],A=keys.map(k=>ids.indexOf(k)),x=ids.map(k=>second.rows[keys.indexOf(k)].value);assert(second.rows.every((r,i)=>r.value===x[A[i]]&&[0,1,2].includes(r.value)),"source consistency");
 const op=(v,pc)=>3*v[A[4*pc]]+v[A[4*pc+1]],arg=(v,pc)=>3*v[A[4*pc+2]]+v[A[4*pc+3]];
 const pcCases=Array.from({length:11},(_,pc)=>{
  const a=A[4*pc],b=A[4*pc+1],options=[],readOptions=[];
  for(let u=0;u<3;u++)for(let v=0;v<3;v++){if(a===b&&u!==v)continue;const z=x.slice();z[a]=u;z[b]=v;options.push(op(z,pc));if(op(z,pc)!==1)continue;
   const changed=Array.from({length:44},(_,i)=>i).filter(i=>z[A[i]]!==x[A[i]]).map(i=>i+48),collateral=changed.filter(i=>i!==48+4*pc&&i!==49+4*pc);
   readOptions.push({changed,collateral,other_words_changed:collateral.filter(i=>Math.floor((i-48)/4)!==pc),other_opcode_changed:collateral.filter(i=>(i-48)%4<2),target_operand_changed:collateral.filter(i=>Math.floor((i-48)/4)===pc),alloc6_retained:op(z,6)===0});
  }
  const actual=log.trace.filter(e=>e.uid===9&&e.pc===pc);
  return {pc,birth_opcode:op(x,pc),birth_arg:arg(x,pc),opcode_sources:[ids[a],ids[b]],possible_opcodes:[...new Set(options)].sort((a,b)=>a-b),read_options:readOptions,actual_execution_count:actual.length,actual_read_count:actual.filter(e=>e.op===1).length};
 });
 const opIds=new Set(A.filter((_,i)=>i%4<2)),argIds=new Set(A.filter((_,i)=>i%4>=2));
 const versionRows=ids.map(k=>{const r=second.rows[keys.indexOf(k)],prior=first.rows[r.source_addr-48];assert(prior&&prior.dst===r.source_addr,"prior receipt "+k);let firstDifference=null,differences=0,changes=0,last=val(first.birth,8,r.source_addr);
  for(let t=first.birth;t<=r.read_tick;t++){const current=val(t,8,r.source_addr);assert(current!==undefined,"resident continuity "+k);if(current!==prior.value){differences++;if(firstDifference===null)firstDifference=t}if(t>first.birth&&current!==last)changes++;last=current}
  return {read_tick:r.read_tick,source_addr:r.source_addr,source_value:r.value,prior_read_tick:prior.read_tick,prior_source_addr:prior.source_addr,prior_value:prior.value,prior_write_tick:prior.write_tick,posttick_value_continuous:differences===0,first_different_tick:firstDifference,different_postticks:differences,posttick_value_changes:changes,destinations:second.rows.filter((_,i)=>keys[i]===k).map(a=>a.dst)}
 });
 const roleHistory=[];
 for(const pc of [6,7,8,9,10]){const a=48+4*pc,transitions=[];let last=null;for(let t=first.birth;t<=second.birth;t++){const w=nodes(t,8)[3].slice(a,a+4);if(last!==null&&!eq(w,last))transitions.push({tick:t,from:last,to:w,actual_slot:trace(8,t)||null});last=w}const exec=log.trace.filter(e=>e.uid===8&&e.pc===pc&&e.tick>first.birth&&e.tick<=second.birth);
  roleHistory.push({pc,birth_word:first.program.slice(4*pc,4*pc+4),first_actual:exec[0]||null,execution_count:exec.length,opcode_counts:Object.fromEntries([...new Set(exec.map(e=>e.op))].map(o=>[o,exec.filter(e=>e.op===o).length])),transitions});
 }
 const liveFree=stateRows.filter(([t,ns])=>t>=second.birth&&ns.length<3&&ns.some(n=>n[0]===9&&n[5])).length,alloc6=log.trace.filter(e=>e.uid===9&&e.pc===6&&e.op===0),refusals=log.refusal_events.filter(e=>e.uid===9&&e.pc===6);
 assert(eq(alloc6.map(e=>e.tick),refusals.map(e=>e.tick))&&refusals.every(e=>e.occupancy===3),"allocation refusal");
 return {new_machine_steps:0,state_rows:stateRows.length,raw_reconstruction:histories.map(h=>({pair:[h.p,h.c],allocation:h.allocation,birth:h.birth,checks:h.checks,true_checks:h.true_checks,final_same:h.final_same,program:h.program})),derived_rows_match:44,sources:ids.length,source_multiplicity:{one:ids.filter((_,k)=>A.filter(a=>a===k).length===1).length,two:ids.filter((_,k)=>A.filter(a=>a===k).length===2).length},opcode_rank:opIds.size,operand_rank:argIds.size,shared_rank:[...opIds].filter(k=>argIds.has(k)).length,pc_cases:pcCases,static_read_impossible_pcs:pcCases.filter(p=>p.read_options.length===0).map(p=>p.pc),static_read_no_collateral_pcs:pcCases.filter(p=>p.read_options.some(r=>r.collateral.length===0)).map(p=>p.pc),static_read_no_other_opcode_collateral_pcs:pcCases.filter(p=>p.read_options.some(r=>r.other_opcode_changed.length===0)).map(p=>p.pc),cross_generation_source_rows:versionRows,continuous_sources:versionRows.filter(r=>r.posttick_value_continuous).length,continuous_destination_cells:versionRows.filter(r=>r.posttick_value_continuous).reduce((s,r)=>s+r.destinations.length,0),uid8_roles:roleHistory,uid9_actual_reads:log.trace.filter(e=>e.uid===9&&e.op===1).length,uid9_actual_alloc6:alloc6.length,uid9_full_denials6:refusals.length,uid9_live_free_postticks:liveFree};
}
const [arm,csvPath,out]=process.argv.slice(2);
if(!arm||!csvPath||!out)throw Error('usage: node verify151.mjs ARM_DIR transfer139.csv OUT_JSON');
const expected={"events.json.gz":"6cbcb0875f1fd546881545bcedc82319ac81fe14cc338f3ca46c53a68f5ad652","states.jsonl.gz":"bb83f68b2b0b0f741c6ec9a32c283c4dcf579f1e1cf4e3150c562cef7e073864"};
const raw=Object.fromEntries(Object.keys(expected).map(n=>[n,readFileSync(join(arm,n))]));
for(const n of Object.keys(expected))if(createHash('sha256').update(raw[n]).digest('hex')!==expected[n])throw Error('raw hash '+n);
const csv=readFileSync(csvPath);
const blob=createHash('sha1').update('blob '+csv.length+'\0').update(csv).digest('hex');
if(blob!=='7768a965b22725f09a86c3c1b990344176f4310e')throw Error('CSV blob');
const result=analyze(JSON.parse(gunzipSync(raw['events.json.gz']).toString('utf8')),gunzipSync(raw['states.jsonl.gz']).toString('utf8').trim().split('\n').map(JSON.parse),csv.toString('utf8'));
writeFileSync(out,JSON.stringify({input_commit:'9471b7ad157ec09a40d05b20df6bd9e0db255714',input_sha256:expected,input_git_blobs:{"events":"b408323ed1e4f2e85902eae79c64d34fd34fe690","states":"e3c7b748e06f844a6a6faa502502a77cf27599c8","transfer139":"7768a965b22725f09a86c3c1b990344176f4310e"},...result},null,2)+'\n');
