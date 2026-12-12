// §154 zero-step organization bottleneck synthesis. No machine stepping.
import {readFileSync,writeFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {createHash} from 'node:crypto';

const files={
 base_events:['artifacts/U1_FUTURE_STATE_CLOSURE/allocation_arc_continuity/run138/arc/events.json.gz','b408323ed1e4f2e85902eae79c64d34fd34fe690'],
 resource146_events:['artifacts/U1_FUTURE_STATE_CLOSURE/resource_succession/run146/events.json.gz','ba2c7dc435be43ea2ca0a9bf8ab1dfdba964612b'],
 exchange148_events:['artifacts/U1_FUTURE_STATE_CLOSURE/topological_resource_exchange/run148/exchange/events.json.gz','d7404e4d1e2b73fc3ebc6961e78dfdf5b2a6e2c8'],
 ablation148_events:['artifacts/U1_FUTURE_STATE_CLOSURE/topological_resource_exchange/run148/ablation/events.json.gz','3d84767ee1b5a6be84bfe3d3c19916438fc2fa2b'],
 evidence146:['artifacts/U1_FUTURE_STATE_CLOSURE/resource_succession/evidence146.json','53a543e4e9b7142df34db8f3309357cfe2bdaaa8'],
 evidence147:['artifacts/U1_FUTURE_STATE_CLOSURE/postbirth_write_causality/evidence147.json','974bee8f71af95d6146c61b96bd8ed4c1a300c80'],
 evidence148:['artifacts/U1_FUTURE_STATE_CLOSURE/topological_resource_exchange/evidence148.json','cd6b2ef631826fc209888055553680f1a3a39278'],
 pool:['bases/U1/G14J/source/asm_core/_bootstrap/pool.py','3977419428dd35781f2e7ff950044406332961ae']
};
const blob=b=>createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex');
const raw={};
for(const [k,[p,sha]] of Object.entries(files)){const b=readFileSync(p);if(blob(b)!==sha)throw Error('blob '+k);raw[k]=b}
const logs={base138:JSON.parse(gunzipSync(raw.base_events)),resource146:JSON.parse(gunzipSync(raw.resource146_events)),exchange148:JSON.parse(gunzipSync(raw.exchange148_events)),ablation148:JSON.parse(gunzipSync(raw.ablation148_events))};
const e146=JSON.parse(raw.evidence146),e147=JSON.parse(raw.evidence147),e148=JSON.parse(raw.evidence148);
function arm(log,name,resource_open,specific_parent_contribution){
 const events=log.events||[],trace=(log.trace||[]).filter(e=>e.uid===9&&e.tick>25793);
 const writes=trace.filter(e=>e.op===2&&e.arg===0&&e.child===10);
 return {name,resource_open,specific_parent_contribution,allocation_success:events.filter(e=>e[0]==='ALLOC'&&e[2]===9&&e[3]===10).length,uid9_reads:trace.filter(e=>e.op===1).length,child_writes:writes.length,max_child_ptr:writes.length?Math.max(...writes.map(e=>e.ptr)):-1,program_writes:writes.filter(e=>e.ptr>=48).length,new_births:events.filter(e=>e[0]==='BIRTH'&&e[2]===9).length,organization_events:(log.organization_events||[]).filter(e=>e.uid===9).length};
}
const arms=[arm(logs.base138,'base138',false,true),arm(logs.resource146,'resource146',true,false),arm(logs.exchange148,'exchange148',true,true),arm(logs.ablation148,'ablation148',true,false)];
const by=n=>arms.find(a=>a.name===n);
if(by('base138').allocation_success!==0||by('base138').uid9_reads!==0)throw Error('base');
for(const n of ['resource146','exchange148','ablation148']){const a=by(n);if(a.allocation_success!==1||a.uid9_reads!==0||a.program_writes!==0||a.new_births!==0)throw Error(n)}
if(by('resource146').child_writes!==102||by('resource146').max_child_ptr!==35||by('exchange148').child_writes!==78||by('exchange148').max_child_ptr!==26||by('ablation148').child_writes!==102||by('ablation148').max_child_ptr!==35)throw Error('write geometry');
if(e147.first_node_diff!==26048||e147.first_program_diff.tick!==26056||e147.first_trace_diff.tick!==26066||e147.first_trace_diff.original.op!==0||e147.first_trace_diff.ablation.op!==2||e147.new_births!==0)throw Error('147');
if(e148.exchange.content!==27||e148.ablation.content!==36||e148.exchange.program!==0||e148.ablation.program!==0||e148.exchange.new_births!==0||e148.ablation.new_births!==0||e148.first_program_diff!==26056||e148.first_grandchild_diff!==26066)throw Error('148');
if(e146.new_alloc[1]!==25801||e146.new_alloc[2]!==9||e146.new_alloc[3]!==10||e146.program_cells!==0||e146.new_births!==0)throw Error('146');
const pool=raw.pool.toString('utf8');
if(!pool.includes('Node(j, uid, u.gen + 1, [None] * N')||!pool.includes('if ch is None or any(v is None for v in ch.mem):'))throw Error('native completion contract');
const result={input_commit:'4d725bc930c99ef4472604c4090b20eae7839ae9',input_blobs:Object.fromEntries(Object.entries(files).map(([k,v])=>[k,v[1]])),new_machine_steps:0,arms,matched_causal:{postbirth_parent_write:{material_diff_tick:26048,program_diff_tick:26056,trace_diff_tick:26066,original_role:'PC5 ALLOC',ablation_role:'PC5 WRITE',new_births:[0,0]},resource_plus_contribution:{exchange_content_cells:27,ablation_content_cells:36,marginal_content_cells:-9,exchange_writes:78,ablation_writes:102,marginal_writes:-24,program_cells:[0,0],new_births:[0,0]}},native_completion_obligation:{allocation_semantics:'new child mem=[None]*N',seal_guard:'fault if child is absent or any child cell is None',program_band:[48,91],theorem:'For a freshly allocated child, zero program-band writes leaves all 44 program cells None; native SEAL therefore cannot produce BIRTH.'},boundary:'Not a single 2x2 causal factorial; lifecycle laws differ. Causal claims only use matched §147/§148 comparisons.',decision:'Require actual program-band delivery to pending child under fixed resource/work accounting while retaining a future-effective historical contribution.'};
writeFileSync(process.argv[2]||'/tmp/evidence154.json',JSON.stringify(result,null,2)+'\n');
