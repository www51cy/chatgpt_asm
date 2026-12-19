// Reproduce A §59 arithmetic only. No engine import or machine execution.
import {readFileSync} from 'node:fs';
function analyze(j){
 const check=(x,m)=>{if(!x)throw Error(m)};
 const mod=x=>(x%3+3)%3, diff=(x,y)=>x.flatMap((v,i)=>v!==y[i]?[[i,mod(v-y[i])]]:[]);
 check(Object.keys(j).length===8,"eight arms required");
 return ["cycle","shuffle51042"].map(mode=>{
  const a=Object.values(j).filter(x=>x.mode===mode), by=Object.fromEntries(a.map(x=>[x.diag,x]));
  check(a.length===4&&["none","T","rule","both"].every(k=>by[k]),"four distinct arms");
  const n=by.none.first[0].before;
  for(const x of a){const p=x.first[0];check(p.uid===5&&JSON.stringify(p.before)===JSON.stringify(n),"common UID5 input");for(const s of [p.before,p.after_intervention,p.local_next])check(s.length===48&&s.every(v=>Number.isInteger(v)&&v>=0&&v<=2),"48 trits");for(const b of x.births)check(b[0]==="BIRTH"&&b[5].length===44&&b[5].every(v=>Number.isInteger(v)&&v>=0&&v<=2),"birth schema");}
  const f=k=>by[k].first[0].local_next, q=f("none");
  return {mode,initial_T_rule:n.slice(42),arms:["none","T","rule","both"].map(k=>({diag:k,first_delta:diff(f(k),q),proposal:by[k].first[0].proposal,births:by[k].births.map(b=>b.slice(1,5)),child_writes:by[k].child_writes})),interaction:f("both").flatMap((v,i)=>{const d=mod(v-f("T")[i]-f("rule")[i]+q[i]);return d?[[i,d]]:[]}),natural_birth_program_different_addresses:by.none.births.length===2?diff(by.none.births[1][5],by.none.births[0][5]).map(([i])=>i+48):null}
 })
}
const input=process.argv[2]??new URL('./originals/M52B/RESULTS_B.json',import.meta.url);
console.log(JSON.stringify(analyze(JSON.parse(readFileSync(input,'utf8'))),null,2));
