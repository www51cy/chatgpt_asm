'use strict'
const fs=require('fs'),A=require('node:assert/strict'),path=require('path')
const H=x=>require('crypto').createHash('sha256').update(x).digest('hex')
const base=path.resolve(__dirname,'../unified/candidate'),classic=path.resolve(process.env.M5_DESIGN||path.join(__dirname,'../../../m5/design'))
const {candidate_files_sha256:files}=require('../unified/manifest.json')
A.equal(H(Object.keys(files).sort().map(k=>files[k]+'  '+k).join('\n')),'122462a95759516f208f7cd3a699d9c71fcaf0613d822f92a0eda01cbc02cda4')
const old={...files,'d04_isa_rom.js':'7e979e2e46bce0216c4a757d3c177eada8497349d5efddaa830447e527dcf38e','d04_composition.js':'2e2a3a28e2357d8c579a6a0683c255c8a86b3570ca084011600861bcef382ff9'}
for(const [dir,checks] of [[base,files],[classic,old]])for(const [name,sha] of Object.entries(checks))A.equal(H(fs.readFileSync(dir+'/'+name)),sha,name)
const D=require(base+'/d04_composition'),{gf,sg,sf,ss,cell,G,handle}=D
const R=require(base+'/d04_resume'),{invariant}=require(base+'/d04_word_guard')
const commits=[base,classic].map(d=>{
 const {commit}=require(d+'/d04_word'),r=require(d+'/d04_resume')
 return (a,ext)=>{
  if(d===base)return commit(a,ext)
  const y=r.unpack(R.pack(a),3),receipt=commit(y,ext)
  a.w=y.w.slice();return receipt
 }
})
const size=512,blank=()=>Buffer.alloc(size)
const get=(a,i,f)=>Number(sf(a,i,f)),status=(a,i)=>get(a,i,'status'),epoch=(a,i)=>get(a,i,'slot_epoch')
const at=(a,i,k)=>Number(a.read(cell(i,k),2))
const word=(a,i,k)=>Array.from({length:4},(_,n)=>at(a,i,48+4*k+n))
const asInt=w=>w.reduce((z,v)=>3*z+v,0)
function pending(a,i){
 const h=sf(a,i,'child'),j=Number(h>>1n&255n)
 return h&&j<3&&status(a,j)===1&&handle(j,epoch(a,j))===h&&sf(a,j,'parent')===handle(i,epoch(a,i))?j:-1
}
// 0..3 epoch, 4 stride, 5..7 source, 8..12 pending handle, 13 cursor+1,
// 14 validation, 15 alloc+1, 16 reader+1, 17 role kind, 18..28 seal ranks,
// 29..72 reserved trits+1, 73..468: 44*(source+1, tick64). Rest zero.
function bind(a,i,h){
 const j=pending(a,i)
 h.writeUInt32LE(status(a,i)?epoch(a,i):0)
 h.writeUIntLE(j<0?0:Number(sf(a,i,'child')&0xffffffffffn),8,5)
 // High epoch bit occupies bit 40 of the handle (stored separately).
 h[469]=j<0?0:Number(sf(a,i,'child')>>40n)
}
function fresh(a){const h=[blank(),blank(),blank()];h.forEach((b,i)=>bind(a,i,b));return h}
function inspect(a,h,c){
 invariant(a,c);A.equal(h.length,3)
 for(let i=0;i<3;i++){
  const b=h[i];A(Buffer.isBuffer(b)&&b.length===size)
  A.equal(b.readUInt32LE(),status(a,i)?epoch(a,i):0)
  const j=pending(a,i)
  A.equal(BigInt(b.readUIntLE(8,5))+(BigInt(b[469])<<40n),j<0?0n:sf(a,i,'child'))
  if(!status(a,i))A(b.equals(blank()))
  if(j<0)A(!b.subarray(8).some(Boolean))
  A(b[4]<92&&[0,1,6].includes(b[5])&&b[6]<92&&b[7]<4&&b[13]<=92&&b[14]<=1&&b[15]<=11&&b[16]<=11&&b[17]<=2)
  A(!b.subarray(470).some(Boolean))
 }
}
function prepare(a,i,h){
 const pc=get(a,i,'pc'),w=word(a,i,pc),op=3*w[0]+w[1],arg=3*w[2]+w[3]
 const mode=asInt(word(a,i,(pc+9)%11))===8&&asInt(word(a,i,(pc+10)%11))===8
 const ext=mode&&[1,2,3,5].includes(op)
 const j=pending(a,i),b=h[i],p=get(a,i,'p0'),v=get(a,i,'r0')
 const q={i,j,pc,op,arg,ext,p,v,ptr:p,reg:v,w}
 if(j<0||ext)return q
 const read=k=>at(a,j,k)
 if(op===4){
  const rank=b[18+pc]
  for(let k=18;k<29;k++)if(b[k]>rank)b[k]--
  b[18+pc]=11
 }
 if(op===1)b[16]=pc+1
 if(op===7&&b[14]&&read(p)<3&&v<3){
  for(let k=0;k<92;k++)if(read(k)===3){q.reg=(v+3-read(p))%3;break}
 }
 if(op!==2||arg%2||!b[4]||!b[5]||b[7]!==v||v===3)return q
 if(!b[17]&&b[5]===1){
  const alloc=b[15]-1,reader=b[16]-1
  let seal=-1
  for(let k=0;k<11;k++)if(k!==pc&&k!==alloc&&k!==reader&&b[k+18]&&(seal<0||b[k+18]>b[seal+18]))seal=k
  if(alloc>=0&&reader>=0&&seal>=0&&new Set([alloc,reader,pc]).size===3){
   const cells=[]
   for(const [k,o] of [[alloc,0],[reader,1],[seal,4]])cells.push([4*k,Math.floor(o/3)],[4*k+1,o%3])
   w.forEach((z,k)=>cells.push([pc*4+k,z]))
   if(cells.every(([k,z])=>[3,z].includes(read(48+k)))){
    b[17]=2;for(const [k,z] of cells)b[29+k]=z+1
   }
  }
 }
 if(b[17]!==2&&b[5]!==6)return q
 const cursor=b[13]?b[13]-1:p
 q.ptr=cursor
 if(!b[17])return q
 for(let k=48;k<92;k++)if(b[k-19]===v+1&&read(k)===3){q.ptr=k;return q}
 let same=-1,first=-1
 for(let l=0;l<92;l++){
  const k=(cursor+l*b[4])%92
  if(k>=48&&b[k-19])continue
  if(read(k)===3){q.ptr=k;return q}
  if(first<0)first=k
  if(same<0&&read(k)===v)same=k
 }
 q.ptr=same>=0?same:first
 return q
}
function finish(a,h,q){
 const {i,j,op,arg,pc,w,ptr,v,ext}=q,b=h[i]
 if(!status(a,i))return
 if(ext){
  if(op===1||op===2)b.fill(0,5,8)
  if(op===2&&j>=0&&(arg===0||arg===2||arg===8)){
   const k=get(a,i,arg===2?'p1':'p0')
   if(k>=48)b.fill(0,73+9*(k-48),82+9*(k-48))
  }
  return
 }
 if(op===1||op===6){b[5]=op;b[6]=op===6&&arg!==8?arg:ptr;b[7]=get(a,i,'r0')}
 if(j<0){
  if(op===0&&pending(a,i)>=0){b.fill(0,8);b[15]=pc+1;bind(a,i,b)}
  return
 }
 if(op===4&&status(a,j)===2){
  let time=-1n
  for(let k=48;k<92;k++){
   const off=73+9*(k-48)
   if(b[off]&&b.readBigUInt64LE(off+1)>=time){
    time=b.readBigUInt64LE(off+1);q.grant=[Number(time),k,b[off]-1,(k+93-b[off])%92]
   }
  }
  if(q.grant)h[j][4]=q.grant[3]
  b.fill(0,8);return
 }
 if(op!==2||arg%2||v===3)return
 A.equal(at(a,j,ptr),v)
 const src=b[5]&&b[7]===v
 if(src&&b[5]===1&&b[6]===ptr&&ptr>=48)b[14]=1
 if(ptr>=48){
  const off=73+9*(ptr-48),d=(ptr+92-b[6])%92
  b.fill(0,off,off+9)
  if(src&&d%2&&d%23){b[off]=b[6]+1;b.writeBigUInt64LE(gf(a,'tick_cursor'),off+1)}
 }
 if(src&&b[4]){
  if(b[5]===6||b[17]===2)b[13]=1+(ptr+b[4])%92
  if(!b[17]&&w.every((z,k)=>[3,z].includes(at(a,j,48+4*pc+k)))){
   b[17]=1;w.forEach((z,k)=>b[29+4*pc+k]=z+1)
  }
 }
}
function step(state,c,observe){
 inspect(state.a,state.h,c)
 const a=state.a.clone(),h=state.h.map(b=>Buffer.from(b)),p=Number(gf(a,'phase')),i=Number(gf(a,'slot_cursor')),t=gf(a,'tick_cursor')
 A(p<7)
 const active=p===5&&status(a,i)===2&&a.read(G.active_mask[0]+i,1)
 const fee=active?4096:p===3?128:0
 if(fee)A(gf(a,'work_remaining')>=BigInt(fee+(p===5?1072:512)),'history credit')
 const q=active?prepare(a,i,h):null
 if(q){ss(a,i,'p0',q.ptr);ss(a,i,'r0',q.reg)}
 const pre=observe?R.pack(a):null
 const receipt=commits[Number(Boolean(q?.ext))](a,{word:c.t.at(t),length:c.t.length})
 const post=observe?R.pack(a):null
 if(q){
  if(q.ptr!==q.p)ss(a,i,'p0',q.p)
  if(q.reg!==q.v)ss(a,i,'r0',q.v)
  finish(a,h,q)
 }
 if(p===3||p===5)for(let k=0;k<3;k++){
  if(!status(a,k)||epoch(a,k)!==epoch(state.a,k)){h[k]=blank();bind(a,k,h[k])}
 }
 if(fee)sg(a,'work_remaining',gf(a,'work_remaining')-BigInt(fee))
 inspect(a,h,c)
 if(observe)observe({pre,post})
 return {a,h,receipt:{...receipt,fee},q}
}
const engine=H(fs.readFileSync(__filename))
function checkpoint({a,h},c){
 inspect(a,h,c)
 const bytes=Buffer.concat([Buffer.from(engine+c.t.sha,'hex'),Buffer.from(R.pack(a),'base64'),...h])
 return {bytes,digest:H(bytes)}
}
function restore(bytes,expected,c){
 A.equal(bytes.length,2079);A.equal(H(bytes),expected)
 A.equal(bytes.subarray(0,64).toString('hex'),engine+c.t.sha)
 const a=R.unpack(bytes.subarray(64,543).toString('base64'),3)
 const h=[0,1,2].map(i=>Buffer.from(bytes.subarray(543+size*i,543+size*(i+1))))
 inspect(a,h,c);return {a,h}
}
module.exports={D,R,H,step,checkpoint,restore,fresh,bind,inspect,pending,at,engine}
