'use strict'
const assert=require('node:assert/strict')
const {address,encode,decode}=require('./d04_aligned')
const {commit}=require('./d04_bounded')
const {B,N,Words}=require('./d04_composition')
const old=require('./verified_d04_bounded.json')
let mappings=0
for(let C=1;C<=243;C++){
 const n=B+N*C, a=new Words(n)
 for(let i=0;i<a.w.length;i++)a.w[i]=BigInt.asUintN(Math.min(64,n-64*i),0x9e3779b97f4a7c15n*BigInt(i+1))
 const b=encode(a);assert.equal(b.bits,n);assert.equal(b.w.length,a.w.length)
 assert.deepEqual(decode(b).w,a.w)
 const used=new Uint8Array(n)
 for(let p=0;p<n;p++){
  const q=address(p,1);if(q>=n||used[q])throw Error('not bijective')
  used[q]=1;mappings++
 }
}
let same=0,failures=0,steady=0
// Adapt canonical fixtures. Check raw physical words on injected failures,
// so a discarded temporary image cannot hide a broken rollback.
function compare(a,ext,opts={}){
 let b=encode(a),pre=b.w.slice()
 b.clone=()=>{throw Error('clone forbidden')}
 let u
 try{u=commit(b,ext,opts)}catch(e){
  assert.deepEqual(b.w,pre);failures++;throw e
 }
 const r=commit(a,ext)
 assert.deepEqual(decode(b).w,a.w)
 for(let k of ['cost','cap','reads','writes'])assert.equal(u[k],r[k])
 same++;return u
}
const result=require('./verify_d04_bounded')(compare)
assert.deepEqual(result.consumption,old.consumption)
for(let i=0;i<7;i++)for(let k of ['cases','maxCost','minSlack','reads','writes'])assert.equal(result.inherited[i][k],old.inherited[i][k])
// Hold the same physical object over a whole synthetic eight-boundary sequence.
const {init,pending,start,word}=require('./verify_d04_composition')()
const {ss,gf,cell,sf}=require('./d04_composition')
const e=require('./d04_v03_origin_evidence.json').gate.x
let a=init();pending(a,true);start(a)
e.forEach((v,i)=>a.write(cell(0,i),2,BigInt(v)))
for(let k of [63,68])a.write(cell(1,k),2,3n)
;[2,2,0,2].forEach((v,i)=>a.write(cell(1,48+i),2,BigInt(v)))
a.write(cell(1,60),2,1n);a.write(cell(0,68),2,2n)
for(let [k,v] of Object.entries({p0:68,p1:63,r0:2,r1:1}))ss(a,0,k,v)
;[18,21,17,9,20,36,45].forEach((n,i)=>word(a,i,n))
let b=encode(a)
for(let i=0;i<8*17;i++){
 const ext={word:0x110000n,length:100000n}
 assert.equal(commit(b,ext).cost,commit(a,ext).cost)
 assert.deepEqual(decode(b).w,a.w);steady++
}
assert.equal(gf(b,'phase'),0n);assert.equal(sf(b,0,'status'),0n);assert.equal(sf(b,1,'p1'),1n)
function sums(rows){
 let out={}
 for(let k of ['cases','reads','writes','splitReads','splitWrites'])out[k]=rows.reduce((s,x)=>s+x[k],0)
 return out
}
console.log(JSON.stringify({mappings,same,failures,steady,before:sums(old.inherited),after:sums(result.inherited),result},null,2))
