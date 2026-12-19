'use strict'
const A=require('node:assert/strict'),fs=require('fs'),path=require('path'),z=require('zlib')
const tmp=path.resolve(process.argv[2]),src=path.resolve(__dirname,'../unified/candidate'),dir=tmp+'/design'
const H=x=>require('crypto').createHash('sha256').update(x).digest('hex')
const m=require('../unified/manifest.json'),files=m.candidate_files_sha256
A.equal(H(Object.keys(files).sort().map(k=>files[k]+'  '+k).join('\n')),'122462a95759516f208f7cd3a699d9c71fcaf0613d822f92a0eda01cbc02cda4')
for(const [k,h] of Object.entries(files))A.equal(H(fs.readFileSync(src+'/'+k)),h)
A.throws(()=>require(src+'/d04_word_journal'),e=>e.actual==='11a95cb1d8a2ce56cd92266ec7de416c56929c0c56f15c69316cb0fd12b9c6c9'&&e.expected==='268a448263b85f8d73541653824f50b371a14f4360fbbb8992aa24319a408cc0')
fs.cpSync(src,dir,{recursive:true,errorOnExist:true,force:false})
const p=dir+'/d04_word_journal.js'
let s=fs.readFileSync(p,'utf8')
function patch(x,y){A.equal(s.split(x).length,2);s=s.replace(x,y)}
patch('268a448263b85f8d73541653824f50b371a14f4360fbbb8992aa24319a408cc0','11a95cb1d8a2ce56cd92266ec7de416c56929c0c56f15c69316cb0fd12b9c6c9')
patch("profile:'D04-v04/word'","profile:'I08-unified/word'")
patch("const word=fetch.map(x=>x[2]).join(''),[name,route,ptr,reg]=op_table[parseInt(word.slice(0,2),3)][parseInt(word.slice(2),3)].split(' ')",`const word=fetch.map(x=>x[2]).join(''),code=parseInt(word.slice(0,2),3),raw=parseInt(word.slice(2),3)
   const arg=[0,0,raw%2,[0,2,3][raw%3],0,0,raw,raw,raw][code]
   const [name,route,ptr,reg]=op_table[code][arg].split(' ')`)
patch("add('FETCH',{actor,pc,word,","add('FETCH',{actor,pc,word,raw,arg,")
patch('module.exports={context,','module.exports={projectUnit:unit,context,')
fs.writeFileSync(p,s)
const api=require(p),r=require(dir+'/d04_resume'),{sf,cell}=require(dir+'/d04_composition')
const tape=z.gunzipSync(fs.readFileSync(dir+'/d04_origin_tape.le21.gz'))
const c=api.context(3,Array.from({length:tape.length/3},(_,i)=>tape.readUIntLE(i*3,3)),'I08-unified-zero')
const old=fs.readFileSync(dir+'/d04_origin_root.json'),origin=JSON.parse(old)
A.equal(c.t.sha,origin.identity.tape21LE)
A.throws(()=>api.session(old,H(old),c),{code:'ERR_ASSERTION'})
const x=r.unpack(origin.state,3),root=r.seal(x,c)
const start=JSON.parse(z.gunzipSync(fs.readFileSync(path.resolve(__dirname,'../../U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200/start.json.gz'))))
const founder=Object.fromEntries(start.payload.nodes[0].items).mem.items
A.deepEqual(founder,Array.from({length:92},(_,k)=>Number(x.read(cell(0,k),2))))
A.equal(api.session(root.bytes,root.digest,c).seal().digest,root.digest)
fs.writeFileSync(tmp+'/root.json',root.bytes)
const stats={engine:api.engine,format:api.format,root:root.digest,rows:0,reads:0,writes:0,soft:0,changed_decode:0}
const dig=require('crypto').createHash('sha256')
async function test(){
 const input=require('readline').createInterface({input:fs.createReadStream(tmp+'/packets'),crlfDelay:Infinity})
 for await(const l of input){
  const [i,t,u,pre,post,cost,res]=JSON.parse(l)
  A.equal(i,stats.rows++)
  const a=r.unpack(pre,3),before=r.seal(a,c),q=api.projectUnit(before,c,1,before.digest)
  A.equal(r.pack(a),pre);A.equal(q.row.state.state,post);A.equal(q.row.receipt.cost,cost)
  const [f,...rest]=q.row.events
  A.equal(f.op,'FETCH');A.equal(f.result,res);A.equal(q.row.tick,String(t))
  const code=parseInt(f.word.slice(0,2),3)
  stats.changed_decode+=Number(f.raw!==f.arg)
  const io=rest.filter(e=>['READ','WRITE'].includes(e.op))
  if(res==='soft_fault')stats.soft++
  if(res==='advance'&&[1,2].includes(code)){
   A.equal(io.length,1);const [e]=io
   A.equal(e.cell,Number(sf(a,0,'p0')))
   if(code===1){A.equal(e.op,'READ');A.equal(e.from[0],0);A.equal(e.reg,'r0');stats.reads++}
   else {A.equal(e.op,'WRITE');A.equal(e.to[0],f.raw%2===1?0:Number(sf(a,0,'child')>>1n&255n));A.equal(e.value,Number(sf(a,0,'r0')));stats.writes++}
  }else A.equal(io.length,0)
  dig.update(q.bytes)
 }
 if(!process.env.SAMPLE)A.equal(stats.rows,53660)
 stats.unit_log_sha256=dig.digest('hex')
 console.log(JSON.stringify(stats,null,2))
}
test().catch(e=>{console.error(stats,e);process.exitCode=1})
