'use strict'
const A=require('node:assert/strict'),{execFileSync}=require('node:child_process')
const {commit}=require('./d04_latch'),old=require('./d04_last_use'),r=require('./d04_resume'),api=require('./d04_latch_resume')
const {B,N,Words,ss,sg,sf,gf,G,handle,cell,free,put}=require('./d04_composition'),{encode}=require('./d04_aligned')
const report={engine:api.engine,sources:api.sources,units:0,credits:0,damage:[0,0],interrupt:0,short:0,
 phases:Array.from({length:7},()=>({n:0,max:0,minSlack:Infinity,ordinary:0,split:0,load:0,store:0,dynamic:0})),capacities:0,ticks:[],frames:0,edges:0}
const samples=new Map()
function trial(a,ext,extra=false){
 const x=encode(a),y=encode(a),events=[],p=Number(gf(a,'phase')),row=report.phases[p]
 const u=old.commit(x,ext),v=commit(y,ext,{observe:e=>events.push(e)})
 A.deepEqual(x.w,y.w);A.equal(y.w[31],0n)
 for(const f of ['cost','cap','used','peak','stores','tails','expiry','entry','tailActions'])A.equal(u[f],v[f],f)
 A.equal(v.ordinary,events.length);A(v.loadPeak<=32&&v.storePeak<=32&&v.cost<=v.cap)
 if(!extra){
  report.units++;report.credits+=v.cost
  row.n++;row.max=Math.max(row.max,v.cost);row.minSlack=Math.min(row.minSlack,v.cap-v.cost)
  row.ordinary+=v.ordinary;row.split+=v.splits;row.dynamic+=v.stores
  row.load=Math.max(row.load,v.loadPeak);row.store=Math.max(row.store,v.storePeak)
 }
 const b=encode(a),before=b.w.slice()
 function fail(opts,re){
  A.throws(()=>commit(b,ext,opts),re);A.deepEqual(b.w,before)
 }
 if(v.ordinary){
  const clean=encode(a)
  A.deepEqual(commit(clean,ext),v);A.deepEqual(clean.w,y.w)
  for(const damage of [29,30]){fail({damage},/latch mismatch/);report.damage[damage-29]++}
  for(const e of events){
   A.equal(e.end-e.begin,e.split?2:1)
   for(let i=e.begin-1;i<=e.end;i++){fail({interrupt:i},/interrupt/);report.interrupt++}
  }
 }
 const key=p+'-'+v.expiry
 if(!samples.has(key)||samples.get(key).v.puts<v.puts)samples.set(key,{fail,v})
 return v
}
const inherited=require("./verify_d04_transaction")((a,ext)=>trial(a,ext))
 report.history=inherited.history;report.isaBound=inherited.bound
A.equal(report.units,3262)
function pair(){
 const a=new Words(B+2*N)
 for(let i=0;i<2;i++)ss(a,i,'slot_epoch',1)
 ss(a,0,'status',2);ss(a,1,'status',1)
 ss(a,0,'child',handle(1,1));ss(a,1,'parent',handle(0,1))
 for(const [i,k] of [[0,48],[0,49],[1,48]])a.write(cell(i,k),2,1n)
 return a
}
const z=pair()
sg(z,'tick_cursor',40000);sg(z,'phase',3);sg(z,'work_remaining',25000)
put(z,...G.active_mask,1n);put(z,...G.occupied_at_start_mask,3n)
const cascade=trial(z,{},true);A.equal(cascade.ordinary,14)
report.cascade=cascade
for(const {fail,v} of samples.values()){
 const cuts=new Set([1,2,3,Math.floor(v.puts/2),v.puts-1,v.puts])
 for(const interrupt of cuts){fail({interrupt},/interrupt/);report.interrupt++}
 fail({limit:v.cost-1},/cap/);report.short++
}
for(let C=1;C<=243;C++){
 const W=4096+16384*C,bound=2048+C*(32+2048+512+6144+1024+16*C)
 A(bound<=W);report.capacities++
 if(C===243)report.largest={C,W,bound,remaining:W-bound}
}
const m=require('./D04_RESUME_FIXTURE.json'),args=[3,r.tape(m.input21),'cold',Buffer.from(m.observer)]
const legacy=r.context(...args),c=api.context(...args)
const frames=JSON.parse(execFileSync('python',['-B','-c','import replay_d04_fixture as f,json;print(json.dumps(f.load_frames()))'],{cwd:__dirname,encoding:'utf8'}))
let session,sum=0,edges=0
report.digests=[]
for(const [i,raw] of frames.entries()){
 const original=Buffer.from(raw),x=r.restore(original,m.packetSHA256[i],legacy)
 const s=r.seal(x,c)
 if(!session)session=api.session(s.bytes,s.digest,c)
 else{A.equal(session.seal().digest,s.digest);report.edges++}
 const anchor=session.anchor()
 session=api.session(anchor.bytes,anchor.digest,c)
 A.throws(()=>session.restore(original,m.packetSHA256[i]))
 session.restore(s.bytes,s.digest);report.frames++;report.digests.push(s.digest)
 const v=session.advance(),u=r.advance(x,legacy)
 A.equal(v.cost,u.cost);A.equal(session.seal().digest,r.seal(x,c).digest)
 sum+=v.cost;edges++
 if(!gf(x,'phase')){
  A.equal(edges,17);A(sum<=4096+16384*3);report.ticks.push(sum);sum=edges=0
 }
}
A.deepEqual([report.frames,report.edges,report.ticks.length],[69,68,4])
const end=session.seal()
A.equal(gf(r.restore(end.bytes,end.digest,c),'terminal'),2n)
A.throws(()=>session.advance(),/terminal/)
A.equal(session.seal().digest,end.digest);report.terminal=2
const cc=api.context(2,r.tape([0x110000]),'mask'),first=r.seal(encode(pair()),cc)
const run=api.session(first.bytes,first.digest,cc)
for(let k=0;k<9;k++)run.advance()
report.rejected=[]
for(let i=0;i<2;i++){
 const s=run.seal(),x=r.restore(s.bytes,s.digest,cc)
 x.write(G.active_mask[0]+1,1,1n)
 const bad=r.seal(x,cc)
 A.throws(()=>run.restore(bad.bytes,bad.digest),i?/prefix mismatch/:/pending active/)
 A.equal(run.seal().digest,s.digest);report.rejected.push(i)
 run.advance()
}
const post=run.seal(),child=r.restore(post.bytes,post.digest,cc)
A.deepEqual(['status','pc','p0'].map(f=>Number(sf(child,1,f))),[2,0,0])
run.advance();A.throws(()=>run.restore(post.bytes,post.digest),/wrong tick/)
for(const dense of [false,true]){
const big=new Words(B+243*N)
for(let i=0;i<243;i++)free(big,i,0)
for(let i=dense?0:242;i<243;i++){
ss(big,i,'slot_epoch',1);ss(big,i,'status',2)
for(let k=0;k<92;k++)big.write(cell(i,k),2,0n)
}
const hi=encode(big),lo=hi.clone(),ext={length:1n,word:0x10ffffn}
const full=report[dense?'dense':'sparse']={cost:0,units:0,ordinary:0,byPhase:Array(7).fill(0)}
require('./d04_transaction').Q(hi)
do{
 const p=Number(gf(hi,"phase"))
 const u=commit(hi,ext),v=old.commit(lo,ext)
 A.equal(u.cost,v.cost);A.deepEqual(hi.w,lo.w)
 full.byPhase[p]+=u.cost;full.cost+=u.cost;full.units++;full.ordinary+=u.ordinary
 A(full.units<=1217)
}while(gf(hi,'phase')!==0n)
require('./d04_transaction').Q(hi)
A.equal(full.units,1217);A.equal(gf(hi,'tick_cursor'),1n)
A.equal(gf(hi,'work_remaining'),0n);A(full.cost<=report.largest.bound)
A.equal(full.ordinary,48*(dense?243:1))
}
console.log(JSON.stringify(report,null,2))
