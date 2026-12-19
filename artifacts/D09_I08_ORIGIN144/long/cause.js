'use strict'
const {M,step}=require('../metered/engine'),{restore,checkpoint,H,at}=M
const fs=require('fs'),z=require('zlib'),A=require('node:assert/strict')
const c={C:3,t:M.R.tape(Array(40020).fill(0x110000))}
const rows=[require('../metered/d05-root.json'),...z.gunzipSync(fs.readFileSync('../metered/d05.jsonl.gz')).toString().trim().split('\n').map(x=>JSON.parse(x).state)]
function state(i){const r=rows[i];return restore(Buffer.from(r.image,'base64'),r.digest,c)}
const matrix=x=>[0,1,2].map(j=>Array.from({length:92},(_,k)=>at(x.a,j,k)).join(''))
const result={initial:matrix(state(0)),pairs:[]},raw=[]
for(const [start,end,j,ks] of [[31,48,0,[91]],[3534,3585,1,[55]],[3568,3585,1,[55,54,52]]]){
 let x=state(start),y=state(start),old=state(j?3533:30)
 const edits=[]
 for(const k of ks){
  let offset=73+9*(k-48),part=b=>b.h[j].subarray(offset,offset+9)
  edits.push([k,part(x).toString('hex'),part(old).toString('hex')]);part(old).copy(part(y))
 }
 A.deepEqual(matrix(x),matrix(y))
 for(let i=start;i<=end;i++){
  if(i>start){x=step(x,c);y=step(y,c)}
  const a=checkpoint(x,c),b=checkpoint(y,c)
  A.equal(a.digest,rows[i].digest)
  A.deepEqual(a.bytes.subarray(0,543),b.bytes.subarray(0,543))
  raw.push(JSON.stringify({start,i,actual:a.digest,control:b.digest,image:b.bytes.toString('base64'),grant:y.grant}))
 }
 const diff=[];for(let k=0;k<1536;k++)if(x.h[k>>9][k%512]!==y.h[k>>9][k%512])diff.push(k)
 result.pairs.push({start,end,edits,actual:x.grant,control:y.grant,historyDifferences:diff})
}
fs.writeFileSync('controls.jsonl.gz',z.gzipSync(raw.join('\n')+'\n'))
console.log(JSON.stringify(result,null,2))
