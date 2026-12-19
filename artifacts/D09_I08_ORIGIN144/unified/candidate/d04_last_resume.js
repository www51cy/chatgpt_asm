'use strict'
// Separate binding. No legacy digest is accepted as a native last-use packet.
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict')
const prior=require('./d04_resume'),{commit}=require('./d04_last_use'),{gf}=require('./d04_composition')
const sources={...prior.sources}
for(const f of ['d04_last_resume.js','d04_last_use.js'])sources[f]=prior.hash(fs.readFileSync(path.join(__dirname,f)))
const engine=prior.hash(JSON.stringify(sources))
function context(...args){
 const c=prior.context(...args)
 return Object.freeze({...c,identity:Object.freeze({...c.identity,engine,profile:'D04-v04/last-use-aligned'})})
}
function bound(c){A.equal(c.identity.engine,engine);A.equal(c.identity.profile,'D04-v04/last-use-aligned')}
function seal(a,c){bound(c);return prior.seal(a,c)}
function restore(bytes,digest,c){bound(c);return prior.restore(bytes,digest,c)}
function advance(a,c){
 bound(c)
 A.notEqual(prior.check(a,c),7,'terminal')
 const u=commit(a,{length:c.t.length,word:c.t.at(gf(a,'tick_cursor'))})
 prior.check(a,c);return u
}
function prefix(a,start,c){
 bound(c);A.equal(prior.check(start,c),0)
 const p=prior.check(a,c);A.equal(gf(a,'tick_cursor'),gf(start,'tick_cursor'))
 const n=p===0?0:p===7?1:1+(p-1)*c.C+Number(gf(a,'slot_cursor'))
 const b=prior.unpack(prior.pack(start),c.C)
 for(let i=0;i<n;i++)advance(b,c)
 A.equal(prior.pack(a),prior.pack(b),'last-use prefix mismatch')
 return n
}
module.exports={engine,sources,context,seal,restore,advance,prefix}
