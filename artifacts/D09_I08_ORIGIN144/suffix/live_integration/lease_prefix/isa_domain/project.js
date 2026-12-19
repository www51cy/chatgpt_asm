'use strict'
const fs=require('fs'), A=require('node:assert/strict'), D=require('./deps/m5/design/d04_composition'), ct=require('./deps/m5/design/D04_ARCHITECTURE_CONTRACT.json')
const {B,N,F,G,Words,project,cell,sf,gf}=D
require('./deps/m5/design/d04_word_journal')
const {encode,decode}=require('./deps/m5/design/d04_aligned'),{commit}=require('./deps/m5/design/d04_word')
const {pairs}=JSON.parse(fs.readFileSync('states.json'))
const unpack=s=>{let x=new Words(B+3*N),buf=Buffer.concat([Buffer.from(s,'base64'),Buffer.alloc(1)]);x.w=x.w.map((_,i)=>buf.readBigUInt64LE(8*i));return x}
function pack(x){let b=Buffer.alloc(480);x.w.forEach((v,i)=>b.writeBigUInt64LE(v,8*i));return b.subarray(0,479).toString('base64')}
const val=(x,j,k)=>Number(x.read(cell(j,k),2))
const file=fs.openSync('rows.csv','wx')
function write(a){fs.writeSync(file,a.join(',')+'\n')}
write(['tick','domain','case','word','result','status','pc','fault','child_cell','new','cost'])
for(const {pre,post,t} of pairs){
 let x=unpack(pre)
 A.equal(pack(x),pre);A.equal(gf(x,'phase'),5n);A.equal(gf(x,'slot_cursor'),0n)
 let pc=Number(sf(x,0,'pc')),start=48+4*pc
 function sample(a,domain,id){
  let word=[0,1,2,3].map(k=>val(a,0,start+k)).join('')
  let {a:ref,result}=project(a)
  let aligned=encode(a),{cost}=commit(aligned),y=decode(aligned)
  A.equal(gf(a,'work_remaining')-gf(y,'work_remaining'),BigInt(cost))
  D.sg(ref,'work_remaining',gf(y,'work_remaining'))
  A.deepEqual(ref.w,y.w)
  if(domain==='actual')A.equal(pack(y),post)
  let changed=[]
  for(let k=0;k<92;k++)if(val(a,1,k)!==val(y,1,k))changed.push(k)
  A.ok(changed.length<=1)
  write([t,domain,id,word,result,sf(y,0,'status'),sf(y,0,'pc'),sf(y,0,'fault'),changed[0]??-1,changed.length?val(y,1,changed[0]):-1,cost])
 }
 sample(x,'actual',0)
 if(!t)continue
 for(let k=0;k<92;k++)for(let v=0;v<3;v++)if(val(x,0,k)!==v){
  let a=x.clone();a.write(cell(0,k),2,BigInt(v));sample(a,'cell',3*k+v)
 }
 for(let w=0;w<81;w++){
  let a=x.clone()
  for(let k=0;k<4;k++)a.write(cell(0,start+k),2,BigInt(Math.floor(w/3**(3-k))%3))
  sample(a,'word',w)
 }
 A.equal(pack(x),pre)
}
fs.closeSync(file)
