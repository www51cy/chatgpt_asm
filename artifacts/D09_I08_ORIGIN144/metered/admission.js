'use strict'
// Construct only the zero-unit admission object. No call to step.
const {M,hash,bounds}=require('./engine'),{R,H,D,restore,checkpoint}=M
const fs=require('fs'),z=require('zlib'),A=require('node:assert/strict')
const un=f=>z.gunzipSync(fs.readFileSync(f))
const b=un('../resident_history/origin.bin.gz'),words=un('../unified/candidate/d04_origin_tape.le21.gz')
const c={C:3,t:R.tape(Array.from({length:words.length/3},(_,i)=>words.readUIntLE(3*i,3)))}
const x=restore(b,'86926d72c434fb5a4b561583eb585027e05554fc067ef7c5e22a61cfcb5a1d13',c)
A(checkpoint(x,c).bytes.equals(b))
const orig=JSON.parse(un('../../U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200/start.json.gz')).payload
const tape=Array.from(Object.fromEntries(orig.pool_state.items)._input_tape)
A.equal(tape.length,68488);A.equal(c.t.length,68488n)
tape.forEach((v,i)=>A.equal(c.t.at(BigInt(i)),BigInt(v.codePointAt(0))))
const founder=Object.fromEntries(orig.nodes[0].items).mem.items
A.deepEqual(Array.from({length:92},(_,k)=>M.at(x.a,0,k)),founder)
A.equal(D.gf(x.a,'phase'),0n);A.equal(D.gf(x.a,'tick_cursor'),0n)
A.deepEqual(M.fresh(x.a),x.h)
console.log(JSON.stringify({engine:hash,root:H(b),input:c.t.sha,scalars:tape.length,neededUnits:tape.length*17,
 syntheticLedgerLimit:4352,usedNaturalUnits:0,independentAdmission:'OPEN',execution:'NOT_AUTHORIZED'},null,2))
