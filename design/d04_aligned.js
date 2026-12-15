'use strict'
// The canonical bit order remains the interchange format. Convert once at
// an external boundary. No rotation, clone, or copy between phase units.
const {Words,G,B}=require('./d04_composition')
const S=G.scratch[0],L=G.scratch[1]
if(S!==617||L!==2048||S+L!==B)throw Error('layout')
function address(p,n){
 if(p<0||n<1||n>64||!Number.isInteger(p)||!Number.isInteger(n))throw Error('field')
 if(p<S){if(p+n>S)throw Error('header crossing');return p+L}
 if(p<B){if(p+n>B)throw Error('scratch crossing');return p-S}
 return p
}
class Aligned extends Words{
 address(p,n){return address(p,n)}
 read(p,n){return super.read(address(p,n),n)}
 write(p,n,x){super.write(address(p,n),n,x)}
 clone(){let b=new Aligned(this.bits);b.w=this.w.slice();return b}
}
function convert(src,Type){
 const dst=new Type(src.bits)
 for(const [start,end] of [[0,S],[S,B],[B,src.bits]]){
  for(let p=start;p<end;p+=64){const n=Math.min(64,end-p);dst.write(p,n,src.read(p,n))}
 }
 return dst
}
module.exports={address,Aligned,encode:a=>convert(a,Aligned),decode:a=>convert(a,Words)}
