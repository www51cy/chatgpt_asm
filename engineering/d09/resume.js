'use strict'
// Private worker for the single-run, synthetic recovery test.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const base=require('./assembly'), j=require('../../design/d04_word_journal')
const r=require('../../design/d04_resume'),{strict}=require('../../design/d04_strict_domain')
const [dir,rootPath,uText,digest,mode]=process.argv.slice(2),u=Number(uText)
const root={bytes:fs.readFileSync(rootPath),digest:'c7776520bdfeb393827ee0c638520ad5658cf68a8b8ac2aa2aacbe99a70bd6cf'}
base.inspect(root.bytes,root.digest,[0x10ffff])
const c=j.context(243,[0x10ffff],'dense-word')
const read=i=>fs.readFileSync(path.join(dir,j.file(i)))
function check(i){
 const b=read(i),x=JSON.parse(b)
 assert(b.length<=65536 && x.index===i)
 return strict(r.restore(Buffer.from(JSON.stringify(x.state)),x.after,c),c)
}
const w=j.open(dir,root,c,u?{index:u,digest}:undefined)
const d=w.head().index
assert(d===u||d===u+1)
let phase=0
for(let i=1;i<=d;i++)phase=check(i)
if(mode==='advance'){
 assert(d===u && u>=1215 && u<1217 && phase<7)
 const ack=w.advance(d+1)
 phase=check(d+1)
 assert.equal(r.hash(read(d+1)),ack.digest)
}
console.log(JSON.stringify({phase,...w.head()}))
