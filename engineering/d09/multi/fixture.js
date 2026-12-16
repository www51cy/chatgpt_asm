'use strict'
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict')
const base=require('../assembly'),j=require('../../../design/d04_word_journal')
const r=require('../../../design/d04_resume'),{strict}=require('../../../design/d04_strict_domain')
const {Words,B,N,cell,ss,sg,free,gf}=require('../../../design/d04_composition')
const {encode}=require('../../../design/d04_aligned')
const tape=Array(39998).fill(0).concat([0x10ffff,0x4e2d,65,0x110000])
const C=3,run='m1-cycle',context=j.context(C,tape,run)
const a=encode(new Words(B+N*C))
sg(a,'tick_cursor',39998)
free(a,1,0)
for(const i of [0,2]){ss(a,i,'status',2);ss(a,i,'slot_epoch',1)}
ss(a,2,'born_tick',39998);ss(a,0,'p0',80);ss(a,0,'r0',1)
for(const [i,v] of [...'00000200'].entries())a.write(cell(0,48+i),2,BigInt(v))
const root=r.seal(a,context)
base.inspect(root.bytes,root.digest,tape)
const width=5*C+2,budget=4*width
function check(b,i,c){
 const row=JSON.parse(b),k=(i-1)%width,tick=39998+Math.floor((i-1)/width)
 const phase=p=>p===0?0:p===width-1?6:1+Math.floor((p-1)/C)
 const slot=p=>p===0||p===width-1?0:(p-1)%C
 const post=r.restore(Buffer.from(JSON.stringify(row.state)),row.after,c)
 A.equal(strict(post,c),phase(i%width))
 A.equal(Number(gf(post,'slot_cursor')),slot(i%width))
 A.equal(Number(gf(post,'tick_cursor')),tick+Number(i%width===0))
 A.equal(row.phase,['ADMIT','SNAPSHOT','INPUT','AGE','GATE','ISA','FINISH'][phase(k)])
 A.equal(row.slot,slot(k));A.equal(row.tick,String(tick))
 A(row.index===i&&b.length<=65536)
 return b
}
if(require.main===module){
 const dir=process.argv[2]
 fs.mkdirSync(dir)
 fs.writeFileSync(path.join(dir,'root.json'),root.bytes)
 const folder=path.join(dir,'plain')
 fs.mkdirSync(folder)
 const plain=j.open(folder,root,context),times=[]
 for(let i=1;i<=budget;i++){
  const start=process.hrtime.bigint()
  const ack=plain.advance(i)
  const b=check(fs.readFileSync(path.join(folder,j.file(i))),i,context)
  A.equal(r.hash(b),ack.digest)
  times.push(Number(process.hrtime.bigint()-start))
 }
 fs.writeFileSync(path.join(dir,'plain.json'),JSON.stringify({times,head:plain.head(),rssKiB:process.resourceUsage().maxRSS}))
 console.log(root.digest,plain.head())
}
module.exports={root,run,tape,C,width,budget,check}
