'use strict'
const A=require('node:assert/strict'),fs=require('fs'),path=require('path')
const M=require('../resident_history/machine'),{D,R,H}=M,{sf,ss,gf,sg,cell,G}=D,rom=require('./rom')
const dirs=[path.resolve(__dirname,'../unified/candidate'),path.resolve(process.env.M5_DESIGN||path.join(__dirname,'../../../m5/design'))]
const engines=dirs.map(d=>({r:require(d+'/d04_resume'),commit:require(d+'/d04_word').commit}))
const hash=H(Buffer.concat([Buffer.from(M.engine),fs.readFileSync(__filename),fs.readFileSync(__dirname+'/rom.js')]))
// Actions include 12 for dispatch/debit. Accesses to the packed D04 bus include address,
// register reads, field handling and result. 64-bit unaligned timestamps cross <=2 words.
const cost={MOV:14,ADD:16,SUB:16,MUL:16,MOD:16,DIV:16,B:16,H:21,S:24,TGET:28,TSET:32,R:29,F:32,CELL:30,ZERO:16,EPOCH:25,GRANT:24,TIME:26}
const programs={},bounds={}
for(const [name,list] of Object.entries(rom)){
 const names=new Set(['i','j'])
 const dist=Array(list.length+1).fill(0)
 for(let ip=list.length-1;ip>=0;ip--){
  const [op,d,x,y,z]=list[ip];A(cost[op]<=32)
  for(const r of [d,x,y,z])if(typeof r==='string'&&/^[a-z]/.test(r)&&!['p0','p1','r0','status','slot_epoch','child'].includes(r))names.add(r)
  if(op==='B')A(z>ip&&z<=list.length)
  dist[ip]=1+Math.max(dist[ip+1],op==='B'?dist[z]:0)
 }
 const map=Object.fromEntries([...names].map((v,i)=>[v,i]))
 // Marker registers are dead before the writer arm. Overlay two of them.
 if(name==='pre'){map.same=map.m1;map.first=map.m2}
 const slots=[...new Set(Object.values(map))]
 slots.forEach((k,i)=>{for(const n of names)if(map[n]===k)map[n]=i})
 A(slots.length<=30,name+slots.length)
 programs[name]={map,list,clear:slots.length}
 // ENTRY, END, register clears, H + table (pre/age), selector (pre).
 bounds[name]={locations:list.length,registers:slots.length,max:dist[0]+slots.length+({pre:5,age:4,post:2})[name]}
}
A(bounds.age.max<=128&&bounds.pre.max+bounds.post.max<=4096)
function run(name,a,h,i){
 const {map,list,clear}=programs[name],r=Array(32).fill(0)
 let n=1,actions=27,peak=27
 const b=h[i];r[map.i]=i
 // Pending handle is zero, or carries the slot number in bits 1 and 2.
 if(name!=='post'){
  r[map.j]=b[8];n++;actions+=cost.H
  r[map.j]=[3,0,3,1,3,2][r[map.j]];n++;actions+=16;A(r[map.j]!==undefined)
 }
 const v=k=>typeof k==='string'?r[map[k]]:k
 const set=(k,val)=>{A(map[k]!==undefined);r[map[k]]=val}
 let grant=null
 while(r[30]<list.length){
  const [o,d,x,y,z]=list[r[30]++]
  n++;actions+=cost[o];peak=Math.max(peak,cost[o])
  switch(o){
   case 'B':{
    const l=v(d),m=v(y)
    if(x==='='?l===m:x==='!='?l!==m:x==='<'?l<m:l<=m)r[30]=z
    break}
   case 'MOV':set(d,v(x));break
   case 'ADD':set(d,v(x)+v(y));break
   case 'SUB':set(d,v(x)-v(y));break
   case 'MOD':set(d,v(x)%v(y));break
   case 'MUL':set(d,v(x)*v(y));break
   case 'DIV':set(d,Math.floor(v(x)/v(y)));break
   case 'R':set(d,Number(sf(a,v(x),y)));break
   case 'F':ss(a,i,d,v(x));break
   case 'H':set(d,b.readUInt8(v(x)+y));break
   case 'S':b.writeUInt8(v(y),v(d)+x);break
   case 'CELL':set(d,Number(a.read(cell(v(x),v(y)+z),2)));break
   case 'ZERO':h[v(d)].writeBigUInt64LE(0n,x);break
   case 'EPOCH':h[v(d)].writeUInt32LE(v(x));break
   case 'TGET':set(d,b.readBigUInt64LE(v(x)-358));break
   case 'TSET':b.writeBigUInt64LE(BigInt(v(x)),v(d)-358);break
   case 'TIME':set(d,gf(a,'tick_cursor'));break
   case 'GRANT':h[v(d)][4]=v(x);grant=[String(v('best')),v('dest'),v('src')-1,v(x)];break
   default:throw Error(o)
  }
 }
 let selector=false
 if(name==='pre'){selector=b[482]===1;n++;actions+=cost.H}
 for(let k=0;k<clear;k++){r[k]=0;n++;actions+=14}
 r[30]=0;n++;actions+=16;A(n<=bounds[name].max)
 return {n,actions,peak,grant,selector}
}
function step(state,c,observe){
 M.inspect(state.a,state.h,c)
 const a=state.a.clone(),h=state.h.map(b=>Buffer.from(b)),p=Number(gf(a,'phase')),i=Number(gf(a,'slot_cursor')),t=gf(a,'tick_cursor')
 A(p<7)
 const active=p===5&&Number(sf(a,i,'status'))===2&&!!a.read(G.active_mask[0]+i,1)
 const fee=active?4096:p===3?128:0
 if(fee)A(gf(a,'work_remaining')>=BigInt(fee+(p===5?1072:512)))
 const pre=active?run('pre',a,h,i):null
 const ext=active&&pre.selector
 const before=observe?R.pack(a):null
 const core=engines[+ext],y=ext?core.r.unpack(R.pack(a),3):a
 const rec=core.commit(y,{word:c.t.at(t),length:c.t.length})
 if(ext)a.w=y.w.slice()
 const after=observe?R.pack(a):null
 const end=active?run('post',a,h,i):p===3?run('age',a,h,i):null
 const used=(pre?.n||0)+(end?.n||0)
 A(used<=fee)
 if(fee)sg(a,'work_remaining',gf(a,'work_remaining')-BigInt(fee))
 M.inspect(a,h,c)
 if(observe)observe({pre:before,post:after})
 return {a,h,receipt:{...rec,fee,used,historyActions:(pre?.actions||0)+(end?.actions||0),historyPeak:Math.max(pre?.peak||0,end?.peak||0)},grant:end?.grant||null,ext}
}
module.exports={M,step,hash,bounds,cost}
