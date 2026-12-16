'use strict'
// Exact M3 worker, with only the fixed run profile and observation kind replaced.
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict')
const file=path.join(__dirname,'../m3/stream_worker.js'),raw=fs.readFileSync(file)
A.equal(require('node:crypto').createHash('sha256').update(raw).digest('hex'),'9c15eb426015cd492b15a3e49fe817f6fd2577f55ebc013f217cd6fe1384a04d')
let source=raw.toString('utf8')
for(const [a,b] of [["require('../multi/fixture')","require('../m4/origin_fixture')"],["'SYNTHETIC_LIVE'","'ORIGIN_LIVE'"]]){
 A.equal(source.split(a).length,2);source=source.replace(a,b)
}
new Function('require','__filename','__dirname',source)(require('node:module').createRequire(file),file,path.dirname(file))
