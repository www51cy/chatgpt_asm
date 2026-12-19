'use strict'
const A=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path'),z=require('node:zlib')
const {spawnSync,execFileSync}=require('node:child_process'),r=require('./d04_resume'),api=require('./d04_word_journal')
const {B,N,Words,ss,sg,sf,gf,cell,handle,free}=require('./d04_composition'),{encode}=require('./d04_aligned')
const {file,open,format}=api
const engine=api.engine
A.equal(engine,require('./verified_d04_word.json').candidate)
function arm(x=2,y=1,complete=true){
let a=new Words(B+3*N);for(let i=0;i<3;i++)free(a,i,0);ss(a,0,"slot_epoch",1);ss(a,0,"status",2);ss(a,0,"r0",2);ss(a,0,"r1",1);ss(a,0,"p0",68);ss(a,0,"p1",63);ss(a,0,"child",handle(1,1));for(let k=0;k<92;k++)a.write(cell(0,k),2,0n);
for(let [i,w] of ["0200","0210","0122","0100","0202","1100","1200"].entries())for(let k=0;k<4;k++)a.write(cell(0,48+i*4+k),2,BigInt(w[k]));
ss(a,1,"slot_epoch",1);ss(a,1,"status",1);ss(a,1,"parent",handle(0,1));for(let k=0;k<92;k++)a.write(cell(1,k),2,k===63||k===68||(!complete&&k===91)?3n:0n);for(let [k,v] of [[48,2],[49,2],[50,0],[51,2],[60,1]])a.write(cell(1,k),2,BigInt(v));
 ss(a,0,'r0',x);ss(a,0,'r1',y);ss(a,1,'r0',1)
 for(let k=0;k<4;k++)a.write(cell(1,72+k),2,BigInt('0200'[k]))
 const c=api.context(3,Array(11).fill(0x110000),'delivery-'+[x,y,+complete].join(''))
 const root=r.seal(encode(a),c)
 return {c,root}
}
if(process.argv[2]==='crash'){
 const {c,root}=arm()
 const [, , ,dir,index,stage]=process.argv
 open(dir,root,c,JSON.parse(process.argv[6])).advance(+index,s=>{if(s===stage)process.kill(process.pid,'SIGKILL')})
 throw Error('missing cut')
}
const previous=z.gunzipSync(fs.readFileSync(path.join(__dirname,'d04_journal_arms.jsonl.gz')))
A.equal(r.hash(previous),require('./verified_d04_journal.json').archive.sha256)
const old=previous.toString().trim().split('\n').map(JSON.parse)
const report={oldArchive:r.hash(previous),engine,format,arms:[],rejected:[],cuts:[],events:{},compared:0}
const base=fs.mkdtempSync(path.join(process.cwd(),'.asm-test-')),mkdir=s=>fs.mkdtempSync(path.join(base,s))
const golden=mkdir('gold'),rows=[],archive=[]
function test(x,y,complete){
 const {c,root}=arm(x,y,complete),direct=api.session(root.bytes,root.digest,c)
 const main=x===2&&y===1&&complete,dir=main?golden:mkdir('other'),j=open(dir,root,c)
 const ref=old[archive.length]
 A.equal(ref.root.state,JSON.parse(root.bytes).state)
 let data=[],packets=[]
 for(let i=1;i<=187;i++){
  const receipt=direct.advance(),s=direct.seal(),ack=j.advance(i)
  const bytes=fs.readFileSync(path.join(dir,file(i))),row=JSON.parse(bytes)
  A.equal(r.hash(bytes),ack.digest);A.equal(row.after,s.digest);A.deepEqual(row.receipt,receipt)
  const prior=ref.packets[i-1]
  A.equal(prior.state.state,row.state.state);A.deepEqual(row.events,prior.events)
  A.equal(row.receipt.cost,prior.receipt.cost)
  A.notEqual(row.after,prior.after)
  A.equal(j.checkpoint().digest,s.digest)
  report.compared++
  packets.push(row)
  for(const e of row.events){
   data.push({tick:+row.tick,...e});report.events[e.op]=(report.events[e.op]||0)+1
  }
  if(main)rows.push(row)
 }
 const end=direct.seal(),b=r.restore(end.bytes,end.digest,c)
 A.equal(gf(b,'tick_cursor'),11n)
 const output=data.filter(e=>e.op==='WRITE'&&e.from[0]===1)
 const fetch=data.filter(e=>e.op==='FETCH'&&e.actor[0]===1).map(e=>[e.tick,e.pc,e.word,e.name])
 const summary={x,y,complete,output,fetch,head:j.head()}
 report.arms.push(summary)
 archive.push({root:JSON.parse(root.bytes),digest:root.digest,packets})
 if(complete){
  A.deepEqual(fetch.map(e=>e.slice(0,2)),[[6,0],[7,3],[8,4],[9,5],[10,6]])
  summary.mix=data.filter(e=>e.op==='WRITE'&&e.to[0]===1).map(e=>[e.tick,e.cell,e.value])
  A.equal(output.length,1)
  const w=output[0];A.deepEqual([w.tick,w.to,w.old],[10,[0,2],3])
  A.equal(sf(b,0,'status'),1n)
 }else{A.equal(fetch.length,0);A.equal(output.length,0);A.equal(sf(b,1,'status'),1n)}
}
for(let x of [2,1])for(let y of [1,0])test(x,y,true)
test(2,1,false)
// Post-observation regression checks. The preregistered joint prediction failed.
report.joint=false
for(const s of report.arms.slice(0,4)){
 A.equal(s.mix[1][2],s.y||s.x)
 A.deepEqual(s.output.map(w=>[w.cell,w.value]),s.x===2?[[0,0]]:[[1,1]])
}
const {root,c}=arm()
report.probes=[]
const gate=require('./d04_v03_origin_evidence.json').gate
for(const mode of ['changed','same','age']){
 const tc=api.context(3,Array(40001).fill(0x110000),mode)
 const a=r.restore(root.bytes,root.digest,c)
 gate.x.forEach((v,k)=>a.write(cell(0,k),2,BigInt(v)))
 a.write(cell(0,76),2,mode==='same'?1n:0n)
 if(mode==='age')sg(a,'tick_cursor',40000)
 const seed=r.seal(a,tc),dir=mkdir('probe'),j=open(dir,seed,tc)
 const direct=api.session(seed.bytes,seed.digest,tc)
 for(let i=1;i<=17;i++){
  direct.advance();j.advance(i);A.equal(direct.seal().digest,j.head().state)
 }
 const q=JSON.parse(fs.readFileSync(path.join(dir,file(mode==='age'?8:11))))
 if(mode==='age')A.deepEqual(q.events.map(e=>[e.op,e.from[0],e.value]),[['AGE',0,0],['AGE',1,0]])
 else A.deepEqual(q.events[0].attempt,{cell:76,old:Number(mode==='same'),value:1,same:mode==='same'})
 report.probes.push(q.events)
}
const oldApi=require('./d04_latch_resume')
const priorContext=oldApi.context(3,r.tape(Array(11).fill(0x110000)),c.identity.run)
const prior=old[0],rawRoot=Buffer.from(JSON.stringify(prior.root))
oldApi.session(rawRoot,prior.digest,priorContext)
A.throws(()=>api.session(rawRoot,prior.digest,c))
A.throws(()=>oldApi.session(root.bytes,root.digest,priorContext))
A.throws(()=>api.session(root.bytes,root.digest,api.context(3,Array(11).fill(0),c.identity.run)))
A.throws(()=>api.session(root.bytes,root.digest,api.context(3,Array(11).fill(0x110000),'other')))
A.throws(()=>api.session(Buffer.from(JSON.stringify(rows[0].state)),rows[0].after,c),/ADMIT/)
report.identityRejected=5
const stages=['micro','computed','partial','written','synced','linked','durable']
const points=[...Array.from({length:17},(_,i)=>i+1),...rows.filter(row=>row.index>17&&row.events.some(e=>['WRITE','READ','ALLOC','SEAL','RELEASE','LOAD'].includes(e.op))).map(row=>row.index)]
function linkPrefix(dir,n){
 for(let i=1;i<=n;i++)fs.linkSync(path.join(golden,file(i)),path.join(dir,file(i)))
}
for(const i of points){
 for(const stage of stages){
  const dir=mkdir('cut');linkPrefix(dir,i-1)
  const trusted=i===1?null:{index:i-1,digest:rows[i-1].prev}
  const child=spawnSync(process.execPath,[__filename,'crash',dir,String(i),stage,JSON.stringify(trusted)])
  A.equal(child.signal,'SIGKILL',String(child.stderr))
  const j=open(dir,root,c,trusted),seen=j.head().index
  A.equal(seen,['linked','durable'].includes(stage)?i:i-1)
  const ack=j.advance(i);A.deepEqual(j.advance(i),ack)
  const end=Math.ceil(i/17)*17
  for(let n=i+1;n<=end;n++)j.advance(n)
  for(let n=i;n<=end;n++)A(fs.readFileSync(path.join(dir,file(n))).equals(fs.readFileSync(path.join(golden,file(n)))))
  const resumed=open(dir,root,c,ack)
  A.equal(resumed.head().state,rows[end-1].after)
  A.equal(resumed.checkpoint().digest,rows[end-1].after)
  report.cuts.push([i,stage,seen,end,resumed.head().digest])
  fs.rmSync(dir,{recursive:true})
 }
}
for(const fault of ['gap','duplicate','reorder','partial','missingEvent','wrongEpoch','lostTail']){
 const dir=mkdir('bad');linkPrefix(dir,17)
 const f=n=>path.join(dir,file(n))
 const row=structuredClone(rows[13])
 if(fault==='lostTail')fs.unlinkSync(f(17))
 else if(fault==='gap')fs.unlinkSync(f(14))
 else if(fault==='duplicate')fs.copyFileSync(f(14),f(18))
 else{
  fs.unlinkSync(f(14))
  if(fault==='reorder')fs.copyFileSync(f(15),f(14))
  if(fault==='partial')fs.writeFileSync(f(14),'{')
  if(fault==='missingEvent'||fault==='wrongEpoch'){
   if(fault==='missingEvent')row.events.pop()
   else row.events.at(-1).to[1]++
   fs.writeFileSync(f(14),JSON.stringify(row)+'\n')
  }
 }
 const ack={index:17,digest:r.hash(fs.readFileSync(path.join(golden,file(17))))}
 if(fault==='lostTail')A.equal(open(dir,root,c).head().index,16)
 A.throws(()=>open(dir,root,c,ack),/sequence gap|receipt mismatch|lost committed prefix|JSON/)
 if(fault!=='lostTail')A.throws(()=>open(dir,root,c),/sequence gap|receipt mismatch/)
 report.rejected.push(fault)
}
const m=require('./D04_RESUME_FIXTURE.json'),args=[3,r.tape(m.input21),'cold',Buffer.from(m.observer)]
const legacy=r.context(...args),cc=api.context(3,m.input21,'cold',Buffer.from(m.observer))
const frames=JSON.parse(execFileSync('python',['-B','-c','import replay_d04_fixture as f,json;print(json.dumps(f.load_frames()))'],{cwd:__dirname,encoding:'utf8'}))
const csv=mkdir('csv')
let first,writer
for(const [i,raw] of frames.entries()){
 const packet=r.seal(r.restore(Buffer.from(raw),m.packetSHA256[i],legacy),cc)
 if(!i){first=packet;writer=open(csv,first,cc)}
 A.equal(writer.head().state,packet.digest)
 writer.advance(i+1)
}
const recovered=open(csv,first,cc)
A.deepEqual(recovered.head(),writer.head())
A.throws(()=>recovered.advance(70),/terminal/)
report.csv=recovered.head()
const acks=rows.map((row,i)=>({index:i+1,digest:r.hash(fs.readFileSync(path.join(golden,file(i+1))))}))
A.deepEqual(open(golden,root,c).head(),report.arms[0].head)
A.throws(()=>open(golden,root,c,{index:1,digest:acks[1].digest}),/lost committed prefix/)
report.suffix=[]
for(const i of [1,13,14,17,82,99,116,151,168,185,187]){
 const j=open(golden,root,c,acks[i-1])
 A.deepEqual(j.head(),report.arms[0].head)
 A.deepEqual(j.advance(1),acks[0]);A.deepEqual(j.advance(i),acks[i-1])
 A.equal(j.checkpoint().digest,rows.at(-1).after)
 report.suffix.push([i,187-i])
}
A.equal(report.cuts.length,175)
A.equal(report.compared,935)
const raw=Buffer.from(archive.map(a=>JSON.stringify(a)).join('\n')+'\n')
report.archive={bytes:raw.length,sha256:r.hash(raw)}
const zip=z.gzipSync(raw,{level:9})
A(z.gunzipSync(zip).equals(raw))
fs.writeFileSync(path.join(__dirname,'d04_word_arms.jsonl.gz'),zip)
fs.rmSync(base,{recursive:true})
console.log(JSON.stringify(report,null,2))
