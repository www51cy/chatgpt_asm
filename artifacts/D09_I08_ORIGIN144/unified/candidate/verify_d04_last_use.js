'use strict'
const A=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path')
const {commit,storeField,barrier,allowed}=require('./d04_last_use')
const {commit:old}=require('./d04_bounded')
const {encode,decode}=require('./d04_aligned')
const {gf,B,N,project}=require('./d04_composition')
const {Q}=require('./d04_transaction')
const r=require('./d04_resume')
const report={prior:r.engine,source:r.hash(fs.readFileSync(path.join(__dirname,'d04_last_use.js'))),slots:0,fields:0,
 phases:Array.from({length:7},()=>({entry:0,exit:0,cases:0,cost:0,tail:0,stores:0,earlyRejected:0,peak:0})),faults:0,peak:null}
report.engine=require('./d04_last_resume').engine
for(let C=1;C<=243;C++)for(let j=0;j<C;j++){
 for(let floor of [0,1,4096+16384*C-32]){
  let base=B+j*N,word=barrier(floor,base)
  for(let d of [-1,0,1]){
   if(floor+d<0)continue
   const bal=(BigInt(floor+d)<<19n)|0x7ffffn
   A.equal(allowed(bal,word),d===1);A.equal(allowed(bal,word&~(1n<<17n)),d===1)
   A.equal(allowed(bal,0n),false)
  }
 }
 report.slots++
}
for(let n of [2,3,64])for(let k=0;k<64;k++)for(let v of [0n,(1n<<BigInt(n))-1n,0xaaaaaaaaaaaaaaaan&((1n<<BigInt(n))-1n)]){
 let w=[0x123456789abcdef0n,0xfedcba9876543210n],ops=0
 const full=()=>w[0]|w[1]<<64n,before=full()
 storeField(i=>{ops++;return w[i]},(i,x)=>{ops++;w[i]=x},BigInt(k),n,v,()=>ops++)
 A.equal(full(),(before&~(((1n<<BigInt(n))-1n)<<BigInt(k)))|(v<<BigInt(k)))
 A(ops<=17);report.fields++
}
let samples=new Map()
function compare(a,ext,record){
 const p=Number(gf(a,'phase')),x=encode(a),y=encode(a)
 const u=old(x,ext,{direct:true}),v=commit(y,ext,{report:t=>{
  if(record&&(!report.peak||report.peak.steps.length<t.steps.length))report.peak=t
 }})
 A.deepEqual(y.w,x.w);Q(y);A.equal(v.cost,u.cost);A.equal(v.stores,u.stores)
 A.equal(v.tails,[0,0,1,1,1,1,5][p]);A.equal(y.w[31],0n)
 if(record){
  const row=report.phases[p];row.entry=Math.max(row.entry,v.entry);row.exit=Math.max(row.exit,v.tailActions);row.cases++;row.cost+=v.cost;row.tail+=v.tails;row.stores+=v.stores
  row.peak=Math.max(row.peak,v.peak)
  const key=p+'-'+v.expiry
  if(!samples.has(key)||samples.get(key).v.puts<v.puts)samples.set(key,{a:encode(a),ext,v})
  if(p>=2){
   let b=encode(a),before=b.w.slice()
   A.throws(()=>commit(b,ext,{early:true}),/cap/);A.deepEqual(b.w,before);row.earlyRejected++
  }
 }
 return {a:decode(y),cost:v.cost}
}
const inherited=require('./verify_d04_transaction')((a,ext)=>compare(a,ext,true))
A.deepEqual(inherited,require('./verified_d04_transaction.json'))
for(const {a,ext,v} of samples.values()){
 const w=a.w.slice()
 for(let k of new Set([1,2,3,Math.floor(v.puts/2),v.puts-2,v.puts-1,v.puts])){
  A.throws(()=>commit(a,ext,{interrupt:k}),/interrupt/);A.deepEqual(a.w,w);report.faults++
 }
 for(let limit of [0,Math.floor(v.cost/2),v.cost-1]){
  A.throws(()=>commit(a,ext,{limit}),/cap/);A.deepEqual(a.w,w);report.faults++
 }
 const b=a.clone();A.equal(commit(b,ext,{limit:v.cost}).cost,v.cost)
}
report.chain=0
const {stats}=require('./verify_d04_composition')((a,e)=>{
 const v=compare(a,e,false);report.chain++
 if(gf(a,'phase')===5n)v.result=project(a).result
 return v
})
report.arms=stats.consumption.map(t=>[t.bypass,t.missing,t.rows.at(-1).slice(1,8)])
A.deepEqual(report.arms,inherited.consumption)
console.log(JSON.stringify(report,null,2))
