'use strict'
// Forward data-flow check independent of the engine's reverse path recurrence.
const A=require('node:assert/strict'),rom=require('./rom'),{cost,bounds}=require('./engine')
const report={}
for(const [phase,code] of Object.entries(rom)){
 const live=[new Set(phase==='post'?['i']:['i','j'])],long=[0]
 const alias=k=>phase==='pre'?({first:'m2',same:'m1'}[k]||k):k
 let reached=0
 for(let ip=0;ip<code.length;ip++){
  if(!live[ip])continue
  reached++
  const [o,d,x,y,z]=code[ip],after=new Set(live[ip])
  const args={R:[x],F:[x],H:[x],S:[d,y],CELL:[x,y],ZERO:[d],TGET:[x],TSET:[d,x],EPOCH:[d,x],GRANT:[d,x],TIME:[],B:[d,y],MOV:[x],ADD:[x,y],SUB:[x,y],MOD:[x,y],MUL:[x,y],DIV:[x,y]}[o]
  A(args&&cost[o]<=32&&args.length<=3)
  for(const reg of args)if(typeof reg==='string')A(after.has(reg),phase+' '+ip+' '+reg)
  if(['R','H','CELL','TGET','TIME','MOV','ADD','SUB','MOD','MUL','DIV'].includes(o)){
   for(const r of after)if(alias(r)===alias(d))after.delete(r)
   after.add(d)
  }
  if(o==='ZERO')A(x%8===0&&x>=0&&x+8<=512)
  const next=o!=='B'?[ip+1]:typeof d==='number'&&typeof y==='number'?[z]:[ip+1,z]
  for(let k of next){
   A(k>ip&&k<=code.length)
   long[k]=Math.max(long[k]||0,long[ip]+1)
   const edge=new Set(after)
   // Nonzero best/dest can only be installed by the adjacent pair of assignments.
   if(o==='B'&&k===ip+1&&x==='='&&y===0&&((phase==='pre'&&d==='best')||(phase==='post'&&d==='dest'))){
    const pair=phase==='pre'?'sl':'src'
    const defs=code.slice(0,ip).map((v,j)=>[v,j]).filter(([v])=>v[0]!=='B'&&v[1]===d)
    A.equal(defs.length,phase==='pre'?12:45)
    A.deepEqual(defs[0][0],['MOV',d,0])
    for(const [v,j] of defs.slice(1)){
     A.equal(v[0],'MOV');A.deepEqual(code[j+1].slice(0,2),['MOV',pair])
    }
    edge.add(pair)
   }
   live[k]=live[k]?new Set([...live[k]].filter(v=>edge.has(v))):edge
  }
 }
 const n=long[code.length]+bounds[phase].registers+({pre:5,post:2,age:4})[phase]
 A(n<=bounds[phase].max);report[phase]={locations:code.length,reached,n}
}
console.log(JSON.stringify(report,null,2))
