'use strict'
// D04 design variant. Old engine and checkpoint source identities stay intact.
const {G,B,N,F,widened,age,run}=require('./d04_composition')
const {packed}=require('./d04_bounded'),{Aligned,address}=require('./d04_aligned')
const isa=require('./d04_isa_rom')
const M=(1n<<64n)-1n,S=G.scratch[0],W=address(...G.work_remaining),I=W>>6,K=BigInt(W%64)
const lane=0xffffffffn<<K,unit=1n<<K,baseMask=0x1ffffn,late=1n<<17n
if(K!==19n||address(...G.slot_cursor)!==W-8||B+242*N>Number(baseMask))throw Error('layout')
// An invalidated (all zero) controller decodes to UINT64_MAX, refusing every debit.
// The low bits never carry into the credit lane. They select base and release state.
function barrier(floor,base){return M^((BigInt(floor)<<K)|BigInt(base))}
function allowed(balance,word){return (balance&lane)>(M^word)}
// 3 constant banks indexed by the 6 low address bits. Each entry supplies
// left/right shift counts and a dispatch bit. No 64-bit shift on either path.
const banks=Object.freeze(Object.fromEntries([2,3,64].map(n=>[n,Object.freeze(Array.from({length:64},(_,k)=>{
 const r=64-k,h=n-r
 return Object.freeze({split:h>0,r:h>0?BigInt(r):0n,h:h>0?BigInt(h):0n,mask:(1n<<BigInt(n))-1n})
}))])))
function storeField(read,write,p,n,v,step){
 const alu=(op,x)=>{step(op);return x&M}
 const i=Number(alu('SHR',p>>6n)),k=alu('AND',p&63n)
 step('LUT');const spec=banks[n][Number(k)]
 step('DISPATCH')
 if(spec.split){
  const {r,h}=spec
  const left=alu('SHR',alu('SHL',read(i)<<r)>>r)
  write(i,alu('OR',left|alu('SHL',v<<k)))
  const j=Number(alu('ADD',BigInt(i)+1n))
  const right=alu('SHL',alu('SHR',read(j)>>h)<<h)
  write(j,alu('OR',right|alu('SHR',v>>r)))
 }else{
  const keep=alu('NOT',~alu('SHL',spec.mask<<k))
  write(i,alu('OR',alu('AND',read(i)&keep)|alu('SHL',v<<k)))
 }
 return spec.split
}
function commit(a,external={},opts={}){
 if(!(a instanceof Aligned)||a.w[31]!==0n)throw Error('control entry')
 // C and its shifted cap table are fixed profile constants. Debug checks
 // and the lower limit used for failure tests are external.
 const entry=['LD','AND','LUT','DISPATCH']
 const C=(a.bits-B)/N,phase=Number(a.w[32]&7n)
 if(!Number.isInteger(C)||C<1||C>243||phase>6)throw Error('profile')
 const cap=[1024,32,2048,512,6144,1024+16*C,1024][phase]
 const header=a.w[I];entry.push('LD')
 const balance=phase?header&lane:BigInt(4096+16384*C)<<K
 if(phase)entry.push('AND')
 entry.push('GE','BR')
 if(balance<(BigInt(cap)<<K))throw Error('reserve')
 const limit=opts.limit??cap
 if(!Number.isInteger(limit)||limit<0||limit>cap)throw Error('limit')
 const indices=new Uint16Array(26),old=new BigUint64Array(26)
 let used=0,puts=0,cost=0,peak=0,stores=0,terminal=0,tails=0,expiry=false,steps=null
 const after=()=>{if(++puts===opts.interrupt)throw Error('interrupt')}
 function save(i){
  for(let k=0;k<used;k++)if(indices[k]===i)return
  if(used===26)throw Error('undo overflow')
  indices[used]=i;old[used++]=a.w[i]
 }
 const noop=()=>{},bus=packed(a,save,after,noop,noop)
 let tailActions=0
 const step=op=>{if(steps)steps.push(op)}
 const read=i=>{step('LD');return a.w[i]}
 function write(i,x){if(i>=32)save(i);step('ST');a.w[i]=x;after()}
 const raw=bus.write
 bus.write=(p,n,x)=>{
  if(p===S+1984&&n===64){
   if(x!==0n)throw Error('reserved')
   // This was the old destructive clear. Keep floor and base live.
   write(31,opts.early?0n:read(31)&(M^late));return
  }
  if(p<B&&p+n>S+1984)throw Error('controller overlap')
  raw(p,n,x)
 }
 function charge(op){
  if(op==='END')steps=['FETCH','INC','AND','DISPATCH']
  if(!cost)steps=entry
  const threshold=M^read(31);step('NOT')
  let current=read(I)
  step('AND');let balance=current&lane
  step('GT');const accept=balance>threshold;step('BR')
  if(!accept)throw Error('cap')
  step('SUB');write(I,current-unit)
  if(threshold&late)tails++
  if(!cost){
   // The phase-specific entry directly selects grant, slot load or token clear.
   // Slot load: one aligned header word, shift and mask. ISA also stores j.
   if(phase>0&&phase<6)entry.push('LD','SHR','AND')
   if(phase===5)entry.push('ST')
   if(phase===6)entry.push('LD','AND','ST')
   steps=null
  }
  cost++
  return threshold
 }
 bus.control=(table,ip)=>{
  steps=[]
  step('FETCH');const code=table[ip]
  step('INC');const next=ip+1
  step('AND');const opcode=code&15n
  step('DISPATCH');if(opcode!==1n)throw Error('opcode')
  const threshold=charge()
  const i=Number(code>>4n&63n),d=Number(code>>10n&63n),off=code>>16n&131071n,n=Number(code>>33n&127n)
  let b
  if(i===63){step('AND');b=threshold&baseMask}else b=read(i)
  const v=read(d);step('ADD');const p=b+off
  if(p+BigInt(n)>BigInt(a.bits)||v>>BigInt(n))throw Error('physical range')
  const cross=storeField(read,write,p,n,v,step)
  if(steps.length>32)throw Error('action overflow')
  peak=Math.max(peak,steps.length);stores++
  if(opts.report)opts.report({ip,cross,n,steps})
  steps=null;return next
 }
 const load=f=>{charge();return bus.read(...G[f])}
 const store=(f,x)=>{charge();bus.write(...G[f],BigInt(x))}
 const clear=()=>{for(let k=0;k<2048;k+=64){charge();bus.write(S+k,64,0n)}}
 const advance=(j,next)=>{
  charge();let n=j+1;charge();charge()
  if(n===C){store('slot_cursor',0);store('phase',next)}else store('slot_cursor',n)
 }
 try{
  steps=entry
  step('SHR');step('AND')
  const slot=Number((header>>(K-8n))&255n)
  if(slot>=C)throw Error('slot')
  step('MUL');step('ADD');const base=B+slot*N
  step('SUB');const lower=balance-(BigInt(limit)<<K)
  step('OR');step('NOT');write(31,M^(lower|BigInt(base)))
  if(phase===0){
   step('AND');step('OR');write(I,(header&~lane)|balance);charge()
   const t=load('tick_cursor');charge();charge()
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
   charge();if(terminal){store('terminal',terminal);store('phase',7)}charge('END')
  }else if(phase===1){
   const j=Number(load('slot_cursor'));charge();charge()
   const st=bus.read(B+j*N+F.status[0],2)
   for(let [f,v] of [['occupied_at_start_mask',st!==0n],['active_mask',st>=2n]]){
    charge();charge();bus.write(G[f][0]+j,1,BigInt(v))
   }
   advance(j,2);charge('END')
  }else if(phase===2){
   let j=Number(load('slot_cursor'));charge();charge()
   let active=bus.read(G.active_mask[0]+j,1);charge()
   if(active){let x=load('input_scalar');charge();charge();if(x!==0x110000n)widened(bus,j,charge)}
   advance(j,3);clear();charge('END')
  }else if(phase===3)age(bus,C,charge)
  else if(phase===4){
   load('slot_cursor');const live=charge()
   run(null,null,C,bus,charge,Number(live&baseMask))
  }else if(phase===5)isa.run(bus,C,charge)
  else{
   store('input_scalar',0)
   for(let f of ['active_mask','occupied_at_start_mask'])for(let i=0;i<243;i+=64){
    charge();bus.write(G[f][0]+i,Math.min(64,243-i),0n)
   }
   store('slot_cursor',0);clear();const t=load('tick_cursor');charge()
   store('tick_cursor',t+1n);store('phase',0);charge('END')
  }
  // The terminal END instruction already consumed the same 8-action debit.
  // Charge its dispatch separately; include expiration and physical clear.
  if(!steps||steps.length!==12)throw Error('missing END debit')
  if(terminal||phase===6){const last=read(I);step('AND');write(I,last&~lane);expiry=true}
  write(31,0n);tailActions=steps.length
  if(entry.length>32||tailActions>32)throw Error('boundary overflow')
  return {cost,cap,used,puts,peak,stores,tails,expiry,entry:entry.length,tailActions}
 }catch(err){
  for(let k=0;k<used;k++)a.w[indices[k]]=old[k]
  for(let k=0;k<2048;k+=64)a.write(S+k,64,0n)
  throw err
 }
}
module.exports={commit,storeField,barrier,allowed}
