'use strict'
// Forward-only controller. Each instruction has one scalar result or one branch.
// Register operands are names; numbers are immediates. No implicit current-row data.
const A=require('node:assert/strict')
function build(body){
 const rom=[],labels={},e=(...v)=>rom.push(v),label=k=>{A(!(k in labels));labels[k]=rom.length}
 body(e,label)
 for(const ins of rom)if(ins[0]==='B'){
  A(Object.hasOwn(labels,ins[4]));ins[4]=labels[ins[4]]
 }
 return rom
}
const pre=build((e,L)=>{
 const b=(a,cmp,x,l)=>e('B',a,cmp,x,l),go=l=>b(0,'=',0,l)
 e('R','pc','i','pc');e('R','p','i','p0');e('R','v','i','r0')
 e('MOV','ptr','p');e('MOV','reg','v')
 for(const [name,off] of [['word',0],['m1',9],['m2',10]]){
  e('ADD','idx','pc',off);e('MOD','idx','idx',11);e('MUL','idx','idx',4);e('MOV',name,0)
  for(let n=0;n<4;n++){e('CELL','x','i','idx',48+n);e('MUL',name,name,3);e('ADD',name,name,'x')}
 }
 e('DIV','op','word',9);e('MOD','arg','word',9);e('MOV','ext',0)
 b('m1','!=',8,'normal');b('m2','!=',8,'normal')
 for(const op of [1,2,3,5])b('op','=',op,'extended')
 go('normal');L('extended');e('MOV','ext',1);go('end')
 L('normal');b('j','=',3,'end')
 b('op','!=',4,'reader')
 e('H','r','pc',18)
 for(let k=18;k<29;k++){e('H','x',k,0);b('x','<=','r','rank'+k);e('SUB','x','x',1);e('S',k,0,'x');L('rank'+k)}
 e('S','pc',18,11);go('end')
 L('reader');b('op','!=',1,'branch');e('ADD','x','pc',1);e('S',16,0,'x');go('end')
 L('branch');b('op','!=',7,'writer');e('H','x',14,0);b('x','=',0,'end');b('v','=',3,'end')
 e('CELL','y','j','p',0);b('y','=',3,'end')
 for(let k=0;k<92;k++){e('CELL','x','j',k,0);b('x','=',3,'relative')}
 go('end');L('relative');e('ADD','reg','v',3);e('SUB','reg','reg','y');e('MOD','reg','reg',3);go('end')
 L('writer');b('op','!=',2,'end');e('MOD','x','arg',2);b('x','!=',0,'end')
 e('H','d',4,0);b('d','=',0,'end');e('H','src',5,0);b('src','=',0,'end');e('H','x',7,0);b('x','!=','v','end');b('v','=',3,'end')
 e('H','kind',17,0);b('kind','!=',0,'route');b('src','!=',1,'route')
 e('H','al',15,0);e('H','rd',16,0)
 for(const r of ['al','rd']){b(r,'=',0,'end');e('SUB',r,r,1);b(r,'=','pc','end')}
 b('al','=','rd','end');e('MOV','best',0)
 for(let k=0;k<11;k++){
  for(const r of ['al','rd','pc'])b(r,'=',k,'seal'+k)
  e('H','x',18+k,0);b('x','<=','best','seal'+k);e('MOV','best','x');e('MOV','sl',k);L('seal'+k)
 }
 b('best','=',0,'end')
 for(const r of ['al','rd','sl'])e('MUL',r,r,4)
 e('MUL','wr','pc',4)
 const cells=[['al',0,0],['al',1,0],['rd',0,0],['rd',1,1],['sl',0,1],['sl',1,1]]
 for(let k=0;k<4;k++){
  e('DIV','w'+k,'word',3**(3-k));e('MOD','w'+k,'w'+k,3);cells.push(['wr',k,'w'+k])
 }
 let n=0
 for(const [r,k,v] of cells){
  e('CELL','x','j',r,48+k);b('x','=',3,'ok'+n);b('x','!=',v,'end');L('ok'+n++)
 }
 for(const [r,k,v] of cells){e('ADD','x',v,1);e('S',r,k+29,'x')}
 e('MOV','kind',2);e('S',17,0,2)
 L('route');b('kind','=',2,'use');b('src','!=',6,'end')
 L('use');e('H','x',13,0);b('x','=',0,'cursor');e('SUB','ptr','x',1)
 L('cursor');b('kind','=',0,'end');e('ADD','y','v',1)
 for(let k=48;k<92;k++){
  e('H','x',k-19,0);b('x','!=','y','r'+k);e('CELL','x','j',k,0);b('x','!=',3,'r'+k);e('MOV','ptr',k);go('end');L('r'+k)
 }
 e('MOV','first',92);e('MOV','same',92);e('MOV','k','ptr')
 for(let k=0;k<92;k++){
  b('k','<',48,'free'+k);e('H','x','k',-19);b('x','!=',0,'next'+k)
  L('free'+k);e('CELL','x','j','k',0);b('x','=',3,'hit')
  b('first','!=',92,'same'+k);e('MOV','first','k');L('same'+k)
  b('same','!=',92,'next'+k);b('x','!=','v','next'+k);e('MOV','same','k')
  L('next'+k);e('ADD','k','k','d');e('MOD','k','k',92)
 }
 e('MOV','ptr','first');b('same','=',92,'end');e('MOV','ptr','same');go('end')
 L('hit');e('MOV','ptr','k')
 L('end');e('F','p0','ptr');e('F','r0','reg')
 // Private spill in the actor's reserved bytes, cleared before publication.
 for(const [n,r] of ['i','j','pc','p','v','ptr','reg','op','arg','word','ext'].entries())e('S',472+n,0,r)
})
const post=build((e,L)=>{
 const b=(a,cmp,x,l)=>e('B',a,cmp,x,l),go=l=>b(0,'=',0,l)
 const clear=from=>{for(let k=from;k<472;k+=8)e('ZERO','i',k)}
 for(const [n,r] of ['j','pc','p','v','ptr','reg','op','arg','word','ext'].entries())e('H',r,473+n,0)
 e('ZERO','i',472);e('ZERO','i',480)
 b('ptr','=','p','reg');e('F','p0','p')
 L('reg');b('reg','=','v','live');e('F','r0','v')
 L('live');e('R','x','i','status');b('x','!=',0,'ext');clear(0);go('end')
 L('ext');b('ext','=',0,'normal')
 b('op','=',1,'drop');b('op','!=',2,'end')
 L('drop');for(let k=5;k<=7;k++)e('S',k,0,0)
 b('op','!=',2,'end');b('j','=',3,'end')
 b('arg','=',2,'p1');b('arg','=',0,'invalidate');b('arg','!=',8,'end');go('invalidate')
 L('p1');e('R','ptr','i','p1')
 L('invalidate');b('ptr','<',48,'end');e('MUL','x','ptr',9);e('S','x',73-432,0);e('TSET','x',0);go('end')
 L('normal');b('op','=',1,'source');b('op','!=',6,'alloc')
 L('source');e('S',5,0,'op');e('S',6,0,'ptr');b('op','!=',6,'value');b('arg','=',8,'value');e('S',6,0,'arg')
 L('value');e('R','x','i','r0');e('S',7,0,'x');b('j','=',3,'end');go('end')
 L('alloc');b('j','!=',3,'pending');b('op','!=',0,'end')
 e('R','h','i','child');b('h','=',0,'end');e('DIV','j','h',2);e('MOD','j','j',256)
 e('R','x','j','status');b('x','!=',1,'end');e('R','x','j','slot_epoch');e('DIV','y','h',512);b('x','!=','y','end')
 clear(8);e('EPOCH','j','x');e('ADD','x','pc',1);e('S',15,0,'x')
 for(let k=0;k<6;k++){e('MOD','x','h',256);e('S',k===5?469:8+k,0,'x');e('DIV','h','h',256)}
 go('end')
 L('pending');b('op','!=',4,'write');e('R','x','j','status');b('x','!=',2,'end')
 e('MOV','best',0);e('MOV','dest',0)
 for(let k=48;k<92;k++){
  e('H','x',73+9*(k-48),0);b('x','=',0,'rel'+k);e('TGET','t',9*k)
  b('t','<','best','rel'+k);e('MOV','best','t');e('MOV','dest',k);e('MOV','src','x');L('rel'+k)
 }
 b('dest','=',0,'clear');e('ADD','x','dest',93);e('SUB','x','x','src');e('MOD','x','x',92);e('GRANT','j','x')
 L('clear');clear(8);go('end')
 L('write');b('op','!=',2,'end');e('MOD','x','arg',2);b('x','!=',0,'end');b('v','=',3,'end')
 e('H','src',5,0);e('H','y',7,0);b('y','=','v','valid');e('MOV','src',0)
 L('valid');b('ptr','<',48,'advance');e('H','addr',6,0)
 b('src','!=',1,'update');b('addr','!=','ptr','update');e('S',14,0,1)
 L('update');e('MUL','off','ptr',9);e('S','off',73-432,0);e('TSET','off',0)
 b('src','=',0,'end');e('ADD','x','ptr',92);e('SUB','x','x','addr');e('MOD','x','x',92)
 for(let d of [2,23]){e('MOD','y','x',d);b('y','=',0,'advance')}
 e('ADD','x','addr',1);e('S','off',73-432,'x');e('TIME','t');e('TSET','off','t')
 L('advance');b('src','=',0,'end');e('H','d',4,0);b('d','=',0,'end')
 e('H','kind',17,0);b('src','=',6,'cursor');b('kind','!=',2,'contract')
 L('cursor');e('ADD','x','ptr','d');e('MOD','x','x',92);e('ADD','x','x',1);e('S',13,0,'x')
 L('contract');b('kind','!=',0,'end');e('MUL','idx','pc',4)
 for(let k=0;k<4;k++){
  e('DIV','w'+k,'word',3**(3-k));e('MOD','w'+k,'w'+k,3)
  e('CELL','x','j','idx',48+k);b('x','=',3,'ok'+k);b('x','!=','w'+k,'end');L('ok'+k)
 }
 e('S',17,0,1)
 for(let k=0;k<4;k++){e('ADD','x','w'+k,1);e('S','idx',29+k,'x')}
 L('end')
})
// AGE releases at most the current slot and its own pending child.
// Pending ownership was validated at entry. The low handle byte encodes 1,3 or 5 mod 8.
const age=build((e,L)=>{
 e('R','x','i','status');e('B','x','!=',0,'end')
 for(let k=0;k<472;k+=8)e('ZERO','i',k)
 e('B','j','=',3,'end')
 for(let k=0;k<472;k+=8)e('ZERO','j',k)
 L('end')
})
module.exports={pre,post,age}
