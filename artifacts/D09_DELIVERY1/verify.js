'use strict'
const A=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),z=require('node:zlib')
const assembly=require('../../engineering/d09/assembly'),api=require('../../design/d04_word_journal'),r=require('../../design/d04_resume')
const D=path.resolve(__dirname,'../../design'),read=f=>fs.readFileSync(path.join(D,f))
const base=fs.mkdtempSync(path.join(process.cwd(),'.delivery1-'))
const out={origin:assembly.origin(),negative:[],cuts:[],phases:{},units:0,bytes:0,cost:0,actions:0,peak:0,duplicates:0}
A.equal(out.origin.unitsAllowed,0)
function reject(label,fn,code){
 A.throws(fn,e=>e.code===code);out.negative.push(label)
}
for(const [name,hash,length] of [
 ['d04_word_arms.jsonl.gz','ec63ca2c9f589c02ebf6fdb9fce33d921c14f628ea9e1807264532a7cc9ec7b1',11],
 ['version_edges/d04_version_probes.jsonl.gz','75dcbdefe52042375b10c14b076f8d8f93596e554a066d96d2d14cefa02c8fe4',40001]]){
 const raw=z.gunzipSync(read(name));A.equal(r.hash(raw),hash)
 for(const line of raw.toString().trim().split('\n')){
  const {root,digest}=JSON.parse(line)
  reject(root.identity.run,()=>assembly.inspect(Buffer.from(JSON.stringify(root)),digest,Array(length).fill(0x110000)),'INVALID_STATE')
 }
}
const raw=z.gunzipSync(read('d04_word_dense.jsonl.gz')),meta=require('../../design/verified_d04_word_capacity.json')
A.equal(r.hash(raw),meta.archive.sha256)
const lines=raw.toString().trimEnd().split('\n')
const root=Buffer.from(lines.shift()),c=api.context(243,[0x10ffff],'dense-word')
const wrong=Buffer.from(root);wrong[0]^=1
reject('changed root',()=>assembly.inspect(wrong,meta.root,[0x10ffff]),'BAD_IDENTITY')
reject('wrong tape',()=>assembly.inspect(root,meta.root,[0]),'BAD_IDENTITY')
reject('low budget',()=>assembly.configureDense(path.join(base,'low'),{budget:1}),'RESOURCE_LIMIT')
for(const stage of ['micro','computed','partial','synced','linked','durable','validated']){
 const dir=path.join(base,stage)
 const m=assembly.configureDense(dir,{inject:s=>{if(s===stage)throw Error('cut '+s)}})
 A.throws(()=>m.advance(1,meta.root),e=>e.message==='cut '+stage)
 A.equal(m.head().stopped,true);A.equal(m.head().index,0)
 A.deepEqual(fs.readdirSync(path.join(dir,'units')),[])
 A.throws(()=>m.advance(1,meta.root),{code:'RECOVERY_REQUIRED'})
 out.cuts.push(stage)
}
const main=path.join(base,'main'),m=assembly.configureDense(main)
const plain=api.session(root,meta.root,c)
reject('gap',()=>m.advance(2,meta.root),'BAD_SEQUENCE')
reject('wrong before',()=>m.advance(1,'bad'),'STALE_TOKEN')
for(let i=1;i<=lines.length;i++){
 const prev=m.head().digest,rec=m.advance(i,prev)
 const b=fs.readFileSync(path.join(main,'units',api.file(i)))
 A(b.equals(Buffer.from(lines[i-1]+'\n')))
 A.equal(rec.digest,r.hash(b))
 const x=rec.row,expect=plain.advance(),post=plain.seal()
 A.deepEqual(x.receipt,expect);A.equal(x.after,post.digest)
 A(post.bytes.equals(Buffer.from(JSON.stringify(x.state))))
 if(i===1){
  reject('missing confirm',()=>m.advance(2,rec.digest),'UNCONFIRMED')
  reject('wrong digest',()=>m.acceptFixture(1,'bad'),'BAD_IDENTITY')
  A.equal(m.head().confirmedFixtureIndex,0)
 }
 const a=m.acceptFixture(i,rec.digest)
 A.deepEqual(m.advance(i,prev),rec);A.deepEqual(m.acceptFixture(i,rec.digest),a);out.duplicates++
 const p=out.phases[x.phase]??={units:0,cost:0,actions:0,last:''}
 p.units++;p.cost+=expect.cost;p.actions+=expect.actions;p.last=rec.digest
 out.units++;out.bytes+=b.length;out.cost+=expect.cost;out.actions+=expect.actions;out.peak=Math.max(out.peak,expect.peak)
}
out.head=m.head()
for(const k of ['cost','actions','units','peak'])A.equal(out[k],meta[k])
for(const k of ['index','digest','state'])A.equal(out.head[k],meta.head[k])
A.equal(out.head.confirmedFixtureIndex,1217)
reject('past window',()=>m.advance(1218,out.head.digest),'BAD_SEQUENCE')
const prior=m.advance(1,meta.root)
A.equal(prior.digest,r.hash(Buffer.from(lines[0]+'\n')));A.deepEqual(m.head(),out.head)
out.archiveSHA256=r.hash(raw)
const csv=['phase,units,cost,actions,last_digest',...Object.entries(out.phases).map(([k,v])=>[k,v.units,v.cost,v.actions,v.last].join(','))].join('\n')+'\n'
fs.writeFileSync(path.join(__dirname,'phases.csv'),csv)
fs.rmSync(base,{recursive:true})
console.log(JSON.stringify(out,null,2))
