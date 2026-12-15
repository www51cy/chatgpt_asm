"""Replay committed evidence without regenerating the source fixture."""
import csv
import json
import subprocess
from verify_d04_delta import HERE, apply_delta, words, packet, sha

def load_frames():
    manifest = json.loads((HERE/'D04_RESUME_FIXTURE.json').read_bytes())
    path = HERE/'D04_RESUME_DELTA.csv'
    if sha(path.read_bytes()) != manifest['deltaSHA256']:
        raise ValueError('delta identity')
    state = words(manifest['first'])
    identity = manifest['first']['identity']
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    frames = []
    cursor = 0
    for i,digest in enumerate(manifest['packetSHA256']):
        b = packet(identity,state)
        if sha(b) != digest:
            raise ValueError('state mismatch')
        frames.append(b.decode())
        k = 0
        while cursor < len(rows) and int(rows[cursor]['from_unit']) == i:
            r = rows[cursor]
            if i+1 >= len(manifest['packetSHA256']) or int(r['to_unit']) != i+1 or int(r['ordinal']) != k:
                raise ValueError('delta order')
            state = apply_delta(state,r)
            cursor += 1
            k += 1
    if cursor != len(rows) or len(frames) != 69:
        raise ValueError('incomplete replay')
    return frames

def main():
    frames = load_frames()
    program = """
const fs=require('node:fs'),A=require('node:assert/strict'),r=require('./d04_resume')
const {gf}=require('./d04_composition')
const m=require('./D04_RESUME_FIXTURE.json')
const c=r.context(3,r.tape(m.input21),'cold',Buffer.from(m.observer))
const frames=JSON.parse(fs.readFileSync(0,'utf8'))
let terminal=0
for(const [i,x] of frames.entries()){
 const a=r.restore(Buffer.from(x),m.packetSHA256[i],c)
 r.advance(a,c)
 if(i+1<frames.length)A.equal(r.seal(a,c).digest,m.packetSHA256[i+1])
 else{terminal=Number(gf(a,'terminal'));A.equal(terminal,2)}
}
console.log(JSON.stringify({restored:frames.length,successors:frames.length-1,terminal}))
"""
    subprocess.run(['node','-e',program],cwd=HERE,input=json.dumps(frames),text=True,check=True)

if __name__=='__main__':
    main()
