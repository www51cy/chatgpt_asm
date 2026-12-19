'use strict'
// Pin M4 fixture; extend only its external horizon, never the root or tape.
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict')
const file=path.join(__dirname,'../m4/origin_fixture.js'),raw=fs.readFileSync(file)
A.equal(require('node:crypto').createHash('sha256').update(raw).digest('hex'),'cf2d986cec554f6e018a55b92815b17986c074bc459b801844d64005b34428b1')
let s=raw.toString('utf8');A.equal(s.split('budget=64*width').length,2);s=s.replace('budget=64*width','budget=128*width')
const m={exports:{}};new Function('require','__filename','__dirname','module',s)(require('node:module').createRequire(file),file,path.dirname(file),m)
module.exports=m.exports
