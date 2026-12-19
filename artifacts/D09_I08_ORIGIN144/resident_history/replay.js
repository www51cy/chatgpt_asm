'use strict'
const {D,R,H,step,fresh,bind,at}=require('./machine'),fs=require('fs'),A=require('node:assert/strict'),z=require('zlib')
const {gf,sg,sf,ss}=D
const tape=z.gunzipSync(fs.readFileSync(__dirname+'/../unified/candidate/d04_origin_tape.le21.gz'))
const c={t:R.tape(Array.from({length:tape.length/3},(_,i)=>tape.readUIntLE(3*i,3))),C:3}
const rows=z.gunzipSync(fs.readFileSync(__dirname+'/../unified/paired.csv.gz')).toString().trim().split('\n')
const saved=new Map(),sum={rows:0,preDiff:0,postDiff:0,ext:0,ptr:0,reg:0,restored:0,fills:0,hit:0,grants:[],maxCost:0}
const csv=['index,tick,uid,ext,pre_diff,post_diff,ptr,reg,fee,word_cost,history_sha256']
async function run(){
 for await(const line of require('readline').createInterface({input:fs.createReadStream(process.argv[2])})){
  const [i,t,uid,pre,post]=JSON.parse(line),r=rows[i+1].split(',')
  A.equal(i,sum.rows++);A.equal(+r[2],uid);A.equal(H(pre),r.at(-2));A.equal(H(post),r.at(-1))
  const a=R.unpack(pre,3),p=sf(a,0,'p1'),v=sf(a,0,'r1')
  ss(a,0,'p0',p);ss(a,0,'r0',v)
  const h=fresh(a)
  if(saved.has(uid)){h[0]=saved.get(uid);bind(a,0,h[0])}
  let projected
  const y=step({a,h},c,x=>projected=x),q=y.q
  const dp=Number(projected.pre!==pre),dy=Number(projected.post!==post)
  sum.preDiff+=dp;sum.postDiff+=dy;sum.ext+=Number(q.ext)
  sum.ptr+=Number(q.ptr!==q.p);sum.reg+=Number(q.reg!==q.v)
  if(q.ptr!==q.p||q.reg!==q.v){
   A.equal(sf(y.a,0,'p0'),p);A.equal(sf(y.a,0,'r0'),v);sum.restored++
  }
  if(r[18].split(';').includes('fill')){
   sum.fills++
   const k=+r[7];A.equal(at(a,q.j,k),3)
   sum.hit+=Number(at(y.a,q.j,k)===Number(v))
  }
  saved.set(uid,y.h[0])
  if(q.grant){saved.set(+r[8],y.h[q.j]);sum.grants.push([t,uid,+r[8],...q.grant])}
  sum.maxCost=Math.max(sum.maxCost,y.receipt.cost+y.receipt.fee)
  csv.push([i,t,uid,+q.ext,dp,dy,q.ptr,q.reg,y.receipt.fee,y.receipt.cost,H(y.h[0])].join(','))
 }
 A.equal(sum.rows,53660);A.equal(sum.fills,1290)
 fs.writeFileSync('replay.csv.gz',z.gzipSync(csv.join('\n')+'\n',{level:9}))
 console.log(JSON.stringify(sum,null,2))
}
run().catch(e=>{console.error(sum,e);process.exitCode=1})
