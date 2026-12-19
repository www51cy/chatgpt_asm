'use strict'
const {R,restore,checkpoint,step}=require('./machine'),fs=require('fs'),z=require('zlib'),A=require('node:assert/strict')
const read=f=>z.gunzipSync(fs.readFileSync(f+'.gz'))
const c={C:3,t:R.tape(Array(40020).fill(0x110000))}
let n=0
for(const name of ['common','actual','removed']){
 let prior=read(name+'-start.bin')
 for(const line of read(name+'.jsonl').toString().trim().split('\n')){
  const r=JSON.parse(line),x=restore(prior,r.before,c),y=step(x,c)
  const cp=checkpoint(y,c)
  A.equal(cp.digest,r.after);A.equal(cp.bytes.toString('base64'),r.state);A.deepEqual(y.receipt,r.receipt)
  prior=cp.bytes;n++
 }
 A(prior.equals(read(name+'-end.bin')))
}
A.equal(n,8656);console.log(JSON.stringify({restarted:n}))
