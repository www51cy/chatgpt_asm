// §152 finite construction fixture; no ASM dynamics.
import {readFileSync,writeFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {createHash} from 'node:crypto';
import {join} from 'node:path';
function compose(x,y){if(![0,1,2].includes(x)||![0,1,2].includes(y))throw Error("trit");return (2*x+2*y)%3}
function research(log,stateRows){
 const must=(b,m)=>{if(!b)throw Error(m)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 must(stateRows.length===3680&&stateRows.every((r,i)=>r[0]===22566+i),"domain");
 const states=new Map(stateRows),node=(t,u)=>states.get(t)?.find(n=>n[0]===u),val=(t,u,a)=>node(t,u)?.[3][a];
 const trace=new Map(log.trace.map(e=>[e.uid+":"+e.tick,e])), at=(u,t)=>trace.get(u+":"+t);
 must(trace.size===log.trace.length,"trace uniqueness");
 const birth=log.events.find(e=>eq(e.slice(0,4),["BIRTH",24230,7,8])), born=log.events.find(e=>eq(e.slice(0,4),["BIRTH",25793,8,9]));
 must(birth&&born&&eq(node(24230,8)[3].slice(48),birth[5])&&eq(node(25793,9)[3].slice(48),born[5]),"birth");
 const old=new Map(), final=new Map();
 for(const e of log.copy_checks){if(e.writer===7&&e.recipient===8&&e.tick<=24230)old.set(e.ptr,e);if(e.writer===8&&e.recipient===9&&e.tick<=25793)final.set(e.ptr,e)}
 must(old.size===44&&final.size===44&&[...old].every(([d,e])=>e.actual_read&&e.source.ptr===d&&e.source.value===birth[5][d-48]),"earlier sources");
 const actualReads=log.trace.filter(e=>e.uid===8&&e.op===1&&e.tick>24230&&e.tick<=25793);
 const rows=[];
 for(const e of log.copy_checks.filter(e=>e.writer===8&&e.recipient===9&&!e.actual_read)){
  const d=e.ptr,s=e.source.ptr,x=e.source.value,t=e.tick,prior=old.get(d),read=at(8,e.source.tick),write=at(8,t),previous=at(8,t-1);
  const advance=log.coverage_events.find(a=>a.tick===t-1&&a.kind==="advance"&&eq(a.pair,[8,9])&&a.address===s&&a.target===d);
  const prov=log.provenance.find(a=>a.tick===t&&a.writer===8&&a.recipient===9&&a.ptr===d);
  must(read?.op===1&&read.ptr===s&&val(e.source.tick,8,s)===x&&write?.op===2&&write.arg===0&&write.ptr===d&&write.reg===x&&write.child===9&&previous?.op===2&&previous.ptr===s&&previous.reg===x&&advance&&prov?.new===x&&val(t,9,d)===x,"cross receipt "+t);
  const pr=at(7,prior.source.tick),pw=at(7,prior.tick);
  must(pr?.op===1&&pr.ptr===d&&pw?.op===2&&pw.arg===0&&pw.ptr===d&&pw.reg===prior.source.value&&pw.child===8&&val(prior.tick,8,d)===prior.source.value,"prior receipt "+t);
  const y=val(t,8,d),y0=prior.source.value;must([0,1,2].includes(y),"target material");
  const continuous=Array.from({length:t-24230+1},(_,i)=>24230+i).every(k=>val(k,8,d)===y0);
  const previousTargetReads=actualReads.filter(r=>r.ptr===d&&r.tick<t), afterAlloc=previousTargetReads.filter(r=>r.tick>24992);
  const srcPrior=old.get(s);
  const distinctPrior=!!srcPrior&&srcPrior.source.tick!==prior.source.tick;
  const otherIncoming=log.provenance.filter(a=>a.tick===t&&a.recipient===8&&a.ptr===d);
  const otherGate=log.generic_writes.filter(a=>a.tick===t&&a.uid===8&&a.address===d);
  // Observed post-tick fixture, not a general slot preimage or runtime admission.
  const admitted=continuous&&distinctPrior&&d>=48&&s>=48&&otherIncoming.length===0&&otherGate.length===0;
  rows.push({tick:t,dst:d,src:s,current_read_tick:e.source.tick,x,prior_read_tick:prior.source.tick,prior_write_tick:prior.tick,prior_value:y0,target_material:y,continuous,distinct_prior:distinctPrior,prior_target_reads:previousTargetReads.length,prior_target_reads_after_alloc:afterAlloc.length,later_target_reads:actualReads.filter(r=>r.ptr===d&&r.tick>t).length,admitted,first_output:x,second_output:admitted?compose(x,y):x,changed:admitted&&compose(x,y)!==x,is_final:final.get(d)?.tick===t});
 }
 must(rows.length===22&&rows.filter(r=>r.is_final).length===21,"cross domain");
 const test=[];for(let x=0;x<3;x++)for(let y=0;y<3;y++){let z=compose(x,y);must((2*z+2*x)%3===y,"inverse");must((z===x)===(x===y),"fixed diagonal");test.push({x,y,z})}
 must(new Set(test.map(r=>r.x+":"+r.z)).size===9,"bijection");
 for(const pair of [[-1,0],[0,3],[null,0],[1,undefined]]){let ok=false;try{compose(...pair)}catch{ok=true}must(ok,"invalid trit")}
 const baseline=born[5].slice(), projection=baseline.slice();
 for(const r of rows)if(r.is_final&&r.admitted)projection[r.dst-48]=r.second_output;
 const decode=p=>Array.from({length:11},(_,i)=>({pc:i,op:3*p[4*i]+p[4*i+1],arg:3*p[4*i+2]+p[4*i+3]}));
 const p0=decode(baseline),p1=decode(projection);
 const diffs=p0.map((a,i)=>({pc:i,before:[a.op,a.arg],after:[p1[i].op,p1[i].arg]})).filter(r=>!eq(r.before,r.after));
 // A fixed-history algebra projection, not a regenerated child or dynamical prediction.
 return {new_machine_steps:0,raw_state_rows:stateRows.length,observed_reads:actualReads.length,cross_writes:rows.length,prior_target_read_after_allocation:rows.filter(r=>r.prior_target_reads_after_alloc>0).length,prior_target_read_since_birth:rows.filter(r=>r.prior_target_reads>0).length,admitted:rows.filter(r=>r.admitted).length,changed:rows.filter(r=>r.changed).length,changed_final:rows.filter(r=>r.changed&&r.is_final).length,truth_table:test,formal_rank:2,baseline_program:baseline,fixed_projection:projection,word_diffs:diffs,projection_read_pcs:p1.filter(r=>r.op===1).map(r=>r.pc),baseline_read_pcs:p0.filter(r=>r.op===1).map(r=>r.pc),rows};
}
const [arm,out]=process.argv.slice(2);
if(!arm||!out)throw Error('usage: node verify152.mjs ARM_DIR OUT_JSON');
const hashes={"events.json.gz":"6cbcb0875f1fd546881545bcedc82319ac81fe14cc338f3ca46c53a68f5ad652","states.jsonl.gz":"bb83f68b2b0b0f741c6ec9a32c283c4dcf579f1e1cf4e3150c562cef7e073864"};
const raw=Object.fromEntries(Object.keys(hashes).map(n=>[n,readFileSync(join(arm,n))]));
for(const n of Object.keys(hashes))if(createHash('sha256').update(raw[n]).digest('hex')!==hashes[n])throw Error('raw SHA '+n);
const result=research(JSON.parse(gunzipSync(raw['events.json.gz']).toString('utf8')),gunzipSync(raw['states.jsonl.gz']).toString('utf8').trim().split('\n').map(JSON.parse));
writeFileSync(out,JSON.stringify({input_commit:'9b33cc39ec179a745dae287bf139a4e0ded13754',input_blob:{"events":"b408323ed1e4f2e85902eae79c64d34fd34fe690","states":"e3c7b748e06f844a6a6faa502502a77cf27599c8"},inherited_sha256:hashes,...result},null,2)+'\n');
