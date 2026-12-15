'use strict'
function safedump(a){return ["pc","status","child","fault"].map(f=>sf(a,0,f))}
const assert=require('node:assert/strict'),fs=require('node:fs')
const ref=require('./d04_composition'),{Q,transaction}=require('./d04_transaction')
const {sg,gf,ss,sf,cell,handle,G,wide}=ref
function verification(observe){
const report={rom:require('./d04_isa_rom').rom.length,phases:Array.from({length:7},()=>({count:0,max:0,minSlack:Infinity})),interruptions:0,shortCredit:0}
const seen=new Set()
function compare(a,ext){
 const pre=a.w.slice(),p=Number(gf(a,'phase')),C=(a.bits-ref.B)/ref.N
 const old=ref.project(a,ext),u=transaction(a,ext)
 if(observe)observe(a,ext,u,old.result)
 const norm=u.a.clone();sg(norm,'work_remaining',gf(old.a,'work_remaining'))
 if(norm.w.some((v,i)=>v!==old.a.w[i]))console.error(safedump(a),safedump(norm),safedump(old.a),u.hist)
 assert.deepEqual(norm.w,old.a.w)
 let s=report.phases[p];s.count++;s.max=Math.max(s.max,u.cost)
 s.minSlack=Math.min(s.minSlack,[1024,32,2048,512,6144,1024+16*C,1024][p]-u.cost)
 let key=p+':'+(p===5?old.result:'')+':'+(u.trace.length>5)
 if(!seen.has(key)){
  seen.add(key)
  for(let i=0;i<=u.trace.length;i++){
   assert.throws(()=>transaction(a,ext,{breakAt:i}),/interrupt/)
   assert.deepEqual(a.w,pre);report.interruptions++
  }
  assert.throws(()=>transaction(a,ext,{limit:u.cost-1}),/cap/);report.shortCredit++
 }
 assert.deepEqual(a.w,pre)
 return {...u,result:old.result}
}
const {stats,init,word,pending,mask,start,compose}=require('./verify_d04_composition')(compare)
report.pcCases=stats.encodings;report.capacity=stats.capacity
report.consumption=stats.consumption.map(x=>[x.bypass,x.missing,x.rows.at(-1).slice(1,8)])
// Longest path with the only backwards edge removed. Include all table targets,
// even infeasible condition combinations. Each extra traversal costs <=12.
const {rom,labels}=require('./d04_isa_rom')
function bound(){
 const memo=new Map(),active=new Set(),back=new Set()
 function length(i){
  if(memo.has(i))return memo.get(i)
  assert(!active.has(i));active.add(i)
  const [op,d,x]=rom[i]
  let dest=op==='END'?[]:op==='TABLE'?x.map(n=>labels[n]):op==='J'?[labels[d]]:
   ['Z','NZ'].includes(op)?[i+1,labels[x]]:[i+1]
  if(dest.includes(labels.scan)&&i>=labels.scan){
   back.add(i);dest=dest.filter(j=>j!==labels.scan)
  }
  const n=1+Math.max(0,...dest.map(length))
  active.delete(i);memo.set(i,n);return n
 }
 let first=length(0)
 assert.deepEqual([...back],[labels.next+2])
 assert.deepEqual(rom.slice(labels.next,labels.next+3),[['ADD','slot','slot',1],['LT','tmp','slot','C'],['NZ','tmp','scan']])
 assert.deepEqual(rom[labels.scan-1],['MOV','slot',0])
 const loop=labels.next+3-labels.scan
 let slack=Infinity
 for(let C=1;C<=243;C++)slack=Math.min(slack,1024+16*C-first-loop*(C-1))
 assert(slack>=0);return {first,loop,slack,reachable:memo.size}
}
report.bound=bound()
const csv=name=>fs.readFileSync(require('node:path').join(__dirname,'../artifacts/U1_FUTURE_STATE_CLOSURE/resource_dependency_closure',name+'227.csv'),'utf8').trim().split(/\r?\n/).slice(1).map(x=>x.split(',')).filter(x=>x[0]==='200')
let paths=[[0,3,6,8,11],[1,4,7,9,12,14],[2,5,10,13,15]],idx=x=>paths.findIndex(p=>p.includes(+x))
let matrix=paths.map(()=>[0,0,0])
for(let row of csv('interfaces'))matrix[idx(row[1])][idx(row[2])]+=+row[3]
assert.deepEqual(matrix,[[0,246,0],[340,0,517],[124,150,0]])
let forced=csv('handoffs').filter(x=>x[6]!=='');assert.equal(forced.length,13)
report.history={matrix,forced:forced.length,short:[]}
// Relative clock; the measured gap is the deadline, not a guessed TTL cause.
function round(a){
 const ext={word:0x110000n,length:100000n}
 for(let i=0;i<12;i++)a=compare(a,ext).a
 assert.equal(gf(a,'phase'),0n);return a
}
for(let row of forced.filter(x=>+x[7]<=2)){
 let a=start(init(2));sg(a,'tick_cursor',40000);ss(a,0,'born_tick',39999)
 ss(a,1,'slot_epoch',1);ss(a,1,'status',3)
 for(let k=0;k<92;k++)a.write(cell(1,k),2,0n)
 a=round(a);assert.equal(sf(a,1,'status'),0n);assert.equal(sf(a,0,'pc'),0n)
 let b=round(a);assert.equal(sf(b,1,'status'),1n);assert.equal(sf(b,1,'slot_epoch'),2n)
 assert.equal(sf(b,0,'child'),handle(1,2));assert.equal(sf(b,1,'born_tick'),40001n)
 assert(1<=+row[7]);report.history.short.push({allocation:+row[1],gap:+row[7],earliest:1})
}
assert.equal(report.history.short.length,5)
// Adversarial preconditions and observer isolation.
let bad=[a=>ss(a,0,'slot_epoch',0),
 a=>ss(a,0,'pc',11),a=>ss(a,0,'p1',92),a=>ss(a,1,'parent',1),
 a=>ss(a,0,'child',handle(1,2)),a=>ss(a,0,'born_tick',8),
 a=>a.write(cell(0,0),2,3n),a=>a.write(cell(1,0),2,0n),
 a=>a.write(G.scratch[0],1,1n),a=>a.write(G.active_mask[0]+2,1,1n),
 a=>{pending(a,true);ss(a,0,'child',0)},a=>sg(a,'input_scalar',0xd800)]
for(let change of bad){let a=init();change(a);assert.throws(()=>Q(a))}
report.rejected=bad.length
for(let n=0;n<81;n++){
 let a=init();word(a,0,n)
 let x=transaction(a),y=transaction(a)
 assert.deepEqual(x.a.w,y.a.w)
 assert.equal(Object.values(x.hist).reduce((s,n)=>s+n,0),x.cost)
}
let poor=init();sg(poor,'work_remaining',1);assert.throws(()=>transaction(poor),/reserve/)
// Negative witness: local PC and material ranges alone do not imply ownership closure.
let zero=init();ss(zero,0,'slot_epoch',0)
const raw=ref.project(zero).a
assert.equal(sf(raw,1,'parent'),1n)
assert.throws(()=>Q(zero),/occupied epoch zero/)
report.zeroEpoch={actor:0,allocatedParent:Number(sf(raw,1,'parent')),decodedEpoch:0}
return report}
module.exports=verification
if(require.main===module)console.log(JSON.stringify(verification(),null,2))
