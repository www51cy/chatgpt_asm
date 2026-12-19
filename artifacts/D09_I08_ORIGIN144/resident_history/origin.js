'use strict'
// Map the accepted old root only. Do not advance the unit cursor.
const {D,R,H,checkpoint,restore,fresh}=require('./machine'),z=require('zlib'),fs=require('fs'),A=require('node:assert/strict')
const b=fs.readFileSync('../closure/root.json')
A.equal(H(b),'756caf28bebf8865ffca867fa89fb74bd90cec9faecfd18a918a04dce93630fa')
const prior=JSON.parse(b),a=R.unpack(prior.state,3)
const buf=z.gunzipSync(fs.readFileSync('../unified/candidate/d04_origin_tape.le21.gz'))
const c={C:3,t:R.tape(Array.from({length:buf.length/3},(_,i)=>buf.readUIntLE(i*3,3)))}
A.equal(c.t.sha,prior.identity.tape21LE);A.equal(c.t.length,68488n)
A.equal(D.gf(a,'phase'),0n);A.equal(D.gf(a,'tick_cursor'),0n)
const cp=checkpoint({a,h:fresh(a)},c)
A.equal(R.pack(restore(cp.bytes,cp.digest,c).a),prior.state)
fs.writeFileSync('origin.bin.gz',z.gzipSync(cp.bytes))
console.log(JSON.stringify({digest:cp.digest,tape:c.t.sha,bytes:cp.bytes.length,ticks:0}))
