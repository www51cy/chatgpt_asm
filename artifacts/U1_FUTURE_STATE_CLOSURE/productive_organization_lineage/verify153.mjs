// §153 zero-step reconstruction of productive organization lineage; no ASM machine steps.
import {readFileSync,writeFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {createHash} from 'node:crypto';
import {join} from 'node:path';
function analyze(log,stateRows){
 const must=(x,m)=>{if(!x)throw Error(m)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),states=new Map(stateRows),node=(t,u)=>states.get(t)?.find(n=>n[0]===u);
 must(stateRows.length===3680&&stateRows.every((r,i)=>r[0]===22566+i),"state domain");
 const trace=new Map();for(const e of log.trace){let k=e.uid+":"+e.tick;must(!trace.has(k),"trace unique");trace.set(k,e)}const tr=(u,t)=>trace.get(u+":"+t);
 const opProgram=(p,pc)=>3*p[4*pc]+p[4*pc+1],argProgram=(p,pc)=>3*p[4*pc+2]+p[4*pc+3],opMem=(m,pc)=>3*m[48+4*pc]+m[49+4*pc];
 function transaction(parent,child){
  const alloc=log.events.find(e=>e[0]==="ALLOC"&&e[2]===parent&&e[3]===child),birth=log.events.find(e=>e[0]==="BIRTH"&&e[2]===parent&&e[3]===child);must(alloc&&birth,"tx "+parent);
  const ae=tr(parent,alloc[1]),be=tr(parent,birth[1]);must(ae?.op===0&&be?.op===4&&be.child===child,"native endpoints "+parent);
  const checks=log.copy_checks.filter(e=>e.writer===parent&&e.recipient===child&&alloc[1]<e.tick&&e.tick<=birth[1]);
  for(const c of checks){let r=tr(parent,c.source.tick),w=tr(parent,c.tick);must(r?.op===1&&r.pc===c.source.pc&&r.ptr===c.source.ptr,"read receipt");must(w?.op===2&&w.pc===c.pc&&w.child===child&&w.ptr===c.ptr&&w.reg===c.source.value,"write receipt")}
  const finals=new Map();for(const c of checks)if(c.ptr>=48)finals.set(c.ptr,c);
  must(finals.size===44&&[...finals.entries()].every(([d,c])=>birth[5][d-48]===c.source.value),"program source completeness "+parent);
  must(eq(node(birth[1],child)[3].slice(48),birth[5]),"birth matrix "+parent);
  return {parent,child,allocation_tick:alloc[1],allocation_pc:ae.pc,birth_tick:birth[1],seal_pc:be.pc,read_pcs:[...new Set(checks.map(x=>x.source.pc))].sort((a,b)=>a-b),write_pcs:[...new Set(checks.map(x=>x.pc))].sort((a,b)=>a-b),program_checks:checks.length,true_checks:checks.filter(x=>x.actual_read).length,final_same_address:[...finals.values()].filter(x=>x.actual_read).length,birth_program:birth[5]};
 }
 const tx67=transaction(6,7),tx78=transaction(7,8),tx89=transaction(8,9),transactions=[tx67,tx78,tx89];
 must(eq([tx78.allocation_pc,tx78.read_pcs,tx78.write_pcs,tx78.seal_pc],[3,[7],[5],6]),"O78 embedding");
 must(eq([tx89.allocation_pc,tx89.read_pcs,tx89.write_pcs,tx89.seal_pc],[6,[7],[8,9],10]),"O89 embedding");
 must(tx78.final_same_address===44,"O78 same address");
 const org7=log.organization_events.filter(e=>e.uid===7),org8=log.organization_events.filter(e=>e.uid===8);
 const g7=org7.find(e=>e.kind==="grant"),route7=org7.find(e=>e.kind==="route"),release7=org7.find(e=>e.kind==="release"),g8=org8.find(e=>e.kind==="grant"),release8=org8.find(e=>e.kind==="release");
 must(g7&&route7&&release7&&eq(g7.roles,[7,5,8])&&route7.next_pc===3&&route7.tick===23855&&tx78.allocation_tick===23856,"O78 relation consumed");
 must(g8&&release8&&eq(g8.roles,[7,5,8])&&g8.tick===24239&&release8.tick===24582,"O8 relation reformed");
 const p8=tx78.birth_program,birthRoles=[6,7,8,9,10].map(pc=>({pc,op:opProgram(p8,pc),arg:argProgram(p8,pc)}));
 must(eq(birthRoles.map(x=>x.op),[4,1,8,2,6]),"P8 selected roles");
 const changed=[];
 for(const e of log.generic_writes.filter(e=>e.uid===8&&e.changed&&e.address>=48&&e.tick>tx78.birth_tick&&e.tick<=tx89.birth_tick)){
  const pc=Math.floor((e.address-48)/4),before=[...e.program_before].map(Number),after=[...e.program_after].map(Number),ob=opProgram(before,pc),oa=opProgram(after,pc);
  if(ob!==oa)changed.push({tick:e.tick,address:e.address,pc,before_op:ob,after_op:oa,old:e.old,new:e.new});
 }
 for(const [tick,pc,b,a] of [[24348,6,4,3],[24992,6,3,0],[25199,8,8,2],[24530,10,6,3],[25791,10,3,4]])must(changed.some(x=>x.tick===tick&&x.pc===pc&&x.before_op===b&&x.after_op===a),"role change "+tick);
 const checks89=log.copy_checks.filter(e=>e.writer===8&&e.recipient===9).sort((a,b)=>a.tick-b.tick),first8=checks89.find(x=>x.pc===8),first9=checks89.find(x=>x.pc===9);
 const productive={alloc:{pc:6,tick:tx89.allocation_tick,op:tr(8,tx89.allocation_tick).op},read:{pc:7,tick:checks89[0].source.tick,op:tr(8,checks89[0].source.tick).op},write8:{pc:8,tick:first8.tick,op:tr(8,first8.tick).op},write9:{pc:9,tick:first9.tick,op:tr(8,first9.tick).op},seal:{pc:10,tick:tx89.birth_tick,op:tr(8,tx89.birth_tick).op}};
 must(productive.alloc.op===0&&productive.read.op===1&&productive.write8.op===2&&productive.write9.op===2&&productive.seal.op===4,"productive roles");
 let completeTicks=0,windowTicks=0;
 for(let t=tx78.birth_tick;t<=tx89.birth_tick;t++){const n=node(t,8);if(!n)continue;windowTicks++;const ops=Array.from({length:11},(_,pc)=>opMem(n[3],pc));if([0,1,2,4].every(o=>ops.includes(o)))completeTicks++}
 const uid9Reads=log.trace.filter(e=>e.uid===9&&e.tick>tx89.birth_tick&&e.op===1),uid9Births=log.events.filter(e=>e[0]==="BIRTH"&&e[2]===9);
 const theorem={chain:"O67 -> P7 -> O78 -> P8 -> O89 -> P9",O78:{A:3,R:[7],W:[5],S:6,waiting_roles:g7.roles,grant:g7.tick,route:route7.tick,allocation:tx78.allocation_tick,birth:tx78.birth_tick},O89:{A:6,R:[7],W:[8,9],S:10,allocation:tx89.allocation_tick,birth:tx89.birth_tick},inherited_relation_reformation:{roles:g8.roles,grant:g8.tick,release:release8.tick,consumed:false},preserved_role:["READ@PC7"],repurposed_sites:[{pc:6,from:"SEAL",to:"ALLOC"},{pc:8,from:"JUMP",to:"WRITE"},{pc:10,from:"LOAD",to:"SEAL"}],existing_site_role:["WRITE@PC9"],static_role_complete_ticks:completeTicks,static_role_window_ticks:windowTicks,downstream:{uid9_read_slots:uid9Reads.length,uid9_births:uid9Births.length}};
 return {new_machine_steps:0,transactions,organization_events:{uid7:org7,uid8:org8},uid8_birth_roles:birthRoles,uid8_opcode_role_changes:changed,uid8_productive_receipts:productive,theorem};
}
const [arm,out]=process.argv.slice(2);
if(!arm||!out)throw Error('usage: node verify153.mjs ARM_DIR OUT_JSON');
const hashes={"events.json.gz":"6cbcb0875f1fd546881545bcedc82319ac81fe14cc338f3ca46c53a68f5ad652","states.jsonl.gz":"bb83f68b2b0b0f741c6ec9a32c283c4dcf579f1e1cf4e3150c562cef7e073864"};
const raw=Object.fromEntries(Object.keys(hashes).map(n=>[n,readFileSync(join(arm,n))]));
for(const n of Object.keys(hashes))if(createHash('sha256').update(raw[n]).digest('hex')!==hashes[n])throw Error('raw SHA '+n);
const result=analyze(JSON.parse(gunzipSync(raw['events.json.gz']).toString('utf8')),gunzipSync(raw['states.jsonl.gz']).toString('utf8').trim().split('\n').map(JSON.parse));
writeFileSync(out,JSON.stringify({input_commit:'cce75b8d67d26a04e88b9352f7a14677f3ce5304',input_blobs:{"events":"b408323ed1e4f2e85902eae79c64d34fd34fe690","states":"e3c7b748e06f844a6a6faa502502a77cf27599c8"},inherited_sha256:hashes,...result},null,2)+'\n');
