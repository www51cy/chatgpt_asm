'use strict'
// Exclusive local writer, trusted directory and immutable root supplied externally.
// Canonical unit file is both state and receipt. Never append on prefix replay.
const A=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto')
const r=require('./d04_resume'),{commit}=require('./d04_word')
const {B,N,G,F,cell,gf,sf,sg,project}=require('./d04_composition'),{decode}=require('./d04_aligned')
const {op_table}=require('./D04_ARCHITECTURE_CONTRACT.json')
const {invariant,advance:plain}=require('./d04_word_guard')
const {entry,rom,P}=require('./d04_word_rom'),isa=require('./d04_isa_rom')
const sources={...require('./d04_latch_resume').sources}
for(const f of ['d04_word.js','d04_word_rom.js','d04_word_guard.js'])sources[f]=r.hash(fs.readFileSync(path.join(__dirname,f)))
const engine=r.hash(JSON.stringify(sources))
A.equal(engine,'268a448263b85f8d73541653824f50b371a14f4360fbbb8992aa24319a408cc0')
const contexts=new WeakSet()
function context(C,words,run,log){
 const old=r.context(C,r.tape(words),run,log)
 const c=Object.freeze({...old,identity:Object.freeze({...old.identity,engine,profile:'D04-v04/word',journal:format})})
 contexts.add(c);return c
}
function start(bytes,trusted,c){
 A(contexts.has(c),'word context')
 const a=r.restore(bytes,trusted,c)
 A.equal(invariant(a,c),0,'trusted ADMIT required')
 return a
}
function session(bytes,trusted,c){
 const a=start(bytes,trusted,c)
 return Object.freeze({advance:()=>plain(a,c),seal:()=>r.seal(a,c)})
}
const format=r.hash(fs.readFileSync(__filename)),json=JSON.stringify
const file=n=>String(n).padStart(12,'0')+'.unit'
const phases=['ADMIT','SNAPSHOT','INPUT','AGE','GATE','ISA','FINISH']
function unit(packet,c,index,prev,cut=()=>{}){
 A(contexts.has(c))
 const a=r.restore(packet.bytes,packet.digest,c),b=a.clone()
 const p=Number(gf(a,'phase')),j=Number(gf(a,'slot_cursor')),t=gf(a,'tick_cursor')
 A(invariant(a,c)<7,'terminal')
 const source=(x,i)=>[i,Number(sf(x,i,'slot_epoch'))],actor=source(a,j)
 const val=(x,i,k)=>Number(x.read(cell(i,k),2))
 const events=[],reads=[],dynamic=[],input=[]
 const add=(op,fields)=>events.push({ordinal:events.length,op,...fields})
 let attempt=null
 // Read completed microinstructions through the existing visit hook. Capture
 // the private copy at creation, without changing a register or ROM entry.
 let w,actions=0,steps=0
 const pre=b.w
 Object.defineProperty(pre,'slice',{value:function(...args){
  const x=Array.prototype.slice.apply(this,args)
  if(!args.length)w=x
  return x
 }})
 const receipt=commit(b,{length:c.t.length,word:c.t.at(t)},{visit(ip,count){
  steps++;actions+=count
  if(steps===1)cut('micro')
  const off=ip-entry[p]
  if(p===5){
   const [op,d,x,y,n]=isa.rom[off]
   if(op==='LD'&&n===2&&typeof x==='string'&&!['slot','j'].includes(x)){
    A.notEqual(d,x)
    const q=Number(w[isa.regs.indexOf(x)])+y
    const i=Math.floor((q-B)/N),k=(q-B-i*N-F.payload[0])/2
    if(k>=0&&k<92&&Number.isInteger(k)){
     const v=Number(w[isa.regs.indexOf(d)])
     A.equal(v,val(a,i,k));reads.push([i,k,v])
    }
   }
   if(op==='ST'&&typeof d==='string'&&y===2)dynamic.push(off)
  }
  if(p===4&&off>=2){
   const [op,d,x,y,n]=P[off-2]
   if(op==='SHA'&&d[0]==='LD'&&d[2]==='X'){
    const v=Number(w[12+d[1]]);A.equal(v,val(a,j,d[3]));reads.push([j,d[3],v])
   }
   if(op==='LD'&&x==='s'&&Array.isArray(y)&&n===2){
    const k=Number(w[13]),old=Number(w[12+d]),value=Number(w[14])
    A.equal(old,val(a,j,k));attempt={cell:k,old,value,same:old===value}
   }
   if(op==='ST'&&d==='s'&&Array.isArray(x)&&y===2)dynamic.push(off-2)
  }
  if(p===2&&rom[ip].op==='DYN')input.push([cell(j,input.length),Number(w[27])])
 }})
 A.equal(steps,receipt.cost);A.equal(actions,receipt.actions)
 invariant(b,c)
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
 const row={format,index,prev,engine,run:c.identity.run,tick:String(t),phase:phases[p],slot:j,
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
 start(root.bytes,root.digest,c)
 const names=fs.readdirSync(dir).filter(n=>!/^\.pending-[a-f0-9-]+$/.test(n)).sort()
 let packet={bytes:Buffer.from(root.bytes),digest:root.digest},prev=root.digest,n=0
 const ack=[]
 function accept(u){
  packet=u.packet;prev=u.digest;n++
  ack.push({index:n,digest:prev})
 }
 // A trusted acknowledgment pins the exact bytes of its unit, including
 // state and predecessor digest. Hash the prefix, execute only the suffix.
 const checkpoint=confirmed?.index??0
 if(confirmed)A(Number.isSafeInteger(checkpoint)&&checkpoint>0&&checkpoint<=names.length,'lost committed prefix')
 for(const name of names){
  A.equal(name,file(n+1),'sequence gap')
  const bytes=fs.readFileSync(path.join(dir,name))
  if(n<checkpoint){
   const row=JSON.parse(bytes),digest=r.hash(bytes)
   A.equal(row.index,n+1,'receipt mismatch')
   A.equal(row.prev,prev,'receipt mismatch')
   A.equal(row.before,packet.digest,'receipt mismatch')
   A.equal(row.format,format,'receipt mismatch')
   const raw=Buffer.from(json(row.state))
   A.equal(r.hash(raw),row.after,'receipt mismatch')
   accept({digest,packet:{bytes:raw,digest:row.after}})
   if(n===checkpoint){
    A.deepEqual(ack[n-1],confirmed,'lost committed prefix')
    invariant(r.restore(raw,packet.digest,c),c)
   }
  }else{
   const u=unit(packet,c,n+1,prev)
   A(bytes.equals(u.bytes),'receipt mismatch')
   accept(u)
  }
 }
 sync(dir)
 function advance(index,cut=()=>{}){
  A(Number.isSafeInteger(index)&&index>0&&index<=n+1,'sequence')
  if(index<=n)return {...ack[index-1]}
  const u=unit(packet,c,index,prev,cut),tmp=path.join(dir,'.pending-'+crypto.randomUUID())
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
 return {advance,checkpoint:()=>({bytes:Buffer.from(packet.bytes),digest:packet.digest}),head:()=>({index:n,digest:prev,state:packet.digest})}
}
module.exports={context,session,engine,open,file,format}
