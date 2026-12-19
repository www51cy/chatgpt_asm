'use strict'
const assert=require('node:assert/strict')
const {writeField,controller,descriptor,isaTable}=require('./d04_control')
const {commit}=require('./d04_bounded')
const {encode,decode}=require('./d04_aligned')
const {G,Words,gf,sg,B,N}=require('./d04_composition')
const {rom,regs}=require('./d04_isa_rom')
const {Q}=require('./d04_transaction')
const M=(1n<<64n)-1n
const result={isaEntries:isaTable(rom,regs).filter(Boolean).length,patterns:0,fieldMax:0,controlMax:0,peakExample:null,types:{},phases:Array.from({length:7},()=>({cases:0,debits:0,stores:0})),rollbacks:0}
function observe({key,ip,p,trace}){
 const r=result.types[key]??={count:0,max:0}
 r.count++;r.max=Math.max(r.max,trace.length)
 if(trace.length>result.controlMax){result.controlMax=trace.length;result.peakExample={key,ip,p,trace}}
 assert(trace.length<=32)
}
// Independent full packet oracle. Include all widths, even those not selected by ROM.
for(let n=1;n<=64;n++)for(let k=0;k<64;k++){
 const m=(1n<<BigInt(n))-1n
 for(let x of [0n,m,m&0xaaaaaaaaaaaaaaaan]){
  let w=[0xabcdabccccccccccn,0xdeadbeef99999999n],count=0
  const full=()=>w[0]|w[1]<<64n,old=full(),step=()=>count++
  const split=writeField(i=>{step();return w[i]},(i,v)=>{step();w[i]=v},BigInt(k),n,x,step)
  assert.equal(split,k+n>64);assert.equal(full(),(old&~(m<<BigInt(k)))|(x<<BigInt(k)))
  assert(count<=19);result.fieldMax=Math.max(result.fieldMax,count);result.patterns++
 }
}
const seen=new Set()
function compare(a,ext,record=true){
 const p=Number(gf(a,'phase')),b=encode(a),expected=a.clone()
 const prev=commit(expected,ext),r=commit(b,ext,{direct:true,report:record?observe:undefined})
 assert.equal(r.debited,r.cost);assert.equal(r.cost,prev.cost)
 assert.deepEqual(decode(b).w,expected.w);Q(b)
 if(record){
  const t=result.phases[p];t.cases++;t.debits+=r.debited;t.stores+=r.stores
  const key=[p,r.stores>0,gf(expected,'phase')===7n].join('/')
  if(!seen.has(key)){
   seen.add(key)
   for(const opt of [{limit:0},{limit:r.cost-1},{interrupt:1},{interrupt:Math.ceil(r.puts/2)},{interrupt:r.puts}]){
    const state=encode(a),before=state.w.slice()
    assert.throws(()=>commit(state,ext,{direct:true,...opt}),opt.limit===undefined?/interrupt/:/cap/)
    assert.deepEqual(state.w,before);result.rollbacks++
   }
  }
 }
 return {a:decode(b),cost:r.cost}
}
const old=require('./verify_d04_transaction')((a,ext)=>compare(a,ext))
assert.deepEqual(old,require('./verified_d04_transaction.json'))
let chained=0
const ref=require('./d04_composition')
const {cell,sf,ss}=ref
const snapshots=[]
function capture(a,id){
 const old=a.w.slice(),rows=[]
 for(let j=0;j<3;j++)if(sf(a,j,'status')){
  const uid=Number(sf(a,j,'slot_epoch'))*256+j
  const memory=Array.from({length:92},(_,k)=>Number(a.read(cell(j,k),2))).map(x=>x===3?null:x)
  rows.push({uid,memory,p1:Number(sf(a,j,'p1')),p0:Number(sf(a,j,'p0')),pc:Number(sf(a,j,'pc'))})
 }
 snapshots.push({id,tick:Number(gf(a,'tick_cursor')),rows})
 assert.deepEqual(a.w,old)
}
const {stats,init,word}=require('./verify_d04_composition')((a,ext)=>{
 const u=compare(a,ext,false);chained++
 if(gf(a,'phase')===5n)u.result=ref.project(a).result
 return u
},(a,b,m,k)=>capture(a,[+b,+m,k].join('-')))
result.chained=chained
result.consumption=stats.consumption.map(x=>[x.bypass,x.missing,x.rows.at(-1).slice(1,8)])
assert.deepEqual(result.consumption,old.consumption)
// Two legal pre-ISA states identical under the legacy single-pointer view.
for(let j of [42,43]){
 const a=init();word(a,0,21);ss(a,0,'p1',j);ss(a,0,'r1',1)
 Q(a);capture(a,'pre-'+j)
 const u=compare(a,{},false);capture(u.a,'post-'+j)
 assert.equal(u.a.read(cell(0,j),2),1n)
 assert.equal(u.a.read(cell(0,85-j),2),0n)
}
// Target a pending-slot split at the second staged record;
// solve explicitly for offset 63, then exercise every write cut.
const splitIndex=Array.from({length:92},(_,i)=>i).find(i=>(1411+34+2*i)%64===63)
const a=init();word(a,0,18);ss(a,0,'p0',splitIndex);ss(a,0,'r0',2)
ss(a,1,'slot_epoch',1);ss(a,1,'status',1)
ss(a,1,'parent',ref.handle(0,1));ss(a,0,'child',ref.handle(1,1))
a.write(G.occupied_at_start_mask[0]+1,1,1n)
Q(a)
let splitSeen=false
const target=encode(a),r=commit(target,{}, {direct:true,report:x=>{if(x.key==='isa/2/split')splitSeen=true}})
assert(splitSeen);assert.equal(target.read(cell(1,splitIndex),2),2n)
assert.deepEqual(decode(target).w,compare(a,{},false).a.w)
for(let i=1;i<=r.puts;i++){
 const b=encode(a),old=b.w.slice()
 assert.throws(()=>commit(b,{},{direct:true,interrupt:i}),/interrupt/)
 assert.deepEqual(b.w,old)
}
result.extraSplit={pointer:splitIndex,interrupts:r.puts}
if(process.argv.includes('--snapshots'))console.log(JSON.stringify(snapshots))
else console.log(JSON.stringify(result,null,2))
