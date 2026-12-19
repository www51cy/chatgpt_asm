// Reproduce the §62 all-consumer audit, using Node's gzip decoder.
// No engine imports, no machine steps. Run from repository root.
import {readFileSync} from "node:fs";
import {gunzipSync} from "node:zlib";
const root="artifacts/U1_FUTURE_STATE_CLOSURE";
const ev=JSON.parse(gunzipSync(readFileSync(process.argv[2]??root+"/register_relative_jump/runs/base_u1/base_u1_events.json.gz")));
const report=JSON.parse(readFileSync(process.argv[3]??root+"/native_selective_carrier/evidence/native_selective_carrier.json"));
const ordered=[...ev.trace,...ev.flow_events].filter(e=>e.uid===1&&e.tick>=3340&&e.tick<=20180).sort((a,b)=>a.tick-b.tick);
if(new Set(ordered.map(e=>e.tick)).size!==ordered.length)throw Error("duplicate slot");
const soft=new Set(ev.soft_events.filter(e=>e.uid===1).map(e=>e.tick));
const prov=new Map(ev.provenance.filter(e=>e.writer===1).map(e=>[e.tick,e]));
const checks=new Map(ev.copy_checks.filter(e=>e.writer===1).map(e=>[e.tick,e]));
const rows=[];
for(let i=0;i<ordered.length;i++){
 const e=ordered[i];
 if(e.op!==1||e.ptr<50||e.ptr>90||(e.ptr-50)%4!==0)continue;
 const consumers=[];
 for(let j=i+1;j<ordered.length;j++){
  const z=ordered[j];
  if([1,6,5].includes(z.op))break;
  if(z.op===7)consumers.push({tick:z.tick,type:"BRANCH"});
  if(z.op===2){
   const w=prov.get(z.tick),c=checks.get(z.tick);
   consumers.push({tick:z.tick,type:z.ptr===e.ptr&&z.arg===0?"COPY":z.ptr===e.ptr?"SELF_SAME":"WRITE_DIFF",soft:soft.has(z.tick),provenance:!!w,recipient:w?.recipient,ptr:z.ptr,source:c?.source,actual_read:c?.actual_read});
  }
 }
 rows.push({read:e.tick,ptr:e.ptr,soft:soft.has(e.tick),consumers});
}
const hist={},consumerCounts={};
for(const r of rows){
 consumerCounts[r.consumers.length]=(consumerCounts[r.consumers.length]??0)+1;
 for(const c of r.consumers)hist[c.type]=(hist[c.type]??0)+1;
}
const bad=rows.filter(r=>r.soft||r.consumers.some(c=>c.type!=="COPY"||c.soft||!c.provenance||!c.actual_read||c.source?.tick!==r.read||c.recipient!==3));
console.log(JSON.stringify({slots:ordered.length,read_count:rows.length,reported_key_match:JSON.stringify(rows.map(r=>r.read))===JSON.stringify(report.carrier_reads.map(r=>r.read_tick)),hist,consumer_counts:consumerCounts,bad_count:bad.length,rows},null,2));
