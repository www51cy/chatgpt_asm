'use strict'
// External admissibility predicate. Does not execute a unit or modify engine identity.
const A=require('node:assert/strict')
const {sf}=require('./d04_composition')
const {invariant}=require('./d04_word_guard')
function strict(a,c){
 const phase=invariant(a,c)
 for(let j=0;j<c.C;j++){
  const get=k=>sf(a,j,k),s=get('status')
  A(!get('fault')||s===3n,'fault outside STOPPED')
  if(s===1n){
   for(const f of ['pc','p0','p1','r0','r1'])A.equal(get(f),0n,'pending '+f)
   const owner=Number((get('parent')>>1n)&255n)
   A(sf(a,owner,'born_tick')<=get('born_tick'),'pending predates owner')
  }
 }
 return phase
}
module.exports={strict}
