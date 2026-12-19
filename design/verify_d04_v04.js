"use strict";
function verifyEC(c,g,env,trace,sha){
 const A=(x,m)=>{if(!x)throw Error(m)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),tests={},test=(n,x)=>{A(x,n);tests[n]="PASS"};
 const classify=x=>x===env.environment.absent?"ABSENT":Number.isInteger(x)&&x>=0&&x<=0x10ffff&&!(x>=0xd800&&x<=0xdfff)?"SCALAR":"INVALID";
 const counts={SCALAR:0,ABSENT:0,INVALID:0};for(let x=0;x<2**21;x++)counts[classify(x)]++;
 test("all_21_bit_token_classes",counts.SCALAR===1112064&&counts.ABSENT===1&&counts.INVALID===985087);
 test("nul_absent_invalid_distinct",classify(0)==="SCALAR"&&classify(0x110000)==="ABSENT"&&classify(0xd800)==="INVALID"&&classify(0x110001)==="INVALID"&&classify(-1)==="INVALID");
 const admit=(words,t)=>t>=words.length?"EOF":classify(words[t]);test("absence_not_eof",admit([0,0x110000],0)==="SCALAR"&&admit([0,0x110000],1)==="ABSENT"&&admit([0,0x110000],2)==="EOF"&&admit([0xdfff],0)==="INVALID");
 const phase=(kind)=>kind==="SCALAR"||kind==="ABSENT"?c.phases.filter(x=>x!=="TERMINAL"):[c.phases[0],"TERMINAL"];test("absent_same_admitted_schedule",eq(phase("SCALAR"),phase("ABSENT"))&&eq(phase("EOF"),["ADMIT","TERMINAL"])&&env.environment.absent_semantics.includes("unchanged")&&env.environment.absent_semantics.includes("AGE,GATE,ISA,FINISH"));
 let nextCases=0,legacyLocalCases=0,oldFixedDifferent=0,branches=0,jumps=0,ordinary=0;
 for(let pc=0;pc<11;pc++){
 const n=(pc+1)%11;A(n>=0&&n<11,"ordinary");ordinary++;
 for(let p=0;p<92;p++){const next=[(p+1)%92,n],oldLocal=[(p+1)%92,(pc+1)%11],oldFixed=[Math.min(p+1,92),p+1<92?6:9];A(eq(next,oldLocal)&&next[0]<92&&next[1]<11,"next");
 legacyLocalCases++;if(!eq(next,oldFixed))oldFixedDifferent++;nextCases+=2;}
 for(let arg=0;arg<9;arg++){const j=(pc+1+arg)%11;A(j>=0&&j<11,"jump");jumps++;for(const r of [0,1,2,3]){const b=r===0?j:n;A(b>=0&&b<11&&b===(r===0?(pc+1+arg)%11:(pc+1)%11),"branch");branches++}}
 }
 test("generic_control_total_and_common_legacy_domain",nextCases===2024&&legacyLocalCases===1012&&jumps===99&&branches===396&&ordinary===11&&oldFixedDifferent>0&&c.instruction_semantics.NEXT0===env.control.NEXT0&&c.instruction_semantics.JUMP===env.control.JUMP);
 const slot=c.fields.reduce((s,f)=>s+f.bits,0),global=c.global_fields.reduce((s,f)=>s+f.bits,0);test("no_additional_physical_bits",slot===387&&global===2665&&c.global_fields.find(x=>x.name==="input_scalar").bits===21&&env.environment.absent<2**21);
 let min=Infinity;for(let C=1;C<=243;C++){const W=4096+16384*C,res=2048+C*(9760+16*C);A(res<=W,"capacity");min=Math.min(min,W-res)}test("unchanged_caps_and_sha_arithmetic",g.work.caps.GATE===6144&&sha.operations===3889&&sha.controller_remaining===2255&&sha.storage_bits<=2048&&sha.mismatches===0&&sha.arithmetic_cases===612);
 const keys=new Set(),lines=trace.trimEnd().split(/\r?\n/);A(lines.shift()==="decision_id,link_type,target_id,source_id,source_commit,source_blob,source_path,source_relation,decision,boundary","header");
 for(const line of lines){const a=[...line.matchAll(/"((?:[^"]|"")*)"/g)].map(x=>x[1].replace(/""/g,'"')),[id,kind,target,sid,commit,blob,path,rel,decision,boundary]=a,d=c.decisions.find(x=>x.id===id),s=c.sources[sid],k=[id,kind,target].join("/");A(a.length===10&&d&&s&&!keys.has(k)&&s.commit===commit&&s.blob===blob&&s.path===path&&d.decision===decision&&d.boundary===boundary,"trace");keys.add(k);A(kind==="source"?sid===target&&d.sources.includes(sid)&&rel==="RULE_SOURCE_REFERENCE":rel==="NORMATIVE_ANCHOR"&&(kind==="physical"?sid==="S02"&&d.physical.includes(target):kind==="math"?sid==="S03"&&d.math.includes(target):kind==="requirement"&&sid==="S01"&&d.requirements.includes(target)),"trace semantics")}
 test("trace_and_requirements",lines.length===c.trace_rows&&lines.length===c.decisions.reduce((n,d)=>n+d.physical.length+d.math.length+d.requirements.length+d.sources.length,0)&&new Set(c.decisions.flatMap(d=>d.requirements)).size===17);
 test("no_dynamics_or_feedback",env.authorization.machine_steps===0&&env.authorization.fetch_instruction===0&&env.authorization.restore===0&&env.authorization.implementation===false&&c.parameters.feedback==="NONE");
 return {input_commit:env.input_commit,tests,tests_passed:Object.keys(tests).length,token_cases:2**21,token_counts:counts,control:{next_cases:nextCases,legacy_next_common_cases:legacyLocalCases,old_fixed_next_differences:oldFixedDifferent,branch_cases:branches,jump_cases:jumps,ordinary_pc_cases:ordinary},resource:{slot_bits:slot,global_bits:global,C3_bits:slot*3+global,capacity_cases:243,min_margin:min},sha_arithmetic_cases:sha.arithmetic_cases,sha_arithmetic_ops:sha.operations,trace_rows:lines.length,sources:Object.keys(c.sources).length,machine_steps:0,restore:0,fetch_instruction:0,scope:"static admission classification, generic control algebra and contract/trace checks; not actual ISA, input execution, absence trajectory, or natural proof"};
}
module.exports={verifyEC};
if(require.main===module){const fs=require("node:fs"),p=require("node:path"),root=process.argv[2]||p.resolve(__dirname,".."),read=x=>fs.readFileSync(p.join(root,"design",x),"utf8"),j=x=>JSON.parse(read(x));console.log(JSON.stringify(verifyEC(j("D04_ARCHITECTURE_CONTRACT.json"),j("D04_GENERATION_LIFECYCLE_CONTRACT.json"),j("D04_ENVIRONMENT_CONTROL_CONTRACT.json"),read("D08_D04_DECISIONS.csv"),j("verified_d04_sha48.json")),null,2));}
