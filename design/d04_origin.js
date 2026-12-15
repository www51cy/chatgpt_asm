'use strict'
// Offline projection. No historical objects are deserialized into executable classes.
const A=require('node:assert/strict'),fs=require('node:fs'),z=require('node:zlib')
const path=require('node:path'),crypto=require('node:crypto')
const {B,N,Words,ss,free,cell}=require('./d04_composition')
const {encode}=require('./d04_aligned'),r=require('./d04_resume'),api=require('./d04_word_journal')
const file=f=>path.join(__dirname,f)
function build(){
 const e=require('./d04_v03_origin_evidence.json').opening
 const b=fs.readFileSync(file('../'+e.path)),raw=z.gunzipSync(b)
 A.equal(crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex'),e.blob)
 A.equal(r.hash(raw),e.raw_sha256)
 const src=JSON.parse(raw),p=src.payload,q=Object.fromEntries(p.pool_state.items)
 const protocol=require(path.resolve(file('../'+e.path),'../../protocol200.json'))
 A.equal(src.sha256,protocol.opening)
 A.deepEqual([p.last_completed_tick,p.next_tick,p.nodes.length,q.founders,q.capacity,q.ttl,q.budget,q._next_tick,q.input_law],
 [-1,0,1,1,3,40000,68488,0,'widened'])
 const n=Object.fromEntries(p.nodes[0].items),m=n.mem.items
 A.deepEqual([n.uid,n.parent,n.gen,n.born,n.live,n.pc,n.ptr,n.reg,n.child,n.halt,n.fault],[0,-1,0,0,true,0,0,0,-1,false,false])
 A.deepEqual(m,q.initial_state.items.concat(Array(44).fill(0)))
 A(m.length===92&&m.every(v=>[0,1,2].includes(v)))
 A.equal(r.hash(q._input_tape),protocol.tape)
 const w=Array.from(q._input_tape,ch=>ch.codePointAt(0)),t=Buffer.alloc(3*w.length)
 A.equal(w.length,68488)
 const c=api.context(3,w,'D04-origin-200-v1')
 w.forEach((v,i)=>{
  A(v<=0x10ffff&&(v<0xd800||v>0xdfff))
  t.writeUIntLE(v,3*i,3);A.equal(c.t.at(BigInt(i)),BigInt(v))
 })
 A.equal(c.t.sha,r.hash(t))
 const a=encode(new Words(B+3*N))
 ss(a,0,'slot_epoch',1);ss(a,0,'status',2)
 m.forEach((v,k)=>a.write(cell(0,k),2,BigInt(v)))
 free(a,1,0);free(a,2,0)
 const root=r.seal(a,c)
 return {root,c,t,source:e.raw_sha256,utf8:protocol.tape}
}
function accept(bytes,tape,b){
 A.equal(r.hash(tape),b.c.t.sha)
 return api.session(bytes,b.root.digest,b.c)
}
function load(){
 const b=build(),bytes=fs.readFileSync(file('d04_origin_root.json'))
 const tape=z.gunzipSync(fs.readFileSync(file('d04_origin_tape.le21.gz')))
 accept(bytes,tape,b)
 return {root:b.root,c:b.c}
}
module.exports={load}
if(require.main===module){
 const b=build(),{root,c,t}=b,j=JSON.parse(root.bytes),s=Buffer.from(j.state,'base64')
 A.deepEqual(accept(root.bytes,t,b).seal(),root)
 for(let i=0;i<8*s.length;i++){
  const x=Buffer.from(s);x[i>>3]^=1<<(i%8)
  A.throws(()=>accept(Buffer.from(JSON.stringify({...j,state:x.toString('base64')})),t,b))
 }
 const variants=[t.subarray(3),t.subarray(0,-3),Buffer.from(t),Buffer.from(t),Buffer.from(t)]
 variants[2].writeUIntLE(0x110000,0,3);variants[3].writeUIntLE(0,0,3)
 const k=3*Array.from({length:t.length/3},(_,i)=>i).find(i=>t.readUIntLE(3*i,3)!==t.readUIntLE(0,3))
 variants[4].writeUIntLE(t.readUIntLE(k,3),0,3);variants[4].writeUIntLE(t.readUIntLE(0,3),k,3)
 for(const v of variants)A.throws(()=>accept(root.bytes,v,b))
 fs.writeFileSync(file('d04_origin_root.json'),root.bytes)
 fs.writeFileSync(file('d04_origin_tape.le21.gz'),z.gzipSync(t,{level:9}))
 A.deepEqual(load().root,root)
 console.log(JSON.stringify({source:b.source,utf8:b.utf8,...c.identity,root:root.digest,bits:B+3*N,
 rejectedBits:s.length*8,rejectedTapes:variants.length,unitsExecuted:0},null,2))
}
