'use strict'
const A=require('node:assert/strict'),fs=require('node:fs'),z=require('node:zlib'),path=require('node:path')
const {rom,entry,P,L}=require('./d04_word_rom'),{commit,bounds,caps}=require('./d04_word')
const old=require('./d04_latch'),r=require('./d04_resume'),api=require('./d04_latch_resume')
const {encode}=require('./d04_aligned'),{B,N,Words,cell,G,sf,ss,gf,sg,free,put,handle}=require('./d04_composition')
const {screen}=require('./d04_admission')
const report={engine:api.engine,entry,length:rom.length,bounds,phases:entry.map(()=>({n:0,cost:0,peak:0,total:0})),coverage:[],arms:0}
const seen=new Set(),visit=(ip,c)=>seen.add(ip)
function compare(a,ext,record=false){
 const p=Number(gf(a,'phase')),b=a.clone()
 const u=old.commit(b,ext),v=commit(a,ext,{visit})
 A.equal(v.cost,u.cost,'cost phase '+p)
 const i=b.w.findIndex((x,i)=>x!==a.w[i])
 if(i>=0)throw Error('word '+i+' phase '+p+' slot '+gf(b,'slot_cursor')+' want '+b.w[i]+' got '+a.w[i])
 if(record){const s=report.phases[p];s.n++;s.cost+=v.cost;s.total+=v.actions;s.peak=Math.max(s.peak,v.peak)}
 return v
}
const inherited=require('./verify_d04_transaction')((a,ext)=>compare(encode(a),ext,true))
const {invariant,advance}=require('./d04_word_guard')
report.static=require('./d04_word_static')()
report.history=inherited.history
const read=f=>fs.readFileSync(path.join(__dirname,f))
const sources={...api.sources}
for(const f of ['d04_word.js','d04_word_rom.js','d04_word_guard.js'])sources[f]=r.hash(read(f))
report.sources=sources;report.candidate=r.hash(JSON.stringify(sources))
const micro=require('./verify_d04_microprogram').verifyMicro(require('./D04_MICROPROGRAM_CONTRACT.json'),require('./D04_ARCHITECTURE_CONTRACT.json'))
report.ssa=[micro.input_microinstructions,micro.allocated_words,micro.max_intermediate]
const raw=z.gunzipSync(read('d04_journal_arms.jsonl.gz'))
A.equal(r.hash(raw),require('./verified_d04_journal.json').archive.sha256)
report.archived=0;report.aborts=0
for(const line of raw.toString().trim().split('\n')){
 const {root,digest,packets}=JSON.parse(line)
 const c=api.context(3,r.tape(Array(11).fill(0x110000)),root.identity.run)
 const a=r.restore(Buffer.from(JSON.stringify(root)),digest,c)
 for(const row of packets){
  A.equal(r.seal(a,c).digest,row.before)
  const b=a.clone(),v=advance(a,c)
  A.equal(r.seal(a,c).digest,row.after);A.equal(v.cost,row.receipt.cost)
  if(!report.arms&&row.index<=17){
   for(const interrupt of new Set([1,Math.ceil(v.cost/2),v.cost])){
    const before=b.w.slice()
    A.throws(()=>commit(b,{length:11n,word:0x110000n},{interrupt}),/interrupt/)
    A.deepEqual(before,b.w);report.aborts++
   }
  }
  report.archived++
 }
 report.arms++
}
function pair(){
 const a=encode(new Words(B+2*N))
 for(let i=0;i<2;i++)ss(a,i,'slot_epoch',1)
 ss(a,0,'status',2);ss(a,1,'status',1)
 ss(a,0,'child',handle(1,1));ss(a,1,'parent',handle(0,1))
 a.write(cell(0,48),2,1n);a.write(cell(0,49),2,1n)
 return a
}
const ctx=api.context(2,r.tape([0x110000]),'witness')
const start=pair(),good=start.clone()
for(let i=0;i<9;i++)advance(good,ctx)
A.equal(gf(good,'phase'),5n)
const bad=good.clone()
bad.write(G.occupied_at_start_mask[0]+1,1,0n)
screen(bad,ctx)
const fake=r.seal(bad,ctx),anchor=r.seal(start,ctx)
A.throws(()=>api.session(anchor.bytes,anchor.digest,ctx).restore(fake.bytes,fake.digest),/prefix mismatch/)
A.throws(()=>invariant(bad,ctx),/before owner turn/)
const first=good.clone()
advance(good,ctx)
compare(bad,{length:1n,word:0x110000n})
A.equal(sf(bad,1,'status'),2n)
A.throws(()=>screen(bad,ctx),/allocation and seal/)
report.witness={bit:G.occupied_at_start_mask[0]+1,before:r.pack(first),flipped:JSON.parse(fake.bytes).state,after:r.pack(bad),legitimate:r.pack(good)}
// All owner, child and cursor placements in C=3 with one variable pending identity.
report.projection={accepted:0,rejected:0,oldFailures:0}
for(let owner=0;owner<3;owner++)for(let child=0;child<3;child++)if(owner!==child)
for(const occupied of [0,1])for(let j=0;j<3;j++)for(let code=0;code<81;code++)for(const hole of [0,1]){
 const a=encode(new Words(B+3*N)),c=api.context(3,r.tape([0x110000]),'projection')
 for(let i=0;i<3;i++){
  ss(a,i,'slot_epoch',1);ss(a,i,'status',i===child?1:2)
  a.write(G.occupied_at_start_mask[0]+i,1,BigInt(i===child?occupied:1))
  a.write(G.active_mask[0]+i,1,BigInt(i!==child))
 }
 ss(a,owner,'child',handle(child,1));ss(a,child,'parent',handle(owner,1))
 if(hole)a.write(cell(child,91),2,3n)
 for(let k=0;k<4;k++)a.write(cell(owner,48+k),2,BigInt(code.toString(3).padStart(4,'0')[k]))
 sg(a,'slot_cursor',j);sg(a,'phase',5);sg(a,'input_scalar',0x110000);sg(a,'work_remaining',20000)
 screen(a,c)
 if(!occupied&&owner>=j){
  A.throws(()=>invariant(a,c),/before owner turn/);report.projection.rejected++
  compare(a,{length:1n,word:0x110000n})
  try{screen(a,c)}catch(e){A.match(e.message,/allocation and seal/);report.projection.oldFailures++}
 }else{
  invariant(a,c);compare(a,{length:1n,word:0x110000n});invariant(a,c);report.projection.accepted++
 }
}
A.equal(report.projection.oldFailures,54)
report.age=[]
for(const [i,j] of [[0,1],[1,0],[0,242],[242,0]]){
 const C=Math.max(i,j)+1,a=encode(new Words(B+N*C))
 for(let k=0;k<C;k++)free(a,k,0)
 for(const k of [i,j]){ss(a,k,'slot_epoch',1);ss(a,k,'status',k===i?2:1)}
 for(let k=0;k<92;k++)a.write(cell(i,k),2,0n)
 ss(a,i,'child',handle(j,1));ss(a,j,'parent',handle(i,1))
 sg(a,'tick_cursor',40000);sg(a,'phase',3);sg(a,'slot_cursor',i)
 ss(a,j,'born_tick',1);sg(a,'input_scalar',0x110000);sg(a,'work_remaining',4096+16384*C-3000)
 for(const k of [i,j])a.write(G.occupied_at_start_mask[0]+k,1,1n)
 a.write(G.active_mask[0]+i,1,1n)
 const c=api.context(C,r.tape(Array(40001).fill(0x110000)),'age')
 invariant(a,c);report.age.push(compare(a,{length:40001n,word:0x110000n}).cost);invariant(a,c)
 A(!sf(a,i,'status')&&!sf(a,j,'status'))
}
report.full=[]
for(const dense of [false,true]){
 const a=encode(new Words(B+N*243)),c=api.context(243,r.tape([0x10ffff]),'max')
 for(let i=0;i<243;i++)if(dense||i===242){ss(a,i,'slot_epoch',1);ss(a,i,'status',2)}else free(a,i,0)
 let cost=0,actions=0
 invariant(a,c)
 for(let n=0;n<1217;n++){
  const v=compare(a,{length:1n,word:0x10ffffn});cost+=v.cost;actions+=v.actions
 }
 invariant(a,c);A.equal(gf(a,'phase'),0n);A.equal(gf(a,'tick_cursor'),1n)
 A.equal(cost,dense?1633025:49697);report.full.push({dense,cost,actions})
}
// D's ISA inputs with sufficient prefix and suffix credit for screen.
function isaFixture(code,pc,s){let a=new Words(B+3*N);for(let i=0;i<3;i++)free(a,i,s===4&&i===2?4294967295:0);
for(let i of [0,1]){ss(a,i,"slot_epoch",1);ss(a,i,"status",i===0?2:s===0?1:s===2?3:2);for(let k=0;k<92;k++)a.write(cell(i,k),2,BigInt((k+i+s)%3));}
ss(a,0,"pc",pc);ss(a,0,"p0",42);ss(a,0,"p1",43);ss(a,0,"r0",s%4);ss(a,0,"r1",(s+1)%4);ss(a,0,"child",s===3?0:handle(1,1));ss(a,1,"parent",handle(0,1));if(s===2)ss(a,1,"fault",1);if(s===0&&pc%2===0)a.write(cell(1,91),2,3n);
for(let k=14;k<19;k++)a.write(cell(0,k),2,0n);a.write(cell(0,14),2,BigInt(s%2));const digits=code.toString(3).padStart(4,"0");for(let k=0;k<4;k++)a.write(cell(0,48+pc*4+k),2,BigInt(digits[k]));
sg(a,"phase",5);sg(a,"tick_cursor",100);sg(a,"work_remaining",3000);sg(a,"input_scalar",0x110000);put(a,...G.active_mask,s===0?1n:3n);put(a,...G.occupied_at_start_mask,3n);return a;}

const dctx=api.context(3,r.tape(Array(101).fill(0x110000)),'D-ISA')
report.independentInputs=0
for(let code=0;code<81;code++)for(let pc=0;pc<11;pc++)for(let s=0;s<5;s++){
 const a=encode(isaFixture(code,pc,s));sg(a,'work_remaining',20000)
 invariant(a,dctx);compare(a,{});invariant(a,dctx);report.independentInputs++
}
report.boundaries=[]
for(const [words,t] of [[[],0n],[[0xd800],0n],[[0x1fffff],0n],[[],(1n<<64n)-1n],[[0],0n],[[0x110000],0n]]){
 const a=pair(),c=api.context(2,r.tape(words),'boundary')
 sg(a,'tick_cursor',t);invariant(a,c)
 compare(a,{length:c.t.length,word:c.t.at(t)});invariant(a,c)
 report.boundaries.push(Number(gf(a,'terminal')))
}
A.deepEqual(report.boundaries,[1,2,2,3,0,0])
report.coverage=entry.map((i,p)=>rom.slice(i,entry[p+1]).filter((x,k)=>seen.has(k+i)).length)
A.equal(seen.size,rom.length)
A.equal(report.archived,935)
A.equal(report.phases.reduce((s,x)=>s+x.n,0),3262)
console.log(JSON.stringify(report,null,2))
