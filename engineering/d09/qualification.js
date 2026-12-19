'use strict'
// Synthetic eligibility adapter only. No authority to issue natural role certificates.
const A=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto')
const d=path.resolve(__dirname,'../../design')
const input=JSON.parse(fs.readFileSync(0))
const source=fs.readFileSync(path.join(d,'verify_d03_revision.js'),'utf8')
A.equal(crypto.createHash('sha256').update(source).digest('hex'),require('../../design/D08_SYSTEM_REVISION.json').sha256['verify_d03_revision.js'])
const fragment=source.slice(source.indexOf('function monitor('),source.indexOf(' const role=(r,v='))
A(fragment.startsWith('function monitor('))
const monitor=new Function(fragment+';return monitor')()
const statuses=input.map(run=>{
 A(['PARTIAL_REPLAY','ALL_SYNTHETIC_UNITS'].includes(run.coverage))
 const complete=run.production.filter(p=>p.alloc&&p.seal&&p.fetch&&Object.keys(p.first).length===92)
 A.equal(complete.length,run.complete)
 const missing=['natural history','independent role mapping','matched causal probes']
 if(!complete.length)missing.push('complete production')
 if(run.coverage==='PARTIAL_REPLAY')missing.push('original continuous observation')
 // No independently certified initial mapping exists on this domain. Neither
 // raw receipts nor a constructed arm can supply it. Do not invent roles.
 const cert=monitor([],[],[])
 A.equal(cert.state,'OPEN');A.equal(cert.accepted_rounds,0)
 return {run:run.name,production:complete.length,missing,function:'OPEN',recursion:cert,open_evolution:'OPEN'}
})
console.log(JSON.stringify(statuses))
