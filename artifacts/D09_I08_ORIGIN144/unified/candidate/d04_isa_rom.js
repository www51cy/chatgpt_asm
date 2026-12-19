'use strict'
// Fixed instruction store. Integers are immediates, strings are working registers.
const {G,F,B,N}=require('./d04_composition')
const S=G.scratch[0], A=S+1024, T=A+N
function build(){
 const rom=[],labels={},copies=new Set(),emit=(...row)=>rom.push(row)
 function label(l){if(l in labels)throw Error(l);labels[l]=rom.length}
 const go=l=>emit('J',l),br=(r,l)=>emit('NZ',r,l),no=(r,l)=>emit('Z',r,l)
 const copy=(d,s)=>{if(d===A||d===T)copies.add(rom.length);for(let k=0;k<N;k+=64){let w=Math.min(64,N-k)
  emit('LD','v',s,k,w);emit('ST',d,k,w,'v')}}
 const ld=(r,b,f)=>emit('LD',r,b,...F[f]),st=(b,f,r)=>emit('ST',b,...F[f],r)
 const mov=(r,x)=>emit('MOV',r,x),eq=(r,x,y)=>emit('EQ',r,x,y)
 const pos=(r,x)=>{emit('MUL',r,x,N);emit('ADD',r,r,B)}
 const trits=(r,k,m)=>{
  mov(r,0)
  for(let i=4;i>=0;i--){
   emit('LD','v','a',F.payload[0]+2*(k+i),2)
   emit('MUL',r,r,3);emit('ADD',r,r,'v')
  }
  emit('MOD',r,r,m)
 }
 const one=()=>copy(A,'a'),two=()=>{one();copy(T,'b')}
 const same=()=>eq('tmp','a','b')
 const owner=()=>{ld('h','a','slot_epoch');emit('SHL','h','h',9)
  emit('SHL','tmp','j',1);emit('OR','h','h','tmp');emit('OR','h','h',1)}
 emit('LD','j',0,...G.slot_cursor);pos('a','j')
 emit('LD','v','j',G.active_mask[0],1);no('v','end')
 ld('v','a','status');eq('v','v',2);no('v','end')
 ld('pc','a','pc');emit('MUL','idx','pc',8);emit('ADD','idx','idx','a')
 mov('code',0)
 for(let i=0;i<4;i++){
  emit('LD','v','idx',F.payload[0]+96+2*i,2);eq('tmp','v',3);br('tmp','badfetch')
  emit('MUL','code','code',3);emit('ADD','code','code','v')
 }
 emit('LT','tmp','code',9);br('tmp','norm0')
 emit('LT','tmp','code',18);br('tmp','norm1')
 emit('LT','tmp','code',27);br('tmp','norm2')
 emit('LT','tmp','code',36);br('tmp','norm3')
 emit('LT','tmp','code',45);br('tmp','norm4')
 emit('LT','tmp','code',54);br('tmp','norm5')
 go('norm_done')
 label('norm0');mov('code',0);go('norm_done')
 label('norm1');mov('code',9);go('norm_done')
 label('norm2');emit('MOD','arg','code',2);emit('ADD','code','arg',18);go('norm_done')
 label('norm3');emit('MOD','arg','code',3);eq('tmp','arg',0);br('tmp','norm3z');emit('ADD','arg','arg',1)
 label('norm3z');emit('ADD','code','arg',27);go('norm_done')
 label('norm4');mov('code',36);go('norm_done')
 label('norm5');mov('code',45);go('norm_done')
 label('norm_done');emit('MOD','arg','code',9);emit('ADD','pc','pc',1);emit('MOD','pc','pc',11)
 emit('TABLE','code',Array.from({length:81},(_,n)=>'c'+n))
 for(let n=0;n<81;n++){
  label('c'+n)
  let o=Math.floor(n/9),d=n%9
  if(o===0||o===4||n===45||n===46){go('resolve');continue}
  if(o===5){go('fault');continue}
  if(n===17){
   ld('x','a','r0');ld('y','a','r1')
   for(let r of ['x','y']){eq('tmp',r,3);br('tmp','fault')}
   emit('ADD','x','x','y');emit('MOD','x','x',3);one();st(A,'r1','x');go('advance');continue
  }
  if(o===1||o===2){
   // Independently encoded port selectors (not looked up in the reference table).
   let [route,p,r]=(o===1?['s00','s11','p00','p11','s10','s01','p10','p01']:
     ['c00','s00','c11','s11','p00','p11','s01','p01','c01'])[d]
   ld('idx','a','p'+p);emit('MUL','idx','idx',2)
   mov('dst',F['r'+r][0])
   if(o===2){ld('x','a','r'+r);eq('tmp','x',3);br('tmp','fault')}
   if(route==='c'){go('resolve');continue}
   if(route==='s')mov('b','a')
   else{trits('slot',14,'C');pos('b','slot')}
   ld('s','b','status');emit('LT','tmp','s',2);br('tmp','fault')
   go(o===1?'read':'write');continue
  }
  if(o===3){
   ld('x','a','p0');ld('y','a','p1')
   if(d<2){let r=d?'y':'x';emit('ADD',r,r,1);emit('MOD',r,r,92)}
   if(d===2||d===4)trits(d===2?'x':'y',d===2?0:7,92)
   if(d===3||d===5)mov(d===3?'x':'y',0)
   one();st(A,'p0',d===6||d===8?'y':'x');st(A,'p1',d>=7?'x':'y')
  }
  if(o===6){
   if(d===8)ld('idx','a','p0');else mov('idx',d)
   emit('MUL','idx','idx',2);emit('ADD','idx','idx','a')
   emit('LD','x','idx',F.payload[0],2);one();st(A,'r0','x')
  }
  if(o>=7){
   one()
   if(o===7){ld('x','a','r0');br('x','advance')}
   emit('ADD','pc','pc','arg');emit('MOD','pc','pc',11)
  }
  go('advance')
 }
 label('resolve')
 mov('s',0);ld('h','a','child');no('h','resolved')
 emit('SHR','slot','h',1);emit('AND','slot','slot',255);pos('b','slot')
 emit('SHR','h','h',9);ld('v','b','slot_epoch');eq('tmp','h','v');no('tmp','resolved')
 ld('s','b','status')
 label('resolved')
 emit('LT','tmp','code',9);br('tmp','alloc')
 eq('tmp','code',45);br('tmp','halt');eq('tmp','code',46);br('tmp','release')
 no('s','fault');eq('tmp','s',1);no('tmp','valid')
 owner();ld('v','b','parent');eq('tmp','v','h');no('tmp','fault')
 label('valid');emit('LT','tmp','code',27);br('tmp','write')
 eq('tmp','s',1);no('tmp','repeated')
 for(let k=0;k<92;k++){
  emit('LD','v','b',F.payload[0]+2*k,2);eq('tmp','v',3);br('tmp','fault')
 }
 two();st(T,'status',2);emit('LD','v',0,...G.tick_cursor);st(T,'born_tick','v');go('both')
 label('repeated');one();go('advance')
 label('halt');emit('LT','tmp','s',2);no('tmp','clear')
 one();st(A,'status',3);go('publish')
 label('release');eq('tmp','s',1);br('tmp','end')
 label('clear');one()
 for(let k=32;k<N;k+=64)emit('ST',A,k,Math.min(N-k,64),0)
 for(let k=0;k<184;k+=64){let w=Math.min(184-k,64);emit('ST',A,F.payload[0]+k,w,(1n<<BigInt(w))-1n)}
 go('publish')
 label('alloc');eq('tmp','s',1);br('tmp','repeated');mov('slot',0)
 label('scan')
 emit('LD','v','slot',G.occupied_at_start_mask[0],1);br('v','next')
 pos('b','slot');ld('v','b','status');br('v','next')
 ld('e','b','slot_epoch');eq('tmp','e',4294967295);no('tmp','found')
 label('next');emit('ADD','slot','slot',1);emit('LT','tmp','slot','C');br('tmp','scan');go('repeated')
 label('found');two();emit('ADD','e','e',1);st(T,'slot_epoch','e');st(T,'status',1)
 emit('LD','v',0,...G.tick_cursor);st(T,'born_tick','v');owner();st(T,'parent','h')
 emit('SHL','h','e',9);emit('SHL','tmp','slot',1);emit('OR','h','h','tmp');emit('OR','h','h',1)
 st(A,'child','h');go('both')
 label('read');emit('ADD','idx','idx','b');emit('LD','x','idx',F.payload[0],2)
 one();emit('ST','dst',A,2,'x');go('advance')
 label('write');same();br('tmp','alias')
 emit('ADD','h','b','idx');emit('LD','y','h',F.payload[0],2)
 two();emit('ST','idx',T+F.payload[0],2,'x')
 eq('tmp','s',3);no('tmp','both');eq('tmp','x','y');br('tmp','both')
 emit('LT','tmp','idx',96);br('tmp','both');st(T,'status',2);st(T,'fault',0)
 label('both');st(A,'pc','pc');copy('b',T);go('publish')
 label('alias');one();emit('ST','idx',A+F.payload[0],2,'x');go('advance')
 label('badfetch');emit('ADD','pc','pc',1);emit('MOD','pc','pc',11);one();go('advance')
 label('fault');one();go('advance')
 label('advance');st(A,'pc','pc')
 label('publish');copy('a',A)
 label('end');emit('ADD','j','j',1);eq('tmp','j','C');no('tmp','cursor')
 mov('j',0);emit('ST',0,...G.phase,6)
 label('cursor');emit('ST',0,...G.slot_cursor,'j')
 for(let k=0;k<2048;k+=64)emit('ST',S,k,64,0)
 emit('END')
 return {rom,labels,copies}
}
const {rom,labels,copies}=build()
const regs='j a pc idx code arg slot b s x y dst h tmp e v'.split(' ')
let controlROM
function run(a,C,charge){
 const addr=r=>{let i=regs.indexOf(r);if(i<0)throw Error(r);return S+64*i}
 const v=x=>x==='C'?BigInt(C):typeof x==='string'?a.read(addr(x),64):BigInt(x)
 let ip=0,copyEnd=0,edited=false
 for(;;){
  // Observer only: 7 LD/ST pairs per copied record.
  if(copies.has(ip)){if(edited)throw Error('late copy');copyEnd=ip+14}
  if(a.control){
   controlROM??=require('./d04_control').isaTable(rom,regs)
   if(controlROM[ip]){
    if(rom[ip][1]==='idx'||rom[ip][1]==='dst')edited=true
    ip=a.control(controlROM,ip);continue
   }
  }
  let [op,d,x,y,z]=rom[ip++];charge(op)
  if(op==='END')return
  if(op==='ST'){
   let dest=Number(v(d))+x
   if(dest>=A&&dest<T+N&&ip>copyEnd&&ip<=labels.cursor+1)edited=true
   a.write(dest,y,v(z));continue
  }
  if(op==='J'){ip=labels[d];continue}
  if(op==='TABLE'){ip=labels[x[Number(v(d))]];continue}
  if(op==='NZ'||op==='Z'){if((v(d)===0n)===(op==='Z'))ip=labels[x];continue}
  let l=v(x),r=y===undefined?0n:v(y),out
  switch(op){
   case 'LD':out=a.read(Number(l)+y,z);break
   case 'MOV':out=l;break
   case 'ADD':out=l+r;break
   case 'MUL':out=l*r;break
   case 'MOD':out=l%r;break
   case 'LT':out=BigInt(l<r);break
   case 'EQ':out=BigInt(l===r);break
   case 'SHL':out=l<<r;break
   case 'SHR':out=l>>r;break
   case 'AND':out=l&r;break
   case 'OR':out=l|r;break
   default:throw Error(op)
  }
  a.write(addr(d),64,out)
 }
}
module.exports={run,rom,labels,regs}
