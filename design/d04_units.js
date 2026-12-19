// Shared reference and metered packed function bodies from AGE, boundaries and GATE design checks.
"use strict";
module.exports=(c,g,p)=>{
 const A=(x,m)=>{if(!x)throw Error(m)},M=w=>(1n<<BigInt(w))-1n,off=fs=>{let o={},p=0;for(let f of fs){o[f.name]=[p,f.bits];p+=f.bits}return [o,p]},[F,N]=off(c.fields),[G,B]=off(c.global_fields);A(N===387&&B===2665&&g.lifetime.ttl===40000,"identity");
 class Words{constructor(bits){this.bits=bits;this.w=Array(Math.ceil(bits/64)).fill(0n)} clone(){let r=new Words(this.bits);r.w=this.w.slice();return r}
 read(p,n){A(Number.isInteger(p)&&n>=1&&n<=64&&p>=0&&p+n<=this.bits,"read range");let j=p>>6,k=p%64,l=Math.min(64-k,n);let v=(this.w[j]>>BigInt(k))&M(l);if(l<n)v|=(this.w[j+1]&M(n-l))<<BigInt(l);return v}
 write(p,n,v){A(Number.isInteger(p)&&n>=1&&n<=64&&p>=0&&p+n<=this.bits&&v>=0n&&v<=M(n),"write range");let j=p>>6,k=p%64,l=Math.min(64-k,n),m=M(l)<<BigInt(k);this.w[j]=(this.w[j]&~m)|((v&M(l))<<BigInt(k));if(l<n){let m=M(n-l);this.w[j+1]=(this.w[j+1]&~m)|((v>>BigInt(l))&m)}}
 }
 const gf=(a,f)=>a.read(G[f][0],G[f][1]),sf=(a,j,f)=>a.read(B+j*N+F[f][0],F[f][1]),sg=(a,f,v)=>a.write(G[f][0],G[f][1],BigInt(v)),ss=(a,j,f,v)=>a.write(B+j*N+F[f][0],F[f][1],BigInt(v));
 const handle=(s,e)=>1n|(BigInt(s)<<1n)|(BigInt(e)<<9n); // explicit reference encoding valid LSB, then slot and epoch
 const free=(a,j,e)=>{ss(a,j,"slot_epoch",e);ss(a,j,"status",0);for(let k=0;k<92;k++)a.write(B+j*N+F.payload[0]+2*k,2,3n)};
 function age(a,C,meter){const b=meter?a:a.clone(),trace=[],emit=(op,args,fn)=>{if(meter)meter(op);else trace.push([op,...args]);return fn()},R=(p,w)=>emit("LD",[p,w],()=>b.read(p,w)),W=(p,w,v)=>emit("ST",[p,w,v.toString()],()=>b.write(p,w,v)),alu=(op,x,y,fn)=>emit(op,[String(x),String(y)],()=>fn(x,y)),br=x=>emit("BR",[Boolean(x)],()=>Boolean(x)),read=(j,f)=>R(B+j*N+F[f][0],F[f][1]),global=f=>R(G[f][0],G[f][1]),write=(f,v)=>W(G[f][0],G[f][1],BigInt(v));let j=Number(global("slot_cursor")),base=alu("MULADD",j,N,(x,y)=>B+x*y),occupied=R(alu("ADD",G.occupied_at_start_mask[0],j,(x,y)=>x+y),1);let removed=[];
 if(br(occupied===1n)){let s=read(j,"status");if(br(s!==0n)){let t=global("tick_cursor"),born=read(j,"born_tick");A(t>=born,"legal age");let age=alu("SUB",t,born,(x,y)=>x-y);if(br(alu("GE",age,40000n,(x,y)=>x>=y))){let ch=read(j,"child"),target=-1;if(br(alu("AND",ch,1n,(x,y)=>x&y)===1n)){let k=Number(alu("MASK_SLOT",ch,255n,(x,y)=>(x>>1n)&y)),e=alu("SHR",ch,9n,(x,y)=>x>>y);A(k<C,"legal handle");alu("MULADD",k,N,(x,y)=>B+x*y);let st=read(k,"status"),ep=read(k,"slot_epoch");if(br(alu("EQ",st,1n,(x,y)=>x===y))&&br(alu("EQ",ep,e,(x,y)=>x===y))){let par=read(k,"parent"),own=read(j,"slot_epoch"),hh=alu("HANDLE",j,own,(x,y)=>handle(x,y));if(br(alu("EQ",par,hh,(x,y)=>x===y)))target=k;else throw Error("illegal reciprocal owner")}}
 let targets=target>=0?[j,target]:[j];br(target>=0);
 // Copy all distinct records before stage writes. 774-bit record overlay, work words reserved separately.
 for(let q=0;q<targets.length;q++){let k=targets[q];for(let n=0;n<N;n+=64){let w=Math.min(64,N-n);W(G.scratch[0]+q*N+n,w,R(B+k*N+n,w))}}
 for(let q=0;q<targets.length;q++){let k=targets[q],s=G.scratch[0]+q*N;for(let n=32;n<N;n+=64){let w=Math.min(64,N-n);W(s+n,w,0n)}for(let n=0;n<184;n+=64){let w=Math.min(64,184-n);W(s+F.payload[0]+n,w,M(w))}removed.push(k)}
 for(let q=0;q<targets.length;q++)for(let n=0;n<N;n+=64){let w=Math.min(64,N-n);W(B+targets[q]*N+n,w,R(G.scratch[0]+q*N+n,w))}
 }}}
 let next=alu("ADD",j,1,(x,y)=>x+y);if(br(alu("EQ",next,C,(x,y)=>x===y))){write("slot_cursor",0);write("phase",4)}else write("slot_cursor",next);
 for(let k=0;k<2048;k+=64)W(G.scratch[0]+k,64,0n);
 // Debit each logical action, with meter update as part of each primitive; equivalent aggregate debit at hidden unit boundary.
 emit("END",[],()=>{});if(meter)return;let cost=trace.length;A(cost<=512&&gf(a,"work_remaining")>=BigInt(cost),"cap");sg(b,"work_remaining",gf(a,"work_remaining")-BigInt(cost));return {b,trace,removed,cost}}
function boundary(){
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
return unit}
function gate(){
 const A=(v,m)=>{if(!v)throw Error(m)},M=w=>(1n<<BigInt(w))-1n,rd=(x,o,w)=>(x>>BigInt(o))&M(w),wr=(x,o,w,v)=>(x&~(M(w)<<BigInt(o)))|((BigInt(v)&M(w))<<BigInt(o));
 const offsets=fs=>{let n=0,o={};for(const f of fs){o[f.name]=n;n+=f.bits}return [o,n]},[F,nb]=offsets(c.fields),[G,gb]=offsets(c.global_fields);A(nb===387&&gb===2665&&G.scratch===617,"layout");
 const P=[],L={},emit=(...a)=>P.push(a),label=x=>L[x]=P.length,R=i=>["r",i],stage=i=>["r",i,1536];
 emit("LD",9,"g",G.slot_cursor,8);emit("ADD",8,R(9),G.active_mask);emit("LD",0,"g",R(8),1);emit("JZ",R(0),"tail");emit("LD",0,"m",F.status,2);emit("LT",1,R(0),2);emit("JNZ",R(1),"tail");
 const start=P.length;for(const op of p.operations)emit("SHA",op);emit("JNZ",R(0),"tail");
 for(let i=0;i<387;i+=64){let w=Math.min(64,387-i);emit("LD",3,"m",i,w);emit("ST","s",1536+i,w,R(3))}
 emit("ADD",4,R(1),R(1));emit("ADD",4,R(4),F.payload);emit("LD",5,"s",stage(4),2);emit("EQ",6,R(5),R(2));emit("JNZ",R(6),"tail");emit("ST","s",stage(4),2,R(2));emit("LT",6,R(1),48);emit("JNZ",R(6),"publish");emit("LD",6,"s",1536+F.status,2);emit("EQ",6,R(6),3);emit("JZ",R(6),"publish");emit("ST","s",1536+F.status,2,2);emit("ST","s",1536+F.fault,1,0);
 label("publish");for(let i=0;i<387;i+=64){let w=Math.min(64,387-i);emit("LD",3,"s",1536+i,w);emit("ST","m",i,w,R(3))}
 label("tail");emit("LD",9,"g",G.slot_cursor,8);emit("ADD",9,R(9),1);emit("LT",8,R(9),"C");emit("JZ",R(8),"last");emit("ST","g",G.slot_cursor,8,R(9));emit("JMP","clear");label("last");emit("ST","g",G.slot_cursor,8,0);emit("ST","g",G.phase,3,5);label("clear");for(let i=0;i<2048;i+=64)emit("ST","s",i,64,0);emit("END");
 const rr=(u,b)=>((u>>>b)|(u<<(32-b)))>>>0;
 let controlROM
 function run(m,g,C,packed,meter,base){
 const rd=(word,off,width)=>packed?packed.read((word==="record"?base:0)+off,width):(word>>BigInt(off))&M(width)
 const wr=(word,off,width,value)=>{
  if(packed){packed.write((word==="record"?base:0)+off,width,BigInt(value));return word}
  return (word&~(M(width)<<BigInt(off)))|((BigInt(value)&M(width))<<BigInt(off))
 }
 if(packed){m="record";g="global"}
 let pc=0,n=0,sha=0,attempt=false,done=false;const t=i=>{A(Number.isInteger(i)&&i>=0&&i<12,"register index");return rd(g,G.scratch+768+64*i,64)},put=(i,x)=>{A(i>=0&&i<12&&x>=0n&&x<=M(64),"register");g=wr(g,G.scratch+768+64*i,64,x)},v=a=>Array.isArray(a)?t(a[1])+BigInt(a[2]||0):a==="C"?BigInt(C):BigInt(a);
 function access(b,o,w,x){A(Number.isInteger(o)&&w>0&&w<=64&&o>=0&&o+w<=(b==="m"?387:b==="s"?2048:617),"access");let k=b==="s"?G.scratch+o:o;if(x===undefined)return rd(b==="m"?m:g,k,w);if(b==="m")m=wr(m,k,w,x);else g=wr(g,k,w,x)}
 if(!packed)A(rd(g,G.phase,3)===4n&&rd(g,G.scratch,2048)===0n&&rd(g,G.work_remaining,32)>=6144n,"prestate");
 while(!done){
 if(packed?.control){
  controlROM??=require('./d04_control').gateTable(P)
  if(controlROM[pc]){pc=packed.control(controlROM,pc,base);n++;continue}
 }
 let ins=P[pc++];A(ins&&++n<=6144,"pc/cap");if(packed)meter(ins[0]);else g=wr(g,G.work_remaining,32,rd(g,G.work_remaining,32)-1n);let [o,d,a,b,z]=ins;
 if(o==="LD")put(d,access(a,Number(v(b)),z));else if(o==="ST")access(d,Number(v(a)),b,v(z));else if(o==="ADD")put(d,v(a)+v(b));else if(o==="LT")put(d,BigInt(v(a)<v(b)));else if(o==="EQ")put(d,BigInt(v(a)===v(b)));else if(o==="JZ"||o==="JNZ"){if((v(d)===0n)===(o==="JZ"))pc=L[a]}else if(o==="JMP")pc=L[d];else if(o==="END")done=true;else if(o==="SHA"){
 sha++;const [q,j,k,l]=d;let x;
 if(q==="LD")put(j,k==="X"?access("m",F.payload+2*l,2):access("s",(k==="R"?0:512)+32*l,32));else if(q==="ST")access("s",(j==="R"?0:512)+32*k,32,t(l));else if(q==="IMM")put(j,BigInt(k));else{const u=Number(t(k)),w=["ADD","XOR","AND","OR"].includes(q)?Number(t(l)):0;switch(q){case"ADD":x=(u+w)>>>0;break;case"XOR":x=(u^w)>>>0;break;case"AND":x=(u&w)>>>0;break;case"OR":x=(u|w)>>>0;break;case"NOT":x=(~u)>>>0;break;case"ROTR":x=rr(u,l);break;case"SHR":x=u>>>l;break;case"SHL":x=(u<<l)>>>0;break;case"MODI":x=u%l;break;case"MULI":x=u*l;break;default:throw Error(q)}A(Number.isInteger(x)&&x>=0&&x<=0xffffffff,"sha word");put(j,BigInt(x))}if(!packed&&sha===p.operations.length)attempt=t(0)===0n;
 }else throw Error(o)}
 return {m,g,n,sha,attempt};
 }
 const primes=[];for(let n=2;primes.length<64;n++)if(primes.every(d=>n%d))primes.push(n);const frac=x=>Math.floor((x-Math.floor(x))*4294967296)>>>0,K=primes.map(x=>frac(Math.cbrt(x))),H=primes.slice(0,8).map(x=>frac(Math.sqrt(x)));
return run}
return {Words,F,G,N,B,age,handle,free,sf,ss,gf,sg,unit:boundary(),run:gate()} };
