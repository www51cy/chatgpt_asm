'use strict'
const fs=require('node:fs'),path=require('node:path'),zlib=require('node:zlib'),os=require('node:os')
const A=require('node:assert/strict'),{execFileSync}=require('node:child_process')
const lastMode=process.argv.includes('--last-use')
const r={...require('./d04_resume'),...(lastMode?require('./d04_last_resume'):{})},{B,N,Words,gf,sg,sf,ss,cell,free}=require('./d04_composition')
const {encode,decode}=require('./d04_aligned'),{commit}=require(lastMode?'./d04_last_use':'./d04_bounded')
const {pack,unpack,tape,context,seal,restore,advance,prefix,hash}=r
const fixed=[0,0x4e2d,0x110000,0x10ffff,0xd800],log=Buffer.from('observer:0\n')
const ctx=context(3,tape(fixed),'cold',log)
if(process.argv[2]==='child'){
 const a=restore(fs.readFileSync(process.argv[3]),process.argv[4],ctx)
 console.log(JSON.stringify({receipt:advance(a,ctx),post:seal(a,ctx).digest}));process.exit(0)
}
const report={engine:r.engine,sources:r.sources,projections:0,notFreshCredit:0,admitted:[0,0,0,0,0,0,0,0],next:0,prefixes:0,rejected:[],arms:[]}
const e=require('./d04_v03_origin_evidence.json')
const original=zlib.gunzipSync(fs.readFileSync(path.resolve(__dirname,'..',e.opening.path)))
A.equal(hash(original),e.opening.raw_sha256)
const text=JSON.parse(original).payload.pool_state.items[3][1]
const scalars=Array.from(text,x=>x.codePointAt(0))
A.equal(scalars.length,68488);A.equal(hash(text),e.opening.tape_sha256)
report.tape={scalars:scalars.length,utf8:hash(text),le21:tape(scalars).sha}
// Projections include deliberate artificial phase credits. Test the bits and
// their effects without promoting them to trusted history.
const capacities=new Set()
require('./verify_d04_transaction')((a,ext)=>{
 const C=(a.bits-B)/N,b=encode(a),d=unpack(pack(b),C)
 capacities.add(C);A.deepEqual(d.w,b.w);A.deepEqual(decode(d).w,a.w)
 if(gf(a,'phase')>0n&&gf(a,'work_remaining')===BigInt(4096+16384*C))report.notFreshCredit++
 const x=commit(b,ext,{direct:true}),y=commit(d,ext,{direct:true})
 A.deepEqual(x,y);A.deepEqual(b.w,d.w);report.projections++
})
A.equal(report.projections,3262);A.equal(capacities.size,243);report.capacities=capacities.size
function reject(label,fn){A.throws(fn);report.rejected.push(label)}
function fresh(C){
 const a=new Words(B+C*N);ss(a,0,'status',2);ss(a,0,'slot_epoch',1)
 for(let i=1;i<C;i++)free(a,i,0)
 return encode(a)
}
function boundary(a,c,anchor){
 const p=Number(gf(a,'phase')),x=seal(a,c),b=restore(x.bytes,x.digest,c)
 A.deepEqual(a.w,b.w);report.admitted[p]++
 if(anchor){prefix(b,anchor,c);report.prefixes++}
 if(p===7){A.throws(()=>advance(b,c),/terminal/);return}
 const u=advance(a,c),v=advance(b,c)
 A.deepEqual(u,v);A.deepEqual(a.w,b.w);report.next++
 return u
}
const saved=[]
let active=fresh(3)
for(let k=0;k<5;k++){
 const anchor=active.clone()
 for(let j=0;j<(k===4?1:17);j++){
  saved.push(seal(active,ctx));boundary(active,ctx,anchor)
 }
}
boundary(active,ctx,unpack(JSON.parse(saved.at(-1).bytes).state,3))
A.equal(gf(active,'terminal'),2n)
for(const [t,why] of [[0n,1n],[(1n<<64n)-1n,3n]]){
 const a=fresh(1),c=context(1,tape([]),'end');sg(a,'tick_cursor',t)
 const b=a.clone();boundary(a,c,b);boundary(a,c,b);A.equal(gf(a,'terminal'),why)
}
for(const C of [1,243]){
 const a=fresh(C),c=context(C,tape([0x110000]),'cap'+C),anchor=a.clone()
 for(let i=0;i<2;i++)boundary(a,c,anchor)
}
// Two legal source states, with a real prefix from ADMIT. All-zero content
// is unchanged by the fixed ABSENT word, GATE and non-expired AGE.
const pair=[]
function set(a,i,k,v){a.write(cell(i,k),2,BigInt(v))}
function word(a,pc,n){for(let k=3;k>=0;k--){set(a,0,48+4*pc+k,n%3);n=Math.floor(n/3)}}
const pcCtx=context(3,tape([0x110000]),'p1')
for(let j of [42,43]){
 const a=fresh(3);word(a,0,21);ss(a,0,'p1',j);ss(a,0,'r1',1)
 const anchor=a.clone();for(let i=0;i<13;i++)advance(a,pcCtx)
 A.equal(gf(a,'phase'),5n)
 const pre=seal(a,pcCtx);boundary(a,pcCtx,anchor)
 A.equal(a.read(cell(0,j),2),1n);A.equal(a.read(cell(0,85-j),2),0n)
 pair.push({j,pre:pre.digest,post:seal(a,pcCtx).digest})
}
A.notEqual(pair[0].pre,pair[1].pre);report.p1=pair
// Reuse the exact four prior fixtures. Intervene outside the executor once,
// after the designated READ. Never label that round an uninterrupted prefix.
const {handle}=require('./d04_composition')
for(let bypass of [false,true])for(let missing of [false,true]){
 const a=fresh(3),c=context(3,tape(Array(15).fill(0x110000)),JSON.stringify([bypass,missing]))
 sg(a,'tick_cursor',7);ss(a,1,'status',1);ss(a,1,'slot_epoch',1)
 ss(a,1,'parent',handle(0,1));ss(a,0,'child',handle(1,1))
 for(let k=0;k<92;k++)set(a,1,k,0)
 e.gate.x.forEach((v,i)=>set(a,0,i,v))
 for(let i of [63,68])set(a,1,i,3)
 if(missing)set(a,1,91,3)
 ;[2,2,0,2].forEach((v,i)=>set(a,1,48+i,v));set(a,1,60,1);set(a,0,68,2)
 for(let [k,v] of Object.entries({p0:68,p1:63,r0:2,r1:1}))ss(a,0,k,v)
 ;[18,21,17,9,20,36,45].forEach((n,i)=>word(a,i,n))
 for(let k=0;k<8;k++){
  const anchor=a.clone()
  for(let j=0;j<17;j++){
   const doCut=bypass&&k===3&&j===13
   const old=doCut?[sf(a,0,'r0'),sf(a,0,'r1')]:null
   boundary(a,c,bypass&&k===3&&j>13?null:anchor)
   if(doCut){ss(a,0,'r0',old[0]);ss(a,0,'r1',old[1])}
  }
 }
 const child=['status','pc','p0','p1'].map(f=>Number(sf(a,1,f)))
 A.deepEqual(child,missing?[1,0,0,0]:bypass?[2,4,1,0]:[2,4,0,1])
 A.equal(a.read(cell(1,68),2),2n);A.equal(a.read(cell(1,63),2),bypass?0n:1n)
 report.arms.push({bypass,missing,child})
}
const sample=saved[13],state=restore(sample.bytes,sample.digest,ctx)
function mutate(f){const a=state.clone();f(a);return a}
reject('tamper',()=>restore(sample.bytes.subarray(1),sample.digest,ctx))
for(let [name,c] of [['same-current-different-future',context(3,tape([0,1,...fixed.slice(2)]),'cold',log)],
 ['offset',context(3,tape(fixed),'cold',Buffer.alloc(0))],['ledger',context(3,tape(fixed),'cold',Buffer.alloc(log.length))],
 ['run',context(3,tape(fixed),'other',log)],['capacity',context(2,tape(fixed),'cold',log)]]){
 reject(name,()=>restore(sample.bytes,sample.digest,c))
}
function rehash(change){
 const x=JSON.parse(sample.bytes);change(x);const b=Buffer.from(JSON.stringify(x));return restore(b,hash(b),ctx)
}
reject('source',()=>rehash(x=>x.identity.engine='0'.repeat(64)))
reject('profile',()=>rehash(x=>x.identity.profile='unmetered'))
reject('extra',()=>rehash(x=>x.other=0))
reject('padding',()=>rehash(x=>{const b=Buffer.from(x.state,'base64');b[b.length-1]|=128;x.state=b.toString('base64')}))
for(let [name,f] of [['scratch',a=>a.write(617,1,1n)],['input',a=>sg(a,'input_scalar',7)],['credit-low',a=>sg(a,'work_remaining',1)],['credit-high',a=>sg(a,'work_remaining',53248)],['future',a=>ss(a,0,'child',handle(1,7))],['pc',a=>ss(a,0,'pc',11)]]){
 reject(name,()=>seal(mutate(f),ctx))
}
const counterfeit=mutate(a=>ss(a,0,'p1',43))
seal(counterfeit,ctx)
reject('valid-bits-wrong-history',()=>prefix(counterfeit,fresh(3),ctx))
const temp=fs.mkdtempSync(path.join(os.tmpdir(),'d04-resume-'))
try{
 report.cold=0
 for(let i of [0,1,4,7,10,13,16]){
  const s=saved[i],file=path.join(temp,'checkpoint.json')
  fs.writeFileSync(file,s.bytes,{flush:true})
  const got=JSON.parse(execFileSync(process.execPath,[__filename,'child',file,s.digest,...(lastMode?['--last-use']:[])],{encoding:'utf8'}))
  const a=restore(s.bytes,s.digest,ctx),receipt=advance(a,ctx)
  A.deepEqual(got,{receipt,post:seal(a,ctx).digest});report.cold++
 }
}finally{fs.rmSync(temp,{recursive:true,force:true})}
if(process.argv.includes('--delta'))console.log(JSON.stringify(saved.map(x=>JSON.parse(x.bytes))))
else console.log(JSON.stringify(report,null,2))
