"use strict";
// Reproduction of D's independent bounded GATE-reference and symbolic path checks.
// No Pool, machine runtime, restore or actual ISA fetch.
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),root=process.argv[2]||".";
const j=p=>JSON.parse(fs.readFileSync(path.join(root,"design",p),"utf8"));
const S=j("D04_SHA48_MICROPROGRAM.json"),V=j("verified_d04_gate_controller.json"),E=j("d04_v03_origin_evidence.json"),A=j("D04_ARCHITECTURE_CONTRACT.json");
const C=V.controller,F=C.offsets.slot,G=C.offsets.global,prog=C.ops.slice();prog.splice(C.shaInsertion,0,...S.operations.map(x=>["SHA",x]));
const assert=(x,s)=>{if(!x)throw Error(s)};
let dp=[],badEdges=0;for(let i=prog.length-1;i>=0;i--){const [o,d,a]=prog[i],dest=o==="END"?[]:o==="JMP"?[C.labels[d]]:["JZ","JNZ"].includes(o)?[i+1,C.labels[a]]:[i+1];if(dest.some(j=>j<=i||j>=prog.length))badEdges++;dp[i]=1+Math.max(0,...dest.map(j=>dp[j]));}assert(!badEdges,"CFG");
function oracle(x){const h=crypto.createHash("sha256").update(Buffer.from(x)).digest();return [27,92,3].map((m,i)=>Number(h.readBigUInt64BE(i*8)%BigInt(m)));}
const rr=(x,n)=>((x>>>n)|(x<<(32-n)))>>>0,mask=n=>(1n<<BigInt(n))-1n,rd=(x,o,n)=>(x>>BigInt(o))&mask(n),wr=(x,o,n,v)=>(x&~(mask(n)<<BigInt(o)))|((BigInt(v)&mask(n))<<BigInt(o));
function run(m,g,cap){let s=0n,pc=0,n=0,sha=0,attempt=false;const t=i=>rd(s,768+64*i,64),put=(i,v)=>s=wr(s,768+64*i,64,v),v=x=>Array.isArray(x)?t(x[1])+BigInt(x[2]||0):x==="C"?BigInt(cap):BigInt(x);
function ld(b,o,w){if(o<0||o+w>({g:617,m:387,s:2048}[b])||w<1||w>64)throw Error("bounds");return rd(b==="g"?g:b==="m"?m:s,o,w);}
function st(b,o,w,x){ld(b,o,w);if(b==="g")g=wr(g,o,w,x);else if(b==="m")m=wr(m,o,w,x);else s=wr(s,o,w,x);}
while(true){let [op,d,a,b,z]=prog[pc++];n++;g=wr(g,G.work_remaining,32,rd(g,G.work_remaining,32)-1n);if(op==="END")break;
if(op==="LD")put(d,ld(a,Number(v(b)),z));else if(op==="ST")st(d,Number(v(a)),b,v(z));else if(op==="ADD")put(d,v(a)+v(b));else if(op==="LT")put(d,+(v(a)<v(b)));else if(op==="EQ")put(d,+(v(a)===v(b)));else if(op==="JMP")pc=C.labels[d];else if(op==="JZ"||op==="JNZ"){if((v(d)===0n)===(op==="JZ"))pc=C.labels[a];}else if(op==="SHA"){sha++;let [q,j,k,l]=d;if(q==="LD")put(j,k==="X"?ld("m",F.payload+2*l,2):ld("s",(k==="R"?0:512)+32*l,32));else if(q==="ST")st("s",(j==="R"?0:512)+32*k,32,t(l));else if(q==="IMM")put(j,k);else{let u=Number(t(k)),w=["ADD","AND","OR","XOR"].includes(q)?Number(t(l)):0,y;switch(q){case"ADD":y=(u+w)>>>0;break;case"AND":y=(u&w)>>>0;break;case"OR":y=(u|w)>>>0;break;case"XOR":y=(u^w)>>>0;break;case"NOT":y=(~u)>>>0;break;case"ROTR":y=rr(u,l);break;case"SHL":y=(u<<l)>>>0;break;case"SHR":y=u>>>l;break;case"MODI":y=u%l;break;case"MULI":y=u*l;break;default:throw Error(q);}put(j,y);}if(sha===3889)attempt=t(0)===0n;}else throw Error(op);}
return {m,g,s,n,sha,attempt};}
let seed=0xcedbe173;function rng(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed;}let cases=0,fail=0,costs=new Set(),triggers=0,revivals=0,changes=0,noops=0;
function test(x,status,active,cap,slot,fill){let m=0n,g=0n;const mf=(k,n,v)=>m=wr(m,F[k],n,v),gf=(k,n,v)=>g=wr(g,G[k],n,v);mf("status",2,status);mf("slot_epoch",32,1);if(status>=2){mf("pc",4,rng()%11);mf("p0",7,rng()%92);mf("p1",7,rng()%92);mf("r0",2,rng()%4);mf("r1",2,rng()%4);mf("fault",1,status===3?1:0);mf("born_tick",64,100);}
for(let i=0;i<92;i++)m=wr(m,F.payload+2*i,2,status<2?3:i<48?x[i]:fill);gf("phase",3,4);gf("tick_cursor",64,200);gf("input_scalar",21,0x110000);gf("slot_cursor",8,slot);gf("active_mask",243,active?1n<<BigInt(slot):0n);gf("occupied_at_start_mask",243,status||active?1n<<BigInt(slot):0n);gf("work_remaining",32,6144);let expected=m;let eligible=active&&status>=2,rs=oracle(x),attempt=eligible&&rs[0]===0;
if(attempt){triggers++;let [_,addr,val]=rs;if(rd(m,F.payload+2*addr,2)!==BigInt(val)){changes++;expected=wr(m,F.payload+2*addr,2,val);if(addr>=48&&status===3){revivals++;expected=wr(wr(expected,F.status,2,2),F.fault,1,0);}}else noops++;}
let out=run(m,g,cap),gg=wr(g,G.work_remaining,32,6144-out.n);gg=wr(gg,G.slot_cursor,8,slot+1===cap?0:slot+1);gg=wr(gg,G.phase,3,slot+1===cap?5:4);cases++;costs.add(out.n);if(out.m!==expected||out.g!==gg||out.s!==0n||out.attempt!==!!attempt||out.sha!==(eligible?3889:0)||out.n>dp[0])fail++;}
for(let cap=1;cap<=243;cap++)for(let slot of new Set([0,cap-1]))for(let [s,a] of [[0,0],[0,1],[1,0],[2,0],[3,0]])test(E.gate.x,s,a,cap,slot,0);
const xs=[E.gate.x,...[0,1,2].map(x=>Array(48).fill(x)),...Array.from({length:128},()=>Array.from({length:48},()=>rng()%3))];for(let x of xs)for(let status of [2,3])for(let fill=0;fill<3;fill++)test(x,status,1,3,2,fill);
assert(!fail,"parity");
const zero=oracle(Array(48).fill(0));assert(zero[0]!==0,"zero content gate");
const words=["0200","0210","0122","0100","0202"],arms=[];
for(const initial of [0,1])for(const bypass of [false,true]){let mem=Array(92).fill(0),child=Array(92).fill(3),r0=2,r1=initial,pc=0,rows=[];for(let i=0;i<5;i++)for(let k=0;k<4;k++)mem[48+4*i+k]=+words[i][k];mem[68]=2;
for(let t=0;t<5;t++){assert(mem.slice(0,48).every(x=>x===0),"content changed");let [a,b,c,d]=mem.slice(48+4*pc,52+4*pc),name=A.op_table[3*a+b][3*c+d],before=[r0,r1],read=null;switch(name){case"W child p0 r0":child[68]=r0;break;case"W self p1 r1":mem[63]=r1;break;case"MIX r1":r1=(r0+r1)%3;break;case"R self p0 r0":read=mem[68];if(!bypass)r0=read;break;case"R self p1 r1":read=mem[63];if(!bypass)r1=read;break;case"W child p1 r1":child[63]=r1;break;default:throw Error(name);}rows.push({t,pc,name,before,after:[r0,r1],read,child68:child[68],child63:child[63]});pc=(pc+1)%11;}
arms.push({initial,bypass,rows,old:child[68],new:child[63],holes:child.filter(x=>x===3).length});}
assert(arms.every(a=>a.old===2&&a.holes===90)&&arms.map(a=>a.new).join(",")==="2,2,1,0","witness");
console.log(JSON.stringify({length:prog.length,longest:dp[0],badEdges,cases,fail,costs:[...costs].sort((a,b)=>a-b),triggers,changes,revivals,noops,zeroContent:zero,arms,scope:"guard projections and symbolic supplied-state path only",machine_steps:0,restore:0,fetch_instruction:0},null,2));
