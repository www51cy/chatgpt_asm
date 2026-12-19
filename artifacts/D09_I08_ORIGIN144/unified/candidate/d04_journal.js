'use strict'
// Exclusive local writer, trusted directory and immutable root supplied externally.
// Canonical unit file is both state and receipt. Never append on prefix replay.
const A=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto')
const r=require('./d04_resume'),api=require('./d04_latch_resume'),{commit}=require('./d04_latch')
const {B,N,G,F,cell,gf,sf,sg,project}=require('./d04_composition'),{decode}=require('./d04_aligned')
const {op_table}=require('./D04_ARCHITECTURE_CONTRACT.json')
const format=r.hash(fs.readFileSync(__filename)),json=JSON.stringify
const file=n=>String(n).padStart(12,'0')+'.unit'
const phases=['ADMIT','SNAPSHOT','INPUT','AGE','GATE','ISA','FINISH']
function unit(packet,c,index,prev){
 const a=r.restore(packet.bytes,packet.digest,c),b=a.clone()
 const p=Number(gf(a,'phase')),j=Number(gf(a,'slot_cursor')),t=gf(a,'tick_cursor')
 A(p<7,'terminal')
 const source=(x,i)=>[i,Number(sf(x,i,'slot_epoch'))],actor=source(a,j)
 const val=(x,i,k)=>Number(x.read(cell(i,k),2))
 const events=[],reads=[],dynamic=[],input=[]
 const add=(op,fields)=>events.push({ordinal:events.length,op,...fields})
 let attempt=null
 const read=b.read.bind(b)
 b.read=(q,n)=>{
  const v=read(q,n)
  if(p===4&&n===2&&q>=G.scratch[0]+1536+F.payload[0]&&q<G.scratch[0]+1536+F.payload[0]+184){
   const k=(q-G.scratch[0]-1536-F.payload[0])/2
   A.equal(k,Number(b.w[13]))
   attempt={cell:k,old:Number(v),value:Number(b.w[14]),same:v===b.w[14]}
  }
  if(n===2&&q>=B){
   const i=Math.floor((q-B)/N),k=(q-B-i*N-F.payload[0])/2
   if(Number.isInteger(k)&&k>=0&&k<92)reads.push([i,k,Number(v)])
  }
  return v
 }
 const receipt=commit(b,{length:c.t.length,word:c.t.at(t)},{
  observe:e=>{if(p===2)input.push([Number(e.addr),Number(e.data)])},
  report:e=>{if(e.n===2)dynamic.push(e.ip)}
 })
 delete b.read
 const after=r.seal(b,c)
 if(p===5){
  const ref=project(decode(a))
  sg(ref.a,'work_remaining',gf(b,'work_remaining'))
  A.deepEqual(ref.a.w,decode(b).w)
  if(ref.result!=='skip'){
   const pc=Number(sf(a,j,'pc')),fetch=reads.slice(0,4)
   A.equal(fetch.length,4)
   fetch.forEach(([i,k,v],l)=>{A.equal(i,j);A.equal(k,48+4*pc+l);A.equal(v,val(a,j,k))})
   const word=fetch.map(x=>x[2]).join(''),[name,route,ptr,reg]=op_table[parseInt(word.slice(0,2),3)][parseInt(word.slice(2),3)].split(' ')
   add('FETCH',{actor,pc,word,cells:fetch.map(x=>x[1]),name,result:ref.result,
    before:['pc','p0','p1','r0','r1'].map(f=>Number(sf(a,j,f))),after:['pc','p0','p1','r0','r1'].map(f=>Number(sf(b,j,f)))})
   if((name==='W'||name==='R')&&ref.result==='advance'){
    const k=Number(sf(a,j,ptr))
    let i=j
    if(route==='child')i=Number(sf(a,j,'child')>>1n&255n)
    if(route==='peer'){i=0;for(let z=18;z>=14;z--)i=(3*i+val(a,j,z))%c.C}
    const old=val(a,i,k),value=Number(sf(a,j,reg))
    A.equal(dynamic.length,1)
    if(name==='W'){
     A.equal(val(b,i,k),value)
     add('WRITE',{from:actor,reg,to:source(a,i),cell:k,old,value,same:old===value,ip:dynamic[0]})
    }else{
     A.deepEqual(reads.at(-1),[i,k,old]);A.equal(Number(sf(b,j,reg)),old)
     add('READ',{from:source(a,i),cell:k,to:actor,reg,old:value,value:old,same:value===old,ip:dynamic[0]})
    }
   }
   if(name==='LOAD'){
    const [i,k,v]=reads.at(-1);A.equal(Number(sf(b,j,'r0')),v)
    add('LOAD',{from:source(a,i),cell:k,to:actor,reg:'r0',old:Number(sf(a,j,'r0')),value:v})
   }
  }
 }
 if(p===2&&input.length){
  A.equal(input.length,48)
  add('INPUT',{to:actor,scalar:Number(gf(a,'input_scalar')),cells:input.map(([q,v],k)=>{
   A.equal(q,cell(j,k));A.equal(val(b,j,k),v);return [k,val(a,j,k),v]
  })})
 }
 if(p===4&&reads.length){
  A.equal(reads.length,48)
  const changes=[]
  for(let k=0;k<92;k++)if(val(a,j,k)!==val(b,j,k))changes.push([k,val(a,j,k),val(b,j,k)])
  A.equal(changes.length,dynamic.length)
  if(attempt)A.equal(val(b,j,attempt.cell),attempt.value)
  add('GATE',{actor,inputs:reads,attempt,changes,stores:dynamic})
 }
 for(let i=0;i<c.C;i++){
  const old=Number(sf(a,i,'status')),value=Number(sf(b,i,'status'))
  if(old===value)continue
  const op=!value?(p===3?'AGE':'RELEASE'):!old?'ALLOC':old===1?'SEAL':'STATUS'
  add(op,{actor,from:source(a,i),to:source(b,i),old,value,
   links:[a,b].map(x=>['parent','child','born_tick'].map(f=>String(sf(x,i,f))))})
 }
 const row={format,index,prev,engine:api.engine,run:c.identity.run,tick:String(t),phase:phases[p],slot:j,
  before:packet.digest,after:after.digest,receipt,events,state:JSON.parse(after.bytes)}
 const bytes=Buffer.from(json(row)+'\n')
 return {bytes,digest:r.hash(bytes),packet:after,row}
}
function sync(dir){
 const fd=fs.openSync(dir,'r')
 try{fs.fsyncSync(fd)}finally{fs.closeSync(fd)}
}
function open(dir,root,c,confirmed){
 // Caller owns the trusted root digest and optionally the last acknowledged head.
 api.session(root.bytes,root.digest,c)
 const names=fs.readdirSync(dir).filter(n=>!/^\.pending-[a-f0-9-]+$/.test(n)).sort()
 let packet={bytes:Buffer.from(root.bytes),digest:root.digest},prev=root.digest,n=0
 const ack=[]
 function accept(u){
  packet=u.packet;prev=u.digest;n++
  ack.push({index:n,digest:prev})
 }
 for(const name of names){
  A.equal(name,file(n+1),'sequence gap')
  const u=unit(packet,c,n+1,prev)
  A(fs.readFileSync(path.join(dir,name)).equals(u.bytes),'receipt mismatch')
  accept(u)
 }
 if(confirmed)A.deepEqual(ack[confirmed.index-1],confirmed,'lost committed prefix')
 sync(dir)
 function advance(index,cut=()=>{}){
  A(Number.isSafeInteger(index)&&index>0&&index<=n+1,'sequence')
  if(index<=n)return {...ack[index-1]}
  const u=unit(packet,c,index,prev),tmp=path.join(dir,'.pending-'+crypto.randomUUID())
  cut('computed')
  const fd=fs.openSync(tmp,'wx',0o600)
  try{
   const half=Math.floor(u.bytes.length/2)
   fs.writeFileSync(fd,u.bytes.subarray(0,half));cut('partial')
   fs.writeFileSync(fd,u.bytes.subarray(half));cut('written')
   fs.fsyncSync(fd);cut('synced')
  }finally{fs.closeSync(fd)}
  // link is an atomic no-replace operation on this local filesystem.
  fs.linkSync(tmp,path.join(dir,file(index)));cut('linked')
  fs.unlinkSync(tmp);sync(dir);cut('durable')
  accept(u)
  return {...ack[n-1]}
 }
 return {advance,head:()=>({index:n,digest:prev,state:packet.digest})}
}
module.exports={unit,open,file,format}
