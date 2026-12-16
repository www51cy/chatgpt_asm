'use strict'
const start=process.hrtime.bigint(),startup=Math.round(process.uptime()*1e9)
const elapsed=t=>Number(process.hrtime.bigint()-t)
// Load only the pinned observation library, never its fixture driver.
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict')
const file=path.join(__dirname,'../observe.js'),source=fs.readFileSync(file,'utf8')
const sha=b=>require('node:crypto').createHash('sha256').update(b).digest('hex')
A.equal(sha(source),'f46f613bdb18621f5a630d1a578bd29340fdb632fe5292b807fa09d765b01148')
const [dir,rootFile,rootHash,run,uText,digest,mode]=process.argv.slice(2)
const lib=source.slice(0,source.indexOf('const dir=path.resolve(process.argv[2])'))+
 '\nconst evidence=[];'+source.slice(source.indexOf('function side('),source.indexOf('function verify(list)'))+
 '\nreturn {base,traced,r,strict,side}'
const {base,traced,r,strict,side}=new Function('require','__filename','__dirname','dir',lib)(require('node:module').createRequire(file),file,path.dirname(file),dir)
const root={bytes:fs.readFileSync(rootFile),digest:rootHash},u=Number(uText)
const f=require('../multi/fixture')
A(root.bytes.equals(f.root.bytes)&&rootHash===f.root.digest&&run===f.run)
const c=traced.context(f.C,f.tape,run)
const init=elapsed(start)+startup,op=process.hrtime.bigint()
const w=traced.open(dir,root,c,u?{index:u,digest}:undefined)
const open=elapsed(op),v=process.hrtime.bigint()
function validate(i){return f.check(fs.readFileSync(path.join(dir,traced.file(i))),i,c)}
const d=w.head().index
A(d<=f.budget&&(d===u||d===u+1))
for(let i=1;i<=d;i++)validate(i)
const validateNs=elapsed(v)
let token=null,ns=0,sideNs=0
if(mode==='advance'){
 A.equal(d,u);A(u<f.budget)
 const start=process.hrtime.bigint()
 const ack=w.advance(u+1),b=validate(u+1)
 ns=Number(process.hrtime.bigint()-start)
 A.equal(sha(b),ack.digest)
 const s=process.hrtime.bigint();token=side(b,'SYNTHETIC_LIVE',rootHash);sideNs=elapsed(s)
}
console.log(JSON.stringify({head:w.head(),token,ns,rss:process.resourceUsage().maxRSS,profile:{init,open,validate:validateNs,side:sideNs,core:ns,rows:d,tails:d-u}}))
