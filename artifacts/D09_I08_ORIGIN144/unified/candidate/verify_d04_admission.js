'use strict'
const A=require('node:assert/strict'),r=require('./d04_resume'),last=require('./d04_last_resume')
const {B,N,Words,ss,sg,sf,gf,G,handle,cell,free}=require('./d04_composition'),{encode}=require('./d04_aligned')
const {screen,admit}=require('./d04_admission')
const out={engine:last.engine,capacities:0,negative:[],witness:[],frames:0,edges:0}
A.equal(last.engine,'b6541ddbf839899082c06e54c946b3f49b86cf901ba4caa681bf66f28d0628a2')
const ctx=C=>last.context(C,r.tape([0x110000]),'mask')
const c=ctx(2),a=encode(new Words(B+2*N))
for(let j=0;j<2;j++)ss(a,j,'slot_epoch',1)
ss(a,0,'status',2);ss(a,1,'status',1)
ss(a,0,'child',handle(1,1));ss(a,1,'parent',handle(0,1))
for(let [i,k] of [[0,48],[0,49],[1,48]])a.write(cell(i,k),2,1n)
const anchor=last.seal(a,c)
function step(x,n){for(let k=0;k<n;k++)last.advance(x,c);return x}
function reject(name,fn,re){A.throws(fn,re);out.negative.push(name)}
function change(x,name,edit){
 const y=x.clone();edit(y);reject(name,()=>screen(y,c));return y
}
change(a,'future',x=>ss(x,1,'born_tick',1))
change(a,'owner',x=>ss(x,1,'parent',0))
change(a,'free residue',x=>ss(x,0,'status',0))
change(a,'dirty scratch',x=>x.write(G.scratch[0],1,1n))
step(a,9);A.equal(gf(a,'phase'),5n)
change(a,'credit',x=>sg(x,'work_remaining',1))
change(a,'token',x=>sg(x,'input_scalar',0))
change(a,'terminal',x=>sg(x,'terminal',1))
for(let k=0;k<2;k++){
 const good=step(a.clone(),k),bad=good.clone()
 bad.write(G.active_mask[0]+1,1,1n)
 const s=last.seal(good,c),b=last.seal(bad,c)
 A.equal(s.bytes.length,b.bytes.length)
 A.deepEqual(admit(s,anchor,c).w,good.w)
 reject('old digest '+k,()=>last.restore(b.bytes,s.digest,c),/manifest/)
 const restored=last.restore(b.bytes,b.digest,c)
 if(!k)reject('pending active',()=>screen(bad,c),/pending active/)
 else screen(bad,c)
 reject('prefix '+k,()=>last.prefix(restored,last.restore(anchor.bytes,anchor.digest,c),c),/prefix mismatch/)
 reject('admission '+k,()=>admit(b,anchor,c))
 const observe=x=>{
  step(x,2-k);A.equal(gf(x,'phase'),6n)
  return ['status','pc','p0'].map(f=>Number(sf(x,1,f)))
 }
 const pair=[observe(good),observe(restored)]
 A.deepEqual(pair,[[2,0,0],[2,1,1]])
 out.witness.push({cursor:k,correct:s.digest,resealed:b.digest,localPass:Boolean(k),pair})
}
const timed=last.context(2,r.tape(Array(40001).fill(0x110000)),'age')
const aged=last.restore(anchor.bytes,anchor.digest,c)
sg(aged,'tick_cursor',40000)
const origin=last.seal(aged,timed)
for(let k=0;k<7;k++)last.advance(aged,timed)
A.equal(gf(aged,'phase'),4n)
A.deepEqual([0,1].map(i=>sf(aged,i,'status')),[0n,0n])
admit(last.seal(aged,timed),origin,timed)
const expired=a.clone();sg(expired,'tick_cursor',40000)
r.check(expired,timed)
reject('expired survivor',()=>screen(expired,timed),/expired survivor/)
for(let C=1;C<=243;C++){
 const x=encode(new Words(B+N*C)),cc=ctx(C)
 for(let i=0;i<C;i++)free(x,i,0)
 const first=last.seal(x,cc)
 last.advance(x,cc)
 const next=last.seal(x,cc)
 A.deepEqual(admit(next,first,cc).w,x.w)
 out.capacities++
}
const m=require('./D04_RESUME_FIXTURE.json'),args=[3,r.tape(m.input21),'cold',Buffer.from(m.observer)]
const legacy=r.context(...args),cc=last.context(...args)
const frames=JSON.parse(require('node:child_process').execFileSync('python',['-B','-c','import replay_d04_fixture as f,json;print(json.dumps(f.load_frames()))'],{cwd:__dirname,encoding:'utf8'}))
let root,next
for(const [i,raw] of frames.entries()){
 const x=r.restore(Buffer.from(raw),m.packetSHA256[i],legacy),packet=last.seal(x,cc)
 if(next){A.equal(next.digest,packet.digest);out.edges++}
 if(!gf(x,'phase'))root=next??packet
 const y=admit(packet,root,cc);A.deepEqual(x.w,y.w);out.frames++
 last.advance(y,cc);next=last.seal(y,cc)
}
A.equal(gf(admit(next,root,cc),'terminal'),2n);out.terminal=2
A.deepEqual([out.frames,out.edges],[69,68])
console.log(JSON.stringify(out,null,2))
