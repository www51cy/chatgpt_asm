'use strict'
const ref=require('./d04_composition'), assert=require('node:assert/strict')
const {G,B,N,gf,sg,sf,handle,cell,wide,widened}=ref
const isa=require('./d04_isa_rom')
const caps=C=>[1024,32,2048,512,6144,1024+16*C,1024]
// External bounded verification predicate. Never supply it to the transition as data.
function Q(a){
 const C=(a.bits-B)/N,p=Number(gf(a,'phase')),j=Number(gf(a,'slot_cursor')),t=gf(a,'tick_cursor')
 const h=gf(a,'terminal'),w=gf(a,'work_remaining'),u=gf(a,'input_scalar')
 assert(Number.isInteger(C)&&C>0&&C<=243&&j<C)
 assert(w<=BigInt(4096+16384*C)&&wide(a,...G.scratch)===0n)
 assert(p===7?h>=1n&&h<=3n:h===0n)
 const oc=wide(a,...G.occupied_at_start_mask),ac=wide(a,...G.active_mask)
 assert((ac&~oc)===0n&&oc>>BigInt(C)===0n)
 if(p===0||p===7)assert(!j&&!oc&&!ac&&!w&&!u)
 else assert(u<=0x110000n&&(u<0xd800n||u>0xdfffn))
 if(p===6)assert(j===0)
 for(let i=0;i<C;i++){
  const get=f=>sf(a,i,f),s=get('status'),e=get('slot_epoch')
  if(p===1||p===2){
   let seen=p===2||i<j
   assert.equal(Boolean(oc>>BigInt(i)&1n),seen&&s!==0n)
   assert.equal(Boolean(ac>>BigInt(i)&1n),seen&&s>=2n)
  }
  assert(get('born_tick')<=t&&get('pc')<11n&&get('p0')<92n&&get('p1')<92n)
  // Provisional entry restriction: a resident must have a representable identity.
  if(s)assert(e>0n,'occupied epoch zero')
  if(!s)assert.equal(wide(a,B+i*N+218,169),0n)
  if(s!==1n)for(let k=0;k<92;k++)assert.equal(a.read(cell(i,k),2)===3n,s===0n)
  if(s===1n)assert(get('parent')&&!get('child'))
  for(let f of ['parent','child']){
   let v=get(f);if(!v)continue
   let l=Number((v>>1n)&255n),epoch=v>>9n
   assert((v&1n)&&l<C&&epoch>0n&&epoch<=sf(a,l,'slot_epoch'))
   let status=sf(a,l,'status'),current=epoch===sf(a,l,'slot_epoch')
   if(f==='parent'&&s===1n)assert(current&&status>=2n&&sf(a,l,'child')===handle(i,e))
   if(f==='child'&&current&&status===1n)assert(s>=2n&&sf(a,l,'parent')===handle(i,e))
  }
 }
 return C
}
function transaction(before,external={},opts={}){
 const C=Q(before),p=Number(gf(before,'phase')),j=Number(gf(before,'slot_cursor'))
 assert(p<7)
 const cap=caps(C)[p],available=p?Number(gf(before,'work_remaining')):4096+16384*C
 if(available<cap)throw Error('reserve')
 let a,cost=0,hist={},trace=[]
 function charge(op){
  if(cost>=Math.min(opts.limit??cap,cap))throw Error('cap')
  cost++;hist[op]=(hist[op]||0)+1
 }
 if(p===2||p===5){
  a=before.clone()
  if(p===5)isa.run(a,C,charge)
  else{
   charge('LD_CURSOR');charge('ADD');charge('LD_MASK');charge('JZ')
   if(a.read(G.active_mask[0]+j,1)){
    charge('LD_TOKEN');charge('EQ');charge('JNZ')
    if(gf(a,'input_scalar')!==0x110000n)widened(a,j,charge)
   }
   charge('ADD');charge('EQ');charge('JZ')
   if(j+1===C){charge('ST_PHASE');sg(a,'phase',3)}
   charge('ST_CURSOR');sg(a,'slot_cursor',(j+1)%C)
   for(let k=0;k<2048;k+=64){charge('CLEAR');a.write(G.scratch[0]+k,64,0n)}
   charge('END')
  }
  sg(a,'work_remaining',BigInt(available-cost))
 }else{
  const u=ref.project(before,external);a=u.a;cost=u.cost
  if(cost>Math.min(opts.limit??cap,cap))throw Error('cap')
 }
 Q(a)
 if(![6,7].includes(p)&&gf(a,'phase')!==7n)assert.equal(gf(a,'work_remaining'),BigInt(available-cost))
 // Shadow image is a verifier/fault-injection device, not physical scratch.
 const shadow=before.clone()
 for(let i=0;i<a.w.length;i++)if(a.w[i]!==before.w[i]){
  if(trace.length===opts.breakAt)throw Error('interrupt')
  shadow.w[i]=a.w[i];trace.push(i)
 }
 if(trace.length===opts.breakAt)throw Error('interrupt')
 return {a:shadow,cost,hist,trace}
}
module.exports={Q,transaction}
