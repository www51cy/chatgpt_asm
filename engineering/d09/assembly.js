'use strict'
// Delivery 1. Exclusive writer, trusted source tree and fresh local directory.
// Only the archived synthetic dense fixture has an advance capability.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),z=require('node:zlib')
const D=path.resolve(__dirname,'../../design'), read=f=>fs.readFileSync(path.join(D,f))
const sha=b=>crypto.createHash('sha256').update(b).digest('hex')
function need(ok,code){if(!ok)throw Object.assign(Error(code),{code})}
const pinned={
 'D08_SYSTEM_REVISION.json':'b296632b4d7a1a1c85b0ab96d64f78950e7e1999996fed8d0b399eab76f8d2af',
 'd04_origin.js':'c834719308fc989c9df858b5983fb5b2627fc0ee5d91aac6ec20ed148571ab19',
 'd04_v03_origin_evidence.json':'2fb2481a501e2d6c45c157f5ac37ae0542eafc37e1d2992da39278d84a78d5d0',
 'd04_origin_root.json':'a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636'
}
for(const [f,h] of Object.entries(pinned))need(sha(read(f))===h,'BAD_IDENTITY')
const manifest=JSON.parse(read('D08_SYSTEM_REVISION.json'))
for(const [f,h] of Object.entries(manifest.sha256))need(sha(read(f))===h,'BAD_IDENTITY')
const journal=require('../../design/d04_word_journal'),r=require('../../design/d04_resume')
const {strict}=require('../../design/d04_strict_domain')
need(journal.engine===manifest.candidate,'BAD_IDENTITY')
const dense='c7776520bdfeb393827ee0c638520ad5658cf68a8b8ac2aa2aacbe99a70bd6cf'
function validate(packet,c){
 const a=r.restore(packet.bytes,packet.digest,c)
 try{return strict(a,c)}catch(err){throw Object.assign(Error('INVALID_STATE',{cause:err}),{code:'INVALID_STATE'})}
}
// No execution or root authority granted by this local predicate.
function inspect(bytes,expected,words){
 need(sha(bytes)===expected,'BAD_IDENTITY')
 const i=JSON.parse(bytes).identity
 const c=journal.context(i.C,words,i.run)
 need(c.t.sha===i.tape21LE,'BAD_IDENTITY')
 need(validate({bytes,digest:expected},c)===0,'INVALID_STATE')
 return Object.freeze({identity:c.identity,root:expected})
}
function origin(){
 const {root,c}=require('../../design/d04_origin').load()
 need(root.digest===pinned['d04_origin_root.json']&&validate(root,c)===0,'BAD_IDENTITY')
 return Object.freeze({identity:c.identity,root:root.digest,unitsAllowed:0})
}
function sync(dir){
 const fd=fs.openSync(dir,'r')
 try{fs.fsyncSync(fd)}finally{fs.closeSync(fd)}
}
function configureDense(dir,{budget=1217*65536,inject=()=>{}}={}){
 const data=z.gunzipSync(read('d04_word_dense.jsonl.gz'))
 need(sha(data)==='a8c82d1cf2611abce8f5bd1bc303a385e7a9d7365c39ec0b161a6edd6c551af6','BAD_IDENTITY')
 const lines=data.toString().split('\n')
 need(lines.pop()===''&&lines.length===1218,'INVALID_PREFIX')
 const root={bytes:Buffer.from(lines.shift()),digest:dense}
 const key=inspect(root.bytes,dense,[0x10ffff]),c=journal.context(243,[0x10ffff],'dense-word')
 const expected=lines.map(x=>sha(x+'\n'))
 const disk=fs.statfsSync(path.dirname(dir))
 need(Number.isSafeInteger(budget)&&budget>=1217*65536&&disk.bavail*disk.bsize>=budget&&
      (!disk.files||disk.ffree>1220),'RESOURCE_LIMIT')
 fs.mkdirSync(dir,{mode:0o700});sync(path.dirname(dir))
 const stage=path.join(dir,'stage'),published=path.join(dir,'units')
 for(const d of [stage,published])fs.mkdirSync(d,{mode:0o700})
 sync(dir)
 const writer=journal.open(stage,root,c)
 let u=0,n=0,prev=root.digest,after=root.digest,stopped=false
 function get(i){
  const bytes=fs.readFileSync(path.join(published,journal.file(i)))
  need(sha(bytes)===expected[i-1],'BAD_IDENTITY')
  const row=JSON.parse(bytes)
  need(row.index===i,'BAD_SEQUENCE')
  return {index:i,digest:expected[i-1],row}
 }
 function head(){return {index:n,confirmedFixtureIndex:u,digest:prev,state:after,stopped}}
 function advance(i,expectedPrevious){
  need(!stopped,'RECOVERY_REQUIRED')
  need(Number.isSafeInteger(i)&&i>0&&i<=1217&&i<=n+1,'BAD_SEQUENCE')
  need(expectedPrevious===(i===1?dense:expected[i-2]),'STALE_TOKEN')
  if(i<=n)return get(i)
  need(n===u,'UNCONFIRMED')
  try{
   const ack=writer.advance(i,inject)
   const src=path.join(stage,journal.file(i)),dest=path.join(published,journal.file(i))
   const b=fs.readFileSync(src)
   need(b.length<=65536,'RESOURCE_LIMIT')
   need(ack.index===i&&sha(b)===ack.digest,'BAD_IDENTITY')
   const x=JSON.parse(b),post={bytes:Buffer.from(JSON.stringify(x.state)),digest:x.after}
   need(x.index===i&&x.prev===prev&&x.before===after,'INVALID_PREFIX')
   validate(post,c)
   need(ack.digest===expected[i-1],'FIXTURE_MISMATCH')
   inject('validated')
   fs.linkSync(src,dest);sync(published)
   const result=get(i)
   prev=ack.digest;after=x.after;n=i
   return result
  }catch(err){stopped=true;throw err}
 }
 // Offline fixture oracle only. Never creates a production U or A token.
 function acceptFixture(i,digest){
  need(!stopped,'RECOVERY_REQUIRED')
  need(Number.isSafeInteger(i)&&i>=1&&i<=n,'BAD_SEQUENCE')
  need(digest===expected[i-1]&&get(i).digest===digest,'BAD_IDENTITY')
  if(i===u+1)u=i
  return {index:i,digest,scope:'FIXTURE_ONLY'}
 }
 return Object.freeze({key,advance,acceptFixture,head})
}
module.exports={inspect,origin,configureDense}
