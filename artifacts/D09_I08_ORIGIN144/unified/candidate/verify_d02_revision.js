"use strict";
function verifyRevision(d1,d2,j,trace,pTrace){
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);const assert=(x,m)=>{if(!x)throw Error(m)};
 const parse=s=>s.trimEnd().split(/\r?\n/).map((line,i)=>{assert(/^"(?:[^"]|"")*"(?:,"(?:[^"]|"")*")*$/.test(line),"CSV row "+i);return [...line.matchAll(/"((?:[^"]|"")*)"/g)].map(m=>m[1].replace(/""/g,'"'))});
 const get=(r,h,k)=>r[h.indexOf(k)],req=Object.fromEntries([...d1.matchAll(/^### (R\d{2}) [^\n]+\n([\s\S]*?)(?=^### R\d{2} |^## 4\. )/gm)].map(m=>[m[1],{downstream:m[2].match(/下游：([^。\n]+)。/)?.[1].split(",").map(x=>x.trim()),text:m[2]}]));
 const tr=parse(trace),p=parse(pTrace),rr=tr.slice(1).filter(r=>get(r,tr[0],"requirement_id")==="R02");
 const acc=req.R02.text.match(/\*\*验收：\*\* ([^\n]+)/)[1],rej=req.R02.text.match(/\*\*反证\/拒绝：\*\* ([^\n]+)/)[1];
 assert(rr.length===8&&rr.every(r=>get(r,tr[0],"verification_obligation")===acc&&get(r,tr[0],"reject_condition")===rej),"AUD-01");
 const links=j.rules.flatMap(r=>r.requirement_links.map(q=>({physical:r.id,...q})));
 assert(Object.keys(req).length===17&&j.rules.length===12&&j.rules.every(r=>same(r.requirements,r.requirement_links.map(q=>q.requirement)))&&links.every(q=>q.kind===(req[q.requirement].downstream.includes("D02")?"DIRECT":"CONTEXT")),"AUD-02 JSON");
 const context=links.filter(q=>q.kind==="CONTEXT");
 assert(context.length===24&&p.length===107&&p.slice(1).every(row=>{const r=j.rules.find(r=>r.id===get(row,p[0],"decision_id"));return r&&get(row,p[0],"direct_requirement_ids")===r.requirement_links.filter(q=>q.kind==="DIRECT").map(q=>q.requirement).join(",")&&get(row,p[0],"context_requirement_ids")===r.requirement_links.filter(q=>q.kind==="CONTEXT").map(q=>q.requirement).join(",")&&get(row,p[0],"verification_obligation")===r.acceptance}),"AUD-02 CSV");
 assert(Object.keys(j.legal_state_contract.predicates).length===6&&j.transition.input_signature.includes("Phi(X,u)")&&d2.includes("X,u"),"AUD-03 declarations");
 assert(j.transition.resource.work.includes("bounded")&&j.transition.resource.history.includes("No unit-cost unbounded")&&d2.includes("单位成本包装无界计算"),"AUD-04 declarations");
 assert(j.relation_lifecycle.latent&&j.relation_lifecycle.expressed&&j.relation_lifecycle.effective&&d2.includes("潜在载体也计费"),"AUD-05 declarations");
 assert(j.environment_boundary.feedback.includes("frozen target-aware")&&acc.includes("信息白名单")&&d2.includes("即使函数固定"),"AUD-06 declarations");
 assert(req.R13.text.includes("不要求所有自然演化")&&d2.includes("R14开放进化不要求"),"AUD-07 declarations");
 return {status:"A static revision consistency checks PASS; D independent re-review pending",audit_issues_addressed:7,r02_rows:rr.length,trace_rows:tr.length-1,physical_trace_rows:p.length-1,physical_links:links.length,direct_links:links.length-context.length,context_links:context.length,context_pairs:context.map(q=>q.physical+"/"+q.requirement),legal_predicates:Object.keys(j.legal_state_contract.predicates),scope:"trace synchronization and declaration checks, not proof of implemented physics or audit of raw data",pool_steps:0,restore:0};
}
module.exports={verifyRevision};
if(require.main===module){const fs=require("node:fs"),path=require("node:path"),root=process.argv[2]||path.resolve(__dirname,".."),read=p=>fs.readFileSync(path.join(root,"design",p),"utf8");console.log(JSON.stringify(verifyRevision(read("D01_REQUIREMENTS.md"),read("D02_PHYSICS.md"),JSON.parse(read("D02_PHYSICS_CONTRACT.json")),read("D08_TRACEABILITY.csv"),read("D08_D02_DECISIONS.csv")),null,2));}
