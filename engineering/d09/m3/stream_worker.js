'use strict'
// M3 bounded streaming worker. Reuses the pinned observe.js traced adapter
// (original journal unit function, format and engine identity). No full-history
// load into Node: only one checkpoint state, at most one tail and one new unit.
const boot=process.hrtime.bigint(),startup=Math.round(process.uptime()*1e9)
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict'),rl=require('node:readline')
const file=path.join(__dirname,'../observe.js'),source=fs.readFileSync(file,'utf8')
const sha=b=>require('node:crypto').createHash('sha256').update(b).digest('hex')
A.equal(sha(source),'f46f613bdb18621f5a630d1a578bd29340fdb632fe5292b807fa09d765b01148')
const [rootFile,rootHash,run,activeDir]=process.argv.slice(2)
const lib=source.slice(0,source.indexOf('const dir=path.resolve(process.argv[2])'))+
 '\nconst evidence=[];'+source.slice(source.indexOf('function side('),source.indexOf('function verify(list)'))+
 '\nreturn {base,traced,r,strict,side}'
const {base,traced,r,side}=new Function('require','__filename','__dirname','dir',lib)(require('node:module').createRequire(file),file,path.dirname(file),activeDir)
const root={bytes:fs.readFileSync(rootFile),digest:rootHash},f=require('../multi/fixture')
A(root.bytes.equals(f.root.bytes)&&rootHash===f.root.digest&&run===f.run)
const c=traced.context(f.C,f.tape,run),elapsed=t=>Number(process.hrtime.bigint()-t)
const init=elapsed(boot)+startup
let packet=null,prev=null,n=null,ready=false,cache={checkpointBytes:0,tailBytes:0}
const bytes=b=>Buffer.from(b,'base64')
const guardRoot=()=>A(fs.readFileSync(rootFile).equals(root.bytes),'changed root')
function initState(q){
 guardRoot()
 const u=q.u;A(Number.isSafeInteger(u)&&u>=0&&u<=f.budget)
 if(u===0){
  A.equal(q.checkpoint,null);A.equal(q.checkpointDigest,null)
  base.inspect(root.bytes,rootHash,f.tape)
  packet={bytes:root.bytes,digest:rootHash};prev=rootHash;n=0
 }else{
  A(q.checkpoint!==null&&typeof q.checkpointDigest==='string')
  const b=bytes(q.checkpoint);A.equal(sha(b),q.checkpointDigest,'checkpoint digest')
  f.check(b,u,c)
  const row=JSON.parse(b)
  packet={bytes:Buffer.from(JSON.stringify(row.state)),digest:row.after};prev=sha(b);n=u
 }
 let tails=0,tailNs=0
 if(q.tail!==null&&q.tail!==undefined){
  f.check(bytes(q.tail),u+1,c)
  const t=process.hrtime.bigint(),x=traced.replay(packet,c,u+1,prev)
  A(x.bytes.equals(bytes(q.tail)),'tail replay mismatch')
  A.equal(x.digest,q.tailDigest)
  packet=x.packet;prev=x.digest;n=u+1;tails=1;tailNs=elapsed(t)
 }
 ready=true
 cache={checkpointBytes:packet.bytes.length,tailBytes:q.tail?bytes(q.tail).length:0}
 return {head:{index:n,digest:prev,state:packet.digest},tails,cache,profile:{init,open:0,validate:0,rows:0,tails,tailNs,starts:1}}
}
function report(x){process.stdout.write(JSON.stringify(x)+'\n')}
report({ok:true,ready:true,cache,profile:{init,rows:0,tails:0,starts:1},rss:process.resourceUsage().maxRSS})
const input=rl.createInterface({input:process.stdin,crlfDelay:Infinity,terminal:false})
input.on('line',line=>{
 try{
  guardRoot()
  const q=JSON.parse(line),t0=process.hrtime.bigint()
  if(q.cmd==='validate'){
   const rows=q.rows||[];let count=0,total=0
   for(const row of rows){
    const b=bytes(row.bytes);f.check(b,row.index,c);count++;total+=b.length
   }
   report({ok:true,profile:{validate:elapsed(t0),rows:count,bytes:total},rss:process.resourceUsage().maxRSS})
  }else if(q.cmd==='init'){
   const x=initState(q);report({ok:true,...x,rss:process.resourceUsage().maxRSS})
  }else if(q.cmd==='advance'){
   A(ready,'not initialized');A(q.u===n,'checkpoint mismatch');A(q.u<f.budget,'budget')
   const t=process.hrtime.bigint(),i=n+1,x=traced.replay(packet,c,i,prev)
   const b=x.bytes;f.check(b,i,c);A.equal(sha(b),x.digest)
   const core=elapsed(t),s=process.hrtime.bigint()
   const token=side(b,'SYNTHETIC_LIVE',rootHash)
   const sideNs=elapsed(s)
   const ufd=fs.openSync(q.unitPath,'wx',0o600)
   try{fs.writeSync(ufd,b);fs.fsyncSync(ufd)}finally{fs.closeSync(ufd)}
   packet=x.packet;prev=x.digest;n=i
   cache={checkpointBytes:packet.bytes.length,tailBytes:0}
   report({ok:true,head:{index:n,digest:prev,state:packet.digest},token,ns:core,cache,
    profile:{core,side:sideNs,rows:0,tails:0},rss:process.resourceUsage().maxRSS})
  }else throw new Error('command')
 }catch(e){
  report({ok:false,error:String(e&&e.message||e)})
  process.exitCode=1
  input.close()
 }
})
