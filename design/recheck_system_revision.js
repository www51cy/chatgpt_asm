'use strict'
// A increment. Keep D's prior reproducer immutable and reuse its exact inputs.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict'),{execFileSync}=require('node:child_process')
const d=__dirname
// Historical snapshot verification: manifest hashes bind commit a5f23f3d, not later HEAD edits.
const SNAPSHOT='a5f23f3dd01f05009022ed5cdaafa5a9fd8309e3'
const read=f=>execFileSync('git',['show',SNAPSHOT+':'+(f.startsWith('../')?f.slice(3):'design/'+f)],{cwd:path.resolve(d,'..')})
const manifest=require('./D08_SYSTEM_REVISION.json')
for(const [file,h] of Object.entries(manifest.sha256))assert.equal(crypto.createHash('sha256').update(read(file)).digest('hex'),h)
const old=read('../science/D04_ARCHITECTURE/review_system_design.js').toString()
const frag=old.slice(old.indexOf('const source=src'),old.indexOf('assert.deepEqual(Object.values(result.monitor)'))
assert(frag.startsWith('const source=src'))
const result={revision:'a5f23f3dd01f05009022ed5cdaafa5a9fd8309e3',verifiedFiles:Object.keys(manifest.sha256).length}
const {check,r2}=new Function('src','blob','read','assert','result',frag+';return {check,r2}')(
 f=>read(f).toString(),b=>crypto.createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex'),read,assert,result)
assert.deepEqual(Object.values(result.monitor).slice(1).map(x=>x.state),['PASS','OPEN','OPEN','OPEN','OPEN'])
assert.equal(result.monitor.noInitialOrSourceVersion.accepted_rounds,0)
let mismatches=0
for(const i of [1,4])for(const j of r2[i].sources.keys())for(const k of ['role','version','carrier','certified']){
 for(const v of [null,undefined,'mismatch']){
  const e=structuredClone(r2);e[i].sources[j][k]=v
  const out=check(e)
  assert.equal(out.state,'OPEN');assert.equal(out.accepted_rounds,i===1?0:1);mismatches++
 }
}
result.sourceMutations=mismatches
const {strict}=require('./d04_strict_domain')
const {encode}=require('./d04_aligned'),{B,N,Words,ss,sg,handle,free}=require('./d04_composition')
const {invariant}=require('./d04_word_guard')
let pairs=0,denied=0
for(let owner=0;owner<3;owner++)for(let child=0;child<3;child++)if(owner!==child){
 const c={C:3,t:{at:()=>0n}},a=encode(new Words(B+3*N))
 for(let j=0;j<3;j++)if(j!==owner)free(a,j,0)
 sg(a,'tick_cursor',5)
 ss(a,owner,'slot_epoch',1);ss(a,owner,'status',2);ss(a,owner,'child',handle(child,1))
 ss(a,child,'slot_epoch',1);ss(a,child,'status',1);ss(a,child,'parent',handle(owner,1))
 assert.equal(strict(a,c),0);pairs++
 for(const [j,f] of [[owner,'fault'],[child,'fault'],[owner,'born_tick'],...[ 'p0','p1','pc','r0','r1'].map(k=>[child,k])]){
  const b=a.clone();ss(b,j,f,1)
  assert.equal(invariant(b,c),0);assert.throws(()=>strict(b,c));denied++
 }
 ss(a,owner,'status',3);ss(a,owner,'fault',1);assert.equal(strict(a,c),0)
}
result.ownerPairs=pairs;result.badDomainRejected=denied
result.units=0
console.log(JSON.stringify(result,null,2))
