'use strict'
const {M,step,hash,bounds,cost}=require('./engine'),{D,H,R,restore,checkpoint}=M,{sg,sf,ss,gf}=D
const fs=require('fs'),z=require('zlib'),A=require('node:assert/strict')
const read=f=>z.gunzipSync(fs.readFileSync(__dirname+'/../resident_history/'+f+'.gz'))
const c={C:3,t:R.tape(Array(40020).fill(0x110000))}
let stats={hash,bounds,cost,n:0,max:{},grants:[],ext:0}
function record(y){
 const k=String(y.receipt.fee)
 stats.max[k]=Math.max(stats.max[k]||0,y.receipt.used)
 stats.n++;stats.ext+=+y.ext
}
function archived(){
 for(const name of ['common','actual','removed']){
  let prior=read(name+'-start.bin')
  for(const line of read(name+'.jsonl').toString().trim().split('\n')){
   const r=JSON.parse(line),x=restore(prior,r.before,c),y=step(x,c)
   const cp=checkpoint(y,c);A.equal(cp.digest,r.after,name+' '+r.i)
   for(let key of ['cost','fee','peak','actions'])A.equal(y.receipt[key],r.receipt[key])
   record(y);prior=cp.bytes
  }
 }
 A.equal(stats.n,8656);console.log(JSON.stringify(stats,null,2))
}
async function replay(){
 const tape=z.gunzipSync(fs.readFileSync(__dirname+'/../unified/candidate/d04_origin_tape.le21.gz'))
 const c={C:3,t:R.tape(Array.from({length:tape.length/3},(_,i)=>tape.readUIntLE(3*i,3)))}
 const rows=z.gunzipSync(fs.readFileSync(__dirname+'/../unified/paired.csv.gz')).toString().trim().split('\n')
 const prior=read('replay.csv').toString().trim().split('\n'),saved=new Map()
 const csv=['row,tick,fee,used,actions,peak,port']
 for await(const line of require('readline').createInterface({input:fs.createReadStream(process.argv[2])})){
  const [i,t,u,pre,post]=JSON.parse(line),r=rows[i+1].split(',')
  A.equal(i,stats.n);A.equal(H(pre),r.at(-2));A.equal(H(post),r.at(-1))
  const a=R.unpack(pre,3);ss(a,0,'p0',sf(a,0,'p1'));ss(a,0,'r0',sf(a,0,'r1'))
  const h=M.fresh(a)
  if(saved.has(u)){h[0]=saved.get(u);M.bind(a,0,h[0])}
  const y=step({a,h},c,v=>{A.equal(v.pre,pre,'pre '+i);A.equal(v.post,post,'post '+i)})
  A.equal(H(y.h[0]),prior[i+1].split(',').at(-1),'history '+i)
  saved.set(u,y.h[0]);record(y)
  if(y.grant){const j=Number(sf(a,0,'child')>>1n&255n);saved.set(+r[8],y.h[j]);stats.grants.push([t,u,+r[8],...y.grant.map(Number)])}
  const v=y.receipt
  csv.push([i,t,v.fee,v.used,v.historyActions,v.historyPeak,+y.ext].join(','))
 }
 A.equal(stats.n,53660);A.deepEqual(stats.grants,require('../resident_history/replay.json').grants)
 fs.writeFileSync('meter.csv.gz',z.gzipSync(csv.join('\n')+'\n',{level:9}))
 console.log(JSON.stringify(stats,null,2))
}
if(process.argv[2])replay().catch(e=>{console.error(stats.n,e);process.exitCode=1})
else archived()
