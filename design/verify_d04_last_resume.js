'use strict'
const A=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path'),{execFileSync}=require('node:child_process')
const r=require('./d04_resume'),last=require('./d04_last_resume'),m=require('./D04_RESUME_FIXTURE.json'),{gf}=require('./d04_composition')
const args=[3,r.tape(m.input21),'cold',Buffer.from(m.observer)]
const old=r.context(...args),ctx=last.context(...args)
if(process.argv[2]==='cold'){
 const a=last.restore(fs.readFileSync(process.argv[3]),process.argv[4],ctx)
 const u=last.advance(a,ctx)
 console.log(JSON.stringify({cost:u.cost,digest:last.seal(a,ctx).digest}));process.exit(0)
}
const frames=JSON.parse(execFileSync('python',['-B','-c','import replay_d04_fixture as f,json;print(json.dumps(f.load_frames()))'],{cwd:__dirname,encoding:'utf8'}))
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'d04-last-')),file=path.join(dir,'one')
const result={legacy:r.engine,candidate:last.engine,packets:frames.length,oldEdges:0,rejections:0,cold:[],newSHA:[]}
let next
try{
 for(let i=0;i<frames.length;i++){
  const raw=Buffer.from(frames[i]),digest=m.packetSHA256[i],a=r.restore(raw,digest,old)
  A.throws(()=>last.restore(raw,digest,ctx));result.rejections++
  // Explicit test-only cross-version import after verifying the old receipt.
  const s=last.seal(a,ctx)
  A.throws(()=>r.restore(s.bytes,s.digest,old));result.rejections++
  if(next){A.equal(next,s.digest);result.oldEdges++}
  result.newSHA.push(s.digest)
  const b=last.restore(s.bytes,s.digest,ctx),phase=Number(gf(a,'phase'))
  const x=r.advance(a,old),y=last.advance(b,ctx)
  A.equal(x.cost,y.cost);A.deepEqual(a.w,b.w);next=last.seal(b,ctx).digest
  if(!result.cold.includes(phase)){
   fs.writeFileSync(file,s.bytes,{flush:true})
   const cold=JSON.parse(execFileSync(process.execPath,[__filename,'cold',file,s.digest]))
   A.deepEqual(cold,{cost:y.cost,digest:next});result.cold.push(phase)
  }
  if(i===frames.length-1){A.equal(gf(b,'terminal'),2n);A.throws(()=>last.advance(b,ctx),/terminal/);result.terminal=2}
 }
}finally{fs.rmSync(dir,{recursive:true,force:true})}
A.equal(result.oldEdges,68);A.equal(result.cold.length,7)
console.log(JSON.stringify(result,null,2))
