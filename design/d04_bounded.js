'use strict'
// Exclusive mutable phase projection. Input must already be a certified boundary.
// The external verifier owns Q, immutable evidence and failure injection.
const {B,N,G,F,age,run,widened}=require('./d04_composition')
const isa=require('./d04_isa_rom'),S=G.scratch[0],M=(1n<<64n)-1n
function commit(a,external={},opts={}){
 const C=(a.bits-B)/N,phase=Number(a.read(...G.phase))
 if(!Number.isInteger(C)||C<1||C>243||phase>6)throw Error('profile')
 const cap=[1024,32,2048,512,6144,1024+16*C,1024][phase]
 const available=phase?Number(a.read(...G.work_remaining)):4096+16384*C
 if(available<cap)throw Error('reserve')
 const max=Math.min(cap,opts.limit??cap)
 let cost=0,reads=0,writes=0,splitReads=0,splitWrites=0,puts=0
 function charge(op){if(opts.audit)opts.audit.begin(op);if(control)control.debit(phase===0&&cost===0);else if(cost>=max)throw Error('cap');cost++}
 // At most ten global words and two records touching <=8 words each.
 // External undo, not resident state. Never expose a journal to machine code.
 const indices=new Uint16Array(26),old=new BigUint64Array(26)
 let used=0
 function save(i){
  for(let k=0;k<used;k++)if(indices[k]===i)return
  if(used===26)throw Error('undo overflow')
  indices[used]=i;old[used++]=a.w[i]
 }
 const after=()=>{if(++puts===opts.interrupt)throw Error('interrupt')}
 const control=opts.direct?require('./d04_control').controller(a,available,max,save,after,opts.report):null
 const bus=packed(a,save,after,
  split=>{reads++;if(split)splitReads++},split=>{writes++;if(split)splitWrites++},opts.audit)
 if(control)bus.control=(table,ip,base)=>{let next=control.store(table,ip,base);cost++;return next}
 const load=f=>{charge();return bus.read(...G[f])}
 const store=(f,x)=>{charge();bus.write(...G[f],BigInt(x))}
 const clear=()=>{for(let k=0;k<2048;k+=64){charge();bus.write(S+k,64,0n)}}
 const step=(j,next)=>{
  charge();let n=j+1;charge();charge()
  if(n===C){store('slot_cursor',0);store('phase',next)}else store('slot_cursor',n)
 }
 let terminal=0
 try{
  if(phase===0){
   if(control)charge('GRANT');else store('work_remaining',available)
   let t=load('tick_cursor');charge();charge()
   if(t===M)terminal=3
   else{
    if(typeof external.length!=='bigint'||external.length<0n||external.length>M)throw Error('length')
    charge();charge()
    if(t>=external.length)terminal=1
    else{
     charge();let x=external.word
     if(typeof x!=='bigint'||x<0n||x>=2097152n)throw Error('external width')
     charge();charge()
     if(x<=0x110000n&&(x<0xd800n||x>0xdfffn)){store('input_scalar',x);store('phase',1)}
     else terminal=2
    }
   }
   charge();if(terminal){store('terminal',terminal);store('phase',7)}charge()
  }else if(phase===1){
   let j=Number(load('slot_cursor'));charge()
   charge();let st=bus.read(B+j*N+F.status[0],2)
   for(let [f,v] of [['occupied_at_start_mask',st!==0n],['active_mask',st>=2n]]){
    charge();charge();bus.write(G[f][0]+j,1,BigInt(v))
   }
   step(j,2);charge()
  }else if(phase===2){
   let j=Number(load('slot_cursor'));charge();charge()
   let active=bus.read(G.active_mask[0]+j,1);charge()
   if(active){let x=load('input_scalar');charge();charge();if(x!==0x110000n)widened(bus,j,charge)}
   step(j,3);clear();charge()
  }else if(phase===3)age(bus,C,charge)
  else if(phase===4){
   let j=Number(load('slot_cursor'));charge()
   run(null,null,C,bus,charge,B+j*N)
  }else if(phase===5)isa.run(bus,C,charge)
  else{
   store('input_scalar',0)
   for(let f of ['active_mask','occupied_at_start_mask'])for(let i=0;i<243;i+=64){
    charge();bus.write(G[f][0]+i,Math.min(64,243-i),0n)
   }
   store('slot_cursor',0);clear();let t=load('tick_cursor');charge()
   store('tick_cursor',t+1n);store('phase',0);charge()
  }
  // End-of-unit materialization of the counter, included in debit semantics.
  if(opts.audit)opts.audit.end()
  if(control){
   if(terminal||phase===6)control.expire()
   return {cost,cap,used,puts,...control.summary()}
  }
  bus.write(...G.work_remaining,terminal||phase===6?0n:BigInt(available-cost))
  return {cost,cap,used,puts,reads,writes,splitReads,splitWrites}
 }catch(err){
  for(let k=0;k<used;k++)a.w[indices[k]]=old[k]
  // The two boundary words may have contained temporary scratch bits when saved.
  for(let k=0;k<2048;k+=64)a.write(S+k,64,0n)
  throw err
 }
}
function packed(a,save,afterWord,onRead,onWrite,audit){
 function writeWord(i,mask,v,canonical){
  if(canonical)save(i)
  a.w[i]=(a.w[i]&(M^mask))|v
  afterWord()
 }
 const bus={
  read(p,n){
   const q=a.address?a.address(p,n):p
   if(audit)audit.access(q,n,false)
   onRead((q&63)+n>64)
   return a.read(p,n)
  },
  write(p,n,x){
   if(!Number.isInteger(p)||p<0||p+n>a.bits||!Number.isInteger(n)||n<1||n>64||x<0n||x>>BigInt(n))throw Error('range')
   if((p<S&&p+n>S)||(p<B&&p+n>B))throw Error('region')
   const saveOld=p<S||p>=B
   if(a.address)p=a.address(p,n)
   if(audit)audit.access(p,n,true)
   const i=p>>6,k=p&63,l=Math.min(n,64-k),mask=(1n<<BigInt(l))-1n
   onWrite(l<n)
   writeWord(i,mask<<BigInt(k),(x&mask)<<BigInt(k),saveOld)
   if(l<n){writeWord(i+1,(1n<<BigInt(n-l))-1n,x>>BigInt(l),saveOld)}
  }
 }
 return bus
}
module.exports={commit,packed}
