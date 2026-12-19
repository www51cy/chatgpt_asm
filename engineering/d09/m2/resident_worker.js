'use strict'
// Private, one-context worker. Never a root or run selector, never authoritative.
const boot=process.hrtime.bigint(),startup=Math.round(process.uptime()*1e9)
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict'),rl=require('node:readline')
const [unitDir,sideDir,rootFile,rootHash,run,uText,digest]=process.argv.slice(2)
const file=path.join(__dirname,'../observe.js'),source=fs.readFileSync(file,'utf8')
const sha=b=>require('node:crypto').createHash('sha256').update(b).digest('hex')
A.equal(sha(source),'f46f613bdb18621f5a630d1a578bd29340fdb632fe5292b807fa09d765b01148')
const lib=source.slice(0,source.indexOf('const dir=path.resolve(process.argv[2])'))+
 '\nconst evidence={push(){}};'+source.slice(source.indexOf('function side('),source.indexOf('function verify(list)'))+
 '\nreturn {base,traced,r,strict,side}'
const {traced,side}=new Function('require','__filename','__dirname','dir',lib)(require('node:module').createRequire(file),file,path.dirname(file),sideDir)
const root={bytes:fs.readFileSync(rootFile),digest:rootHash},u=Number(uText)
const f=require('../multi/fixture')
A(root.bytes.equals(f.root.bytes)&&rootHash===f.root.digest&&run===f.run)
const c=traced.context(f.C,f.tape,run),elapsed=t=>Number(process.hrtime.bigint()-t)
const init=elapsed(boot)+startup,op=process.hrtime.bigint()
const w=traced.open(unitDir,root,c,u?{index:u,digest}:undefined)
const open=elapsed(op),v=process.hrtime.bigint()
function validate(i){return f.check(fs.readFileSync(path.join(unitDir,traced.file(i))),i,c)}
const d=w.head().index
A(d<=f.budget&&(d===u||d===u+1))
for(let i=1;i<=d;i++)validate(i)
const report=x=>process.stdout.write(JSON.stringify(x)+'\n')
report({head:w.head(),profile:{init,open,validate:elapsed(v),rows:d,tails:d-u,starts:1}})
const input=rl.createInterface({input:process.stdin,crlfDelay:Infinity,terminal:false})
input.on('line',line=>{
 try {
  const q=JSON.parse(line),head=w.head()
  A.equal(q.index,head.index);A.equal(q.digest,head.digest);A.equal(q.state,head.state)
  A(q.u===head.index||q.u+1===head.index);A(head.index<=f.budget)
  A(q.mode==='check'||q.mode==='advance')
  A(fs.readFileSync(rootFile).equals(root.bytes),'changed root')
  let token=null,ns=0,sideNs=0
  if(q.mode==='advance'){
   A.equal(q.u,head.index);A(q.u<f.budget)
   const t=process.hrtime.bigint(),ack=w.advance(q.u+1),b=validate(q.u+1)
   ns=elapsed(t);A.equal(sha(b),ack.digest)
   const s=process.hrtime.bigint();token=side(b,'SYNTHETIC_LIVE',rootHash);sideNs=elapsed(s)
  }
  report({head:w.head(),token,ns,rss:process.resourceUsage().maxRSS,profile:{init:0,open:0,validate:0,rows:0,tails:0,starts:0,core:ns,side:sideNs}})
 }catch(e){console.error(e);process.exit(1)}
})
