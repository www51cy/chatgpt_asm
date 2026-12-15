'use strict'
const assert=require('node:assert/strict')
const {Words,B,N,G,F,sg,gf,ss,sf,handle,cell,free}=require('./d04_composition')
const {transaction,Q}=require('./d04_transaction')
function verify(commit=require("./d04_bounded").commit){
const phases=Array.from({length:7},()=>({cases:0,maxCost:0,maxUndo:0,reads:0,writes:0,splitReads:0,splitWrites:0,minSlack:Infinity}))
let samples=new Map()
function test(a,ext,prior){
 Q(a)
 const p=Number(gf(a,'phase')),s=phases[p],b=a.clone()
 b.clone=()=>{throw Error('clone forbidden')}
 const r=commit(b,ext)
 Q(b)
 assert.equal(r.cost,prior.cost+[0,1,0,0,2,0,0][p])
 const expected=prior.a.clone()
 if(gf(b,'phase')!==7n&&p!==6)sg(expected,'work_remaining',gf(expected,'work_remaining')-BigInt(r.cost-prior.cost))
 assert.deepEqual(b.w,expected.w)
 s.cases++;s.maxCost=Math.max(s.maxCost,r.cost);s.maxUndo=Math.max(s.maxUndo,r.used)
 for(let f of ['reads','writes','splitReads','splitWrites'])s[f]+=r[f]
 s.minSlack=Math.min(s.minSlack,r.cap-r.cost)
 if(!samples.has(p)||samples.get(p).r.used<r.used)samples.set(p,{a:a.clone(),ext,r})
 assert(r.used<=26&&r.puts===r.writes+r.splitWrites)
}
const inherited=require('./verify_d04_transaction')(test)
assert.deepEqual(inherited,require('./verified_d04_transaction.json'))
assert.equal(phases.reduce((s,x)=>s+x.cases,0),3262)
const totalInherited=phases.map(x=>({...x}))
// Exercise actual cascade with nonadjacent records and the owner in slot 0.
// C=243, both fields must retain their individual epochs.
function pair(index){
 const a=new Words(B+243*N)
 for(let j=1;j<243;j++)free(a,j,j)
 ss(a,0,'slot_epoch',3);ss(a,0,'status',2);ss(a,0,'child',handle(index,index))
 ss(a,index,'status',1);ss(a,index,'parent',handle(0,3));ss(a,index,'born_tick',39999)
 sg(a,'tick_cursor',40000);sg(a,'phase',3);sg(a,'work_remaining',4096+16384*243)
 for(let f of ['active_mask','occupied_at_start_mask'])a.write(G[f][0],1,1n)
 a.write(G.occupied_at_start_mask[0]+index,1,1n)
 return a
}
for(let i of [1,19,91,242]){
 const a=pair(i),u=transaction(a);test(a,{},u)
 assert.equal(sf(u.a,0,'status'),0n);assert.equal(sf(u.a,i,'status'),0n)
 assert.equal(sf(u.a,i,'slot_epoch'),BigInt(i))
}
// One high-undo specimen per phase. All raw word write boundaries, including
// the first half of a crossing store and the final meter update.
const cuts=[]
for(let p=0;p<7;p++){
 const {a,ext,r}=samples.get(p),original=a.w.slice()
 for(let i=1;i<=r.puts;i++){
  assert.throws(()=>commit(a,ext,{interrupt:i}),/interrupt/)
  assert.deepEqual(a.w,original)
 }
 for(let limit of new Set([0,Math.floor(r.cost/2),r.cost-1])){
  assert.throws(()=>commit(a,ext,{limit}),/cap/);assert.deepEqual(a.w,original)
 }
 cuts.push({p,puts:r.puts,cross:r.splitWrites,cost:r.cost,undo:r.used})
}
// Actual budget carried through the entire previous functional suite.
// Clone only in the harness, whose API checks immutable inputs.
let chained=0
const suite=require('./verify_d04_composition')((a,ext)=>{
 const b=a.clone(),prior=transaction(a,ext),r=commit(b,ext)
 Q(b);const norm=b.clone();sg(norm,'work_remaining',gf(prior.a,'work_remaining'))
 assert.deepEqual(norm.w,prior.a.w);chained++
 return {a:b,cost:r.cost,result:refResult(a)}
})
function refResult(a){
 if(gf(a,'phase')===5n)return require('./d04_composition').project(a).result
}
const consumption=suite.stats.consumption.map(x=>[x.bypass,x.missing,x.rows.at(-1).slice(1,8)])
assert.deepEqual(consumption,inherited.consumption)
const summary={inherited:totalInherited,cascades:4,cuts,creditFailures:21,chained,consumption}
return summary}
module.exports=verify
if(require.main===module)console.log(JSON.stringify(verify(),null,2))
