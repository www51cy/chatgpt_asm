'use strict'
const A=require('node:assert/strict'),fs=require('node:fs')
const {B,N,G,Words,gf,ss,sg,put}=require('./d04_composition'),{encode}=require('./d04_aligned')
const last=require('./d04_last_use'),ctl=require('./d04_control'),isa=require('./d04_isa_rom')
const src=f=>fs.readFileSync(__dirname+'/'+f+'.js','utf8')
const engine=require('./d04_last_resume').engine
A.equal(engine,'b6541ddbf839899082c06e54c946b3f49b86cf901ba4caa681bf66f28d0628a2')
// Extract the actual instruction generator, without running the GATE.
const body=src('d04_units').split('function gate(){')[1].split(' const rr=')[0]
const P=Function('c','p',body+';return P')(require('./D04_ARCHITECTURE_CONTRACT.json'),require('./D04_SHA48_MICROPROGRAM.json'))
const inp=require('./D04_MICROPROGRAM_CONTRACT.json').input_program.allocated
const report={engine,dispatch:4,debit:8,rom:{},units:0,phases:Array.from({length:7},()=>({units:0,credits:0,max:0,minSlack:Infinity,dynamic:0,peak:0,ordinaryRecord:0,split:0,tablePeak:0}))}
for(const [name,program,table] of [['INPUT',inp,[]],['GATE',P,ctl.gateTable(P)],['ISA',isa.rom,ctl.isaTable(isa.rom,isa.regs)]]){
 const rows=report.rom[name]={length:program.length,classes:{},opcodes:{}}
 for(const [i,x] of program.entries()){
  const op=x.op??(x[0]==='SHA'?x[1][0]:x[0])
  rows.opcodes[op]=(rows.opcodes[op]||0)+1
  let k='other'
  if(table[i]){
   k='dynamic';A([2,3,64].includes(Number(table[i]>>33n&127n)))
  }else if(op==='STORE'||op==='ST'){
   if(name==='INPUT')A(['old','new','snap'].includes(x.args[0])&&Number.isInteger(x.args[1]))
   if(name==='ISA')A(Number.isInteger(x[1])&&Number.isInteger(x[2]))
   if(name==='GATE')A(x[0]==='SHA'?Number.isInteger(x[1][2]):x[1]!=='m'&&Number.isInteger(x[2]))
   k='fixed'
  }else if(['LOAD','LD'].includes(op))k='read'
  rows.classes[k]=(rows.classes[k]||0)+1
 }
}
// Test-only substitution of ordinary record writes, leaving original source,
// profile and the old read/undo pathways intact. Never used for packets.
const code=src('d04_last_use'),needle='  raw(p,n,x)'
A.equal(code.split(needle).length,2)
const generic=Function('const M=(1n<<64n)-1n;'+src('verify_d04_actions').split('let patterns=')[0].split('const M=(1n<<64n)-1n')[1]+';return field')()
const trial={}
Function('require','module',code.replace(needle,`
  if(p<B)return raw(p,n,x)
  if(phase!==2&&phase!==3)throw Error('unexpected record ST')
  const j=p>>6,words=[a.w[j],a.w[j+1]]
  const baseline=opts.generic(words,p&63,n,x)
  let actions=0
  const split=storeField(i=>{actions++;return read(i)},(i,v)=>{actions++;write(i,v)},BigInt(p),n,x,()=>actions++)
  if(words[0]!==a.w[j]||words[1]!==a.w[j+1])throw Error('adjacent word')
  opts.record(p,n,actions,split,baseline.count)
`))(require,trial)
function check(a,ext,extra=false){
 const p=Number(gf(a,'phase')),x=encode(a),y=encode(a)
 const row=extra?report.ageProbe:report.phases[p]
 const u=last.commit(x,ext)
 const v=trial.exports.commit(y,ext,{generic,record:(q,n,m,cross,count)=>{
  row.ordinaryRecord++;row.tablePeak=Math.max(row.tablePeak,m)
  A.equal(cross,(q&63)+n>64);A(m<=17)
  A.equal(count,cross?20:12);if(cross){row.split++;row.first??={q,n,generic:12+3+count,table:12+3+m}}
 }})
 A.deepEqual(x.w,y.w);A.deepEqual(u,v)
 if(extra)return
 report.units++;row.units++;row.credits+=u.cost;row.max=Math.max(row.max,u.cost)
 row.minSlack=Math.min(row.minSlack,u.cap-u.cost);row.dynamic+=u.stores
 row.peak=Math.max(row.peak,u.peak,u.entry,u.tailActions)
}
require('./verify_d04_transaction')((a,ext)=>check(a,ext))
A.equal(report.units,3262)
report.ageProbe={ordinaryRecord:0,split:0,tablePeak:0}
const z=new Words(B+N)
ss(z,0,'slot_epoch',1);ss(z,0,'status',2)
sg(z,'tick_cursor',40000);sg(z,'phase',3);sg(z,'work_remaining',16000)
for(let f of ['active_mask','occupied_at_start_mask'])put(z,...G[f],1n)
require('./d04_transaction').Q(z);check(z,{},true)
A(report.ageProbe.split)
console.log(JSON.stringify(report,null,2))
