'use strict'
const fs=require('fs'),A=require('node:assert/strict'),z=require('zlib'),H=b=>require('crypto').createHash('sha256').update(b).digest('hex')
const w=process.argv[2],base=w+'/design/',alt=w+'/candidate/'
const {pairs,cases,counts,root,prefix}=require(w+'/inputs.json')
fs.cpSync(base,alt,{recursive:true})
function patch(f,x,y){
 const p=alt+f,s=fs.readFileSync(p,'utf8')
 A.equal(s.split(x).length,2);fs.writeFileSync(p,s.replace(x,y))
}
// Q already requires reciprocal ownership for every resolved pending child.
patch('d04_isa_rom.js',"label('alloc');eq('tmp','s',1);br('tmp','end')","label('alloc');eq('tmp','s',1);br('tmp','repeated')")
patch('d04_composition.js',"if(s===1)return 'refuse'","if(s===1)return name==='ALLOC'?advance():'refuse'")
const tape=z.gunzipSync(fs.readFileSync(base+'d04_origin_tape.le21.gz')),origin=require(base+'d04_origin_root.json')
A.equal(H(tape),origin.identity.tape21LE)
const ctx={C:3,t:{at:t=>BigInt(tape.readUIntLE(Number(t)*3,3))}}
const {B,N,Words,free,ss,sf,sg,gf,G,cell,handle,put}=require(base+'d04_composition')
const R=require(base+'d04_resume'),D=require(base+'d04_aligned')
const mem=(x,j)=>Array.from({length:92},(_,k)=>Number(x.read(cell(j,k),2)))
A.deepEqual(mem(R.unpack(origin.state,3),0),root)
const stats={},rows=['kind,tick,parent,child,pc,p0,r0,base,candidate,cost0,cost1,pc0,pc1,pre_sha,base_sha,candidate_sha']
function engine(path){
 const {commit}=require(path+'d04_word'),{project}=require(path+'d04_composition'),{invariant}=require(path+'d04_word_guard')
 const {pack,unpack}=require(path+'d04_resume'),{decode}=require(path+'d04_aligned')
 return pre=>{
  const x=unpack(pre,3);A.equal(invariant(x,ctx),5)
  const {a,result}=project(decode(x)),before=gf(x,'work_remaining')
  const {cost,peak}=commit(x);invariant(x,ctx)
  A(cost<=1072&&peak<=32);A.equal(before-gf(x,'work_remaining'),BigInt(cost))
  sg(a,'work_remaining',gf(x,'work_remaining'));A.deepEqual(a.w,decode(x).w)
  return {result,cost,post:pack(x),pc:Number(sf(x,0,'pc')),x}
 }
}
const f=engine(base),g=engine(alt)
function mword(x){const k=48+4*Number(sf(x,0,'pc'));return mem(x,0).slice(k,k+2).join('')==='00'}
function check(kind,t,a,b,x,pc,ptr,reg){
 const pre=R.pack(x),l=f(pre),r=g(pre)
 const v=stats[kind]??={n:0,changed:0,max0:0,max1:0,outcomes:{}}
 v.n++;v.changed+=l.post!==r.post;v.max0=Math.max(v.max0,l.cost);v.max1=Math.max(v.max1,r.cost)
 const key=l.result+'/'+r.result;v.outcomes[key]=(v.outcomes[key]||0)+1
 if((kind==='prior'&&mword(x))||kind.startsWith('pending')||(kind==='actual'&&t>0)){
  A.equal(key,'refuse/advance')
  for(const y of [l,r]){
   const expected=x.clone();sg(expected,'slot_cursor',1);ss(expected,0,'pc',y===l?pc:(pc+1)%11)
   sg(expected,'work_remaining',gf(x,'work_remaining')-BigInt(y.cost))
   A.equal(R.pack(expected),y.post)
  }
 }else{A.equal(l.post,r.post);A.equal(l.cost,r.cost)}
 A.equal(R.pack(x),pre)
 rows.push([kind,t,a,b,pc,ptr,reg,l.result,r.result,l.cost,r.cost,l.pc,r.pc,...[pre,l.post,r.post].map(s=>H(Buffer.from(s,'base64')))].join(','))
 return l
}
for(const [t,[pre,post,c]] of pairs.entries()){
 const x=D.decode(R.unpack(pre,3)),pc=Number(sf(x,0,'pc'))
 const l=check('actual',t,0,t?1:-1,x,pc,0,0)
 A.equal(l.post,post);A.equal(l.cost,c)
 A.equal(mem(l.x,1).filter(v=>v===3).length,92)
 A.equal(prefix[t][4],92)
}
function fixture(t,pc,ptr,reg,m,child){
 const x=new Words(B+3*N)
 for(let j=0;j<3;j++)free(x,j,0)
 for(const [k,v] of Object.entries({phase:5,tick_cursor:t,input_scalar:ctx.t.at(t),work_remaining:30000}))sg(x,k,v)
 put(x,...G.active_mask,1n);put(x,...G.occupied_at_start_mask,child?3n:1n)
 for(const [k,v] of Object.entries({slot_epoch:1,status:2,pc,p0:ptr,r0:reg,born_tick:Math.max(t-1,0)}))ss(x,0,k,v)
 if(child){
  ss(x,0,'child',handle(1,1));ss(x,1,'parent',handle(0,1));ss(x,1,'slot_epoch',1);ss(x,1,'status',1);ss(x,1,'born_tick',t-1)
 }
 for(const [j,arr] of [m,child].entries())if(arr)arr.forEach((v,k)=>x.write(cell(j,k),2,BigInt(v??3)))
 return x
}
for(const [kind,t,a,b,pc,p,r,m,ch] of cases){
 const x=fixture(t,pc,p,r,m,ch),l=check(kind,t,a,b,x,pc,p,r)
 if(kind==='prior'){
  const expected=mem(x,1);expected[p]=r
  counts.prior_delivered=(counts.prior_delivered||0)+Number(JSON.stringify(expected)===JSON.stringify(mem(l.x,1)))
 }
 if(kind==='fill'||kind==='seal'){
  A.equal(l.result,'advance');const expected=mem(x,1)
  if(kind==='fill'){A.equal(expected[p],3);expected[p]=r}
  else A.equal(sf(l.x,1,'born_tick'),BigInt(t))
  A.deepEqual(mem(l.x,1),expected);A.equal(sf(l.x,1,'status'),kind==='fill'?1n:2n)
  for(const [j,k] of [[0,'child'],[1,'parent']])A.equal(sf(l.x,j,k),sf(x,j,k))
 }
 if(kind==='reuse')A.equal(l.result,'fault')
}
for(let i=0;i<81;i++){
 const m=root.slice();m.splice(48,4,...i.toString(3).padStart(4,'0').split('').map(Number))
 const x=fixture(1,0,0,0,m,Array(92).fill(null))
 check(i<9?'pending_control':'other',1,-1,-1,x,0,0,0)
 if(i<9){
  const y=fixture(1,0,0,0,m,null)
  put(y,...G.occupied_at_start_mask,7n);put(y,...G.active_mask,7n)
  for(let j of [1,2]){ss(y,j,'status',2);ss(y,j,'slot_epoch',1);root.forEach((v,k)=>y.write(cell(j,k),2,BigInt(v)))}
  A.equal(check('full',1,-1,-1,y,0,0,0).result,'refuse')
 }
}
const csv=rows.join('\n')+'\n'
fs.writeFileSync(__dirname+'/paired.csv.gz',z.gzipSync(csv,{level:9}))
fs.writeFileSync(__dirname+'/SHA256SUMS',H(csv)+'  paired.csv\n')
console.log(JSON.stringify({counts,stats,rows:rows.length-1,sha:H(csv),candidate:['d04_isa_rom.js','d04_composition.js'].map(n=>H(fs.readFileSync(alt+n)))},null,2))
