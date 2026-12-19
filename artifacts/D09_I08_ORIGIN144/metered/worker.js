'use strict'
// Synthetic tape only. Accept one authenticated prior packet, never an expected output.
const {M,step,hash}=require('./engine'),{D,H,R,restore,checkpoint}=M
const fs=require('fs'),A=require('node:assert/strict')
const c={C:3,t:R.tape(Array(40020).fill(0x110000))}
const identity={engine:hash,journal:H(fs.readFileSync(__filename)),run:'I08-closed-synthetic-256',tape:c.t.sha}
const J=x=>Buffer.from(JSON.stringify(x))
const packet=cp=>({identity,image:cp.bytes.toString('base64'),digest:cp.digest})
const root=packet(checkpoint(restore(require('zlib').gunzipSync(fs.readFileSync(__dirname+'/../resident_history/common-start.bin.gz')),'e823e277bcec547d8e177e049deecdf7c890c60d5af18478f136ae43a3f7f2ae',c),c))
console.log(JSON.stringify(root))
require('readline').createInterface({input:process.stdin}).on('line',line=>{
 const {prior,index,prev}=JSON.parse(line);A.deepEqual(prior.identity,identity)
 const a=restore(Buffer.from(prior.image,'base64'),prior.digest,c),t=Number(D.gf(a.a,'tick_cursor'))
 const phase=Number(D.gf(a.a,'phase')),slot=Number(D.gf(a.a,'slot_cursor'))
 A.equal(index,t*17+(phase===0?1:phase===6?17:2+3*(phase-1)+slot))
 A(index<=4352)
 let bus
 const y=step(a,c,pair=>{bus=pair}),state=packet(checkpoint(y,c)),events=[]
 function add(op,fields){events.push({ordinal:events.length,op,...fields})}
 if(phase===5&&D.sf(a.a,slot,'status')===2n&&a.a.read(D.G.active_mask[0]+slot,1)){
  const pc=Number(D.sf(a.a,slot,'pc'))
  const word=Array.from({length:4},(_,k)=>M.at(a.a,slot,48+4*pc+k))
  const op=3*word[0]+word[1],raw=3*word[2]+word[3]
  const arg=y.ext?raw:[0,0,raw%2,[0,2,3][raw%3],0,0,raw,raw,raw][op]
  const dir=y.ext?(process.env.M5_DESIGN||__dirname+'/../../../m5/design'):__dirname+'/../unified/candidate'
  const r=require(dir+'/d04_resume'),d=require(dir+'/d04_composition'),x=r.unpack(bus.pre,3)
  const ref=d.project(require(dir+'/d04_aligned').decode(x))
  d.sg(ref.a,'work_remaining',D.gf(R.unpack(bus.post,3),'work_remaining'))
  A.equal(r.pack(ref.a),bus.post)
  const val=k=>Number(d.sf(x,slot,k))
  add('FETCH',{slot,pc,word,extended:y.ext,arg,result:ref.result,p0:val('p0'),r0:val('r0')})
  const [name,route,ptr,reg]=require(dir+'/D04_ARCHITECTURE_CONTRACT.json').op_table[op][arg].split(' ')
  if((name==='W'||name==='R')&&ref.result==='advance'){
   let j=slot
   if(route==='child')j=Number(d.sf(x,slot,'child')>>1n&255n)
   if(route==='peer'){j=0;for(let k=18;k>=14;k--)j=(3*j+M.at(x,slot,k))%3}
   const k=val(ptr),old=M.at(x,j,k),value=name==='W'?val(reg):old
   A.equal(name==='W'?M.at(y.a,j,k):Number(d.sf(y.a,slot,reg)),value)
   add(name==='W'?'WRITE':'READ',{slot,j,k,reg,old,value})
  }
  if(name==='LOAD'&&ref.result==='advance'){
   const k=arg===8?val('p0'):arg,value=M.at(x,slot,k)
   A.equal(Number(d.sf(y.a,slot,'r0')),value);add('LOAD',{slot,k,value})
  }
 }
 for(let j=0;j<3;j++){
  const from=Number(D.sf(a.a,j,'status')),to=Number(D.sf(y.a,j,'status'))
  if(from!==to)add('STATUS',{j,from,to})
  const cells=[]
  for(let k=0;k<92;k++){
   const x=M.at(a.a,j,k),z=M.at(y.a,j,k)
   if(x!==z)cells.push([k,x,z])
  }
  if(cells.length)add('MATERIAL',{j,cells})
  if(!a.h[j].equals(y.h[j]))add('HISTORY',{j,old:H(a.h[j]),new:H(y.h[j])})
 }
 if(y.grant)add('GRANT',{slot,relation:y.grant})
 console.log(JSON.stringify({index,prev,engine:hash,format:identity.journal,run:identity.run,phase,slot,tick:t,before:H(J(prior)),after:H(J(state)),receipt:y.receipt,events,state}))
})
