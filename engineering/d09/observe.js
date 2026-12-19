'use strict'
// Versioned instrumentation of the isolated word worker. Frozen modules on disk untouched.
const A=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),z=require('node:zlib')
const D=path.resolve(__dirname,'../../design'),load=require('node:module').createRequire(path.join(D,'d04_word.js'))
const base=require('./assembly'),j=load('./d04_word_journal'),r=load('./d04_resume'),H=r.hash
const {strict}=load('./d04_strict_domain'),{encode}=load('./d04_aligned')
const {Words,B,N,ss,cell,gf}=load('./d04_composition')
const J=x=>Buffer.from(JSON.stringify(x,(_,v)=>typeof v==='bigint'?String(v):v))
const source=f=>fs.readFileSync(path.join(D,f+'.js'),'utf8')
const schema='D09-rom-word-v1',adapter=H(fs.readFileSync(__filename))
function isolated(f,imports,edit){
 const m={exports:{}},file=path.join(D,f+'.js')
 new Function('module','require','__filename','__dirname',edit(source(f)))(m,k=>imports[k]??load(k),file,D)
 return m.exports
}
let steps,access
function record(...args){access.push(args)}
function tracked(words){
 return new Proxy(words,{
  get(a,k){const x=a[k];if(typeof k==='string'&&/^\d+$/.test(k))record('rd',+k,x);return x},
  set(a,k,v){record('wr',+k,a[k],v);a[k]=v;return true}
 })
}
const store=load('./d04_word_rom')
const rom=store.rom.map(ins=>({...ins,body(u){
 const v={...u,ext:new Proxy(u.ext,{get(a,k){record('external',k,a[k]);return a[k]}})}
 for(const k of ['r','w','base','ld','fix','put','bit','expire']){
  v[k]=(...args)=>{
   // Position is the port invocation. Its physical word accesses follow in the same array.
   const e=[k,...args];access.push(e)
   const result=u[k](...args)
   if(result!==undefined)e.push(result)
   return result
  }
 }
 const ret=ins.body(v)
 record('next',ins.op==='END'?0:ret??ins.next,ret!==undefined)
 return ret
}}))
const word=isolated('d04_word',{'./d04_word_rom':{...store,rom},tracked},s=>{
 const t=s.replace('const w=a.w.slice(),base=',"const w=require('tracked')(a.w.slice()),base=")
 A.notEqual(t,s);return t
})
const traced=isolated('d04_word_journal',{'./d04_word':{commit(a,ext,opts){
 steps=[];access=[]
 return word.commit(a,ext,{...opts,visit(ip,count){
  steps.push([ip,rom[ip].op,count,access]);access=[]
  opts.visit(ip,count)
 }})
}}},s=>s+'\nmodule.exports.replay=unit')
function sync(p){const fd=fs.openSync(p,'r');try{fs.fsyncSync(fd)}finally{fs.closeSync(fd)}}
function put(p,b){
 const fd=fs.openSync(p,'wx')
 try{fs.writeFileSync(fd,b);fs.fsyncSync(fd)}finally{fs.closeSync(fd)}
 sync(path.dirname(p));A(fs.readFileSync(p).equals(b))
}
const dir=path.resolve(process.argv[2]),tape=[0x10ffff]
fs.mkdirSync(dir)
const evidence=[],runs=[]
function side(b,kind,root){
 const x=JSON.parse(b)
 A.equal(steps.length,x.receipt.cost)
 A.equal(steps.reduce((n,s)=>n+s[2],0),x.receipt.actions)
 A.equal(Math.max(...steps.map(s=>s[2])),x.receipt.peak)
 for(let i=0;i<steps.length;i++){
  const [ip,op,count,a]=steps[i],target=a.find(e=>e[0]==='next')[1]
  A.equal(target,steps[i+1]?.[0]??0);A.equal(op,rom[ip].op)
  A(count<=32)
 }
 const meta={schema,adapter,kind,root,run:x.run,index:x.index,unit:H(b),before:x.before,after:x.after,part:'all'}
 const data=J({...meta,steps})
 const file=x.run+'-'+x.index+'.gz'
 put(path.join(dir,file),z.gzipSync(data,{level:9}))
 const token={...meta,file,sha256:H(data),steps:steps.length}
 evidence.push(token);return token
}
function verify(list){
 for(const t of list){
  const b=z.gunzipSync(fs.readFileSync(path.join(dir,t.file)))
  A.equal(H(b),t.sha256)
  const x=JSON.parse(b)
  for(const k of ['schema','adapter','kind','root','run','index','unit','before','after','part'])A.equal(x[k],t[k])
 }
}
const raw=z.gunzipSync(fs.readFileSync(path.join(D,'d04_word_dense.jsonl.gz')))
A.equal(H(raw),'a8c82d1cf2611abce8f5bd1bc303a385e7a9d7365c39ec0b161a6edd6c551af6')
const lines=raw.toString().trimEnd().split('\n'),root=H(lines[0])
base.inspect(Buffer.from(lines[0]),root,tape)
const dense=traced.context(243,tape,'dense-word')
for(const i of [1,2,245,488,731,974,1217]){
 const x=JSON.parse(lines[i]),bytes=Buffer.from(i===1?lines[0]:JSON.stringify(JSON.parse(lines[i-1]).state))
 const packet={bytes,digest:x.before}
 strict(r.restore(bytes,x.before,dense),dense)
 const u=traced.replay(packet,dense,i,x.prev)
 A.equal(u.bytes.toString(),lines[i]+'\n')
 strict(r.restore(u.packet.bytes,u.packet.digest,dense),dense)
 side(u.bytes,'REPLAY_DERIVED',root)
}
const a=encode(new Words(B+N))
ss(a,0,'slot_epoch',1);ss(a,0,'status',2);ss(a,0,'p0',80)
for(const [k,x] of [...'0201'].entries())a.write(cell(0,48+k),2,BigInt(x))
const src=r.seal(a,j.context(1,tape,'synthetic-source'))
base.inspect(src.bytes,src.digest,tape)
put(path.join(dir,'source.json'),src.bytes)
function certify(p,run,cf){
 const x=JSON.parse(p.bytes),expected=a.clone()
 if(cf)ss(expected,0,'r0',1)
 const ref=r.seal(expected,j.context(1,tape,run))
 A.equal(p.digest,ref.digest);A(p.bytes.equals(ref.bytes))
 base.inspect(p.bytes,ref.digest,tape)
 A.equal(gf(expected,'tick_cursor'),0n)
 return x.identity
}
for(const cf of [false,true]){
 const run=cf?'d3-cf':'d3-sham',c=j.context(1,tape,run),ct=traced.context(1,tape,run)
 const state=a.clone()
 ss(state,0,'r0',Number(cf))
 const p=r.seal(state,c),identity=certify(p,run,cf)
 const hidden=state.clone();ss(hidden,0,'p1',1)
 A.throws(()=>certify(r.seal(hidden,c),run,cf))
 A.throws(()=>base.inspect(p.bytes,p.digest,[1]))
 const arms={arm_class:cf?'COUNTERFACTUAL':'SHAM',scope:'SYNTHETIC_ONLY',source:src.digest,index:0,
  root:p.digest,identity,tape,tick:'0',ttl:40000,units:7,changes:cf?[[0,1,'r0',0,1]]:[],
  unchanged:'all other canonical state bits',protocol:'39586ec34cf6f31152b3173f54eb5317bb690e76'}
 const off=path.join(dir,run+'-off'),on=path.join(dir,run+'-on')
 for(const f of [off,on])fs.mkdirSync(f)
 const plain=j.open(off,p,c),observed=traced.open(on,p,ct)
 function confirm(index){
  require('node:child_process').execFileSync('python',[path.join(__dirname,'ports.py'),dir],
   {input:J({root:p.digest,packet:p.bytes.toString(),index,parts})})
 }
 const parts=[],bundle=[p.bytes+'\n']
 for(let i=1;i<=7;i++){
  A.equal(parts.length,i-1);verify(parts);confirm(i-1)
  const expected=plain.advance(i),actual=observed.advance(i)
  const b=fs.readFileSync(path.join(on,j.file(i)))
  A(b.equals(fs.readFileSync(path.join(off,j.file(i)))))
  A.deepEqual(actual,expected);A.equal(H(b),expected.digest)
  const q=observed.checkpoint(),s=r.restore(q.bytes,q.digest,c)
  strict(s,c)
  if(i===1)A.throws(()=>base.inspect(q.bytes,q.digest,tape))
  parts.push(side(b,'SYNTHETIC_LIVE',p.digest));bundle.push(b.toString())
 }
 verify(parts);confirm(7)
 A.throws(()=>verify([{...parts[0],sha256:root}]))
 A.throws(()=>verify([{...parts[0],file:'absent'}]))
 A.deepEqual(j.open(on,p,c,observed.head().index?{index:7,digest:observed.head().digest}:undefined).head(),plain.head())
 const bytes=Buffer.from(bundle.join(''))
 put(path.join(dir,run+'.jsonl.gz'),z.gzipSync(bytes))
 runs.push({...arms,head:plain.head(),archive:H(bytes)})
}
verify(evidence)
put(path.join(dir,'index.json'),J({schema,adapter,runs,evidence}))
console.log(runs.map(x=>x.head),evidence.reduce((n,t)=>n+t.steps,0))
