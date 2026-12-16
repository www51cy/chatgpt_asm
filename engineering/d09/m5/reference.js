'use strict'
// Continue the previously authenticated reference prefix; never advance it again.
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict')
const f=require('./origin_fixture'),j=require('../../../design/d04_word_journal'),o=require('../../../design/d04_origin').load()
const dir=process.argv[2],folder=path.join(dir,'plain'),pin={index:1088,digest:'278877c573ea898ad98a6adce3066f4c3ec69aa95927cb1a8a123e60064ee8e0'}
A.equal(fs.readdirSync(folder).length,1088);A(fs.readFileSync(path.join(dir,'root.json')).equals(f.root.bytes))
const plain=j.open(folder,o.root,o.c,pin),before=plain.head();A.equal(before.state,'bf3a29c9e2456dc99401d020daac7fe665029d490dc6e3449e4bbcf9c0de579c')
const t=process.hrtime.bigint();for(let i=1089;i<=f.budget;i++){plain.advance(i);f.check(fs.readFileSync(path.join(folder,j.file(i))),i,o.c)}
fs.writeFileSync(path.join(dir,'reference128.json'),JSON.stringify({before,head:plain.head(),advances:f.budget-1088,ns:Number(process.hrtime.bigint()-t)},null,2)+'\n',{flag:'wx'})
console.log(JSON.stringify(plain.head()))
