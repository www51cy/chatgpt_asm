'use strict'
// External verifier. One trusted ADMIT digest, no unanchored resume option.
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict')
const r=require('./d04_resume'),{gf}=require('./d04_composition'),{screen}=require('./d04_admission')
const {commit}=require('./d04_latch')
const sources={...r.sources}
for(const f of ['d04_last_use.js','d04_last_resume.js','d04_admission.js','d04_latch.js','d04_latch_resume.js'])
 sources[f]=r.hash(fs.readFileSync(path.join(__dirname,f)))
Object.freeze(sources)
const engine=r.hash(JSON.stringify(sources)),profile='D04-v04/latched'
function context(...args){
 const c=r.context(...args)
 return Object.freeze({...c,identity:Object.freeze({...c.identity,engine,profile})})
}
function session(bytes,trustedDigest,c){
 A.equal(c.identity.engine,engine);A.equal(c.identity.profile,profile)
 let current=r.restore(bytes,trustedDigest,c)
 A.equal(screen(current,c),0)
 let root=current.clone()
 function step(x){
  A.notEqual(screen(x,c),7,'terminal')
  const u=commit(x,{length:c.t.length,word:c.t.at(gf(x,'tick_cursor'))})
  screen(x,c)
  return u
 }
 function advance(){
  const x=current.clone(),u=step(x)
  if(gf(x,'phase')===0n)root=x.clone()
  current=x
  return u
 }
 function restore(packet,digest){
  const x=r.restore(packet,digest,c),p=screen(x,c)
  A.equal(gf(root,'tick_cursor'),gf(x,'tick_cursor'),'wrong tick')
  const n=p===0?0:p===7?1:1+(p-1)*c.C+Number(gf(x,'slot_cursor'))
  const y=root.clone()
  for(let i=0;i<n;i++)step(y)
  A.deepEqual(y.w,x.w,'prefix mismatch')
  current=y
  return n
 }
 return Object.freeze({advance,restore,seal:()=>r.seal(current,c),anchor:()=>r.seal(root,c)})
}
module.exports={engine,profile,sources,context,session}
