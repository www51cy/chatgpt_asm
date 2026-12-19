'use strict'
// Conditional word model. Explicit field routines use fixed-width masks supplied
// by the instruction, single-word ALU truncation, no shifts by 64.
const assert=require('node:assert/strict')
const {encode,decode,address}=require('./d04_aligned'),{commit}=require('./d04_bounded')
const {G,gf}=require('./d04_composition')
const M=(1n<<64n)-1n
function field(w,p,n,value){
 let count=0
 const alu=x=>{count++;return x&M},read=i=>{count++;return w[i]},write=(i,x)=>{count++;w[i]=x}
 const m=(1n<<BigInt(n))-1n // immediate
 const j=Number(alu(BigInt(p)>>6n)),k=alu(BigInt(p)&63n),r=alu(64n-k)
 count+=2 // compare, branch
 const cross=BigInt(n)>r
 if(value===undefined){
  let lo=alu(read(j)>>k)
  if(cross){const h=Number(alu(BigInt(j)+1n));lo=alu(lo|alu(read(h)<<r))}
  return {count:count+1,value:lo&m}
 }
 function merge(i,mask,v){
  const kept=alu(read(i)&alu(~mask))
  write(i,alu(kept|v))
 }
 merge(j,alu(m<<k),alu(value<<k))
 if(cross)merge(Number(alu(BigInt(j)+1n)),alu(m>>r),alu(value>>r))
 return {count}
}
let patterns=0,rd=0,wr=0
for(let i=0;i<64;i++)for(let n=1;n<=64;n++){
 const mask=(1n<<BigInt(n))-1n
 for(let x of [0n,mask,mask&0xaaaaaaaaaaaaaaaan]){
  const w=[0xbca000ffffffff21n,0x1133557799bbddffn],full=()=>w[0]|(w[1]<<64n)
  const original=full(),a=field(w,i,n)
  assert.equal(a.value,(original>>BigInt(i))&mask)
  let b=field(w,i,n,x)
  assert.equal(full(),(original&~(mask<<BigInt(i)))|(x<<BigInt(i)))
  rd=Math.max(rd,a.count);wr=Math.max(wr,b.count);patterns++
 }
}
assert.deepEqual([rd,wr],[12,20])
// Debit witness for a word containing a nonzero remaining credit: no borrow
// outside the 32-bit lane. ADMIT grant and FINISH expiry are separate.
const k=BigInt(address(...G.work_remaining)%64),lane=0xffffffffn<<k
assert(k+32n<=64n)
for(let n of [1n,2n,3985408n,0xffffffffn]){
 const a=(M^lane)|(n<<k),b=a-(1n<<k)
 assert.equal(b&~lane,a&~lane);assert.equal((b&lane)>>k,n-1n)
}
// Envelope of a predecoded microinstruction. 3 dispatch (fetch/decode/advance),
// 6 debit (read/mask/compare/branch/subtract/store). At most 3 auxiliary
// register accesses and 1 field access. Reserve one effective address add
// for each indirect store, so the data and address registers use <=2 reads.
const overhead=9
const phases=Array.from({length:7},()=>({units:0,instructions:0,max:0,maxFields:0,maxRegs:0,excess:0}))
function audit(p){
 const row=phases[p];row.units++
 let active=false,r=0,f=0,c=0,kind
 function finish(){
  if(!active)return
  row.instructions++
  // Non-field ops allow up to 6 local ALU/control actions. Indexed LOAD
  // can require an additional multiply. A field STORE has no payload ALU.
  const total=overhead+r+c+(f?(c===wr?1:2):6)
  row.max=Math.max(row.max,total);row.maxFields=Math.max(row.maxFields,f)
  row.maxRegs=Math.max(row.maxRegs,r)
  if(f>1||r>4||total>32){row.excess++;row.first??={kind,r,f,c,total}}
 }
 return {begin(op){finish();kind=op||'control';active=true;r=f=c=0},
  access(q,n,store){
   if(!active)return // aggregate debit is modelled separately
   const reg=n===64&&q%64===0&&((p===2&&q>=320&&q<960)||(p===4&&q>=768&&q<1536)||(p===5&&q<1024))
   if(reg)r++
   else{f++;c+=store?wr:rd}
  },end(){finish();active=false}}
}
require('./verify_d04_transaction')((a,ext,u)=>{
 const p=Number(gf(a,'phase')),b=encode(a),row=phases[p],n=row.instructions
 let v=commit(b,ext,{audit:audit(p)})
 assert.equal(row.instructions-n,v.cost)
 const expected=u.a.clone()
 const delta=[0,1,0,0,2,0,0][p]
 if(delta)require('./d04_composition').sg(expected,'work_remaining',gf(expected,'work_remaining')-BigInt(delta))
 assert.deepEqual(decode(b).w,expected.w)
})
console.log(JSON.stringify({patterns,rd,wr,overhead,phases},null,2))
