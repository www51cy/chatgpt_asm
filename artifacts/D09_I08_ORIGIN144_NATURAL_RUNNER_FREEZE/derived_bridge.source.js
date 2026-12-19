'use strict'
// Reuse the exact metered observer body. No candidate dynamics are replaced.
const fs=require('fs'),z=require('zlib'),A=require('node:assert/strict')
const {M,step,hash}=require('../metered/engine'),{D,H,R,restore,checkpoint}=M
const src=fs.readFileSync(__dirname+'/../metered/worker.js','utf8')
A.equal(H(Buffer.from(src)),'e07edb3fb79ccd43112fa20e82d4c82a2c3779d2e93cc6c67d742c4776aa7a53')
const spec=require('../metered/admission.json')
A.equal(hash,spec.engine)
const mode=process.argv[2],natural=mode==='origin'
A(natural||mode==='fixture')
const read=f=>z.gunzipSync(fs.readFileSync(__dirname+'/../'+f+'.gz'))
const words=read('unified/candidate/d04_origin_tape.le21')
const c={C:3,t:R.tape(natural?Array.from({length:words.length/3},(_,i)=>words.readUIntLE(i*3,3)):Array(40020).fill(0x110000))}
if(natural){A.equal(c.t.sha,spec.input);A.equal(c.t.length,68488n)}
const limit=natural?1164297:4352
const identity={engine:hash,journal:H(fs.readFileSync(__filename)),run:'I08-'+mode+'-v1',tape:c.t.sha}
const J=x=>Buffer.from(JSON.stringify(x))
const packet=cp=>({identity,image:cp.bytes.toString('base64'),digest:cp.digest})
const b=read('resident_history/'+(natural?'origin':'common-start')+'.bin')
const root=packet(checkpoint(restore(b,natural?spec.root:'e823e277bcec547d8e177e049deecdf7c890c60d5af18478f136ae43a3f7f2ae',c),c))
A.equal(root.image,b.toString('base64'))
const start=src.indexOf(' let bus'),end=src.indexOf(' console.log(JSON.stringify({index')
A(start>0&&end>start)
const observe=eval('(a,t,phase,slot)=>{\n'+src.slice(start,end)+'return {state,events,y}}')
function indexOf(t,p,s){
 A(p>=0&&p<=6&&s>=0&&s<3)
 return 17*t+(p===0?1:p===6?17:2+3*(p-1)+s)
}
if(process.argv[3]==='schedule'){
 let n=0
 for(let t=0;t<68488;t++)for(let p=0;p<=6;p++)for(let s=0;s<(p===0||p===6?1:3);s++)A.equal(indexOf(t,p,s),++n)
 A.equal(n,1164296);A.equal(indexOf(68488,0,0),limit);console.log(JSON.stringify({n,identity,root:root.digest,eofAdmission:limit}));process.exit(0)
}
console.log(JSON.stringify(root))
require('readline').createInterface({input:process.stdin}).on('line',line=>{
 const {prior,index,prev}=JSON.parse(line)
 A.deepEqual(prior.identity,identity)
 A(Number.isSafeInteger(index)&&index>=1&&index<=limit)
 const a=restore(Buffer.from(prior.image,'base64'),prior.digest,c)
 const t=Number(D.gf(a.a,'tick_cursor')),phase=Number(D.gf(a.a,'phase')),slot=Number(D.gf(a.a,'slot_cursor'))
 A.equal(index,indexOf(t,phase,slot))
 // Origin is connected for restore only. Natural transition requires explicit A authorization token.
 A(!natural||process.env.D09_NATURAL_AUTHORIZATION==='AUTHORIZED','NATURAL_AUTHORIZATION_REQUIRED')
 const {state,events,y}=observe(a,t,phase,slot)
 const ids=x=>[0,1,2].map(j=>[Number(D.sf(x.a,j,'slot_epoch')),Number(D.sf(x.a,j,'status'))])
 const actors={before:ids(a),after:ids(y)}
 events.push({ordinal:events.length,op:'SLOTS',...actors})
 console.log(JSON.stringify({index,prev,engine:hash,format:identity.journal,run:identity.run,phase,slot,tick:t,before:H(J(prior)),after:H(J(state)),receipt:y.receipt,events,state}))
})
