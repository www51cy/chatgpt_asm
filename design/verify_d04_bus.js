'use strict'
// Compare every offset/width against an independent concatenated bit oracle.
// Whole integers are only used in this external test.
const assert=require('node:assert/strict'),{Words}=require('./d04_composition'),{packed}=require('./d04_bounded')
let cases=0,cross=0
for(let k=0;k<64;k++)for(let w=1;w<=64;w++){
 const mask=(1n<<BigInt(w))-1n
 for(let v of [0n,mask,mask&0xaaaaaaaaaaaaaaaan]){
  let a=new Words(192);a.w=[0x123456789abcdefn,0xfedcba9876543210n,0x13579bdf2468ace0n]
  const full=()=>a.w.reduceRight((x,y)=>(x<<64n)|y,0n),original=full()
  let n=0,split=k+w>64,addresses=[]
  const bus=packed(a,i=>addresses.push(i),()=>n++,f=>assert.equal(f,split),f=>assert.equal(f,split))
  assert.equal(bus.read(k,w),(original>>BigInt(k))&mask)
  bus.write(k,w,v)
  assert.equal(full(),(original&~(mask<<BigInt(k)))|(v<<BigInt(k)))
  assert.deepEqual(addresses,split?[0,1]:[0]);assert.equal(n,split?2:1)
  assert.equal(bus.read(k,w),v);cases++;cross+=Number(split)
 }
}
console.log(JSON.stringify({cases,cross}))
