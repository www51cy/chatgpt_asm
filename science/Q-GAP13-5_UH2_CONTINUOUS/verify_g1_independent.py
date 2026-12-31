#!/usr/bin/env python3
"""D: pinned archive cross-check, codec counterexamples and gate controls.
Only existing fixed archive windows, no new natural trajectory.
"""
import dataclasses, gzip, hashlib, itertools, json, pathlib, sys, tempfile, copy
ROOT=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'artifacts/G1_CROSS_STRUCTURE_CLOSED_SIMULATION'))
import g1_candidate as g
import g1_checker as ck
import u1r
from u1r import state as st
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(x):return json.loads(json.dumps(x))
def restore_image(img):return st.HistoryWorld.restore(st._checkpoint(img))
def main():
    archive=ROOT/'artifacts/U1_R_G1/world.jsonl.gz'
    raw=archive.read_bytes(); logical=gzip.decompress(raw)
    assert sha(raw)=='4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c'
    assert sha(logical)=='519b0ad2ba027f3aaaaa5a7f233427808ce6cf781aeae931a89763293747fa80'
    rows=[json.loads(l) for l in logical.splitlines()]
    tally=dict(pre=0,post=0,obs=0,codec=0,priority_checkpoint=0)
    perms=list(itertools.permutations(range(3)))
    mismatches=[]
    for i in range(0,len(rows),8):
        group=rows[i:i+8]; f=group[0]
        w=st.HistoryWorld.from_base(st.World(f['profile'],tuple(map(tuple,f['history'])),f['tick'],tuple(r['token'] for r in group)))
        for r in group:
            s=restore_image(r['image'])
            after,obs=u1r.step(w)
            tally['pre']+=w.digest()==r['before']
            tally['post']+=after==s and s.digest()==r['after']
            diff=[k for k,v in norm(obs).items() if r.get(k)!=v]
            tally['obs']+=not diff
            if diff:mismatches.append([i,r['tick'],diff])
            for p in perms:
                x=g.make_from_legacy(w,p)
                y=g.make_from_legacy(s,p)
                tally['codec']+=x.to_legacy()==w and y.to_legacy()==s
                tally['priority_checkpoint']+=g.G1World.restore(y.checkpoint())==y
            w=s
    assert tally==dict(pre=320,post=320,obs=320,codec=1920,priority_checkpoint=1920), (tally,mismatches[:3])
    old=restore_image(rows[0]['image'])
    x=g.make_from_legacy(old)
    base=json.loads(x.checkpoint())['candidate']
    tests={}
    def mutated(name,change):
        d=copy.deepcopy(base);change(d)
        payload=g.canon(d); blob=g.canon({'candidate':d,'sha256':g.sha(payload)})
        try:
            y=g.G1World.restore(blob)
            tests[name]={'accepted':True,'canonical_roundtrip_same':y.checkpoint()==blob,'old_state_equal':y.to_legacy()==old}
        except Exception as e:tests[name]={'accepted':False,'error':type(e).__name__}
    mutated('fractional_tick',lambda d:d.__setitem__('tick',d['tick']+0.75))
    mutated('string_token',lambda d:d['tape'].__setitem__(0,str(d['tape'][0])))
    mutated('boolean_priority',lambda d:d['priority'].__setitem__(0,False))
    mutated('fractional_material',lambda d:d['capsules'][1][1].__setitem__(0,d['capsules'][1][1][0]+0.5))
    duplicate=x.checkpoint().replace(b'"tick":'+str(x.tick).encode(),b'"tick":0,"tick":'+str(x.tick).encode(),1)
    tests['duplicate_key']={'accepted':g.G1World.restore(duplicate)==x}
    mutable=dataclasses.replace(x,tape=list(x.tape))
    tests['mutable_direct_tape']={'accepted':True,'equals_canonical':mutable==x,'initial_decode_equal':mutable.to_legacy()==old}
    mutable.tape[0]=(mutable.tape[0]+1)%128
    tests['mutable_direct_tape']['decoded_identity_changed']=mutable.to_legacy().digest()!=old.digest()
    # Actual full-entry header mtime mutation with unchanged gunzip bytes.
    d8=ck.D8_GZ.read_bytes(); altered=bytearray(d8);altered[4]^=1
    assert gzip.decompress(altered)==gzip.decompress(d8)
    with tempfile.TemporaryDirectory() as tmp:
        p=pathlib.Path(tmp)/'bad.gz'; original=ck.D8_GZ
        try:
            p.write_bytes(altered);ck.D8_GZ=p
            header_reject=ck.main()['status']=='G1_FORMAL_CHECKS_FAIL'
            p.write_bytes(b'not gzip')
            malformed_reject=ck.main()['status']=='G1_FORMAL_CHECKS_FAIL'
        finally:ck.D8_GZ=original
    # Archive evidence gate gap: 40 copies of same valid 8-frame window.
    # Only replays a subset of authorized archived inputs, not new trajectory.
    with tempfile.TemporaryDirectory() as tmp:
        r=pathlib.Path(tmp)/'artifacts/U1_R_G1/world.jsonl.gz';r.parent.mkdir(parents=True)
        r.write_bytes(gzip.compress(b'\n'.join(g.canon(a) for a in rows[:8]*40)+b'\n',mtime=0))
        assert sha(r.read_bytes())!=sha(raw)
        original=ck.ROOT
        try:
            ck.ROOT=pathlib.Path(tmp)
            duplicate_result=ck.main()
        finally:ck.ROOT=original
    print(json.dumps({'archive':tally,'archive_sha256':sha(raw),'archive_logical_sha256':sha(logical),
         'codec_negative_controls':tests,'actual_mtime_flip_rejected':header_reject,'actual_bad_gzip_rejected':malformed_reject,
         'duplicate_archive':{'unique_rows':8,'total_rows':320,'checker_status':duplicate_result['status'],
           'claimed_transitions':duplicate_result.get('closed_simulation',{}).get('mapped_transitions_checked')},
         'new_natural_run':False,'scope':'fixed archived input windows and zero-transition codec tests'},sort_keys=True,indent=2))
if __name__=='__main__':main()
