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
let x=seed()
for(let k=0;k<3;k++)set(x.a,1,k,k)
;[[0],[6],[2],[6,1],[2],[6,2],[2],[2],[2],[4],[8]].forEach(([op,arg],k)=>inst(x.a,1,k,op,arg))
const seal=s=>checkpoint(s,c)
const dump=(f,b)=>fs.writeFileSync(f+'.gz',z.gzipSync(b,{level:9}))
const summary={engine}
function walk(s,start,end,name){
 const log=[],r={start:seal(s).digest,grants:[],seals:[],writes:0,fill:0,maxFeeAndWord:0,fetchAfterBirth:0,gateProgramChanges:0}
 summary[name]=r;dump(name+'-start.bin',seal(s).bytes)
 for(let i=start;i<end&&gf(s.a,'phase')<7n;i++){
  const p=Number(gf(s.a,'phase')),slot=Number(gf(s.a,'slot_cursor'))
  const cp=seal(s),y=step(s,c),q=y.q,after=seal(y)
  if(q?.grant)r.grants.push([i,q.i,q.j,...q.grant])
  if(q&&q.j>=0&&sf(y.a,q.j,'status')===2n)r.seals.push([i,q.i,q.j])
  if(q?.i===1&&q.j===2&&q.op===2&&q.arg%2===0&&q.v<3){
   r.writes++;r.fill+=Number(at(s.a,2,q.ptr)===3)
   A.equal(at(y.a,2,q.ptr),q.v)
  }
  if(q?.i===2)r.fetchAfterBirth++
  if(p===4)for(let k=48;k<92;k++)r.gateProgramChanges+=Number(at(s.a,slot,k)!==at(y.a,slot,k))
  r.maxFeeAndWord=Math.max(r.maxFeeAndWord,y.receipt.cost+y.receipt.fee)
  log.push(JSON.stringify({i,p,slot,before:cp.digest,after:after.digest,receipt:y.receipt,q,state:after.bytes.toString('base64')}))
  s=(i+1)%289===0?restore(after.bytes,after.digest,c):y
 }
 const last=seal(s);r.end=last.digest;r.units=log.length
 r.material=Array.from({length:92},(_,k)=>at(s.a,2,k)).join('')
 r.status=Number(sf(s.a,2,'status'));r.stride=s.h[2][4]
 dump(name+'-end.bin',last.bytes);dump(name+'.jsonl',log.join('\n')+'\n')
 return last
}
const mid=walk(x,0,48,'common')
for(const name of ['actual','removed']){
 const s=restore(mid.bytes,mid.digest,c);A.equal(s.h[1][4],91)
 if(name==='removed')s.h[1][4]=0
 walk(s,48,256*17,name)
}
console.log(JSON.stringify(summary,null,2))
