'use strict'
// Fixed original opening, complete tape; external stop at 64 complete ticks.
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict'),z=require('node:zlib')
const base=require('../assembly'),j=require('../../../design/d04_word_journal')
const r=require('../../../design/d04_resume'),{strict}=require('../../../design/d04_strict_domain')
const {gf}=require('../../../design/d04_composition')
const {root,c:context}=require('../../../design/d04_origin').load()
const tapeRaw=z.gunzipSync(fs.readFileSync(path.join(__dirname,'../../../design/d04_origin_tape.le21.gz')))
const tape=Array.from({length:tapeRaw.length/3},(_,i)=>tapeRaw.readUIntLE(3*i,3))
const C=3,run='D04-origin-200-v1',width=5*C+2,budget=64*width
A.equal(root.digest,'a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636')
A.equal(r.hash(tapeRaw),'85d4f67ddd1a48f326b8fd38b3c4855cac41b8ca210f4bd9966347f3cf13cc11')
A.equal(tape.length,68488);A(tape.every(v=>v<=0x10ffff&&(v<0xd800||v>0xdfff)))
A.equal(r.hash(Buffer.from(tape.map(v=>String.fromCodePoint(v)).join(''))),'0e38f9619b72950fb391ac99b4e22483b7f1c25b478dc43cc1fcd1827dec5063')
base.inspect(root.bytes,root.digest,tape)
function check(b,i,c){
 A(Number.isSafeInteger(i)&&i>=1&&i<=budget)
 const row=JSON.parse(b),k=(i-1)%width,tick=Math.floor((i-1)/width)
 const phase=p=>p===0?0:p===width-1?6:1+Math.floor((p-1)/C)
 const slot=p=>p===0||p===width-1?0:(p-1)%C
 const post=r.restore(Buffer.from(JSON.stringify(row.state)),row.after,c)
 A.equal(strict(post,c),phase(i%width));A.equal(Number(gf(post,'slot_cursor')),slot(i%width))
 A.equal(Number(gf(post,'tick_cursor')),tick+Number(i%width===0))
 A.equal(row.phase,['ADMIT','SNAPSHOT','INPUT','AGE','GATE','ISA','FINISH'][phase(k)])
 A.equal(row.slot,slot(k));A.equal(row.tick,String(tick));A(row.index===i&&b.length<=65536)
 return b
}
if(require.main===module){
 const dir=process.argv[2];fs.mkdirSync(dir);fs.writeFileSync(path.join(dir,'root.json'),root.bytes)
 const folder=path.join(dir,'plain');fs.mkdirSync(folder)
 const plain=j.open(folder,root,context),times=[]
 for(let i=1;i<=budget;i++){
  const start=process.hrtime.bigint(),ack=plain.advance(i)
  const b=check(fs.readFileSync(path.join(folder,j.file(i))),i,context)
  A.equal(r.hash(b),ack.digest);times.push(Number(process.hrtime.bigint()-start))
 }
 fs.writeFileSync(path.join(dir,'plain.json'),JSON.stringify({times,head:plain.head(),rssKiB:process.resourceUsage().maxRSS}))
 console.log(JSON.stringify({root:root.digest,head:plain.head(),units:budget}))
}
module.exports={root,run,tape,C,width,budget,check}
