'use strict'
// External design codec. A snapshot is valid at a completed unit, never inside it.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto')
const A=require('node:assert/strict')
const {B,N,G,Words,gf,wide}=require('./d04_composition')
const {Q}=require('./d04_transaction'),{encode,decode,Aligned}=require('./d04_aligned')
const {commit}=require('./d04_bounded')
const hash=x=>crypto.createHash('sha256').update(x).digest('hex')
const json=x=>JSON.stringify(x)
const files=['d04_resume.js','d04_bounded.js','d04_control.js','d04_aligned.js','d04_units.js','d04_isa_rom.js','d04_transaction.js','d04_composition.js',
 ...['ARCHITECTURE_CONTRACT','GENERATION_LIFECYCLE_CONTRACT','ENVIRONMENT_CONTROL_CONTRACT','MICROPROGRAM_CONTRACT','SHA48_MICROPROGRAM'].map(x=>'D04_'+x+'.json')]
const sources=Object.freeze(Object.fromEntries(files.map(f=>[f,hash(fs.readFileSync(path.join(__dirname,f)))])))
const engine=hash(json(sources)),format='asm-d04-design-le-v1',MAX=(1n<<64n)-1n
function tape(words){
 const b=Buffer.alloc(words.length*3)
 for(let i=0;i<words.length;i++){
  const v=words[i];A(Number.isInteger(v)&&v>=0&&v<2**21);b.writeUIntLE(v,3*i,3)
 }
 const length=BigInt(words.length)
 return Object.freeze({length,sha:hash(b),at:t=>t>=0n&&t<length?BigInt(b.readUIntLE(3*Number(t),3)):undefined})
}
function context(C,t,run,log=Buffer.alloc(0)){
 A(Number.isInteger(C)&&C>=1&&C<=243&&typeof run==='string'&&run.length&&Buffer.isBuffer(log))
 return Object.freeze({C,t,identity:Object.freeze({format,engine,profile:'D04-v04/direct-aligned',C,run,
  tape21LE:t.sha,words:String(t.length),observerBytes:log.length,observerSHA:hash(log)})})
}
function pack(a){
 const c=a instanceof Aligned?decode(a):a
 A.equal(a.w.length,Math.ceil(a.bits/64))
 A.equal(a.w.at(-1)>>BigInt(a.bits-64*(a.w.length-1)),0n)
 const b=Buffer.alloc(c.w.length*8)
 c.w.forEach((v,i)=>b.writeBigUInt64LE(v,i*8))
 return b.subarray(0,Math.ceil(c.bits/8)).toString('base64')
}
function unpack(data,C){
 A(Number.isInteger(C)&&C>0&&C<=243)
 const a=new Words(B+N*C),b=Buffer.from(data,'base64')
 A.equal(b.length,Math.ceil(a.bits/8));A.equal(b.toString('base64'),data)
 const all=Buffer.alloc(a.w.length*8);b.copy(all)
 for(let i=0;i<a.w.length;i++)a.w[i]=all.readBigUInt64LE(8*i)
 A.equal(pack(a),data)
 return encode(a)
}
function valid(x){return x!==undefined&&x<=0x110000n&&(x<0xd800n||x>0xdfffn)}
function check(a,ctx){
 const C=Q(a);A.equal(C,ctx.C)
 const p=Number(gf(a,'phase')),t=gf(a,'tick_cursor'),word=ctx.t.at(t)
 if(p===7){
  const reason=t===MAX?3n:word===undefined?1n:!valid(word)?2n:0n
  A.equal(gf(a,'terminal'),reason)
 }else if(p){
  A(t<MAX&&valid(word));A.equal(gf(a,'input_scalar'),word)
  const j=Number(gf(a,'slot_cursor')),cost=[1024,32,2048,512,6144,1024+16*C,1024]
  const remaining=cost.slice(p).reduce((s,v,i)=>s+v*(p+i===6?1:C-(i===0?j:0)),0)
  const past=1+(p-1)*C+j,w=Number(gf(a,'work_remaining'))
  A(w>=remaining&&w<=4096+16384*C-past,'credit prefix or suffix')
 }
 return p
}
function advance(a,ctx){
 A.notEqual(check(a,ctx),7,'terminal')
 const ext={length:ctx.t.length,word:ctx.t.at(gf(a,'tick_cursor'))}
 const receipt=commit(a,ext,{direct:true})
 check(a,ctx);return receipt
}
// External integrity anchor must come from the accepted manifest. The digest
// inside the serialized object would not protect against a rewritten payload.
function seal(a,ctx){
 check(a,ctx)
 const bytes=Buffer.from(json({identity:ctx.identity,state:pack(a)}))
 return {bytes,digest:hash(bytes)}
}
function restore(bytes,digest,ctx){
 A(Buffer.isBuffer(bytes));A.equal(hash(bytes),digest,'manifest digest')
 const x=JSON.parse(bytes.toString('utf8'));A.deepEqual(x.identity,ctx.identity)
 const a=unpack(x.state,ctx.C);check(a,ctx)
 A(seal(a,ctx).bytes.equals(bytes),'noncanonical encoding')
 return a
}
// A stronger admission option for synthetic within-tick fixtures. Anchor
// comes from an independently supplied ADMIT image; no cross-tick search.
function prefix(a,start,ctx){
 A.equal(check(start,ctx),0);const p=check(a,ctx),c=ctx.C
 A.equal(gf(a,'tick_cursor'),gf(start,'tick_cursor'))
 let steps=p===0?0:p===7?1:1+(p-1)*c+Number(gf(a,'slot_cursor'))
 const b=unpack(pack(start),c)
 for(let i=0;i<steps;i++)advance(b,ctx)
 A.equal(pack(b),pack(a),'phase prefix mismatch')
 return steps
}
module.exports={pack,unpack,tape,context,seal,restore,advance,prefix,check,sources,hash,engine}
