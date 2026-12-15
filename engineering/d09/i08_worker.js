'use strict'
// Load only the pinned observation library, never its fixture driver.
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict')
const file=path.join(__dirname,'observe.js'),source=fs.readFileSync(file,'utf8')
const sha=b=>require('node:crypto').createHash('sha256').update(b).digest('hex')
A.equal(sha(source),'f46f613bdb18621f5a630d1a578bd29340fdb632fe5292b807fa09d765b01148')
const [dir,rootFile,rootHash,run,uText,digest,mode]=process.argv.slice(2)
const lib=source.slice(0,source.indexOf('const dir=path.resolve(process.argv[2])'))+
 '\nconst evidence=[];'+source.slice(source.indexOf('function side('),source.indexOf('function verify(list)'))+
 '\nreturn {base,traced,r,strict,side}'
const {base,traced,r,strict,side}=new Function('require','__filename','__dirname','dir',lib)(require,file,__dirname,dir)
const root={bytes:fs.readFileSync(rootFile),digest:rootHash},u=Number(uText)
base.inspect(root.bytes,rootHash,[0x10ffff])
A(['d3-sham','d3-cf'].includes(run))
const c=traced.context(1,[0x10ffff],run)
const w=traced.open(dir,root,c,u?{index:u,digest}:undefined)
function validate(i){
 const b=fs.readFileSync(path.join(dir,traced.file(i))),x=JSON.parse(b)
 A.equal(x.index,i);A(b.length<=65536)
 const phase=strict(r.restore(Buffer.from(JSON.stringify(x.state)),x.after,c),c)
 A.equal(phase,i%7)
 return b
}
const d=w.head().index
A(d<=7&&(d===u||d===u+1))
for(let i=1;i<=d;i++)validate(i)
let token=null
if(mode==='advance'){
 A.equal(d,u);A(u<7)
 const ack=w.advance(u+1),b=validate(u+1)
 A.equal(sha(b),ack.digest)
 token=side(b,'SYNTHETIC_LIVE',rootHash)
}
console.log(JSON.stringify({head:w.head(),token}))
