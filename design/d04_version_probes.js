'use strict';
// Fixed regressions from verify_d04_word_journal.js; no new natural history.
const fs=require('node:fs'),path=require('node:path'),z=require('node:zlib'),A=require('node:assert/strict');
const D=path.resolve(process.argv[2]||'.','design'),O=path.resolve(process.argv[3]);
const r=require(path.join(D,'d04_resume')),api=require(path.join(D,'d04_word_journal'));
const {cell,sg}=require(path.join(D,'d04_composition'));
const info=require(path.join(D,'verified_d04_word_journal.json')),gate=require(path.join(D,'d04_v03_origin_evidence.json')).gate;
const raw=z.gunzipSync(fs.readFileSync(path.join(D,'d04_word_arms.jsonl.gz')));A.equal(r.hash(raw),info.archive.sha256);
const old=JSON.parse(raw.toString().split('\n')[0]),c=api.context(3,Array(11).fill(0x110000),old.root.identity.run);
const root={bytes:Buffer.from(JSON.stringify(old.root)),digest:old.digest};A.equal(r.hash(root.bytes),root.digest);
A.equal(api.engine,info.engine);A.equal(api.format,info.format);fs.mkdirSync(O,{recursive:true});
const arms=[];let paired=0;
for(const [k,mode] of ['changed','same','age'].entries()){
 const tc=api.context(3,Array(40001).fill(0x110000),mode),a=r.restore(root.bytes,root.digest,c);
 gate.x.forEach((v,j)=>a.write(cell(0,j),2,BigInt(v)));a.write(cell(0,76),2,mode==='same'?1n:0n);
 if(mode==='age')sg(a,'tick_cursor',40000);
 const seed=r.seal(a,tc),dir=fs.mkdtempSync(path.join(O,mode+'-')),j=api.open(dir,seed,tc),plain=api.session(seed.bytes,seed.digest,tc),packets=[];
 for(let i=1;i<=17;i++){
  const expected=plain.advance(),ack=j.advance(i),b=fs.readFileSync(path.join(dir,api.file(i))),q=JSON.parse(b);
  A.equal(r.hash(b),ack.digest);A.equal(q.after,plain.seal().digest);A.deepEqual(q.receipt,expected);packets.push(q);paired++;
 }
 A.deepEqual(packets[(mode==='age'?8:11)-1].events,info.probes[k]);
 arms.push({root:JSON.parse(seed.bytes),digest:seed.digest,packets,head:j.head()});fs.rmSync(dir,{recursive:true});
}
const data=Buffer.from(arms.map(x=>JSON.stringify(x)).join('\n')+'\n');fs.writeFileSync(path.join(O,'d04_version_probes.jsonl.gz'),z.gzipSync(data,{level:9}));
console.log(JSON.stringify({engine:api.engine,format:api.format,observed:paired,plain:paired,rawBytes:data.length,sha256:r.hash(data),heads:arms.map(x=>x.head),naturalUnits:0},null,2));
