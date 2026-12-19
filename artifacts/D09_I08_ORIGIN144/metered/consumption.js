'use strict'
const {M,step}=require('./engine'),{R,D,H,restore,checkpoint}=M
const fs=require('fs'),z=require('zlib'),A=require('node:assert/strict')
const read=f=>z.gunzipSync(fs.readFileSync(f)).toString().trim().split('\n').map(l=>JSON.parse(l))
const old=read('../resident_history/actual.jsonl.gz'),now=read('d05.jsonl.gz')
const c={C:3,t:R.tape(Array(40020).fill(0x110000))}
const start=old.find(x=>x.i===3584),bytes=Buffer.from(start.state,'base64')
let x=restore(bytes,start.after,c),y=restore(bytes,start.after,c)
A.equal(x.h[2][4],53);y.h[2][4]=0
const pos=64+479+2*512+4
const out={start:start.after,ablation:checkpoint(y,c).digest,offset:pos,units:0,otherDifferences:0,receiptDifferences:0,fetch:[],soft:0,alloc:0,otherParentWrites:0,otherParentFirst:0}
const log=[]
for(let i=3586;i<=4352;i++){
 const original=old[i-49],row=now[i-1];A.equal(original.i,i-1)
 x=step(x,c);y=step(y,c)
 const a=checkpoint(x,c),b=checkpoint(y,c)
 A.equal(a.digest,original.after);A.equal(a.digest,row.state.digest)
 const diff=[]
 for(let k=0;k<a.bytes.length;k++)if(a.bytes[k]!==b.bytes[k])diff.push(k)
 if(diff.some(k=>k!==pos)){out.otherDifferences++;out.first??=i}
 if(JSON.stringify(x.receipt)!==JSON.stringify(y.receipt))out.receiptDifferences++
 for(const e of row.events){
  if(e.op==='FETCH'&&e.slot===2){
   out.fetch.push(e.pc);out.soft+=Number(e.result==='soft_fault');out.alloc+=Number(e.word[0]===0&&e.word[1]===0)
  }
  if(e.op==='WRITE'&&e.slot===1&&e.j===0){out.otherParentWrites++;out.otherParentFirst+=Number(e.old===3)}
 }
 out.units++
 log.push(JSON.stringify({i,actual:a.digest,removed:b.digest,diff,receipt:y.receipt,state:b.bytes.toString('base64')}))
}
A.equal(out.units,767)
fs.writeFileSync('removed53.jsonl.gz',z.gzipSync(log.join('\n')+'\n',{level:9}))
console.log(JSON.stringify(out,null,2))
