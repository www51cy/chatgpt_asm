"use strict";
// D independent finite arithmetic oracle; does not import or run a Pool or ISA.
const fs=require("node:fs"), path=require("node:path");
const m=JSON.parse(fs.readFileSync(path.join(process.argv[2]||".","design/D04_MICROPROGRAM_CONTRACT.json"),"utf8"));
const mod=(x,y)=>((x%y)+y)%y;
function oracle(s,cp){
 const bytes=cp<128?[cp]:cp<2048?[192+(cp>>6),128+(cp&63)]:cp<65536?[224+(cp>>12),128+((cp>>6)&63),128+(cp&63)]:[240+(cp>>18),128+((cp>>12)&63),128+((cp>>6)&63),128+(cp&63)],n=bytes.reduce((a,b)=>256*a+b,0),b=8*bytes.length;
 let snap=[];
 for(let k=0;k<3;k++){let c=s.slice(k*14,k*14+7),w=s.slice(k*14+7,k*14+14),q=c[c[0]%7],mode=(c[1]+w[1])%3,shift=1+c[2]%3,carry=0,nw=[];
 for(let i=0;i<7;i++){let digit=Math.floor((n+q)/3**(7*k+i))%3,x=2**b*w[i]+digit+carry;nw.push(x%3);carry=Math.floor(x/3);if(i===0&&mode===1||i===1&&mode===2)carry=0;}
 let j=(n+w[0]+c[0])%3,addr=(c[0]+c[2])%7;let nc=c.map((v,i)=>{let d=mod(nw[i]-w[i],3),fb=d&&d===mod(v-w[i],3)?d:0;return mod(v+mod(1+v-w[i],3)*c[mod(i-shift,7)]+(i===addr?j:0)+fb,3)});snap.push([...nc,...nw]);}
 let out=snap.map(x=>x.slice()),T=[],R=[];
 for(let i=0;i<3;i++){let t=s[42+i],r=s[45+i],donor=t!==0&&r!==2?mod(i+((t===1)!==(r===1)?-1:1),3):-1;if(donor>=0)out[i][6]=(out[i][6]+snap[donor][snap[donor][0]%7])%3;R.push(donor>=0&&snap[i][0]===0?s[45+donor]:(r+snap[i][0]+snap[i][7])%3);T.push((t+snap[i][0]+snap[i][7]+out[i][6])%3);}
 return [...out.flat(),...T,...R];
}
function run(s,cp){let w=Array(16).fill(undefined),a={input_scalar:[cp],content:s,old:[],snap:[],new:[]};
 for(const p of m.input_program.allocated){let z=p.args.map(x=>typeof x==="object"?w[x.word]:x),[x,y,t]=z,v;
 switch(p.op){case"LOAD":v=a[x][y];break;case"STORE":a[x][y]=t;continue;case"LT":v=+(x<y);break;case"EQ":v=+(x===y);break;case"ADD":v=x+y;break;case"SUB":v=x-y;break;case"MUL":v=x*y;break;case"DIV":v=Math.floor(x/y);break;case"MOD":v=x%y;break;case"AND":v=+(!!x&&!!y);break;case"OR":v=+(!!x||!!y);break;case"SELECT":v=x?y:t;break;case"SHR":v=Math.floor(x/2**y);break;case"SHL":v=x*2**y;break;case"BAND":v=Number(BigInt(x)&BigInt(y));break;default:throw Error(p.op);}
 if(!Number.isSafeInteger(v)||v<0)throw Error("invalid");w[p.dst]=v;}return a.new;
}
let seed=12345678;function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed;}
let cases=0,fail=0,first=null;const cp=[0,1,65,127,128,2047,2048,0xd7ff,0xe000,0xffff,0x10000,0x10ffff,0x7532,0x4f8b];
function test(s,n){let a=oracle(s,n),b=run(s,n);cases++;if(a.some((x,i)=>x!==b[i])){fail++;first??={cp:n,s,expected:a,actual:b};}}
for(const n of cp){for(const fill of [0,1,2])test(Array(48).fill(fill),n);for(let i=0;i<48;i++)for(let x=1;x<=2;x++){let s=Array(48).fill(0);s[i]=x;test(s,n);}}
for(let i=0;i<2048;i++){let n=rand()%0x110000;if(n>=0xd800&&n<=0xdfff)n=0xe000;test(Array.from({length:48},()=>rand()%3),n);}
console.log(JSON.stringify({cases,fail,first,scope:"independent numeric execution of allocated local microcode only; no pool, ISA, restore"},null,2));
if(fail)process.exitCode=1;
