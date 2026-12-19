'use strict'
// Supplementary Linux process interruption test. External evidence carrier only.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os')
const assert=require('node:assert/strict'),{spawnSync}=require('node:child_process')
const {Words,B,N,ss,sg,free}=require('./d04_composition')
const {transaction,Q}=require('./d04_transaction')
function pack(a){
 const b=Buffer.alloc(4+8*a.w.length);b.writeUInt32LE(a.bits)
 a.w.forEach((v,i)=>b.writeBigUInt64LE(v,4+8*i));return b
}
function unpack(b){
 const a=new Words(b.readUInt32LE());assert.equal(b.length,4+8*a.w.length)
 for(let i=0;i<a.w.length;i++)a.w[i]=b.readBigUInt64LE(4+i*8)
 Q(a);return a
}
function publish(dir,stop){
 const current=path.join(dir,'current'),tmp=path.join(dir,'draft')
 const b=pack(transaction(unpack(fs.readFileSync(current))).a)
 const kill=k=>{if(stop===k)process.kill(process.pid,'SIGKILL')}
 const fd=fs.openSync(tmp,'wx')
 kill(0);fs.writeFileSync(fd,b.subarray(0,200));kill(1)
 fs.writeFileSync(fd,b.subarray(200));kill(2);fs.fsyncSync(fd);fs.closeSync(fd);kill(3)
 fs.renameSync(tmp,current);kill(4)
 const d=fs.openSync(dir,'r');fs.fsyncSync(d);fs.closeSync(d);kill(5)
}
if(process.argv[2]==='child')publish(process.argv[3],Number(process.argv[4]))
else{
 let a=new Words(B+2*N);ss(a,0,'status',2);ss(a,0,'slot_epoch',1);free(a,1,0)
 sg(a,'phase',5);sg(a,'work_remaining',36864)
 const {G}=require('./d04_composition')
 for(let f of ['active_mask','occupied_at_start_mask'])a.write(G[f][0],1,1n)
 const old=pack(a),next=pack(transaction(a).a);assert.notDeepEqual(old,next)
 const outcomes=[]
 for(let i=0;i<=6;i++){
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'d04-publish-'))
  try{
   const file=path.join(dir,'current');fs.writeFileSync(file,old)
   const r=spawnSync(process.execPath,[__filename,'child',dir,String(i)],{timeout:10000})
   if(i<6)assert.equal(r.signal,'SIGKILL');else assert.equal(r.status,0)
   let bytes=fs.readFileSync(file);unpack(bytes)
   assert.deepEqual(bytes,i<4?old:next);outcomes.push(i<4?'old':'new')
  }finally{fs.rmSync(dir,{recursive:true,force:true})}
 }
 console.log(JSON.stringify({operation:'ALLOC',killed:6,normal:1,outcomes}))
}
