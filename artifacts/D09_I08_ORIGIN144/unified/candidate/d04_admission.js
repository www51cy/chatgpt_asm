'use strict'
// External, synthetic, same-tick only. Both expected digests come from outside
// the packet. Trust in the ADMIT origin is a caller obligation.
const A=require('node:assert/strict'),r=require('./d04_resume'),last=require('./d04_last_resume')
const {gf,sf,G}=require('./d04_composition')
function screen(a,c){
 const p=r.check(a,c)
 if(p<3||p===7)return p
 const j=Number(gf(a,'slot_cursor')),t=gf(a,'tick_cursor')
 for(let i=0;i<c.C;i++){
  const occ=a.read(G.occupied_at_start_mask[0]+i,1),active=a.read(G.active_mask[0]+i,1)
  const s=sf(a,i,'status'),born=sf(a,i,'born_tick')
  if(occ)A(sf(a,i,'slot_epoch')>0n,'snapshot epoch')
  if(!s){
   if(p===3&&i>=j&&active)A.fail('unvisited active missing')
   continue
  }
  if(p>3||i<j)A(t-born<40000n,'expired survivor')
  if(p<=4)A(occ&&Boolean(active)===(s>=2n),'survivor mask')
  else if(s===1n){
   A(!active,'pending active')
   if(!occ)A.equal(born,t,'allocation time')
  }else{
   A(occ,'same tick allocation and seal')
   if(!active)A.equal(born,t,'seal time')
  }
 }
 return p
}
function admit(packet,anchor,c){
 const start=last.restore(anchor.bytes,anchor.digest,c),a=last.restore(packet.bytes,packet.digest,c)
 screen(a,c)
 last.prefix(a,start,c)
 return a
}
module.exports={screen,admit}
