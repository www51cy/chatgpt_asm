'use strict'
const A=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),z=require('node:zlib')
const r=require('./d04_resume'),api=require('./d04_word_journal'),{B,N,Words,ss,gf}=require('./d04_composition'),{encode}=require('./d04_aligned')
const C=243,c=api.context(C,[0x10ffff],'dense-word'),a=encode(new Words(B+N*C))
for(let i=0;i<C;i++){ss(a,i,'slot_epoch',1);ss(a,i,'status',2)}
const root=r.seal(a,c),direct=api.session(root.bytes,root.digest,c)
const dir=fs.mkdtempSync(path.join(process.cwd(),'.dense-')),j=api.open(dir,root,c)
const out={engine:api.engine,format:api.format,root:root.digest,units:0,cost:0,actions:0,peak:0,events:{},byPhase:Array(7).fill(0),checkpoints:[]}
const contents=[Buffer.concat([root.bytes,Buffer.from('\n')])]
let checkpoint
for(let n=1;n<=1217;n++){
 const v=direct.advance(),s=direct.seal(),ack=j.advance(n)
 const bytes=fs.readFileSync(path.join(dir,api.file(n))),row=JSON.parse(bytes)
 A.equal(ack.digest,r.hash(bytes));A.equal(row.after,s.digest);A.deepEqual(v,row.receipt)
 contents.push(bytes)
 out.units++;out.cost+=v.cost;out.actions+=v.actions;out.peak=Math.max(v.peak,out.peak)
 out.byPhase[['ADMIT','SNAPSHOT','INPUT','AGE','GATE','ISA','FINISH'].indexOf(row.phase)]+=v.cost
 for(const e of row.events)out.events[e.op]=(out.events[e.op]||0)+1
 if([1,244,487,730,973,1216,1217].includes(n)){
  out.checkpoints.push(ack)
  if(n===973)checkpoint=ack
 }
}
const baseline=require('./verified_d04_word.json').full.find(x=>x.dense)
A.deepEqual([out.cost,out.actions],[baseline.cost,baseline.actions])
A.equal(out.events.INPUT,243);A.equal(out.events.FETCH,243)
const restarted=api.open(dir,root,c,checkpoint)
A.deepEqual(restarted.head(),j.head())
const last=restarted.checkpoint(),end=r.restore(last.bytes,last.digest,c)
A.equal(gf(end,'phase'),0n);A.equal(gf(end,'tick_cursor'),1n);A.equal(gf(end,'work_remaining'),0n)
A.deepEqual(restarted.advance(974),{index:974,digest:r.hash(contents[974])})
out.head=restarted.head()
const raw=Buffer.concat(contents),zip=z.gzipSync(raw,{level:9})
A(z.gunzipSync(zip).equals(raw));out.archive={bytes:raw.length,sha256:r.hash(raw),compressed:zip.length}
fs.writeFileSync(path.join(__dirname,'d04_word_dense.jsonl.gz'),zip)
fs.rmSync(dir,{recursive:true})
console.log(JSON.stringify(out,null,2))
