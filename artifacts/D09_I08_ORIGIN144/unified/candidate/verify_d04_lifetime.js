'use strict'
// External instrumentation: compare real writes with a candidate scratch
// lifetime. No probe values are given to the actual interpreter.
const assert=require('node:assert/strict'),{encode,address}=require('./d04_aligned')
const {commit}=require('./d04_bounded'),{B,N,G,gf}=require('./d04_composition')
const {Q}=require('./d04_transaction')
const M=(1n<<64n)-1n,idx=address(...G.work_remaining)>>6
const rows=Array.from({length:7},()=>({count:0,explicitClears:0,debitsAfterClear:0,maxTail:0,expiryAfterClear:0}))
let layouts=0
function layout(floor,base,ip,p,j){
 const fields=[[floor,22],[base,17],[ip,12],[p,3],[j,8]]
 let h=0n,bits=0n
 for(let [x,n] of fields){
  assert(x>=0&&x<2**n);h|=BigInt(x)<<bits;bits+=BigInt(n)
 }
 assert(bits===62n&&h<=M)
 for(let [x,n] of fields){assert.equal(BigInt.asUintN(n,h),BigInt(x));h>>=BigInt(n)}
 return bits
}
for(let C=1;C<=243;C++)for(let j=0;j<C;j++){
 layout(4096+16384*C,B+N*j,4095,6,j);layouts++
}
require('./verify_d04_transaction')((a,ext)=>{
 const p=Number(gf(a,'phase')),s=rows[p],b=encode(a),control=encode(a),C=(a.bits-B)/N
 const j=Number(gf(b,'slot_cursor'))
 const u=commit(control,ext,{direct:true}),available=p?Number(gf(b,'work_remaining')):4096+16384*C
 layout(available-u.cap,B+j*N,0,p,j)
 let tail=0,clears=0,expiry=0
 const w=b.w,shift=BigInt(address(...G.work_remaining)%64)
 const balance=x=>(x>>shift)&0xffffffffn
 b.w=new Proxy(w,{set(t,k,v){
  if(k==='31'){assert.equal(v,0n);clears++}
  if(k===String(idx)&&clears){
   if(balance(t[k])===balance(v)+1n)tail++
   else{assert.equal(balance(v),0n);expiry++}
  }
  t[k]=v;return true
 }})
 const observed=commit(b,ext,{direct:true})
 assert.deepEqual(observed,u);assert.deepEqual(w,control.w);Q(b)
 s.count++;s.explicitClears+=clears;s.debitsAfterClear+=tail;s.maxTail=Math.max(s.maxTail,tail);s.expiryAfterClear+=expiry
})
console.log(JSON.stringify({layouts,candidateBits:62,scratchWord:31,rows},null,2))
