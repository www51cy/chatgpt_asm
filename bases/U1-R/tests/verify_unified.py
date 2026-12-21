"""Recompute the preregistered archived G0/G1 windows; no natural execution."""
if not __debug__:raise RuntimeError('acceptance requires enabled assertions; do not use -O')
import collections,gzip,json,pathlib,sys
from unittest.mock import patch
from dataclasses import replace
P=pathlib.Path(__file__).resolve().parent
ROOT=P.parents[2]
sys.path.insert(0,str(P.parent/'src'))
import u1r
from u1r import state as st, transition as kernel
from u1r.observe import observe
from hashlib import sha256

def replay_base(w,reverse=False):
    """Historical base projection using the shared canonical kernel only."""
    after,trace=kernel.evolve(w,reverse)
    return after,observe(w,after,trace)

def eq(a,b):
    assert st.enc(a)==st.enc(b)

def reject(fn,exc):
    try:fn()
    except exc:return
    raise AssertionError('missing rejection')

def archive(name):
    folder=ROOT/'artifacts'/('U1_R_'+name)
    raw=(folder/'world.jsonl.gz').read_bytes()
    pins=dict((p,h) for h,p in (line.split() for line in (folder/'SHA256SUMS').read_text().splitlines()))
    path=f'artifacts/U1_R_{name}/world.jsonl.gz'
    assert sha256(raw).hexdigest()==pins[path]
    plain=gzip.decompress(raw)
    if path[:-3] in pins:assert sha256(plain).hexdigest()==pins[path[:-3]]
    if name=='G0':
        summary=(folder/'result.json').read_bytes()
        assert sha256(summary).hexdigest()==pins[f'artifacts/U1_R_{name}/result.json']
        assert sha256(plain).hexdigest()==json.loads(summary)['ledger_raw_sha256']
    rows=[json.loads(line) for line in plain.splitlines()]
    groups=collections.defaultdict(list)
    for r in rows:groups[r['segment'],r['profile'],r['source_boundary']].append(r)
    assert len(rows)==320 and len(groups)==40 and all(len(g)==8 for g in groups.values())
    return groups,sha256(raw).hexdigest(),sha256(plain).hexdigest()

def from_image(img):
    return u1r.World.restore(st.enc({'image':img,'sha256':sha256(st.enc(img)).hexdigest()}))

def fillid(e):
    return {(j,e['image']['base']['rows'][j][st.E],k,x) for j,k,x in e['firstfill']}

def run():
    g0s,z0,r0=archive('G0');g1s,z1,r1=archive('G1')
    assert g0s.keys()==g1s.keys()
    stats=collections.Counter();profiles=collections.defaultdict(collections.Counter)
    for key,rs in g1s.items():
        old=g0s[key];a=rs[0];profile=a['profile']
        assert [(r['tick'],r['token'],r['original_admit']) for r in rs]==[(r['tick'],r['token'],r['original_admit']) for r in old]
        tape=tuple(r['token'] for r in rs)
        base=u1r.BaseWorld(profile,tuple(map(tuple,a['history'])),a['tick'],tape)
        w=u1r.World.from_base(base)
        assert base.digest()==old[0]['before'] and w.digest()==a['before']
        stats['authenticated_initial_boundaries']+=1
        for i,(r0e,r1e) in enumerate(zip(old,rs)):
            for mode,w0,ref,step,unobserved in [('G0',base,r0e,replay_base,kernel.advance_state),('G1',w,r1e,u1r.step,u1r.advance_state)]:
                before=w0.checkpoint()
                with patch.object(kernel,'prepare',wraps=kernel.prepare) as prep, patch.object(kernel,'physical',wraps=kernel.physical) as physical, patch.object(kernel,'work_cost',wraps=kernel.work_cost) as cost:
                    after,event=step(w0)
                    assert prep.call_count==physical.call_count==cost.call_count==1
                stats[mode+'_single_preparation']+=1
                assert event['before']==ref['before'] and event['after']==ref['after']
                eq(event,{k:ref[k] for k in event})
                assert set(ref)-set(event)==({'segment','source_boundary','original_admit','firstfill_sources'} if mode=='G0' else {'segment','source_boundary','original_admit','history_reset','prior_write_interventions'})
                if mode=='G0':
                    producers=[{'target':[j,k,val],'sources':[(r['actor'],r['address'],r['word']) for r in event['accepted'] if ((j,st.M+k),val) in r['writes']]} for j,k,val in event['firstfill']]
                    eq(producers,ref['firstfill_sources'])
                assert type(w0).restore(after.checkpoint())==after
                assert step(w0,True)==(after,event)
                assert unobserved(w0)==after
                assert step(w0)==(after,event)
                event['image']['schema']='FORGED'
                if event['offered']:event['offered'][0]['kind']='FORGED'
                assert w0.checkpoint()==before and after.digest()==ref['after']
                eq(step(w0)[1],{k:ref[k] for k in event})
                stats[mode+'_exact']+=1;stats[mode+'_restore']+=1;stats[mode+'_reverse']+=1;stats[mode+'_observation']+=1
                profiles[profile][mode+'_firstfills']+=len(ref['firstfill'])
                if mode=='G0':base=after
                else:
                    # Recompute actual recorded G1 historical intervention, not just base trajectory.
                    reset=replace(w0,history=tuple(map(tuple,ref['pre_rel'])))
                    rn,rr=step(reset)
                    eq(rn.image(),ref['history_reset']['after']);eq(rr['firstfill'],ref['history_reset']['firstfill'])
                    eq([(j,k,x,y) for j in range(st.C) for k,(x,y) in enumerate(zip(after.base.rows[j],rn.base.rows[j])) if x!=y],ref['history_reset']['differences'])
                    stats['history_reset_exact']+=1
                    for iv in ref['prior_write_interventions']:
                        cf=from_image(iv['cf_before'])
                        j,k=iv['field']
                        assert cf==replace(w0,base=replace(w0.base,rows=st.patch(w0.base.rows,{(j,k):iv['reverted']})))
                        nn,ee=step(cf);eq(nn.image(),iv['cf_after'])
                        def effects(e):return {(tuple(key),v) for r in e['accepted'] for key,v in r['writes'] if tuple(key)!=(j,k) and e['pre_rel'][key[0]][key[1]]!=v}
                        actual=step(w0)[1];x,y=effects(actual),effects(ee)
                        eq(sorted(x-y),iv['effect_lost']);eq(sorted(y-x),iv['effect_gained'])
                        f0={z for z in fillid(actual) if (z[0],st.M+z[2])!=(j,k)};f1={z for z in fillid(ee) if (z[0],st.M+z[2])!=(j,k)}
                        eq(sorted(f0-f1),iv['firstfill_lost']);eq(sorted(f1-f0),iv['firstfill_gained'])
                        stats['prior_intervention_exact']+=1
                    w=after
            if i==3:saved0,saved1=base.checkpoint(),w.checkpoint()
        for mode,seed,end,step in [('G0',saved0,base,replay_base),('G1',saved1,w,u1r.step)]:
            cur=type(end).restore(seed)
            for ref in (old[4:] if mode=='G0' else rs[4:]):
                cur,event=step(cur);eq(event,{k:ref[k] for k in event})
            assert cur==end
            stats[mode+'_split']+=1
            reject(lambda:step(end),EOFError);stats[mode+'_EOF']+=1
        bad=json.loads(w.checkpoint());bad['image']['history'][0][st.P0]=92
        bad['sha256']=sha256(st.enc(bad['image'])).hexdigest()
        reject(lambda:u1r.World.restore(st.enc(bad)),ValueError);stats['invalid_history']+=1
        reject(lambda:u1r.World(w.base,list(w.history)),ValueError);stats['mutable_history']+=1
        for mode,rows in [('G0',base.rows),('G1',w.base.rows)]:
            profiles[profile][mode+'_end_live']+=sum(r[st.S]==2 for r in rows)
    result={'status':'BOUNDED_SAME_LAW_CONSOLIDATION','input_commit':'ebb4bff3b97ca7c9a248295f4361e1723e981911','archive_sha256':{'G0_gzip':z0,'G0_raw':r0,'G1_gzip':z1,'G1_raw':r1},'counts':dict(stats),'profiles':{p:dict(v) for p,v in profiles.items()},'boundary':'Archived engineering replay only; no new natural trajectory, full physical resource refinement or independent D acceptance.'}
    print(json.dumps(result,indent=2,sort_keys=True))
if __name__=='__main__':run()
