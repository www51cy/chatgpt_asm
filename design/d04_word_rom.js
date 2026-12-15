'use strict'
// Compiled control store. Closures only bind constants/ROM labels, never an execution.
const {G,F,B,N}=require('./d04_composition'),{address}=require('./d04_aligned')
const isa=require('./d04_isa_rom'),input=require('./D04_MICROPROGRAM_CONTRACT.json').input_program.allocated
const sha=require('./D04_SHA48_MICROPROGRAM.json'),mask=n=>(1n<<BigInt(n))-1n
const rom=[],entry=[],S=G.scratch[0],header=f=>address(G[f][0],1)
let phase
function emit(op,body,next){
 const i=rom.length
 rom.push({op,body,next:next??i+1,phase})
}
function start(p){phase=p;entry.push(rom.length)}
const get=(u,f)=>u.ld(header(f),G[f][1])
const load=(r,f)=>emit('LD',u=>u.w(r,get(u,f)))
const store=(f,v)=>emit('FIX',u=>u.fix(header(f),G[f][1],typeof v==='function'?v(u):BigInt(v)))
function clear(){for(let i=0;i<32;i++)wipe(i)}
function wipe(i){
 emit('CLEAR',u=>{if(i===31)u.w(31,u.r(31)&~(1n<<17n));else if(i!==30)u.w(i,0n)})
}
const end=(n=0,expire=false)=>emit('END',u=>{if(n)u.w(0,0n);if(expire)u.expire()})
function advance(p,r,finish){
 emit('ALU',u=>u.w(r,u.r(r)+1n))
 emit('ALU',u=>u.w(25,BigInt(u.r(r)===u.C)))
 const at=rom.length
 emit('BR',u=>u.r(25)?at+2:at+1)
 const skip=rom.length
 emit('FIX',u=>{u.fix(header('slot_cursor'),8,u.r(r));return skip+3})
 store('slot_cursor',0);store('phase',p)
 finish()
}
start(0)
emit('GRANT',()=>{})
load(0,'tick_cursor')
// Invert tick for a zero test without another live result.
emit('ALU',u=>u.w(0,mask(64)^u.r(0)))
const stop={}
emit('BR',u=>!u.r(0)?stop.limit:undefined)
emit('ALU',u=>u.w(0,BigInt((mask(64)^u.r(0))>=u.ext.length)))
emit('BR',u=>u.r(0)?stop.eof:undefined)
emit('ALU',u=>{let x=u.ext.word;if(typeof x!=='bigint'||x<0n||x>=2097152n)throw Error('word');u.w(0,x)})
emit('ALU',u=>{const x=u.r(0);u.w(0,x<=0x110000n&&(x<0xd800n||x>0xdfffn)?x:0x200000n)})
emit('BR',u=>u.r(0)>=0x200000n?stop.bad:undefined)
store('input_scalar',u=>u.r(0));store('phase',1);emit('BR',()=>{});end(1)
for(const [name,v] of [['limit',3],['eof',1],['bad',2]]){
 stop[name]=rom.length;emit('BR',()=>{});store('terminal',v);store('phase',7);end(1,true)
}
start(1)
load(0,'slot_cursor')
emit('ALU',u=>u.w(0,(u.base()+32n)<<8n|u.r(0)))
emit('LD',u=>{const t=u.r(0);u.w(0,(t&255n)<<2n|u.ld(Number(t>>8n),2))})
for(const f of ['occupied_at_start_mask','active_mask']){
 emit('ALU',u=>{const t=u.r(0);u.w(0,(t&1023n)|BigInt((t&3n)>=(f==='active_mask'?2n:1n))<<10n)})
 emit('BIT',u=>{const t=u.r(0);u.bit(header(f)+Number(t>>2n&255n),t>>10n)})
}
emit('ALU',u=>u.w(0,(u.r(0)>>2n&255n)+1n))
emit('ALU',u=>{const t=u.r(0);u.w(0,t===u.C?0n:t)})
const lastSlot=rom.length
emit('BR',u=>u.r(0)?lastSlot+1:lastSlot+2)
emit('FIX',u=>{u.fix(header('slot_cursor'),8,u.r(0));return lastSlot+4})
store('slot_cursor',0);store('phase',2);end(1)
start(2)
load(16,'slot_cursor')
emit('ALU',u=>u.w(17,u.r(16)+BigInt(header('active_mask'))))
emit('LD',u=>u.w(18,u.ld(Number(u.r(17)),1)))
let inputTail
emit('BR',u=>!u.r(18)?inputTail:undefined)
load(17,'input_scalar');emit('ALU',u=>u.w(18,BigInt(u.r(17)===0x110000n)))
emit('BR',u=>u.r(18)?inputTail:undefined)
const offsets={old:0,snap:96,new:180}
for(const {op,dst,args} of input){
 const [x,y,z]=args,v=(u,a)=>typeof a==='object'?u.r(5+a.word):BigInt(a)
 if(op==='STORE'){
  if(!Number.isInteger(y)||!(x in offsets))throw Error('destination')
  emit('FIX',u=>u.fix(offsets[x]+2*y,2,v(u,z)))
 }else if(op==='LOAD')emit('LD',u=>u.w(5+dst,x==='input_scalar'?get(u,x):
  u.ld((x==='content'?Number(u.base())+34:offsets[x])+2*Number(v(u,y)),2)))
 else emit('ALU',u=>u.w(5+dst,alu(op,v(u,x),v(u,y),z===undefined?0n:v(u,z))))
}
function latch(base,off,p,n){
 emit('LD',u=>u.w(27,u.ld(p,n)))
 emit('DYN',u=>u.put((base===31?u.base():u.r(base))+BigInt(off),n,u.r(27)))
}
for(let k=0;k<48;k++)latch(31,34+2*k,180+2*k,2)
inputTail=rom.length;advance(3,16,()=>{clear();end()})
start(3)
load(13,'slot_cursor')
emit('ALU',u=>u.w(14,u.base()))
emit('ALU',u=>u.w(15,u.r(13)+BigInt(header('occupied_at_start_mask'))))
emit('LD',u=>u.w(16,u.ld(Number(u.r(15)),1)))
let ageTail,single,double
const test=(fn,label)=>emit('BR',u=>fn(u)?label():undefined)
const field=(d,r,f)=>emit('LD',u=>u.w(d,u.ld(Number(u.r(r))+F[f][0],F[f][1])))
test(u=>!u.r(16),()=>ageTail)
field(16,14,'status');test(u=>!u.r(16),()=>ageTail)
load(17,'tick_cursor');field(18,14,'born_tick')
emit('ALU',u=>u.w(17,u.r(17)-u.r(18)))
emit('ALU',u=>u.w(16,BigInt(u.r(17)>=40000n)));test(u=>!u.r(16),()=>ageTail)
field(17,14,'child')
emit('ALU',u=>u.w(16,u.r(17)&1n))
const lone=()=>single-1
test(u=>!u.r(16),lone)
emit('ALU',u=>u.w(18,u.r(17)>>1n&255n))
emit('ALU',u=>u.w(17,u.r(17)>>9n))
emit('ALU',u=>u.w(28,BigInt(B)+BigInt(N)*u.r(18)))
field(19,28,'status');field(20,28,'slot_epoch')
emit('ALU',u=>u.w(16,BigInt(u.r(19)===1n)));test(u=>!u.r(16),lone)
emit('ALU',u=>u.w(16,BigInt(u.r(20)===u.r(17))));test(u=>!u.r(16),lone)
field(21,28,'parent');field(22,14,'slot_epoch')
emit('ALU',u=>u.w(22,u.r(22)<<9n|u.r(13)<<1n|1n))
emit('ALU',u=>u.w(16,BigInt(u.r(21)===u.r(22))))
emit('BR',u=>{if(!u.r(16))throw Error('owner')})
emit('BR',()=>double)
emit('BR',()=>single)
function erase(count){
 for(let q=0;q<count;q++)for(let k=0;k<N;k+=64){
  const n=Math.min(64,N-k)
  emit('LD',u=>u.w(23,u.ld(Number(u.r(q?28:14))+k,n)))
  emit('FIX',u=>u.fix(q*N+k,n,u.r(23)))
 }
 for(let q=0;q<count;q++){
  for(let k=32;k<N;k+=64)emit('FIX',u=>u.fix(q*N+k,Math.min(64,N-k),0n))
  for(let k=0;k<184;k+=64){const n=Math.min(64,184-k);emit('FIX',u=>u.fix(q*N+34+k,n,mask(n)))}
 }
 for(let q=0;q<count;q++)for(let k=0;k<N;k+=64)latch(q?28:31,k,q*N+k,Math.min(64,N-k))
 // Static successor field of final store, no extra branch.
 rom.at(-1).target=()=>ageTail
}
single=rom.length;erase(1);double=rom.length;erase(2)
ageTail=rom.length;advance(4,13,()=>{clear();end()})
function alu(op,a,b,c){
 switch(op){
 case 'ADD':return a+b
 case 'SUB':return a-b
 case 'MUL':return a*b
 case 'DIV':return a/b
 case 'MOD':return a%b
 case 'LT':return BigInt(a<b)
 case 'EQ':return BigInt(a===b)
 case 'SELECT':return a?b:c
 case 'SHR':return a>>b
 case 'SHL':return a<<b
 case 'AND':case 'BAND':return a&b
 case 'OR':return a|b
 case 'MOV':return a
 default:throw Error(op)
 }
}
start(4)
load(10,'slot_cursor')
emit('ALU',u=>u.w(11,u.base()))
function gateProgram(c,p){
 const A=(v,m)=>{if(!v)throw Error(m)}
 const offsets=fs=>{let n=0,o={};for(const f of fs){o[f.name]=n;n+=f.bits}return [o,n]},[F,nb]=offsets(c.fields),[G,gb]=offsets(c.global_fields);A(nb===387&&gb===2665&&G.scratch===617,"layout");
 const P=[],L={},emit=(...a)=>P.push(a),label=x=>L[x]=P.length,R=i=>["r",i],stage=i=>["r",i,1536];
 emit("LD",9,"g",G.slot_cursor,8);emit("ADD",8,R(9),G.active_mask);emit("LD",0,"g",R(8),1);emit("JZ",R(0),"tail");emit("LD",0,"m",F.status,2);emit("LT",1,R(0),2);emit("JNZ",R(1),"tail");
 const start=P.length;for(const op of p.operations)emit("SHA",op);emit("JNZ",R(0),"tail");
 for(let i=0;i<387;i+=64){let w=Math.min(64,387-i);emit("LD",3,"m",i,w);emit("ST","s",1536+i,w,R(3))}
 emit("ADD",4,R(1),R(1));emit("ADD",4,R(4),F.payload);emit("LD",5,"s",stage(4),2);emit("EQ",6,R(5),R(2));emit("JNZ",R(6),"tail");emit("ST","s",stage(4),2,R(2));emit("LT",6,R(1),48);emit("JNZ",R(6),"publish");emit("LD",6,"s",1536+F.status,2);emit("EQ",6,R(6),3);emit("JZ",R(6),"publish");emit("ST","s",1536+F.status,2,2);emit("ST","s",1536+F.fault,1,0);
 label("publish");for(let i=0;i<387;i+=64){let w=Math.min(64,387-i);emit("LD",3,"s",1536+i,w);emit("ST","m",i,w,R(3))}
 label("tail");emit("LD",9,"g",G.slot_cursor,8);emit("ADD",9,R(9),1);emit("LT",8,R(9),"C");emit("JZ",R(8),"last");emit("ST","g",G.slot_cursor,8,R(9));emit("JMP","clear");label("last");emit("ST","g",G.slot_cursor,8,0);emit("ST","g",G.phase,3,5);label("clear");for(let i=0;i<2048;i+=64)emit("ST","s",i,64,0);emit("END");
 return {P,L}
}
const {P,L}=gateProgram(require('./D04_ARCHITECTURE_CONTRACT.json'),sha)
const g0=rom.length
for(const [o,d,a,b,z] of P){
 const v=(u,x)=>Array.isArray(x)?u.r(12+x[1])+BigInt(x[2]||0):x==='C'?u.C:BigInt(x)
 // Three tail bits move to the dead message ring after SHA ends.
 const pos=(u,s,k)=>s==='g'?2048+Number(v(u,k)):s==='m'?Number(u.base())+k:k===1920?0:Number(v(u,k))
 if(o==='SHA'){
  const [op,j,k,l]=d
  if(op==='LD')emit('LD',u=>u.w(12+j,u.ld(k==='X'?Number(u.base())+34+2*l:(k==='R'?0:512)+32*l,k==='X'?2:32)))
  else if(op==='ST')emit('FIX',u=>u.fix((j==='R'?0:512)+32*k,32,u.r(12+l)))
  else emit('ALU',u=>{
   const x=op==='IMM'?k:Number(u.r(12+k)),y=['ADD','XOR','AND','OR'].includes(op)?Number(u.r(12+l)):l
   const e={IMM:()=>x,ADD:()=>x+y,XOR:()=>x^y,AND:()=>x&y,OR:()=>x|y,NOT:()=>~x,ROTR:()=>x>>>y|x<<(32-y),SHR:()=>x>>>y,SHL:()=>x<<y,MODI:()=>x%y,MULI:()=>x*y}
   u.w(12+j,BigInt(e[op]()>>>0))
  })
 }else if(o==='LD')emit('LD',u=>u.w(12+d,u.ld(pos(u,a,b),z)))
 else if(o==='ST'){
  if(d==='s'&&a===1920&&b===64)wipe(30)
  else if(d==='s'&&a===1984)wipe(31)
  else if(d==='m'||Array.isArray(a))emit('DYN',u=>u.put(BigInt(pos(u,d,a)),b,v(u,z)))
  else emit('FIX',u=>u.fix(pos(u,d,a),b,v(u,z)))
 }else if(o==='END')end()
 else if(o==='JMP')emit('BR',()=>g0+L[d])
 else if(o==='JZ'||o==='JNZ')emit('BR',u=>(v(u,d)===0n)===(o==='JZ')?g0+L[a]:undefined)
 else emit('ALU',u=>u.w(12+d,alu(o,v(u,a),v(u,b))))
}
start(5)
const i0=rom.length
for(const [o,d,x,y,z] of isa.rom){
 const reg=a=>isa.regs.indexOf(a)
 const v=(u,a)=>typeof a!=='string'?BigInt(a):a==='C'?u.C:u.r(reg(a))
 if(o==='LD'){
  const off=typeof x==='string'?y+(['slot','j'].includes(x)?2048:0):address(x+y,z)
  emit('LD',u=>u.w(reg(d),u.ld((typeof x==='string'?Number(v(u,x)):0)+off,z)))
 }else if(o==='ST'){
  if(typeof d==='string'){
   const off=BigInt(x-(['dst','idx'].includes(d)?S:0))
   emit('DYN',u=>u.put(v(u,d)+off,y,v(u,z)))
  }else if(d===S&&x>=1920)wipe(x/64)
  else{const p=address(d+x,y);emit('FIX',u=>u.fix(p,y,v(u,z)))}
 }else if(o==='END')end()
 else if(o==='TABLE')emit('BR',u=>i0+isa.labels[x[Number(v(u,d))]])
 else if(o==='J')emit('BR',()=>i0+isa.labels[d])
 else if(o==='NZ'||o==='Z')emit('BR',u=>(v(u,d)===0n)===(o==='Z')?i0+isa.labels[x]:undefined)
 else emit('ALU',u=>u.w(reg(d),alu(o,v(u,x),y===undefined?0n:v(u,y))))
}
start(6)
store('input_scalar',0)
for(const f of ['active_mask','occupied_at_start_mask'])for(let i=0;i<243;i+=64)
 emit('FIX',u=>u.fix(header(f)+i,Math.min(64,243-i),0n))
store('slot_cursor',0);clear();load(0,'tick_cursor')
emit('ALU',u=>u.w(0,u.r(0)+1n))
store('tick_cursor',u=>u.r(0));store('phase',0);end(1,true)
for(const ins of rom){
 if(ins.target){ins.next=ins.target();delete ins.target}
 Object.freeze(ins)
}
module.exports={rom:Object.freeze(rom),entry:Object.freeze(entry),P,L}
