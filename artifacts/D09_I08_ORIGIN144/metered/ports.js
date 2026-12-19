'use strict'
const {M,step,bounds}=require('./engine'),A=require('node:assert/strict')
const {R,D,checkpoint,fresh}=M,{B,N,G,ss,sf,sg,gf,handle,put,cell,free}=D
const {encode}=require('../unified/candidate/d04_aligned'),c={C:3,t:R.tape(Array(40002).fill(0x110000))}
function set(a,i,k,v){a.write(cell(i,k),2,BigInt(v))}
function ins(a,i,pc,n){for(let k=0;k<4;k++)set(a,i,48+4*pc+k,Math.floor(n/3**(3-k))%3)}
function seed(i,j,age=false){
 const a=encode(new D.Words(B+N*3))
 for(let k=0;k<3;k++){
  free(a,k,0xffffffff);ss(a,k,'status',k===j?1:2);ss(a,k,'born_tick',age&&k!==i&&k!==j?1:0)
  for(let l=0;l<92;l++)set(a,k,l,0)
 }
 ss(a,i,'child',handle(j,0xffffffff));ss(a,j,'parent',handle(i,0xffffffff))
 ss(a,i,'p0',51);ss(a,i,'p1',64);ss(a,i,'r0',1);ss(a,i,'r1',2)
 set(a,j,51,3);set(a,j,64,3);set(a,i,14,3-i-j)
 sg(a,'phase',age?3:5);sg(a,'slot_cursor',i);sg(a,'tick_cursor',age?40000:0)
 sg(a,'input_scalar',0x110000);sg(a,'work_remaining',40000)
 put(a,...G.occupied_at_start_mask,7n);put(a,...G.active_mask,BigInt(7^(1<<j)))
 const h=fresh(a);h[i][4]=51;h[i][14]=1;h[i][73]=5
 return {a,h}
}
const stats={age:0,ageMax:0,marked:0,regular:0,max:0,peak:0,cells:0}
function both(s){
 const before=checkpoint(s,c).digest,l=M.step(s,c),r=step(s,c)
 A.equal(checkpoint(r,c).digest,checkpoint(l,c).digest)
 A.equal(checkpoint(s,c).digest,before);A.equal(l.receipt.cost,r.receipt.cost)
 stats.peak=Math.max(stats.peak,r.receipt.historyPeak)
 return r
}
for(let i=0;i<3;i++)for(let j=0;j<3;j++)if(i!==j){
 // Choose age cut before the pending child has been visited; younger child when j<i.
 const u=seed(i,j,true);if(j<i)ss(u.a,j,'born_tick',1)
 const y=both(u)
 A(!y.h[i].some(Boolean)&&!y.h[j].some(Boolean))
 A.equal(y.receipt.used,128);stats.age++;stats.ageMax=y.receipt.used
 for(let pc=0;pc<11;pc++)for(let mask=0;mask<4;mask++)for(let n=0;n<81;n++){
  const s=seed(i,j);ss(s.a,i,'pc',pc);ins(s.a,i,pc,n)
  ins(s.a,i,(pc+9)%11,(mask&1)?8:0);ins(s.a,i,(pc+10)%11,(mask&2)?8:0)
  const r=both(s),ext=mask===3&&[1,2,3,5].includes(Math.floor(n/9))
  A.equal(r.ext,ext)
  if(ext)stats.marked++;else stats.regular++
  if(ext&&n===23){A.equal(M.at(r.a,3-i-j,64),2);stats.cells++}
  stats.max=Math.max(stats.max,r.receipt.used)
 }
}
console.log(JSON.stringify(stats,null,2))
