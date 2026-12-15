'use strict'
// D: run from repository root. Static/fixture checks only. No transition or restore.
const fs=require('node:fs'),assert=require('node:assert/strict'),crypto=require('node:crypto')
const read=f=>fs.readFileSync('design/'+f),src=f=>read(f).toString()
const load=f=>require(process.cwd()+'/design/'+f)
const sha=b=>crypto.createHash('sha256').update(b).digest('hex')
const blob=b=>crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex')
const result={input:'f2e74ed6ac4c5f1fe6a78864a5aff856bc8880ec',units:0}
const root=read('d04_origin_root.json'),id=JSON.parse(root).identity
assert.equal(sha(root),load('verified_d04_origin.json').root)
assert.equal(sha(read('d04_word_journal.js')),id.journal)
const tape=require('node:zlib').gunzipSync(read('d04_origin_tape.le21.gz'))
assert.equal(sha(tape),id.tape21LE)
const words=new Set()
for(let i=0;i<tape.length;i+=3)words.add(tape.readUIntLE(i,3))
assert.equal(tape.length,3*Number(id.words))
let scalars=0
for(let x=0;x<=0x10ffff;x++){
 if(x>=0xd800&&x<=0xdfff)continue
 const bytes=Buffer.from(String.fromCodePoint(x))
 const n=bytes.readUIntBE(0,bytes.length)
 // In the common zero preimage the three neighborhoods contain successive base-3 digits.
 let v=n,s=0
 for(let j=0;j<21;j++){s+=v%3*3**j;v=Math.floor(v/3)}
 assert.equal(v,0);assert.equal(n,s);scalars++
}
result.origin={engine:id.engine,journal:id.journal,words:tape.length/3,distinct:words.size,scalars}
// Expose only the nested mathematical monitor and its unchanged fixture constructors.
const source=src('verify_d03_revision.js')
const start=source.indexOf('function monitor('),end=source.indexOf(' test("AUD03_two_certified')
assert(start>0&&end>start)
const {monitor,r1,r2,A,B}=new Function('const test=()=>{};'+source.slice(start,end)+';return {monitor,r1,r2,A,B}')()
const check=events=>monitor(['A'],events,['B','C'])
const missing=structuredClone(r2.slice(1))
delete missing[0].sources[0].version
const gap=structuredClone(r2)
gap.splice(4,0,{kind:'observe',live:[B]})
const duplicate=structuredClone(r2)
duplicate[5].receipts[0].id=r1[2].receipts[0].id
const noReceipt=structuredClone(r2)
noReceipt[2].receipts.pop()
result.monitor={blob:blob(read('verify_d03_revision.js')),control:check(r2),noInitialOrSourceVersion:check(missing),
 missingLiveRow:check(gap),repeat:check(duplicate),missingReceipt:check(noReceipt)}
assert.deepEqual(Object.values(result.monitor).slice(1).map(x=>x.state),['PASS','PASS','FAIL','OPEN','OPEN'])
const {B:base,N,Words,ss,sg,handle,free}=load('d04_composition')
const {encode}=load('d04_aligned'),{invariant}=load('d04_word_guard')
const c={C:2,t:{at:()=>0n}}
function probe(status,fault){
 const a=encode(new Words(base+2*N))
 ss(a,0,'status',2);ss(a,0,'slot_epoch',1);free(a,1,0)
 if(status===1){
  ss(a,0,'child',handle(1,1));ss(a,1,'slot_epoch',1)
  ss(a,1,'status',1);ss(a,1,'parent',handle(0,1))
 }
 ss(a,status===1?1:0,'fault',fault)
 return invariant(a,c)
}
result.localAdmitPhase={normal:probe(2,0),liveFault:probe(2,1),pendingFault:probe(1,1)}
const spec=load('D04_ARCHITECTURE_CONTRACT.json')
const isa=load('d04_isa_rom')
result.directPointerLoads=isa.rom.filter(row=>row[0]==='LD'&&row[2]==='a'&&[222,229].includes(row[3])&&row[4]===7).length
result.pointerReaders=spec.fields.filter(f=>['p0','p1'].includes(f.name)).map(f=>f.readers)
const stat=load('d04_word_static')()
assert.deepEqual(stat,load('verified_d04_word.json').static)
let cases=0,min=Infinity
for(let C=1;C<=243;C++){
 const W=4096+16384*C,cap=[1024,32,2048,512,6144,1024+16*C,1024]
 const total=13+47+C*(13+1424+142+3979+453+12*(C-1))
 min=Math.min(min,W-total)
 for(let j=0;j<C;j++){
  const b=base+N*j
  assert(b<2**17&&b+N<=base+N*C)
  for(const k of cap)for(const balance of [k,W]){
   const floor=(balance-k)*2**19
   for(const pad of [0,2**17]){
    const t=floor+pad+b
    assert(t>=floor&&t<floor+2**19)
    assert.equal(t%2**17,b)
    cases++
   }
  }
 }
}
result.control={thresholdCases:cases,minSlack:min,sites:stat.reachable,loop:stat.loop}
console.log(JSON.stringify(result,null,2))
