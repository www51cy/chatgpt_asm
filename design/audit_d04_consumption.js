'use strict'
// Read-only contrast of archived canonical packets. Never advances the machine.
const A=require('node:assert/strict'),fs=require('node:fs'),z=require('node:zlib'),path=require('node:path')
const r=require('./d04_resume'),{cell,sf,B,N,F}=require('./d04_composition'),{decode}=require('./d04_aligned')
const raw=z.gunzipSync(fs.readFileSync(path.join(__dirname,'d04_journal_arms.jsonl.gz')))
A.equal(r.hash(raw),require('./verified_d04_journal.json').archive.sha256)
const arms=raw.toString().trim().split('\n').map(JSON.parse)
function at(arm,t){
 const row=arms[arm].packets[17*(t+1)-1]
 A.equal(row.phase,'FINISH');A.equal(+row.tick,t)
 return decode(r.unpack(row.state.state,3))
}
function diff(a,b){
 const indices=[]
 for(let p=0;p<a.bits;p++)if(a.read(p,1)!==b.read(p,1))indices.push(p)
 return indices
}
const rows=['armA,armB,tick,differentBits,cell63A,cell63B,cell68A,cell68B,p0A,p0B,p1A,p1B,r0A,r0B,new0A,new0B,new1A,new1B']
for(const [i,j,k] of [[0,2,68],[0,1,63],[2,3,null]]){
 for(let t=6;t<=10;t++){
  const a=at(i,t),b=at(j,t),d=diff(a,b)
  if(t===6)A.deepEqual(d,k?[cell(1,k),cell(1,k)+1]:[])
  if(!k)A.equal(d.length,0)
  const vals=(s,k)=>[a,b].map(x=>Number(x.read(cell(s,k),2)))
  if(t===10){
   if(k===68)A.deepEqual([...vals(0,0),...vals(0,1)],[0,3,3,1])
   if(k===63){
    A.deepEqual(d,[cell(1,k),cell(1,k)+1,B+N+F.p1[0]])
    A.deepEqual(vals(0,0),[0,0])
   }
  }
  rows.push([i,j,t,d.join('|'),...vals(1,63),...vals(1,68),...['p0','p1','r0'].flatMap(f=>[a,b].map(x=>sf(x,1,f))),...vals(0,0),...vals(0,1)].join(','))
 }
}
console.log(rows.join('\n'))
