'use strict'
// Design-level direct threaded control. No machine read of audit data.
// Fixed descriptor fields (one 64-bit word): 4 opcode, 6 base register,
// 6 data register, 17 displacement, 7 width. The instruction decoder wires
// fields to fixed ports. Address and value come from working registers.
const {address,Aligned}=require('./d04_aligned')
const {G}=require('./d04_composition')
const M=(1n<<64n)-1n,W=address(...G.work_remaining),I=W>>6,K=BigInt(W&63)
const mask=0xffffffffn<<K,unit=1n<<K
if(K+32n>64n)throw Error('meter alignment')
function descriptor(base,data,offset,n){
 if(base<0||base>63||data<0||data>63||offset<0||offset>=131072||n<1||n>64)throw Error('descriptor')
 return 1n|BigInt(base)<<4n|BigInt(data)<<10n|BigInt(offset)<<16n|BigInt(n)<<33n
}
function isaTable(rom,regs){
 return rom.map(([o,b,k,n,d])=>{
  if(o!=='ST'||typeof b!=='string')return 0n
  // a,b are absolute record bases. dst and idx are scratch-relative selectors.
  if(!['a','b','dst','idx'].includes(b))throw Error('unsupported base')
  return descriptor(regs.indexOf(b),regs.indexOf(d),k-(b==='a'||b==='b'?0:617),n)
 })
}
function gateTable(program){
 return program.map(([o,space,addr,n,src])=>{
  if(o!=='ST')return 0n
  if(space==='m')return descriptor(63,12+src[1],addr,n)
  if(space==='s'&&Array.isArray(addr))return descriptor(12+addr[1],12+src[1],addr[2],n)
  return 0n
 })
}
// Host records and range checks are external. Each emitted operation is
// a single fixed-word action in this model. ALU outputs are truncated to 64 bits.
function writeField(read,write,p,n,v,step){
 const alu=(op,x)=>{step(op);return x&M}
 const j=Number(alu('SHR',p>>6n)),k=alu('AND',p&63n),r=alu('SUB',64n-k)
 step('GT');const split=BigInt(n)>r;step('BR')
 if(!split){
  const m=(1n<<BigInt(n))-1n // compile-time immediate
  const keep=alu('NOT',~alu('SHL',m<<k))
  const left=alu('AND',read(j)&keep)
  write(j,alu('OR',left|alu('SHL',v<<k)))
 }else{
  // 1 <= k,r,h <= 63. Low word preserves its k low bits,
  // high word preserves everything above the h newly written bits.
  const left=alu('SHR',alu('SHL',read(j)<<r)>>r)
  write(j,alu('OR',left|alu('SHL',v<<k)))
  const hi=Number(alu('ADD',BigInt(j)+1n))
  const h=alu('SUB',BigInt(n)-r)
  const right=alu('SHL',alu('SHR',read(hi)>>h)<<h)
  write(hi,alu('OR',right|alu('SHR',v>>r)))
 }
 return split
}
function controller(a,available,limit,save,after,report){
 if(!(a instanceof Aligned))throw Error('aligned required')
 const floor=BigInt(available-limit)<<K
 let trace=null,debited=0,stores=0,peak=0,types={}
 const step=op=>{if(trace)trace.push(op)}
 const read=i=>{step('LD');return a.w[i]}
 function write(i,x){if(i>=32)save(i);step('ST');a.w[i]=x;after()}
 function debit(grant=false){
  let old=read(I)
  if(grant){step('AND');step('OR');old=(old&~mask)|(BigInt(available)<<K)}
  step('AND');let balance=old&mask
  step('GT');const ok=balance>floor;step('BR')
  if(!ok)throw Error('cap')
  step('SUB');write(I,old-unit);debited++
 }
 function expire(){const x=read(I);step('AND');write(I,x&~mask)}
 function store(table,ip,base){
  trace=[]
  step('FETCH');const code=table[ip]
  step('INC');const next=ip+1
  step('AND');const op=code&15n
  step('DISPATCH');if(op!==1n)throw Error('store decode')
  debit()
  // Prewired slices of a fixed descriptor, equivalent to parallel field ports.
  const i=Number((code>>4n)&63n),d=Number((code>>10n)&63n)
  const off=(code>>16n)&131071n,n=Number((code>>33n)&127n)
  const b=i===63?BigInt(base):read(i),v=read(d)
  step('ADD');const p=b+off
  if(p+BigInt(n)>BigInt(a.bits)||v>>BigInt(n))throw Error('physical range')
  const cross=writeField(read,write,p,n,v,step)
  const key=[i===63?'gate-record':i>=12&&base!==undefined?'gate-stage':'isa',n,cross?'split':'single'].join('/')
  const row=types[key]??={count:0,max:0}
  row.count++;row.max=Math.max(row.max,trace.length)
  peak=Math.max(peak,trace.length);stores++
  if(report)report({key,ip,p:Number(p),trace})
  trace=null
  return next
 }
 return {debit,store,expire,summary:()=>({debited,stores,peak,types})}
}
module.exports={controller,writeField,isaTable,gateTable,descriptor}
