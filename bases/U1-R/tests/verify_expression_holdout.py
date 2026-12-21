"""Fixed unseen boundaries in original source-pinned segments, not new natural I08."""
import sys,pathlib,base64,gzip,json,collections,hashlib
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from verify_expression_formation import candidate,signature,archive,st,u1r,component_ids
if not __debug__:raise RuntimeError('assertions required')
def sha(b):return hashlib.sha256(b).hexdigest()
def decode(r):
    # Same original field projection from historical R0/verify.py and G0
    # verify_world.py at fixed 38577b24. Validate state envelope and identity.
    x=r['state'];b=base64.b64decode(x['image'],validate=True)
    assert len(b)==2079 and sha(b)==x['digest']
    assert sha(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode())==r['after']
    assert x['identity']['run']=='I08-origin-v1'
    assert b[:64].hex()=='c21372a96d111d01d169c5c4db7f62de46b9aa43527e1508687fcf2e996815f7'+x['identity']['tape']
    v=int.from_bytes(b[64:543],'little')
    def f(off,n):return (v>>off)&((1<<n)-1)
    def row(j):
        def g(off,n):return f(2665+j*387+off,n)
        return (g(0,32),g(32,2),g(222,7),g(229,7),g(236,2),g(238,2),g(240,41),g(281,41),g(322,1))+tuple(g(34+2*k,2) for k in range(92))+(g(323,64),)
    return tuple(row(j) for j in range(3)),f(3,64),f(67,21)

def main():
    folder=pathlib.Path(sys.argv[1]);pins=json.loads((folder/'source_pins.json').read_bytes())
    assert pins['data_head']=='493d6e8015536c65fffbd2505391e71cd0be3d91'
    original,_,_=archive('G1');out=[];raw=[];counts=collections.Counter()
    for entry in pins['raw_objects']:
        name=entry['path'];start=int(pathlib.Path(name).name[:12]);blob=(folder/entry['sha']).read_bytes()
        assert len(blob)==entry['size'] and sha(blob)==entry['sha'] and entry['chunks']==[entry['sha']]
        lines=gzip.decompress(blob).splitlines(keepends=True);assert len(lines)==272
        prev=None;states={}
        for i,line in enumerate(lines,start):
            row=json.loads(line);assert row['index']==i
            if prev is not None:assert (row['prev'],row['before'])==prev
            prev=(sha(line),row['after'])
            states[i]=(row,decode(row));counts['native_records_authenticated']+=1
        finishes=[i for i,(r,_) in states.items() if r['phase']==6]
        assert len(finishes)==16
        train=finishes[0];fresh=finishes[8]
        assert fresh==train+8*17
        adm=[i for i,(r,_) in states.items() if i>fresh and r['phase']==0]
        assert adm==[fresh+1+17*k for k in range(7)]
        tape=tuple(states[i][1][2] for i in adm);rows,t,_=states[fresh][1]
        for profile in ('compat','unified'):
            # Cross-check parser against old actual first root, before evaluating
            # the untouched projected boundary.
            old=original[name,profile,train][0]
            rr,tt,_=states[train][1]
            oldroot=u1r.World.from_base(st.World(profile,rr,tt,tuple(r['token'] for r in original[name,profile,train])))
            assert oldroot.digest()==old['before'];counts['old_root_identity_exact']+=1
            root=u1r.World.from_base(st.World(profile,rows,t,tape))
            base=trial=root;bs=set();ts=set()
            for i in adm:
                base,e=u1r.step(base);bs|=signature(e)
                n,c,d=candidate(trial,True,True,reserve=True,revival=True)
                assert candidate(trial,True,True,True,reserve=True,revival=True)==(n,c,d)
                assert u1r.World.restore(n.checkpoint())==n
                ts|=signature(c);raw.append({'source':name,'boundary':fresh,'profile':profile,'admit':i,'baseline':e,'candidate':c,'classification':d})
                trial=n;counts['candidate_reverse_restore_exact']+=1
            out.append({'segment':name,'boundary':fresh,'profile':profile,'root':root.digest(),'old':len(bs),'new':len(ts),
                        'lost':sorted(bs-ts),'gained':sorted(ts-bs),'old_live':sum(r[st.S]==2 for r in base.base.rows),
                        'new_live':sum(r[st.S]==2 for r in trial.base.rows)})
    total={k:sum(r[k] for r in out) for k in ('old','new','old_live','new_live')}
    total.update(lost=sum(len(r['lost']) for r in out),gained=sum(len(r['gained']) for r in out),
      unified_old_live=sum(r['old_live'] for r in out if r['profile']=='unified'),unified_new_live=sum(r['new_live'] for r in out if r['profile']=='unified'))
    status='LIMITED_HOLDOUT_PASS' if total['lost']==0 and total['unified_new_live']>total['unified_old_live'] else 'REJECT'
    if len(sys.argv)==3:pathlib.Path(sys.argv[2]).write_bytes(gzip.compress(b''.join(st.enc(r)+b'\n' for r in raw),mtime=0))
    print(json.dumps({'input_commit':'a353bdef93833ccbc40f1fd9510e5ec55bbb87a8','component_ids':component_ids(),
      'data_commit':pins['data_head'],'source_pins':pins['raw_objects'],'checks':dict(counts),'status':status,'total':total,
      'windows':out,'boundary':'same original segments, later unused 7-tick boundaries; not independent lineage or natural run'},sort_keys=True,indent=2))
if __name__=='__main__':main()
