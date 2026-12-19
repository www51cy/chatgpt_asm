"use strict";
function verifyBoundary(c){
 const A=(x,m)=>{if(!x)throw Error(m)},MAX=(1n<<64n)-1n,ABS=0x110000n,phase={ADMIT:0,SNAPSHOT:1,INPUT:2,AGE:3,GATE:4,ISA:5,FINISH:6,TERMINAL:7},W=C=>4096+16384*C;
 const classify=x=>x===ABS||x>=0n&&x<=0x10ffffn&&(x<0xd800n||x>0xdfffn);
 // State below is a boundary projection of the declared fields. Tape is immutable external; no full runtime.
 const start=t=>({phase:0,tick:t,token:0n,active:0n,occupied:0n,cursor:0,work:0,terminal:0,scratch:Array(32).fill(0n)});
 function unit(s,C,external,records){
  let q={...s,scratch:s.scratch.slice()},trace=[],op=(name,fn)=>{trace.push(name);return fn()},set=(k,v)=>op("ST "+k,()=>q[k]=v),r=k=>op("LD "+k,()=>q[k]),cmp=(name,x)=>op(name,()=>x),jump=x=>op("BR",()=>x),charge=(n)=>{A(q.work>=n,"credit");q.work-=n};
  if(s.phase===0){set("work",W(C));let t=r("tick"),code=0;
   // Selected priority: cursor-limit before EOF, then invalid token, then valid word.
   if(jump(cmp("EQ_CURSOR_MAX",t===MAX)))code=3;
   else if(jump(cmp("GE_TAPE_LENGTH",t>=external.length)))code=1;
   else{let x=op("LD external[tick]",()=>external.word);if(jump(cmp("CLASSIFY_21_BIT",classify(x)))){set("token",x);set("phase",1)}else code=2}
   if(jump(code!==0)){set("terminal",code);set("phase",7)}
   op("END",()=>{});charge(trace.length);if(code)q.work=0;
  }else if(s.phase===1){let j=r("cursor");const st=op("LD current status",()=>records[j]),oc=cmp("NE_FREE",st!==0),ac=cmp("IS_LIVE_OR_STOPPED",st>=2);
   // Each mask update denotes one addressed bit write, not a giant physical integer operation.
   op("ST occupied bit",()=>{if(oc)q.occupied|=1n<<BigInt(j)});op("ST active bit",()=>{if(ac)q.active|=1n<<BigInt(j)});let n=op("ADD cursor",()=>j+1);
   if(jump(cmp("EQ_CAPACITY",n===C))){set("cursor",0);set("phase",2)}else set("cursor",n);op("END",()=>{});charge(trace.length);
  }else if(s.phase===6){set("token",0n);for(let k=0;k<243;k+=64){op("ST occupied chunk",()=>{q.occupied&=~(((1n<<BigInt(Math.min(64,243-k)))-1n)<<BigInt(k))});op("ST active chunk",()=>{q.active&=~(((1n<<BigInt(Math.min(64,243-k)))-1n)<<BigInt(k))})}set("cursor",0);for(let j=0;j<32;j++)op("ST scratch word",()=>q.scratch[j]=0n);let t=r("tick");A(t<MAX,"legal finish cursor");set("tick",op("ADD tick",()=>t+1n));set("phase",0);op("END",()=>{});charge(trace.length);q.work=0;
  }else throw Error("unsupported phase");
  return {q,cost:trace.length,trace};
 }
 let admissions=0,snapshots=0,finishes=0,totals={valid:0,eof:0,invalid:0,cursor:0},max={ADMIT:0,SNAPSHOT:0,FINISH:0};
 for(let C=1;C<=243;C++){
  for(const [t,len,word,code] of [[0n,1n,0n,0],[0n,1n,ABS,0],[0n,1n,0x10ffffn,0],[0n,1n,0xd800n,2],[0n,1n,0x110001n,2],[0n,0n,0n,1],[MAX,MAX,0n,3],[MAX-1n,MAX,ABS,0]]){
    let s=start(t),o=unit(s,C,{length:len,word},[]);admissions++;max.ADMIT=Math.max(max.ADMIT,o.cost);A(o.q.tick===t&&o.q.terminal===code&&o.q.phase===(code?7:1)&&o.q.token===(code?0n:word)&&o.q.work===(code?0:W(C)-o.cost),"admit");totals[["valid","eof","invalid","cursor"][code]]++;
  }
  for(let pattern=0;pattern<4;pattern++){let records=Array.from({length:C},(_,j)=>(j+pattern)%4),s=unit(start(0n),C,{length:1n,word:ABS},[]).q;for(let j=0;j<C;j++){let out=unit(s,C,{},records);snapshots++;max.SNAPSHOT=Math.max(max.SNAPSHOT,out.cost);s=out.q;let oc=0n,ac=0n;for(let k=0;k<=j;k++){if(records[k])oc|=1n<<BigInt(k);if(records[k]>=2)ac|=1n<<BigInt(k)}A(s.occupied===oc&&s.active===ac&&s.token===ABS&&s.cursor===(j+1===C?0:j+1)&&s.phase===(j+1===C?2:1),"snapshot");}
   for(let token of [0n,ABS,0x10ffffn])for(let tick of [0n,MAX-1n]){let x={...s,phase:6,token,tick,work:1024};let o=unit(x,C,{},[]);finishes++;max.FINISH=Math.max(max.FINISH,o.cost);let z=start(tick+1n);A(Object.keys(z).every(k=>k==="scratch"?o.q[k].every(v=>v===0n):o.q[k]===z[k]),"finish");}
  }
 }
 A(max.ADMIT<=1024&&max.SNAPSHOT<=32&&max.FINISH<=1024,"phase caps");
 return {admissions,snapshots,finishes,totals,max,terminalPriority:["CURSOR_LIMIT","EOF","INVALID_INPUT","VALID"],finish:"retain admitted token at entry; clear token/masks/cursor/scratch and advance tick on atomic exit; expire unused credit",scope:"logical boundary reference, CLASSIFY and addressed mask store are bounded semantic operations not yet fully lowered; terminal expiry and pre-debit checks require explicit controller refinement; no actual runtime, physical atomicity or full Q",machine_steps:0,restore:0,fetch_instruction:0};
}
module.exports={verifyBoundary};
if(require.main===module){const fs=require("node:fs"),path=require("node:path"),r=process.argv[2]||".";console.log(JSON.stringify(verifyBoundary(JSON.parse(fs.readFileSync(path.join(r,"design/D04_ARCHITECTURE_CONTRACT.json"),"utf8"))),null,2));}
