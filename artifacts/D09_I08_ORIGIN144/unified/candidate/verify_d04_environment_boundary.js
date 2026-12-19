'use strict'
// A design-level projection of existing ROM callbacks; never calls commit/advance/restore/fetch.
const A=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),z=require('node:zlib'),crypto=require('node:crypto')
const root=path.resolve(process.argv[2]||'.'),d=path.join(root,'design'),load=f=>require(path.join(d,f)),read=f=>fs.readFileSync(path.join(d,f)),H=b=>crypto.createHash('sha256').update(b).digest('hex')
const {rom,entry}=load('d04_word_rom.js'),r=load('d04_resume.js'),{caps}=load('d04_word.js'),{G}=load('d04_composition.js'),{address}=load('d04_aligned.js'),c=load('D04_ENVIRONMENT_CONTROL_CONTRACT.json'),origin=load('verified_d04_origin.json')
const head=f=>address(G[f][0],1),MAX=(1n<<64n)-1n,N=2**21,abs=c.environment.absent
A.equal(abs,0x110000);A.deepEqual(entry,[0,25,39,1464,1645,5626,7328])
const words=Array.from({length:N},(_,i)=>i),t=r.tape(words),counts={scalar:0,absent:0,invalid:0};let v=0n
const u={r:()=>v,w:(i,x)=>{A.equal(i,0);v=x},ext:{word:0n}}
const bad=rom[8].body({r:()=>0x200000n});A.equal(bad,21)
for(let i=0;i<N;i++){
 const x=t.at(BigInt(i));A.equal(x,BigInt(i));u.ext.word=x;rom[6].body(u);rom[7].body(u)
 const branch=rom[8].body(u),scalar=i<=0x10ffff&&(i<0xd800||i>0xdfff)
 if(scalar||i===abs){A.equal(v,x);A.equal(branch,undefined);counts[scalar?'scalar':'absent']++}
 else {A.equal(v,0x200000n);A.equal(branch,bad);counts.invalid++}
}
A.equal(t.at(-1n),undefined);A.equal(t.at(BigInt(N)),undefined)
A.deepEqual(counts,{scalar:1112064,absent:1,invalid:985087})
// ADMIT decision prefix, external header/temporary words only, not a machine image.
function classify(tick,length,word){let q=0n,ip=1;const u={r:()=>q,w:(i,x)=>{A.equal(i,0);q=x},ld:(p,n)=>{A.equal(p,head('tick_cursor'));A.equal(n,64);return tick},ext:{length,word}};while(ip<=8)ip=rom[ip].body(u)??rom[ip].next;return ip===9?['admitted',String(q)]:ip===13?['limit']:ip===17?['eof']:ip===21?['invalid']:A.fail('path '+ip)}
const cases=[[0n,0n,undefined,['eof']],[MAX,0n,undefined,['limit']],[MAX,MAX,0n,['limit']],[0n,1n,0n,['admitted','0']],[0n,1n,BigInt(abs),['admitted',String(abs)]],[0n,1n,0xd800n,['invalid']],[0n,1n,0x110001n,['invalid']],[1n,1n,0n,['eof']],[MAX-1n,MAX,0x10ffffn,['admitted','1114111']]]
for(const [tick,len,w,expected] of cases)A.deepEqual(classify(tick,len,w),expected)
let rejected=0;for(const x of [-1,2**21,1.5,NaN,Infinity,'0',undefined]){A.throws(()=>r.tape([x]));rejected++}
const mutable=[0,abs,65],fixed=r.tape(mutable);mutable[1]=0;A.equal(fixed.at(1n),BigInt(abs));A.notEqual(fixed.sha,r.tape(mutable).sha)
// INPUT control prefix only. No material kernel/ROM body after its entry is executed.
const start=entry[2],tail=rom[start+6].body({r:()=>1n});A.equal(tail,1425)
function route(active,word){let ip=start;const regs=Array(32).fill(0n),u={r:i=>regs[i],w:(i,x)=>{regs[i]=x},ld:(p,n)=>p===head('slot_cursor')?0n:p===head('active_mask')?BigInt(active):p===head('input_scalar')?BigInt(word):A.fail('unexpected read')};let steps=0;while(ip<start+7){ip=rom[ip].body(u)??rom[ip].next;steps++}return {ip,steps}}
const routeCases=[];for(const active of [0,1])for(const word of [0,1,0x7f,0x80,0x7ff,0x800,0xd7ff,0xe000,0xffff,0x10000,0x10ffff,abs]){const q=route(active,word);A.equal(q.ip,active&&word!==abs?start+7:tail);routeCases.push({active,word,...q})}
// In the skipped suffix the only FIXs are cursor and phase. Inspect their actual writes via dummy endpoints, not a state.
const tailWrites=[];for(let i=tail;i<entry[3];i++){A(!['DYN','BIT','LD'].includes(rom[i].op));if(rom[i].op==='FIX')rom[i].body({r:()=>1n,fix:(p,n,x)=>tailWrites.push([p,n,String(x)])})}
A.deepEqual(tailWrites.map(x=>x[0]),[head('slot_cursor'),head('slot_cursor'),head('phase')]);A.equal(tailWrites.at(-1)[2],'3')
const budgetSource=read('d04_word.js').toString();A(budgetSource.includes('W=4096+16384*C')&&budgetSource.includes('if(!p)w[I]=(head&~lane)|(BigInt(W)<<K)'))
let min=Infinity;for(let C=1;C<=243;C++){const k=caps(C),W=4096+16384*C,total=k[0]+k[6]+C*k.slice(1,6).reduce((a,b)=>a+b,0);A(W>=total);min=Math.min(min,W-total)}
const bytes=z.gunzipSync(read('d04_origin_tape.le21.gz'));A.equal(bytes.length,3*68488);const old=[];for(let i=0;i<bytes.length;i+=3){const x=bytes.readUIntLE(i,3);A(x<=0x10ffff&&(x<0xd800||x>0xdfff));old.push(x)}
const utf8=H(old.map(x=>String.fromCodePoint(x)).join(''));A.equal(utf8,origin.utf8);A.equal(H(bytes),origin.tape21LE);A.equal(r.tape(old).sha,origin.tape21LE)
console.log(JSON.stringify({source:{rom:H(read('d04_word_rom.js')),resume:H(read('d04_resume.js')),word:H(read('d04_word.js')),contract:H(read('D04_ENVIRONMENT_CONTROL_CONTRACT.json'))},counts,roundtrip:N,admitBoundaryCases:cases.length,rejectedOutsideEncoding:rejected,immutableTape:true,inputRouteCases:routeCases.length,inputPaths:{inactive:route(0,0),activePresent:route(1,0),activeAbsent:route(1,abs)},skippedTailWrites:tailWrites,capacityCases:243,minReservedCreditMargin:min,origin:{words:old.length,distinct:new Set(old).size,utf8,tape21LE:H(bytes)},machine_units:0,restore:0,fetch:0},null,2))
