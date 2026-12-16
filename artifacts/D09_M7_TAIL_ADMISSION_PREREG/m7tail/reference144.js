'use strict'
// Same D04 journal, authenticated 128-tick prefix, only 272 new units.
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict'),crypto=require('node:crypto')
const repo=path.resolve(__dirname,'../m5'),fixture=path.join(repo,'engineering/d09/m4/origin_fixture.js'),raw=fs.readFileSync(fixture)
A.equal(crypto.createHash('sha256').update(raw).digest('hex'),'cf2d986cec554f6e018a55b92815b17986c074bc459b801844d64005b34428b1')
const s=raw.toString('utf8');A.equal(s.split('budget=64*width').length,2)
const f={exports:{}};new Function('require','__filename','__dirname','module',s.replace('budget=64*width','budget=144*width'))(require('node:module').createRequire(fixture),fixture,path.dirname(fixture),f)
const j=require(path.join(repo,'design/d04_word_journal')),o=require(path.join(repo,'design/d04_origin')).load()
const folder=process.argv[2],first=Number(process.argv[3]),last=Number(process.argv[4]);A(Number.isInteger(first)&&first>=2177&&last===first+16&&last<=2448&&(first-1)%17===0)
A.equal(fs.readdirSync(folder).length,first-1)
const prev=fs.readFileSync(path.join(folder,j.file(first-1))),digest=crypto.createHash('sha256').update(prev).digest('hex')
if(first===2177)A.equal(digest,'70c4edc3b09c7cad85b0424f0555b8426029376856bb414c78b9406926bce6ee')
const plain=j.open(folder,o.root,o.c,{index:first-1,digest}),before=plain.head()
for(let i=first;i<=last;i++){plain.advance(i);f.exports.check(fs.readFileSync(path.join(folder,j.file(i))),i,o.c)}
console.log(JSON.stringify({before,head:plain.head(),advances:17}))
