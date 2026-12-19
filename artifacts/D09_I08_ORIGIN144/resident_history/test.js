'use strict'
const {D,R,H,step,fresh,bind,at,checkpoint,restore,inspect,engine}=require('./machine'),fs=require('fs'),A=require('node:assert/strict'),z=require('zlib')
const {B,N,G,cell,ss,sf,sg,gf,put,handle,free}=D
const {encode}=require('../unified/candidate/d04_aligned')
const c={C:3,t:R.tape(Array(40020).fill(0x110000))}
const set=(a,j,k,v)=>a.write(cell(j,k),2,BigInt(v))
function inst(a,j,k,op,arg=0){
 ;[Math.floor(op/3),op%3,Math.floor(arg/3),arg%3].forEach((v,n)=>set(a,j,48+4*k+n,v))
}
function seed(){
 const a=encode(new D.Words(B+3*N))
 for(let i=0;i<3;i++)free(a,i,0)
 for(let i=0;i<2;i++){
  ss(a,i,'slot_epoch',1);ss(a,i,'status',i?1:2)
  for(let k=0;k<92;k++)set(a,i,k,0)
 }
 ss(a,0,'child',handle(1,1));ss(a,1,'parent',handle(0,1))
 ss(a,0,'p0',91);set(a,1,91,3)
 inst(a,0,0,6);inst(a,0,1,2);inst(a,0,2,4);inst(a,0,3,5)
 inst(a,1,0,0);inst(a,1,1,6);inst(a,1,2,2);inst(a,1,3,2)
 inst(a,1,4,2);inst(a,1,5,2);inst(a,1,6,2);inst(a,1,7,2)
 return {a,h:fresh(a)}
}
function isa(a){
 sg(a,'phase',5);sg(a,'work_remaining',30000);sg(a,'input_scalar',0x110000)
 put(a,...G.occupied_at_start_mask,3n);put(a,...G.active_mask,1n)
}
const report={engine,root:checkpoint(seed(),c).digest}
let x=seed(),log=[],chain=[],consumed=0
function save(x){return checkpoint(x,c)}
function compare(x,y){A.equal(save(x).digest,save(y).digest)}
const count=17*11
for(let i=0;i<count;i++){
 const cp=save(x),p=Number(gf(x.a,'phase')),slot=Number(gf(x.a,'slot_cursor'))
 chain.push(cp)
 const y=step(x,c),b=step(restore(cp.bytes,cp.digest,c),c,()=>{})
 compare(y,b);A.equal(cp.digest,save(x).digest)
 const q=y.q
 log.push({i,p,slot,before:cp.digest,after:save(y).digest,receipt:y.receipt,q,child0:at(y.a,2,0),child91:at(y.a,2,91)})
 if(q?.grant)A.deepEqual(q.grant,[1,91,0,91])
 if(q&&slot===1&&q.ptr!==q.p){consumed++;A.equal(sf(y.a,1,'p0'),0n)}
 x=y
}
report.consumed=consumed
A(consumed>0);A.equal(sf(x.a,1,'status'),2n);A.equal(x.h[1][4],91)
const final=save(x)
report.end=final.digest;report.restarts=count
for(let i=0;i<final.bytes.length;i++){
 const b=Buffer.from(final.bytes);b[i]^=1;A.throws(()=>restore(b,final.digest,c))
}
report.corruptRejected=final.bytes.length
fs.writeFileSync('units.jsonl.gz',z.gzipSync(log.map(v=>JSON.stringify(v)).join('\n')+'\n'))
for(const [k,cp] of [['start',chain[0]],['grant',chain[48]],['end',final]])fs.writeFileSync(k+'.bin.gz',z.gzipSync(cp.bytes))
report.grantCheckpoint=chain[48].digest
const trials=[]
for(const d of [91,0,1]){
 const cp=chain[48],s=restore(cp.bytes,cp.digest,c)
 A.equal(s.h[1][4],91);s.h[1][4]=d
 let w=s;const targets=[]
 for(let i=48;i<count;i++){
  const y=step(w,c)
  if(y.q&&y.q.i===1&&y.q.op===2){
   const k=y.q.ptr
   targets.push([k,at(w.a,2,k),at(y.a,2,k)])
   A.equal(at(y.a,2,k),y.q.v)
  }
  w=y
 }
 if(d===91)compare(w,x)
 trials.push({stride:d,targets,filled:Array.from({length:92},(_,k)=>at(w.a,2,k)).filter(v=>v<3).length,digest:save(w).digest})
}
A(trials[0].filled>trials[1].filled)
A.notDeepEqual(trials[0].targets,trials[2].targets)
report.trials=trials
// AGE and slot reuse. Real AGE and ISA operate on synthetic legal cuts.
let s=seed()
sg(s.a,'tick_cursor',40000);sg(s.a,'phase',3);sg(s.a,'input_scalar',0x110000)
sg(s.a,'work_remaining',40000);put(s.a,...G.occupied_at_start_mask,3n);put(s.a,...G.active_mask,1n)
s.h[0][4]=51;s.h[0][13]=7;s.h[0][14]=1;s.h[0][73]=3
let y=step(s,c)
for(let j of [0,1]){A.equal(sf(y.a,j,'status'),0n);A(!y.h[j].some(Boolean))}
report.ageCleared=2
// Same freed slots, new synthetic ISA cut with third resident.
const b=y.a.clone();ss(b,2,'slot_epoch',1);ss(b,2,'status',2);ss(b,2,'born_tick',39999)
for(let k=0;k<92;k++)set(b,2,k,0)
sg(b,'phase',5);sg(b,'slot_cursor',2);put(b,...G.occupied_at_start_mask,4n);put(b,...G.active_mask,4n)
const reuse=step({a:b,h:fresh(b)},c);A.equal(sf(reuse.a,0,'slot_epoch'),2n)
A.equal(sf(reuse.a,0,'status'),1n);A(!reuse.h[0].subarray(4).some(Boolean))
A.throws(()=>inspect(reuse.a,[s.h[0],...reuse.h.slice(1)],c))
report.reusedEpoch=2
// Snapshot of already sealed child survives the parent's expiry.
s=restore(chain[48].bytes,chain[48].digest,c);sg(s.a,'tick_cursor',40000)
sg(s.a,'phase',3);sg(s.a,'slot_cursor',0);put(s.a,...G.active_mask,3n);sg(s.a,'work_remaining',40000)
y=step(s,c);A.equal(sf(y.a,0,'status'),0n);A.equal(y.h[1][4],91)
report.sealedSurvived=true
// All D04 opcodes with a dual marker plus unmarked controls. Compare direct word cores.
const path=require('path'),dirs=[path.resolve(__dirname,'../unified/candidate'),path.resolve(process.env.M5_DESIGN||path.join(__dirname,'../../../m5/design'))]
let port=0,plain=0
for(const marker of [false,true])for(let n=0;n<81;n++){
 const t=seed();isa(t.a)
 inst(t.a,0,0,Math.floor(n/9),n%9)
 for(let k of [9,10])inst(t.a,0,k,0,marker?8:0)
 ss(t.a,0,'p1',7);ss(t.a,0,'r1',2);ss(t.a,0,'r0',1);set(t.a,0,7,2)
 const full=marker&&[1,2,3,5].includes(Math.floor(n/9))
 const dir=dirs[+full],r=require(dir+'/d04_resume'),a=r.unpack(R.pack(t.a),3)
 const cost=require(dir+'/d04_word').commit(a).cost
 const w=step(t,c)
 sg(a,'work_remaining',gf(a,'work_remaining')-4096n)
 A.equal(R.pack(w.a),r.pack(a));A.equal(w.receipt.cost,cost)
 if(full)port++;else plain++
}
report.port={port,plain}
// Multiport peer writes to a distinct live holder, and p1/r1 child delivery.
s=seed();isa(s.a)
for(let k of [9,10])inst(s.a,0,k,0,8)
ss(s.a,0,'p1',17);ss(s.a,0,'r1',2);inst(s.a,0,0,2,2)
A.equal(at(step(s,c).a,1,17),2)
ss(s.a,2,'slot_epoch',1);ss(s.a,2,'status',2)
for(let k=0;k<92;k++)set(s.a,2,k,0)
put(s.a,...G.occupied_at_start_mask,7n);put(s.a,...G.active_mask,5n)
s.h=fresh(s.a);inst(s.a,0,0,2,5);set(s.a,0,14,2);y=step(s,c)
A.equal(at(y.a,2,17),2);A.equal(at(y.a,1,17),0)
report.peerWrite=true
// Exhausted credit must not publish a partial mutation.
let low=seed();isa(low.a);sg(low.a,'work_remaining',4240)
const lowHash=save(low).digest;A.throws(()=>step(low,c),/history credit/);A.equal(lowHash,save(low).digest)
report.creditRejected=true
report.bound=1024+3*(32+2048+512+128+6144+1072+4096)+1024
A(report.bound<=53248)
console.log(JSON.stringify(report,null,2))
