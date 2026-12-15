'use strict'
// Abstract values for straight-line INPUT. Overapproximate all scalar/trit inputs.
const A=require('node:assert/strict'),fs=require('node:fs'),z=require('node:zlib')
const {rom,entry,P}=require('./d04_word_rom'),isa=require('./d04_isa_rom')
const input=require('./D04_MICROPROGRAM_CONTRACT.json').input_program.allocated
const {B,N,F,G,Words,free,ss,handle}=require('./d04_composition')
const {encode}=require('./d04_aligned'),{strict}=require('./d04_strict_domain')
const {unpack}=require('./d04_resume')
const R=[],memory={content:48,old:48,snap:42,new:48},init={old:new Set(),snap:new Set(),new:new Set()}
const pair=x=>[BigInt(x),BigInt(x)],get=x=>typeof x==='object'?R[x.word]:pair(x)
let loads=0,stores=0,high=0n
for(const [i,{op,dst,args:[x,y,v]}] of input.entries()){
 const ins=rom[entry[2]+7+i]
 if(op==='STORE'){
  A(ins.op==='FIX'&&Number.isInteger(y)&&y>=0&&y<memory[x]&&get(v)[1]<=2n,'store '+i)
  init[x].add(y);stores++;continue
 }
 let value
 if(op==='LOAD'){
  A.equal(ins.op,'LD')
  if(x==='input_scalar')value=[0n,0x10ffffn]
  else{
   const [l,h]=get(y);A(l>=0n&&h<BigInt(memory[x]),'read '+i)
   if(x!=='content')for(let j=l;j<=h;j++)A(init[x].has(Number(j)),'undefined '+i)
   value=[0n,2n];loads++
  }
 }else{
  A.equal(ins.op,'ALU')
  const [a,b]=get(x),[c,d]=get(y)
  if(['DIV','MOD'].includes(op))A(c>0n)
  if(['SHL','SHR'].includes(op))A(d<64n)
  switch(op){
   case 'ADD':value=[a+c,b+d];break
   case 'SUB':value=[a-d,b-c];break
   case 'MUL':value=[a*c,b*d];break
   case 'MOD':value=[0n,b<d?b:d-1n];break
   case 'DIV':value=[a/d,b/c];break
   case 'LT':case 'EQ':value=[0n,1n];break
   case 'AND':case 'BAND':value=[0n,b<d?b:d];break
   case 'OR':value=[0n,b+d];break
   case 'SHR':value=[a>>d,b>>c];break
   case 'SHL':value=[a<<c,b<<d];break
   case 'SELECT':{const [e,f]=get(v);value=[c<e?c:e,d>f?d:f];break}
   default:throw Error(op)
  }
 }
 A(value[0]>=0n&&value[1]<(1n<<64n),'range '+i+' '+value)
 if(value[1]>high)high=value[1]
 A(dst>=0&&dst+5<16);R[dst]=value
}
A.equal(init.new.size,48)
const ops=require('./D04_SHA48_MICROPROGRAM.json').operations
const mods={}
for(const [op,j,k,l] of ops){
 if(op==='LD')A(l>=0&&l<({X:48,R:16,S:8})[k])
 else if(op==='ST')A(k>=0&&k<({R:16,S:8})[j])
 else if(op==='MULI')A(l>=0&&(2**32-1)*l<2**53)
 else if(op==='MODI')A(l>0)
 if(op!=='ST'){A(j>=0&&j+12<24);mods[j]=op==='MODI'?l:null}
}
A.equal(mods[1],92);A.equal(mods[2],3)
let gateCases=0
for(let k=0;k<92;k++)for(let t=0;t<3;t++){
 const p=1536+34+2*k;A(p>=1570&&p+2<=1754&&p+2<1920);gateCases++
}
let addressCases=0
for(let C=1;C<=243;C++)for(let j=0;j<C;j++){
 const base=B+j*N
 A(base>=2665&&base+387<=B+N*C&&base<2**17)
 for(const f of ['active_mask','occupied_at_start_mask'])A(G[f][0]+j<617)
 for(let k=0;k<92;k++){
  A(base+34+2*k+2<=base+218)
  for(const a of [1024,1411])A(a+34+2*k+2<=a+218&&a+387<=1920)
  addressCases++
 }
}
const dynamic=isa.rom.filter(([op,d])=>op==='ST'&&typeof d==='string')
for(const [,d,q,n] of dynamic){
 if(d==='dst')A(q===617+1024&&n===2)
 else if(d==='idx')A([617+1024+34,617+1411+34].includes(q)&&n===2)
 else A(['a','b'].includes(d)&&q>=0&&q+n<=387&&[3,64].includes(n))
}
const stat=require('./d04_word_static')()
A.deepEqual(stat,require('./verified_d04_word.json').static)
// Check ISA lowering against the decoded reference row. Abstract ports never touch a machine.
const S=617,baseReg=isa.regs
const reg=k=>baseReg.indexOf(k)
let probes=0
for(const [ip,[op,d,x,y,z]] of isa.rom.entries()){
 const ins=rom[entry[5]+ip]
 A.equal(ins.phase,5)
 if(op==='TABLE'){
  for(let code=0;code<81;code++)A.equal(ins.body({r:i=>{A.equal(i,reg(d));return BigInt(code)}}),entry[5]+isa.labels['c'+code])
  continue
 }
 if(op==='END')continue
 if(op==='ST'&&d===S&&x>=1920){A.equal(ins.op,'CLEAR');continue}
 const values=[0n,1n,2n,3n,91n,242n,4294967295n]
 const addr=p=>p<S?p+2048:p<B?p-S:p
 for(const seed of values){
  const r=i=>seed===0n?0n:BigInt.asUintN(64,seed+BigInt(i)*7n), val=k=>k==='C'?243n:typeof k==='string'?r(reg(k)):BigInt(k)
  const writes=[],reads=[],u={r,C:243n,w:(i,v)=>writes.push([i,v]),ld:(q,n)=>{reads.push([q,n]);return seed},
   fix:(q,n,v)=>writes.push([q,n,v]),put:(q,n,v)=>writes.push([Number(q),n,v])}
  const next=ins.body(u)
  if(op==='LD'){
   const q=typeof x==='number'?addr(x+y):Number(val(x))+y+(['slot','j'].includes(x)?2048:0)
   A.deepEqual(reads,[[q,z]]);A.deepEqual(writes,[[reg(d),seed]])
  }else if(op==='ST'){
   const q=typeof d==='number'?addr(d+x):Number(val(d))+x-(['idx','dst'].includes(d)?S:0)
   A.deepEqual(writes,[[q,y,val(z)]])
  }else if(['J','NZ','Z'].includes(op)){
   const jump=op==='J'||(op==='Z')===(val(d)===0n)
   A.equal(next??ins.next,jump?entry[5]+isa.labels[op==='J'?d:x]:entry[5]+ip+1)
  }else{
   const a=val(x),b=y===undefined?0n:val(y)
   const fn={MOV:()=>a,ADD:()=>a+b,MUL:()=>a*b,SHL:()=>a<<b,SHR:()=>a>>b,MOD:()=>a%b,
    EQ:()=>BigInt(a===b),LT:()=>BigInt(a<b),OR:()=>a|b,AND:()=>a&b}
   A.deepEqual(writes,[[reg(d),fn[op]()]])
  }
  probes++
 }
}
let boundaries=0;const exclusions={}
function verify(x){
 const {C}=x.identity,a=unpack(x.state,C)
 // Byte projections only. Local domain, no claim of verifying tape identity here.
 const tick=require('./d04_composition').gf(a,'input_scalar')
 try{A.notEqual(strict(a,{C,t:{at:()=>tick}}),7);boundaries++}catch(e){A(/^delivery-/.test(x.identity.run)&&e.message.startsWith("pending r0"));const k=x.identity.run;exclusions[k]=(exclusions[k]||0)+1}
}
verify(require('./d04_origin_root.json'))
for(const stem of ['arms','dense']){
 const lines=z.gunzipSync(fs.readFileSync(__dirname+'/d04_word_'+stem+'.jsonl.gz')).toString().trim().split('\n').map(JSON.parse)
 if(stem==='arms')for(const x of lines){verify(x.root);for(const p of x.packets)verify(p.state)}
 else {verify(lines[0]);for(const p of lines.slice(1))verify(p.state)}
}
let negatives=0
for(const f of ['pc','p0','p1','r0','r1','fault','liveFault']){
 const a=encode(new Words(B+2*N)),c={C:2,t:{at:()=>0n}}
 ss(a,0,'status',2);ss(a,0,'slot_epoch',1);free(a,1,0)
 ss(a,0,'child',handle(1,1));ss(a,1,'slot_epoch',1);ss(a,1,'status',1);ss(a,1,'parent',handle(0,1))
 A.equal(strict(a,c),0)
 if(f==='liveFault')ss(a,0,'fault',1);else ss(a,1,f,1)
 A.throws(()=>strict(a,c));negatives++
}
console.log(JSON.stringify({input:input.length,loads,stores,high:String(high),sha:ops.length,gateCases,addressCases,
 probes,dynamicStores:dynamic.length,sites:stat.reachable,exclusions,boundaries,negatives,machineUnits:0},null,2))
