'use strict'
// Evaluate immutable instruction bodies on abstract word ports. Charge both
// halves of every variable field, independent of observed run frequencies.
const A=require('node:assert/strict'),{rom,entry}=require('./d04_word_rom'),{bounds,caps}=require('./d04_word')
const isa=require('./d04_isa_rom')
function analyze(){
 const ports={operands:0,fields:0,results:0},graph=[],byClass={},words=entry.map(()=>new Set())
 const scan=entry[5]+isa.labels.scan,back=entry[5]+isa.labels.next+2
 const table=entry[5]+isa.rom.findIndex(x=>x[0]==='TABLE')
 for(const [ip,ins] of rom.entries()){
  const {phase:p,op}=ins,first=ip===entry[p],done=op==='END'
  const edges=new Set()
  let peak=0
  // Branch tests use zero/nonzero, the invalid-token sentinel and one 81-way table.
  for(const v of ip===table?Array.from({length:81},(_,i)=>BigInt(i)):[1n,0n,0x200000n]){
   let operands=0,fields=0,results=0,n=first?(p?27:29):12
   const reg=i=>{A(Number.isInteger(i)&&i>=0&&i<32&&i!==30);words[p].add(i);n++}
   const u={C:243n,ext:{word:1n,length:1n},r(i){operands++;reg(i);return v},w(i){results++;reg(i)},
    ld(){fields++;n+=first?3:12;return v},fix(q,width){fields++;results++;n+=first?3:10},
    bit(){fields++;results++;n+=15},put(){fields++;results++;n+=op==='DYN'?18:17},base(){operands++;n++;return v},expire(){n+=3}}
   let dest
   try{dest=ins.body(u)}catch(e){
    if(e.message==='owner'&&p===3&&op==='BR'&&!v)continue
    throw e
   }
   if(!first)n+=({LD:5,ALU:6,BR:3,CLEAR:2,FIX:1}[op]||0)
   for(const [key,value] of Object.entries({operands,fields,results}))ports[key]=Math.max(ports[key],value)
   A(operands<=3&&fields<=1&&results<=1,'ports '+ip);if(done)n++
   else{
    const next=dest??ins.next
    A.equal(rom[next]?.phase,p,'phase escape '+ip)
    if(next<=ip)A(ip===back&&next===scan,'cycle')
    edges.add(next)
   }
   peak=Math.max(peak,n)
  }
  A(peak>0&&peak<=bounds[op]&&peak<=32,op+' '+ip+' '+peak)
  const row=byClass[op]??={sites:0,peak:0}
  row.sites++;row.peak=Math.max(row.peak,peak)
  graph.push([...edges])
 }
 A.equal(graph[table].length,81)
 A(graph[back].includes(scan))
 A.deepEqual(isa.rom[isa.labels.scan-1],['MOV','slot',0])
 A.deepEqual(isa.rom.slice(isa.labels.next,isa.labels.next+3),[['ADD','slot','slot',1],['LT','tmp','slot','C'],['NZ','tmp','scan']])
 const distance=[],reachable=new Set(entry)
 for(let i=0;i<rom.length;i++)if(reachable.has(i))for(const j of graph[i])reachable.add(j)
 A.equal(reachable.size,rom.length)
 for(let i=rom.length-1;i>=0;i--)distance[i]=1+Math.max(0,...graph[i].filter(j=>j>i).map(j=>distance[j]))
 const longest=entry.map(i=>distance[i]),loop=back-scan+1
 let slack=Infinity,largest
 for(let C=1;C<=243;C++){
  const max=longest.slice();max[5]+=loop*(C-1)
  max.forEach((v,p)=>A(v<=caps(C)[p]))
  const total=max[0]+C*max.slice(1,6).reduce((a,b)=>a+b)+max[6]
  const W=4096+16384*C
  A(total<=W);slack=Math.min(slack,W-total);largest={C,W,total,max}
 }
 return {ports,byClass,reachable:reachable.size,longest,loop,slack,largest,
  registerPorts:words.map(s=>[...s].sort((a,b)=>a-b))}
}
module.exports=analyze
if(require.main===module)console.log(JSON.stringify(analyze(),null,2))
