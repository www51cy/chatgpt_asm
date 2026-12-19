// §61 finite conditional projection. No engine imports, no step/fetch/restore.
// Run from repo root: node artifacts/U1_FUTURE_STATE_CLOSURE/register_relative_jump/analyze_selective_carrier.mjs
import {readFileSync} from "node:fs";
function analyze(contract,facts) {
 const words=contract.decode.words;
 if(words.length!==81 || new Set(words.map(w=>w.raw)).size!==81) throw Error("contract word domain");
 const rows=[];
 for(let pc=0;pc<11;pc++) for(let reg=0;reg<3;reg++){
   const old=Array.from({length:9},(_,arg)=>(pc+1+arg)%11);
   const next=old.map(x=>(x+9*reg)%11);
   rows.push({pc,reg,old_count:new Set(old).size,new_count:new Set(next).size,retained_targets:old.filter(x=>next.includes(x)).length,retained_same_word:old.filter((x,i)=>x===next[i]).length});
 }
 const aggregate=[0,1,2].map(reg=>{const subset=rows.filter(x=>x.reg===reg);return {reg,contexts:subset.length,target_counts:[...new Set(subset.map(x=>x.new_count))],retained_target_counts:[...new Set(subset.map(x=>x.retained_targets))],same_word_edges:subset.reduce((s,x)=>s+x.retained_same_word,0)}});
 const aliases=[0,2,3].map(arg=>{
   const group=words.filter(w=>w.op===3&&w.effective_arg===arg);
   if(group.length!==3 || new Set(group.map(w=>w.raw[2])).size!==3 || new Set(group.map(w=>w.raw.slice(0,2)+w.raw[3])).size!==1) throw Error("NEXT alias mismatch");
   return {effective_arg:arg,raw_words:group.map(w=>w.raw),data_trit_offset:2,data_values:group.map(w=>Number(w.raw[2])),effective_words:[...new Set(group.map(w=>w.effective_word))]};
 });
 const base=facts.arms.base_u1,cand=facts.arms.candidate_reljump;
 const d=facts.candidate_jump_evidence.reg_distribution,shifted=d["1"]+d["2"],jumps=shifted+d["0"];
 const out={scope:"pure finite projection of the fixed source formulas and static contract, not actual machine steps or global equivalence",jump_by_reg:aggregate,jump_union_count_by_pc:[...new Set(Array.from({length:11},(_,pc)=>new Set(Array.from({length:27},(_,i)=>(pc+1+i%9+9*Math.floor(i/9))%11)).size))],next_raw_aliases:aliases,observed:{completed_steps:[base.attempts,cand.attempts],births:[base.n_births,cand.n_births],candidate_shifted:shifted,candidate_jump:jumps,shifted_fraction:shifted/jumps,unused_completed_step_budget:facts.budget_used.cap-facts.budget_used.total}};
 if(aggregate[0].same_word_edges!==99 || aggregate.slice(1).some(x=>x.same_word_edges!==0 || x.retained_target_counts[0]!==7) || out.jump_union_count_by_pc[0]!==11)throw Error("conditional target projection");
 return out;
}
const contract = JSON.parse(readFileSync(process.argv[2] ?? "science/U1_EFFECTIVE_EXECUTION_CONTRACT.json","utf8"));
const facts = JSON.parse(readFileSync(process.argv[3] ?? "artifacts/U1_FUTURE_STATE_CLOSURE/register_relative_jump/runs/comparison_facts.json","utf8"));
console.log(JSON.stringify(analyze(contract,facts),null,2));
