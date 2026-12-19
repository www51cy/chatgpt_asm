'use strict'
const A=require('node:assert/strict'),{gf,sf,G}=require('./d04_composition')
const {screen}=require('./d04_admission'),{commit}=require('./d04_word')
function invariant(a,c){
 const p=screen(a,c)
 if(p===5||p===6){
  const limit=p===6?c.C:Number(gf(a,'slot_cursor'))
  for(let i=0;i<c.C;i++)if(sf(a,i,'status')===1n&&!a.read(G.occupied_at_start_mask[0]+i,1)){
   const owner=Number(sf(a,i,'parent')>>1n&255n)
   A(owner<limit&&a.read(G.active_mask[0]+owner,1),'allocation before owner turn')
  }
 }
 return p
}
// Only for trusted synthetic starts. Never accept an arbitrary mid-tick packet.
function advance(a,c){
 A.notEqual(invariant(a,c),7,'terminal')
 const b=a.clone(),u=commit(b,{length:c.t.length,word:c.t.at(gf(a,'tick_cursor'))})
 invariant(b,c)
 a.w=b.w
 return u
}
module.exports={invariant,advance}
