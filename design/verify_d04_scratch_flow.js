'use strict'
// A: source-projected, bit-level must-definition / may-liveness on actual ROM.
// Does not execute commit, restore, or machine fetch. Conditional on listed address domains.
const A=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto')
const D=path.resolve(process.argv[2]||'.','design'),load=n=>require(path.join(D,n)),H=n=>crypto.createHash('sha256').update(fs.readFileSync(path.join(D,n))).digest('hex')
const {rom,entry,P}=load('d04_word_rom.js'),isa=load('d04_isa_rom.js'),input=load('D04_MICROPROGRAM_CONTRACT.json').input_program.allocated
const {B,N,F}=load('d04_composition.js'),M=(1n<<1920n)-1n,mask=(p,n)=>((1n<<BigInt(n))-1n)<<BigInt(p),word=i=>i<30?mask(64*i,64):0n
const rows=[],classified={externalDynamic:0,inputDynamic:0,gateDynamic:0,isaDynamic:0},table=entry[5]+isa.rom.findIndex(x=>x[0]==='TABLE')
const add=(x,p,n)=>{A(Number.isInteger(p)&&p>=0&&p+n<=1920);return x|mask(p,n)}
for(let ip=0;ip<rom.length;ip++){
 const ins=rom[ip],p=ins.phase;let reads=0n,writes=M,edges=new Set(),mem=[],regWrites=null
 // All current BR bodies: zero/nonzero, invalid sentinel, or 81-way code. Extra probe distinguishes computed addresses.
 for(const v of ip===table?Array.from({length:81},(_,i)=>BigInt(i)):[0n,1n,3000n,0x200000n]){
  let w=0n,ops=[];const u={C:243n,ext:{word:1n,length:1n},r(i){A(i>=0&&i<32&&i!==30);reads|=word(i);return v},w(i){A(i>=0&&i<32&&i!==30);w|=word(i)},ld(q,n){ops.push(['ld',q,n]);return v},fix(q,n){ops.push(['fix',q,n])},bit(q){ops.push(['bit',q,1])},put(q,n){ops.push(['put',Number(q),n])},base:()=>BigInt(B),expire(){}}
  let next;try{next=ins.body(u)}catch(e){if(p===3&&ins.op==='BR'&&v===0n&&e.message==='owner')continue;throw e}
  if(ins.op!=='END')edges.add(next??ins.next);mem.push(ops);regWrites=regWrites===null?w:regWrites&w
 }
 A(mem.length);writes=regWrites;const shapes=new Set(mem.map(JSON.stringify));A(mem.every(m=>m.length===mem[0].length));A(mem[0].length<=1)
 if(mem[0].length){const [op,q,n]=mem[0][0];A(mem.every(m=>m[0][0]===op&&m[0][2]===n));let ranges=[]
  if(shapes.size===1){if(q<1920)ranges=[[q,n]];else A(q>=2048,'control overlap '+ip)}
  else if(p===2&&ip>=entry[2]+7&&ip<entry[2]+7+input.length){const x=input[ip-entry[2]-7];A.equal(x.op,'LOAD');const [src,idx]=x.args;A.equal(typeof idx,'object');A(['old','snap'].includes(src));A.equal(op,'ld');ranges=[[src==='old'?0:96,src==='old'?96:84]];classified.inputDynamic++}
  else if(p===4&&ip>=entry[4]+2){const x=P[ip-entry[4]-2];if((x[0]==='LD'&&x[2]==='s')||(x[0]==='ST'&&x[1]==='s')){A.equal(n,2);ranges=[[1536+F.payload[0],184]];classified.gateDynamic++}else{A(x[0]==='LD'&&x[2]==='g');classified.externalDynamic++}}
  else if(p===5){const x=isa.rom[ip-entry[5]];if(x[0]==='ST'&&['dst','idx'].includes(x[1])){A.equal(n,2);const S=617;if(x[1]==='dst'){A.equal(x[2],S+1024);ranges=[[1024+F.r0[0],4]]}else{A([S+1024+F.payload[0],S+1024+N+F.payload[0]].includes(x[2]));ranges=[[x[2]-S,184]]}classified.isaDynamic++}else{A((x[0]==='LD'&&['j','a','idx','b','slot','h'].includes(x[2]))||(x[0]==='ST'&&['a','b'].includes(x[1])));classified.externalDynamic++}}
  else {A([1,2,3].includes(p));classified.externalDynamic++}
  for(const [a,b] of ranges){if(op==='ld')reads=add(reads,a,b);else if(shapes.size===1)writes=add(writes,a,b);else{ // variable write preserves prior values of other possible bits; require entire candidate region initialized
    reads=add(reads,a,b)
  }}
 }
 for(const e of edges)A.equal(rom[e].phase,p)
 rows.push({reads,writes,edges:[...edges]})
}
// Definite data written within this unit (scratch's initial zero is deliberately not a definition).
const incoming=Array(rom.length).fill(null);for(const i of entry)incoming[i]=0n
let iterations=0,changes=true;while(changes){changes=false;iterations++;A(iterations<100);for(let i=0;i<rows.length;i++){if(incoming[i]===null)continue;const out=incoming[i]|rows[i].writes;for(const j of rows[i].edges){const old=incoming[j],v=old===null?out:old&out;if(old!==v){incoming[j]=v;changes=true}}}}
const bits=x=>{let n=0;while(x){x&=x-1n;n++}return n};const missing=[],phase=entry.map(()=>({sites:0,edges:0,readSites:0,missingSites:0,maxLiveBits:0}));for(let i=0;i<rows.length;i++){A(incoming[i]!==null);const p=rom[i].phase,r=rows[i],s=phase[p];s.sites++;s.edges+=r.edges.length;if(r.reads)s.readSites++;const m=r.reads&~incoming[i];if(m){s.missingSites++;missing.push({ip:i,phase:p,missingBits:bits(m),words:Array.from({length:30},(_,j)=>j).filter(j=>m&word(j)),source:p===5?isa.rom[i-entry[5]]:p===2?input[i-entry[2]-7]:p===4?P[i-entry[4]-2]:null})}}
// Conservative backwards data liveness on same graph; possible write targets are treated as uses, not kills.
const live=Array(rom.length).fill(0n);let backward=0;changes=true;while(changes){changes=false;backward++;A(backward<100);for(let i=rows.length-1;i>=0;i--){const r=rows[i],out=r.edges.reduce((x,j)=>x|live[j],0n),v=r.reads|(out&~r.writes);if(v!==live[i]){live[i]=v;changes=true}}}
for(let i=0;i<rows.length;i++)phase[rom[i].phase].maxLiveBits=Math.max(phase[rom[i].phase].maxLiveBits,bits(live[i]))
const tail=P.findIndex(x=>x[0]==='ST'&&x[1]==='s'&&x[2]===1920&&x[3]===3)+entry[4]+2
const tailRead=P.findIndex(x=>x[0]==='LD'&&x[2]==='s'&&x[3]===1920&&x[4]===3)+entry[4]+2
A(tail<tailRead);A.equal(rows[tail].writes,7n);A.equal(rows[tailRead].reads,7n);A.equal(live[tail]&mask(0,512),0n);A.equal(incoming[tailRead]&7n,7n)
// Tail write dominates its read, and no intervening projected write touches those bits.
const bypass=new Set([entry[4]]);for(let i=entry[4];i<entry[5];i++)if(bypass.has(i)&&i!==tail)for(const e of rows[i].edges)bypass.add(e);A(!bypass.has(tailRead));for(let i=tail+1;i<tailRead;i++)A.equal(rows[i].writes&7n,0n)
// Refine ISA with exact code at TABLE and exact 2-bit status when loaded.
// Other values remain unknown. Branches on unknowns retain both successors.
// Join must-definitions only at the same (IP,code,status,tmp) abstract state.
const unknown=null,states=new Map(),queue=[],i0=entry[5];let cursor=0,transitions=0
function offer(ip,c,s,t,defined){const k=JSON.stringify([ip,c,s,t]),old=states.get(k);const v=old===undefined?defined:old&defined;if(old===v)return;states.set(k,v);queue.push([ip,c,s,t,k])}
offer(i0,null,null,null,0n)
while(cursor<queue.length){const [ip,c,s,t,k]=queue[cursor++],defined=states.get(k),r=rows[ip],out=defined|r.writes,x=isa.rom[ip-i0],[op,d,a,b,z]=x
 const val=v=>typeof v==='number'?v:v==='code'?c:v==='s'?s:v==='tmp'?t:null
 let combos=[[c,s,t]],edges=r.edges
 if(op==='TABLE'){A.equal(d,'code');for(let n=0;n<81;n++){offer(i0+isa.labels[a[n]],n,s,t,out);transitions++}continue}
 if(op==='Z'||op==='NZ'){const v=val(d);if(v!==null)edges=[(v===0)===(op==='Z')?i0+isa.labels[a]:ip+1]}
 else if(op==='LD'&&d==='s'){A.equal(z,2);A.equal(b,F.status[0]);combos=[0,1,2,3].map(v=>[c,v,t])}
 else if(op==='MOV'&&d==='s'){A.equal(a,0);combos=[[c,0,t]]}
 else if(['EQ','LT','SHL'].includes(op)&&d==='tmp'){const v=val(a),w=val(b);combos=[[c,s,(v===null||w===null)?null:op==='EQ'?Number(v===w):op==='LT'?Number(v<w):null]]}
 else if(['MOV','ADD','MUL'].includes(op)&&d==='code'){A(ip<table);combos=[[null,s,t]]}
 else if(!['ST','J','END','Z','NZ'].includes(op))A(!['code','s','tmp'].includes(d),'unclassified tracked write '+ip)
 for(const e of edges){A(r.edges.includes(e));for(const [cc,ss,tt] of combos){offer(e,cc,ss,tt,out);transitions++}}
}
const refinedMissing=[];for(const [k,d] of states){const [ip,c,s,t]=JSON.parse(k),m=rows[ip].reads&~d;if(m)refinedMissing.push({ip,code:c,status:s,tmp:t,missingBits:bits(m)})}
const refined={states:states.size,workItems:cursor,transitions,missingStates:refinedMissing.length,missingSites:new Set(refinedMissing.map(x=>x.ip)).size,examples:refinedMissing.slice(0,20)}
const out={source:Object.fromEntries(['d04_word_rom.js','d04_isa_rom.js','D04_MICROPROGRAM_CONTRACT.json','D04_SHA48_MICROPROGRAM.json','d04_composition.js'].map(n=>[n,H(n)])),sites:rows.length,classified,forwardIterations:iterations,backwardIterations:backward,phase,coarseMissing:{sites:missing.length,byWord:Object.fromEntries([7,9].map(w=>[w,missing.filter(x=>x.words.includes(w)).length])),ips:missing.map(x=>x.ip)},refined,gateTail:{write:tail,read:tailRead,priorRingLiveBits:bits(live[tail]&mask(0,512)),definedTailBits:bits(incoming[tailRead]&7n),writeDominatesRead:true,interveningWrites:0},machine_units:0,restore:0,fetch:0}
console.log(JSON.stringify(out,null,2))
