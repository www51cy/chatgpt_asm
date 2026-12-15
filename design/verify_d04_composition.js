'use strict'
const A=require('node:assert/strict'),{Words,cell,project:reference,wide,put,B,N,G,sf,ss,gf,sg,handle,free}=require('./d04_composition')
function suite(project=reference,snapshot){
const get=(a,i,k)=>Number(a.read(cell(i,k),2)),set=(a,i,k,v)=>a.write(cell(i,k),2,BigInt(v))
function init(C=3){
 let a=new Words(B+N*C)
 sg(a,'phase',5);sg(a,'work_remaining',4096+16384*C);sg(a,'tick_cursor',7)
 for(let i=0;i<C;i++){
  if(i===0){ss(a,i,'status',2);ss(a,i,'slot_epoch',1);mask(a,i,1)}
  else free(a,i,0)
 }
 return a
}
function mask(a,i,v){for(let f of ['active_mask','occupied_at_start_mask'])a.write(G[f][0]+i,1,BigInt(v))}
function word(a,pc,n){for(let i=3;i>=0;i--){set(a,0,48+4*pc+i,n%3);n=Math.floor(n/3)}}
function pending(a,full){
 ss(a,0,'child',handle(1,1));ss(a,1,'parent',handle(0,1));ss(a,1,'status',1);ss(a,1,'slot_epoch',1)
 a.write(G.occupied_at_start_mask[0]+1,1,1n)
 if(full)for(let k=0;k<92;k++)set(a,1,k,0)
}
let stats={encodings:0,capacity:0,maxISA:0,phaseCosts:[],witness:[]}
function check(a){
 let before=a.w.slice(),u=project(a);A.deepEqual(a.w,before)
 stats.maxISA=Math.max(stats.maxISA,u.cost);return u
}
for(let pc=0;pc<11;pc++)for(let n=0;n<81;n++){
 let a=init(),op=Math.floor(n/9),d=n%9
 word(a,pc,n);ss(a,0,'pc',pc);ss(a,0,'p0',42);ss(a,0,'p1',43);ss(a,0,'r1',1)
 set(a,0,42,2);set(a,0,43,1);set(a,0,0,1);set(a,0,7,2)
 if(op===4||op===2&&[0,2,8].includes(d))pending(a,op===4)
 let u=check(a),b=u.a,read=f=>Number(sf(b,0,f))
 A.equal(gf(b,'slot_cursor'),1n)
 A.equal(read('pc'),op===5?(d===1?0:pc):(pc+1+(op>=7?d:0))%11)
 A.equal(read('status'),op===5?(d===1?0:3):2)
 A.equal(read('fault'),+(n>=47&&n<=53))
 if(op===0||op===4)A.equal(sf(b,1,'status'),op===0?1n:2n)
 if(op===1)A.deepEqual([read('r0'),read('r1')],[[2,1],[0,1],[2,1],[0,1],[1,1],[0,2],[1,1],[0,2],[0,1]][d])
 if(op===2)A.equal(get(b,[0,2,8].includes(d)?1:0,[2,3,5].includes(d)?43:42),[0,0,1,1,0,1,1,1,1][d])
 if(op===3)A.deepEqual([read('p0'),read('p1')],[[43,43],[42,44],[1,43],[0,43],[42,2],[42,0],[43,43],[42,42],[43,42]][d])
 if(op===6)A.equal(read('r0'),get(a,0,d===8?42:d))
 stats.encodings++
}
for(let C=1;C<=243;C++){
 let a=init(C)
 for(let i=1;i<C-1;i++)ss(a,i,'slot_epoch',4294967295)
 let u=check(a)
 A.equal(u.result,C===1?'refuse':'advance')
 if(C>1){A.equal(sf(u.a,0,'child'),handle(C-1,1));A.equal(sf(u.a,C-1,'parent'),handle(0,1))
 a.write(G.occupied_at_start_mask[0]+C-1,1,1n);A.equal(check(a).result,'refuse')}
 stats.capacity++
}
for(let n of [0,46,36,45]){
 let a=init();pending(a,false);word(a,0,n)
 A.equal(check(a).result,n===36?'fault':n===45?'halt':'refuse')
}
for(let old of [0,1])for(let p of [47,48])for(let epoch of [1,2]){
 let a=init();pending(a,true);mask(a,1,1);word(a,0,18)
 ss(a,1,'slot_epoch',epoch);ss(a,1,'status',3);ss(a,1,'fault',1);ss(a,0,'p0',p);ss(a,0,'r0',1);set(a,1,p,old)
 let b=check(a).a,rev=epoch===1&&p===48&&!old
 A.equal(sf(b,1,'status'),rev?2n:3n);A.equal(sf(b,1,'fault'),rev?0n:1n);A.equal(sf(b,0,'fault'),BigInt(epoch===2))
 A.equal(get(b,1,p),epoch===1?1:old)
 A.equal(project(b).result,rev?'advance':'skip')
}
{
 let a=init();pending(a,true);word(a,0,36)
 let b=check(a).a;A.equal(sf(b,1,'born_tick'),7n);A.equal(project(b).result,'skip')
 ss(a,1,'status',2);mask(a,1,1);ss(a,1,'born_tick',2);A.equal(sf(check(a).a,1,'born_tick'),2n)
 word(a,0,45);A.equal(check(a).result,'release')
}
function compose(a,token,bypass=false){
 let costs=[]
 for(let p=0;p<=6;p++)for(let j=0;j<([0,6].includes(p)?1:3);j++){
  A.equal(Number(gf(a,'phase')),p);A.equal(Number(gf(a,'slot_cursor')),j)
  const u=project(a,{word:BigInt(token),length:100000n})
  if(bypass&&p===5&&j===0)for(let f of ['r0','r1'])ss(u.a,0,f,sf(a,0,f))
  costs.push(u.cost);a=u.a
 }
 A.equal(gf(a,'phase'),0n);A.equal(gf(a,'work_remaining'),0n);A.equal(wide(a,...G.active_mask),0n)
 return {a,costs}
}
function start(a){sg(a,'phase',0);sg(a,'work_remaining',0);mask(a,0,0);mask(a,1,0);return a}
for(let t of [0,0x4e2d,0x10ffff,0x110000]){
 let a=start(init());word(a,0,27)
 let u=compose(a,t);A.equal(gf(u.a,'tick_cursor'),8n);A.equal(sf(u.a,0,'p0'),1n)
 stats.phaseCosts.push([t,u.costs])
}
for(let r of [0,1])for(let bypass of [false,true]){
 let a=init();pending(a,false);start(a)
 ss(a,0,'r0',2);ss(a,0,'r1',r);ss(a,0,'p0',68);ss(a,0,'p1',63);set(a,0,68,2)
 ;[18,21,17,9,20].forEach((n,i)=>word(a,i,n))
 for(let k=0;k<5;k++){
  a=compose(a,0x110000,bypass&&k===3).a
  A.equal(sf(a,0,'pc'),BigInt(k+1))
 }
 let pair=[get(a,1,68),get(a,1,63)]
 A.deepEqual(pair,[2,r?(bypass?0:1):2]);stats.witness.push({r,bypass,pair})
}
// Supplement after the preregistered checks: actual E5 content, legal synthetic PC.
// This tests a fixed address conflict and its absence. No founder migration.
const E=require('./d04_v03_origin_evidence.json').gate
stats.E5=[]
for(const age of [0,39999,40000]){
 let a=start(init());sg(a,'tick_cursor',age)
 E.x.forEach((v,i)=>set(a,0,i,v))
 ss(a,0,'status',3);ss(a,0,'fault',1);ss(a,0,'pc',7)
 let {a:b,costs}=compose(a,0x110000)
 let row=[get(b,0,76),...['status','fault','pc','p0'].map(f=>Number(sf(b,0,f)))]
 A.deepEqual(row,age===40000?[3,0,0,0,0]:[1,2,0,8,1])
 stats.E5.push({age,row,costs})
}
stats.gateJoint=[]
for(let r of [0,1])for(let bypass of [false,true]){
 let a=init();pending(a,false);start(a);E.x.forEach((v,i)=>set(a,0,i,v))
 ss(a,0,'r0',2);ss(a,0,'r1',r);ss(a,0,'p0',68);ss(a,0,'p1',63);set(a,0,68,2)
 ;[18,21,17,9,20].forEach((n,i)=>word(a,i,n))
 let counts=[]
 for(let k=0;k<5;k++){
  let u=compose(a,0x110000,bypass&&k===3);a=u.a
  counts.push(u.costs.reduce((s,x)=>s+x,0))
  A.equal(get(a,0,76),1);A.equal(sf(a,0,'pc'),BigInt(k+1))
 }
 let pair=[get(a,1,68),get(a,1,63)]
 A.deepEqual(pair,[2,r?(bypass?0:1):2]);stats.gateJoint.push({r,bypass,pair,counts})
}
for(let [word,length,code] of [[0xd800n,10n,2],[0n,7n,1],[0n,0n,3]]){
 let a=start(init());if(code===3)sg(a,'tick_cursor',(1n<<64n)-1n)
 let {a:b}=project(a,{word,length});A.equal(gf(b,'terminal'),BigInt(code));A.equal(gf(b,'phase'),7n)
 A.equal(gf(b,'tick_cursor'),gf(a,'tick_cursor'))
}
for(let r of [0,1,2,3])for(let pc=0;pc<11;pc++)for(let arg=0;arg<9;arg++){
 let a=init();ss(a,0,'pc',pc);ss(a,0,'r0',r);word(a,pc,63+arg)
 A.equal(sf(check(a).a,0,'pc'),BigInt((pc+1+(r===0?arg:0))%11))
}
stats.branch=396
// Exploratory downstream consumption. All other child cells are supplied,
// including JUMP+2 and the prefix 100. Never count these as endogenous work.
stats.consumption=[]
for(let bypass of [false,true])for(let missing of [false,true]){
 let a=init();pending(a,true);start(a)
 E.x.forEach((v,i)=>set(a,0,i,v))
 for(let k of [63,68])set(a,1,k,3)
 if(missing)set(a,1,91,3)
 ;[2,2,0,2].forEach((v,k)=>set(a,1,48+k,v));set(a,1,60,1)
 ss(a,0,'r0',2);ss(a,0,'r1',1);ss(a,0,'p0',68);ss(a,0,'p1',63);set(a,0,68,2)
 ;[18,21,17,9,20,36,45].forEach((n,i)=>word(a,i,n))
 let rows=[]
 for(let k=0;k<8;k++){
  let u=compose(a,0x110000,bypass&&k===3);a=u.a
  if(snapshot)snapshot(a,bypass,missing,k)
  let row=['status','pc','p0','p1'].map(f=>Number(sf(a,1,f)))
  rows.push([k,...row,get(a,1,68),get(a,1,63),Number(sf(a,0,'status')),u.costs])
  if(k===5)A.deepEqual(row,missing?[1,0,0,0]:[2,0,0,0])
  if(k===6&&!missing)A.equal(row[1],3)
 }
 A.equal(get(a,1,68),2);A.equal(get(a,1,63),bypass?0:1)
 A.deepEqual(rows[7].slice(1,5),missing?[1,0,0,0]:bypass?[2,4,1,0]:[2,4,0,1])
 A.equal(sf(a,0,'status'),missing?3n:0n)
 stats.consumption.push({bypass,missing,rows})
}
return {stats,init,word,pending,mask,start,compose}}
module.exports=suite
if(require.main===module)console.log(JSON.stringify(suite().stats,null,2))
