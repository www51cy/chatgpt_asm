'use strict'
// Finite design projections only. Callers supply one phase boundary, no tape loop.
const assert=require('node:assert/strict'), c=require('./D04_ARCHITECTURE_CONTRACT.json')
const U=require('./d04_units')(c,require('./D04_GENERATION_LIFECYCLE_CONTRACT.json'),require('./D04_SHA48_MICROPROGRAM.json'))
const {F,G,N,B,sf,ss,gf,sg,handle}=U, S=G.scratch[0], base=i=>B+i*N
const input=require('./D04_MICROPROGRAM_CONTRACT.json').input_program.allocated
const cell=(i,k)=>base(i)+F.payload[0]+2*k
function chunks(n,f){for(let k=0;k<n;k+=64)f(k,Math.min(n-k,64))}
function wide(a,p,n){let v=0n;chunks(n,(k,w)=>v|=a.read(p+k,w)<<BigInt(k));return v}
function put(a,p,n,v){chunks(n,(k,w)=>a.write(p+k,w,BigInt.asUintN(w,v>>BigInt(k))))}
function isa(a,C,j){
 const trace=[],staged=new Map()
 function op(name,x){trace.push(name);return x}
 const R=(p,w)=>op('LD',a.read(p,w)),W=(p,w,v)=>op('ST',a.write(p,w,BigInt(v)))
 const get=(i,f)=>R(base(i)+F[f][0],F[f][1]),actor=f=>Number(get(j,f))
 function stage(i){
  if(!staged.has(i)){
   assert(staged.size<2)
   let p=S+387*staged.size
   chunks(N,(k,w)=>W(p+k,w,R(base(i)+k,w)))
   staged.set(i,p)
  }
  return staged.get(i)
 }
 const set=(i,f,v)=>W(stage(i)+F[f][0],F[f][1],v)
 function clear(i){
  const p=stage(i)
  chunks(N-32,(k,w)=>W(p+32+k,w,0))
  chunks(184,(k,w)=>W(p+F.payload[0]+k,w,(1n<<BigInt(w))-1n))
 }
 const trit=k=>Number(R(cell(j,k),2))
 function addr(k,m){let v=0;for(let l=4;l>=0;l--)v=op('ADD',op('MUL',v*3)+trit(k+l));return op('MOD',v%m)}
 function child(){
  let h=get(j,'child')
  if(!op('PRESENT',h&1n))return -1
  let i=Number(op('SLOT',(h>>1n)&255n))
  return op('RESOLVE',get(i,'slot_epoch')===op('SHR',h>>9n)&&get(i,'status')!==0n)?i:-1
 }
 function dispatch(){
  if(!R(G.active_mask[0]+j,1)||actor('status')!==2)return 'skip'
  let pc=actor('pc'),k=48+4*pc
  const fault=()=>{set(j,'pc',op('MOD',op('ADD',pc+1)%11));return 'soft_fault'}
  const advance=(n=0)=>{set(j,'pc',op('MOD',op('ADD',pc+1+n)%11));return 'advance'}
  let d=[0,1,2,3].map(i=>trit(k+i))
  if(d.includes(3))return fault()
  let code=op('PAIR',3*d[0]+d[1]),arg=op('PAIR',3*d[2]+d[3])
  if(code===0)arg=0
  else if(code===1)arg=0
  else if(code===2)arg=arg%2
  else if(code===3)arg=[0,2,3][arg%3]
  else if(code===4)arg=0
  else if(code===5)arg=0
  let [name,which,ptr,reg]=op('DECODE',c.op_table[code][arg]).split(' ')
  if(name==='ILLEGAL')return fault()
  if(['ALLOC','HALT','RELEASE','SEAL'].includes(name)){
   let i=child(),s=i<0?0:Number(get(i,'status'))
   if(name==='HALT'&&s<2){set(j,'status',3);return 'halt'}
   if(name==='SEAL'){
    if(s>=2)return advance()
    if(s!==1||get(i,'parent')!==handle(j,get(j,'slot_epoch')))return fault()
    for(let l=0;l<92;l++)if(op('HOLE',R(cell(i,l),2)===3n))return fault()
    set(i,'status',2);set(i,'born_tick',R(...G.tick_cursor));return advance()
   }
   if(s===1)return name==='ALLOC'?advance():'refuse'
   if(name!=='ALLOC'){clear(j);return 'release'}
   for(let l=0;l<C;l++){
    op('SCAN',l)
    if(R(G.occupied_at_start_mask[0]+l,1)||get(l,'status')!==0n)continue
    let e=get(l,'slot_epoch')
    if(e===4294967295n)continue
    e=op('INC',e+1n)
    set(l,'slot_epoch',e);set(l,'status',1);set(l,'born_tick',R(...G.tick_cursor))
    set(l,'parent',handle(j,get(j,'slot_epoch')));set(j,'child',handle(l,e))
    return advance()
   }
   advance();return 'refuse_advance'
  }
  if(name==='W'||name==='R'){
   let i=which==='self'?j:which==='child'?child():addr(14,C),p=actor(ptr)
   if(i<0||p>=92)return fault()
   let s=get(i,'status')
   if(s<2n&&!(s===1n&&which==='child'&&get(i,'parent')===handle(j,get(j,'slot_epoch'))))return fault()
   let old=R(cell(i,p),2)
   if(name==='R')set(j,reg,old)
   else{
    let v=get(j,reg);if(v===3n)return fault()
    W(stage(i)+F.payload[0]+2*p,2,v)
    if(s===3n&&p>=48&&old!==v){set(i,'status',2);set(i,'fault',0)}
   }
  }else if(name==='MIX'){
   let x=actor('r0'),y=actor('r1');if(x===3||y===3)return fault()
   set(j,'r1',op('MOD',op('ADD',x+y)%3))
  }else if(code===3){
   let x=actor('p0'),y=actor('p1')
   if(arg<2)set(j,'p'+arg,((arg?y:x)+1)%92)
   else if(arg<6)set(j,arg<4?'p0':'p1',arg%2?0:addr(arg<4?0:7,92))
   else{if(arg!==7)set(j,'p0',y);if(arg!==6)set(j,'p1',x)}
  }else if(name==='LOAD')set(j,'r0',trit(arg===8?actor('p0'):arg))
  else if(name==='JUMP'||name==='BRANCH')return advance(name==='JUMP'||actor('r0')===0?arg:0)
  else throw Error(name)
  return advance()
 }
 const result=dispatch()
 for(let [i,p] of staged)chunks(N,(k,w)=>W(base(i)+k,w,R(p+k,w)))
 chunks(2048,(k,w)=>W(S+k,w,0))
 return {result,trace}
}
function widened(a,j,charge=()=>{}){
 const offset={old:S,snap:S+96,new:S+180,content:cell(j,0)}
 const reg=i=>S+320+64*i
 for(let {op,dst,args} of input){
  charge(op)
  let [x,y,z]=args.map(v=>typeof v==='object'?a.read(reg(v.word),64):typeof v==='number'?BigInt(v):v)
  if(op==='STORE'){assert(z<3n);a.write(offset[x]+2*Number(y),2,z);continue}
  let v
  switch(op){
   case 'LOAD':v=x==='input_scalar'?gf(a,x):a.read(offset[x]+2*Number(y),2);break
   case 'EQ':v=BigInt(x===y);break
   case 'LT':v=BigInt(x<y);break
   case 'SELECT':v=x?y:z;break
   case 'ADD':v=x+y;break
   case 'SUB':v=x-y;break
   case 'MUL':v=x*y;break
   case 'DIV':v=x/y;break
   case 'MOD':v=x%y;break
   case 'AND':case 'BAND':v=x&y;break
   case 'OR':v=x|y;break
   case 'SHL':v=x<<y;break
   case 'SHR':v=x>>y;break
   default:throw Error(op)
  }
  a.write(reg(dst),64,v)
 }
 for(let k=0;k<48;k++){charge("LD");let v=a.read(offset.new+2*k,2);charge("ST");a.write(cell(j,k),2,v)}
}
function project(before,external={}){
 let a=before.clone(),C=(a.bits-B)/N,j=Number(gf(a,'slot_cursor')),p=Number(gf(a,'phase')),cost,result,trace
 assert(Number.isInteger(C)&&C>=1&&C<=243&&j<C&&wide(a,S,2048)===0n)
 const cap=[1024,32,2048,512,6144,1024+16*C,1024][p]
 if(p===3){let u=U.age(a,C);a=u.b;cost=u.cost}
 else if(p===4){
  let u=U.run(wide(a,base(j),N),wide(a,0,B),C)
  put(a,base(j),N,u.m);put(a,0,B,u.g);cost=u.n
 }else if(p===2||p===5){
  if(p===5){let u=isa(a,C,j);trace=u.trace;result=u.result;cost=trace.length+10}
  else{
   let active=a.read(G.active_mask[0]+j,1)&&gf(a,'input_scalar')!==0x110000n
   if(active)widened(a,j)
   put(a,S,2048,0n);cost=42+(active?input.length+96:0)
  }
  sg(a,'slot_cursor',(j+1)%C);if(j+1===C)sg(a,'phase',p+1)
  sg(a,'work_remaining',gf(a,'work_remaining')-BigInt(cost))
 }else{
  let fields={phase:'phase',tick:'tick_cursor',token:'input_scalar',active:'active_mask',occupied:'occupied_at_start_mask',cursor:'slot_cursor',work:'work_remaining',terminal:'terminal'}
  let s={scratch:Array(32).fill(0n)}
  for(let [k,f] of Object.entries(fields)){let v=wide(a,...G[f]);s[k]=G[f][1]<=32&&k!=='token'?Number(v):v}
  let records=[];records[j]=Number(sf(a,j,'status'))
  let u=U.unit(s,C,external,records);cost=u.cost
  for(let [k,f] of Object.entries(fields))put(a,...G[f],BigInt(u.q[k]))
  u.q.scratch.forEach((v,i)=>a.write(S+64*i,64,v))
 }
 assert(cost<=cap&&wide(a,S,2048)===0n)
 return {a,cost,result,trace}
}
module.exports={...U,widened,cell,project,wide,put}
