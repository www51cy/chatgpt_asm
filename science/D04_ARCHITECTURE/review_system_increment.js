'use strict'
// Independent design probes. No machine, fetch, restore or journal calls.
const assert=require('node:assert/strict'), fs=require('node:fs')
const dir=__dirname+'/../../design/',load=f=>require(dir+f)
const result={input:'be71a85fffb30141f752d59a9ec0885282c1bdd5',units:0}
const source=fs.readFileSync(dir+'verify_d03_revision.js','utf8')
const {monitor,r2}=new Function('test',source.slice(source.indexOf('function monitor('),source.indexOf('test("AUD03_two_certified'))+';return {monitor,r2}')(()=>{})
let missing=0
for(let i=0;i<7;i++)for(let j=0;j<(i<4?1:2);j++){
 const e=structuredClone(r2);e[i].live.splice(j,1)
 const x=monitor(['A'],e,['B','C'])
 assert.equal(x.state,'OPEN')
 assert.equal(x.accepted_rounds,+(i>=4));missing++
 e[i].complete=true
 assert.equal(monitor(['A'],e,['B','C']).state,i?'FAIL':'OPEN')
}
result.missingPairs=missing
const {storeField}=load('d04_last_use')
const M=(1n<<64n)-1n,F=(1n<<128n)-1n
let trials=0,max=0
for(const n of [2,3,64])for(let k=0;k<64;k++){
 const mask=(1n<<BigInt(n))-1n
 // One-hot basis of input bits, complements, and all-zero background.
 for(let i=-1;i<128+n;i++)for(const flip of [false,true]){
  const pattern=(1n<<BigInt(i))^(flip?-1n:0n),x=pattern&F,v=pattern>>128n&mask
  const w=[x&M,x>>64n];let count=0
  storeField(j=>{count++;return w[j]},(j,b)=>{count++;w[j]=b},BigInt(k),n,v,()=>count++)
  assert.equal(w[0]|w[1]<<64n,(x&~(mask<<BigInt(k)))|(v<<BigInt(k)))
  max=Math.max(max,count);trials++
 }
}
assert.equal(max,17);Object.assign(result,{trials,max})
// Abstract instruction ports only. Enumerate each branch partition, check control writes,
// independently compute the maximum with the scan edge unrolled by capacity.
const {rom,entry}=load('d04_word_rom')
let back=[],edges=[],clear31=0
for(const [i,row] of rom.entries()){
 const p=row.phase,targets=new Set()
 for(const value of row.op==='BR'&&p===5?Array.from({length:81},(_,i)=>BigInt(i)):[0n,131073n,2097152n]){
  const port={C:243n,ext:{length:2n,word:0n},r:j=>{assert(j>=0&&j<32&&j!==30);return value},
   w:(j,x)=>{assert(j>=0&&j<32&&j!==30);if(j===31){assert.equal(row.op,'CLEAR');assert.equal(x,value&~131072n);clear31++}},
   base:()=>2665n,ld:()=>value,put(){},fix(){},bit(){},expire(){assert.equal(row.op,'END')}}
  let target
  try{target=row.body(port)??row.next}catch(e){if(p===3&&row.op==='BR'&&!value&&e.message==='owner')continue;throw e}
  if(row.op!=='END'){assert.equal(rom[target].phase,p);targets.add(target)}
 }
 edges.push([...targets])
 for(const t of targets)if(t<=i)back.push([i,t])
}
assert.equal(back.length,1)
const [[last,first]]=back
const d=[]
for(let i=rom.length-1;i>=0;i--)d[i]=1+Math.max(0,...edges[i].filter(j=>j>i).map(j=>d[j]))
const lengths=entry.map(i=>d[i])
let slack=Infinity
for(let C=1;C<=243;C++){
 const cost=d[entry[0]]+d[entry[6]]+C*entry.slice(1,6).reduce((n,i)=>n+d[i],0)
 slack=Math.min(slack,4096+16384*C-cost)
 assert(d[entry[5]]<=1024+16*C)
 const prev=d[first]
 for(let i=last;i>=entry[5];i--)d[i]=1+Math.max(0,...edges[i].map(j=>j===first&&i===last?prev:d[j]))
}
Object.assign(result,{sites:rom.length,back,clear31Sites:clear31/3,lengths,slack})
assert.equal(slack,14409)
console.log(JSON.stringify(result,null,2))
