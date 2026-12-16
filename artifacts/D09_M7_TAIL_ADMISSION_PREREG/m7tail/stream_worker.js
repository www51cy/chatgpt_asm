'use strict'
// Extend only the external horizon; keep the original worker and fixture physics.
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict'),crypto=require('node:crypto')
const hash=b=>crypto.createHash('sha256').update(b).digest('hex')
const repo=path.resolve(__dirname,'../m5'),base=path.join(repo,'engineering/d09')
const fixture=path.join(base,'m4/origin_fixture.js'),fraw=fs.readFileSync(fixture)
A.equal(hash(fraw),'cf2d986cec554f6e018a55b92815b17986c074bc459b801844d64005b34428b1')
function once(s,a,b){A.equal(s.split(a).length,2);return s.replace(a,b)}
const f={exports:{}};new Function('require','__filename','__dirname','module',once(fraw.toString('utf8'),'budget=64*width','budget=144*width'))(require('node:module').createRequire(fixture),fixture,path.dirname(fixture),f)
A.equal(f.exports.budget,2448)
const worker=path.join(base,'m3/stream_worker.js'),raw=fs.readFileSync(worker)
A.equal(hash(raw),'9c15eb426015cd492b15a3e49fe817f6fd2577f55ebc013f217cd6fe1384a04d')
let s=once(raw.toString('utf8'),"'SYNTHETIC_LIVE'","'ORIGIN_LIVE'")
const rq=require('node:module').createRequire(worker)
new Function('require','__filename','__dirname',s)(n=>n==='../multi/fixture'?f.exports:rq(n),worker,path.dirname(worker))
