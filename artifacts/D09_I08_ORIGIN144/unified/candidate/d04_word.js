'use strict'
// Atomic logical microinstruction model. All cross-instruction data in aligned
// words. Reservation, diagnostics and isolated publication surround the core.
const {rom,entry}=require('./d04_word_rom'),{storeField}=require('./d04_last_use')
const {B,N,G}=require('./d04_composition'),{address,Aligned}=require('./d04_aligned')
const M=(1n<<64n)-1n,K=19n,unit=1n<<K,lane=0xffffffffn<<K,I=address(...G.work_remaining)>>6
const caps=C=>[1024,32,2048,512,6144,1024+16*C,1024]
const bounds={GRANT:30,LD:32,ALU:24,BR:20,FIX:31,BIT:30,DYN:32,CLEAR:16,END:21}
function commit(a,ext={},opts={}){
 if(!(a instanceof Aligned))throw Error('aligned')
 const C=(a.bits-B)/N,p=Number(a.w[32]&7n)
 if(!Number.isInteger(C)||C<1||C>243||p>6||a.w.slice(0,32).some(Boolean))throw Error('entry')
 const cap=caps(C)[p],W=4096+16384*C,head=a.w[I]
 const initial=p?Number((head&lane)>>K):W
 if(initial<cap)throw Error('reserve')
 if(!p&&(typeof ext.length!=='bigint'||ext.length<0n||ext.length>M))throw Error('length')
 // Private image for external abort only. No lookup into preimage in the loop.
 const w=a.w.slice(),base=B+N*Number(head>>11n&255n)
 w[30]=BigInt(entry[p])
 w[31]=M^((BigInt(initial-cap)<<K)|BigInt(base))
 if(!p)w[I]=(head&~lane)|(BigInt(W)<<K)
 let cost=0,peak=0,actions=0
 for(;;){
  // First selection uses phase header, later selections read the actual IP.
  // ROM carries an explicit fall-through address. Count read/fetch/dispatch/store.
  const ip=Number(w[30]),ins=rom[ip],first=ip===entry[p]
  if(!ins||ins.phase!==p)throw Error('bad ip')
  const threshold=M^w[31],h=w[I]
  if((h&lane)<=threshold)throw Error('debit')
  w[I]=h-unit
  let count=first?(p?27:29):12
  function r(i){if(i<0||i===30||i>31)throw Error('register');count++;return w[i]}
  function write(i,x){
   if(x<0n||x>M||typeof x!=='bigint')throw Error('word range')
   if(i<0||i>=w.length||i===30)throw Error('IP overlap')
   count++;w[i]=x
  }
  function range(q,n){
   if(!Number.isInteger(q)||n<1||n>64||q<0||q+n>a.bits||q<2048&&q+n>1920)throw Error('field range')
  }
  function ld(q,n){
   range(q,n)
   const i=q>>6,k=q&63,s=64-k
   if(first){if(q!==address(...G.slot_cursor)||n!==8)throw Error('entry LD');count+=3}
   else count+=n>s?12:8
   let v=w[i]>>BigInt(k)
   if(n>s)v|=w[i+1]<<BigInt(s)
   return v&((1n<<BigInt(n))-1n)
  }
  function fix(q,n,v){
   range(q,n)
   if(v<0n||v>>BigInt(n))throw Error('value')
   const i=q>>6,k=BigInt(q&63),m=(1n<<BigInt(n))-1n
   // Fixed shifts and keep masks are control constants.
   count+=first?2:4
   write(i,(w[i]&(M^(m<<k&M)))|(v<<k&M))
   if(k+BigInt(n)>64n){
    const shift=64n-k
    count+=4;write(i+1,(w[i+1]&~(m>>shift))|(v>>shift))
   }
  }
  const u={C:BigInt(C),ext,r,w:write,ld,fix,
   base(){count++;return threshold&131071n},
   expire(){count+=2;write(I,w[I]&~lane)},
   bit(q,v){count+=14;const i=q>>6,k=BigInt(q&63);write(i,(w[i]&~(1n<<k))|(v<<k))},
   put(q,n,v){
    range(Number(q),n)
    if(v<0n||v>>BigInt(n))throw Error('payload')
    if(ins.op==='DYN')count++ // effective address add
    storeField(i=>{count++;return w[i]},write,q,n,v,()=>count++)
   }}
  // Upper allowances for address math, branching or ALU in this instruction.
  if(!first)count+=({LD:5,ALU:6,BR:3,CLEAR:2,FIX:1}[ins.op]||0)
  const target=ins.body(u)
  const done=ins.op==='END'
  w[30]=done?0n:BigInt(target??ins.next)
  if(done){count++;w[31]=0n}
  if(!bounds[ins.op]||count>bounds[ins.op]||count>32)throw Error('cost '+ip+' '+ins.op+' '+count)
  cost++;actions+=count;peak=Math.max(peak,count)
  if(opts.visit)opts.visit(ip,count)
  if(cost===opts.interrupt)throw Error('interrupt')
  if(done)break
 }
 if(w.slice(0,32).some(Boolean))throw Error('dirty scratch')
 a.w=w
 return {cost,actions,peak}
}
module.exports={commit,bounds,caps}
