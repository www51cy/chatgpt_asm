"use strict";
function verifySHA(p,e,sha256){
 const A=(v,m)=>{if(!v)throw Error(m)},legal=(v)=>Number.isInteger(v)&&v>=0&&v<=0xffffffff;
 const execute=x=>{A(x.length===48&&x.every(v=>[0,1,2].includes(v)),"domain");const bank={X:x.slice(),R:Array(16).fill(undefined),S:Array(8).fill(undefined)},T=Array(12).fill(undefined);
 const read=i=>{A(Number.isInteger(i)&&i>=0&&i<12&&legal(T[i]),"uninitialized register "+i);return T[i]},put=(i,v)=>{A(Number.isInteger(i)&&i>=0&&i<12&&legal(v),"register range");T[i]=v};
 for(const ins of p.operations){let [op,d,a,b]=ins,v;
 if(op==="LD"){A(["X","R","S"].includes(a)&&Number.isInteger(b)&&b>=0&&b<bank[a].length&&legal(bank[a][b]),"load range/init");put(d,bank[a][b]);continue}
 if(op==="ST"){A(["R","S"].includes(d)&&Number.isInteger(a)&&a>=0&&a<bank[d].length,"store range");bank[d][a]=read(b);continue}
 if(op==="IMM"){put(d,a);continue}
 const u=read(a);if(["ROTR","SHR","SHL"].includes(op)){A(b>=1&&b<=31,"shift");v=op==="ROTR"?((u>>>b)|(u<<(32-b)))>>>0:op==="SHR"?u>>>b:(u<<b)>>>0}
 else if(op==="NOT")v=(~u)>>>0;
 else if(op==="MODI"){A(Number.isInteger(b)&&b>0,"mod");v=u%b}
 else if(op==="MULI"){v=u*b;A(legal(v),"multiply overflow")}
 else {const w=read(b);if(op==="ADD")v=(u+w)>>>0;else if(op==="XOR")v=(u^w)>>>0;else if(op==="OR")v=(u|w)>>>0;else if(op==="AND")v=(u&w)>>>0;else throw Error(op)}
 put(d,v)}
 return {digest:bank.S.map(v=>v.toString(16).padStart(8,"0")).join(""),residues:T.slice(0,3)};
 };
 let seed=17381;const xs=[e.gate.x,...[0,1,2].map(v=>Array(48).fill(v))];for(let i=0;i<48;i++)for(let v of [1,2]){let x=Array(48).fill(0);x[i]=v;xs.push(x)}for(let i=0;i<512;i++){const x=[];for(let j=0;j<48;j++){seed=(Math.imul(seed,1664525)+1013904223)>>>0;x.push(seed%3)}xs.push(x)}
 let count=0;for(const x of xs){const r=execute(x),digest=sha256(Uint8Array.from(x)),res=[27,92,3].map((m,i)=>Number(BigInt("0x"+digest.slice(16*i,16*i+16))%BigInt(m)));A(r.digest===digest&&JSON.stringify(r.residues)===JSON.stringify(res),"SHA parity");count++}
 const hist=execute(e.gate.x);A(hist.digest===e.gate.digest&&JSON.stringify(hist.residues)===JSON.stringify([0,76,1]),"historical gate");
 A(p.operations.length===p.charged_arithmetic_operations&&p.controller_remaining>=p.legacy_reserved_tail,"arithmetic budget");A(91*(2**32%92)<2**32&&26*(2**32%27)<2**32&&2*(2**32%3)<2**32,"residue multiply bound");
 return{arithmetic_cases:count,digest_words_compared:count*8,residue_values_compared:count*3,mismatches:0,operations:p.operations.length,pack_ops:p.sections.pack_end,round_ops:p.sections.rounds_end-p.sections.pack_end,final_digest_ops:p.sections.digest_end-p.sections.rounds_end,residue_ops:p.operations.length-p.sections.digest_end,round_min:Math.min(...p.sections.round_counts),round_max:Math.max(...p.sections.round_counts),gate_cap:p.gate_cap,controller_remaining:p.controller_remaining,storage_bits:16*32+8*32+12*64+387,historical:hist,machine_steps:0,restore:0,fetch_instruction:0,scope:"finite arithmetic parity and literal bounded program; actual controller/packed access/atomic publish/cost implementation OPEN"};
}
module.exports={verifySHA};
if(require.main===module){const fs=require("node:fs"),p=require("node:path"),crypto=require("node:crypto"),root=process.argv[2]||p.resolve(__dirname,".."),j=x=>JSON.parse(fs.readFileSync(p.join(root,"design",x),"utf8"));console.log(JSON.stringify(verifySHA(j("D04_SHA48_MICROPROGRAM.json"),j("d04_v03_origin_evidence.json"),x=>crypto.createHash("sha256").update(x).digest("hex")),null,2));}
