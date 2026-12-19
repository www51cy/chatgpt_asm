"""Zero-step causal and resource-time verification; no dynamical replay."""
from run131 import *
from collections import Counter

def load(d):
    for line in (d/'SHA256SUMS').read_text().splitlines():
        h,n=line.split(maxsplit=1);assert H(d/n)==h,n
    return dict(map(json.loads,gzip.open(d/'states.jsonl.gz','rt'))),json.load(gzip.open(d/'events.json.gz','rt'))

def projection(cp):
    a=cp['payload'];s=dict(a['pool_state']['items']);return ({k:v for k,v in a.items() if k not in ('pool_class','pool_mro','profile_record','pool_state','run_id')},{k:v for k,v in s.items() if k not in ('withdraw','withdrawals')})

def main():
    old,cps,make=prepare();A,E=load(OLD);B,F=load(OUT/'fact');C,G=load(OUT/'veto');assert list(B)==list(C)==list(range(CUT+1,END+1)) and all(A[t]==B[t] for t in B)
    # Existing event list suffix offsets are taken from restored real checkpoints, not inferred by timestamp.
    _,_,fresh=r.prepare();prev=f.g.restore(old,lambda:fresh(InheritedSealContinuityPool));start=f.g.restore(r.read_checkpoint(OLD/'start.json'),lambda:fresh(InheritedSealContinuityPool));offset={k:len(v)-len(r.logs(start)[k]) for k,v in r.logs(prev).items()}
    assert all(F[k]==v[offset[k]:] for k,v in E.items());assert projection(r.read_checkpoint(OUT/'fact/end.json'))==projection(r.read_checkpoint(OLD/'end.json'))
    assert projection(r.read_checkpoint(OUT/'fact/cut20738.json'))==projection(r.read_checkpoint(OUT/'veto/cut20738.json'))
    first=next(t for t in B if B[t]!=C[t]);assert first==TARGET
    diff=[]
    for a,b in zip(B[first],C[first]):
        assert a[:3]+a[4:]==b[:3]+b[4:];diff.extend([a[0],j,x,y] for j,(x,y) in enumerate(zip(a[3],b[3])) if x!=y)
    assert diff==[[4,69,0,2]]
    receipt,=G['withdrawals'];assert (receipt['tick'],receipt['uid'],receipt['pc'],receipt['address'],receipt['old'],receipt['new'],receipt['digest'])==(TARGET,4,7,69,2,0,DIGEST) and not F['withdrawals']
    gate=lambda L:next(x for x in L['generic_writes'] if x['uid']==4 and x['tick']==TARGET)
    x,y=gate(F),gate(G);assert all(x[k]==y[k] for k in x if k not in ('changed','program_after')) and (x['changed'],y['changed'])==(1,0) and y['program_before']==y['program_after']
    res={};rows=[]
    for name,S,L,cp in [('fact',B,F,cps[0]),('veto',C,G,cps[1])]:
        d=OUT/name;assert cp==r.read_checkpoint(d/'start.json')
        with (d/'attempts.jsonl').open() as a:
            for t in S:assert json.loads(next(a))==['attempt',t] and json.loads(next(a))==['done',t]
            assert not a.read()
        checkpoints=[]
        for p in sorted(d.glob('*.json')):
            cp=r.read_checkpoint(p);q=f.g.restore(cp,make);rid=cp['payload']['run_id'];t=cp['payload']['last_completed_tick'];m,_=r.capture_node_tables(q,run_id=rid,tick=t);ids,mat=r.memory_rows_to_matrix(m);assert r.capture_checkpoint(q,run_id=rid)==cp and [list(z) for z in mat]==[n[3] for n in r.ns(q)]
            if t in S:assert r.ns(q)==S[t]
            if p.name=='end.json':write_table(P/f'terminal_{name}131.csv',m,MEMORY_FIELDS);assert read_memory_csv(P/f'terminal_{name}131.csv')==(ids,mat)
            checkpoints.append(t)
        free=next(t for t in S if len(S[t])<3);assert free==21540
        tr=[x for x in L['trace'] if x['uid']==4];after=[x for x in tr if x['tick']>free];assert not any(x['writer']==4 for x in L['copy_checks'])
        node=lambda t:next(n for n in S[t] if n[0]==4)
        for x in after:
            if x['op'] not in (0,2):continue
            t=x['tick'];n=node(t);rows.append([name,t,x['pc'],x['op'],x['arg'],x['child'],n[9],len(S[t]),n[3][68],n[3][69]])
        res[name]=dict(steps=len(S),checkpoints=checkpoints,first_free=free,free_posttick_rows=sum(len(S[t])<3 for t in S),dispatch=dict(Counter(x['op'] for x in tr)),after_release=dict(Counter(x['op'] for x in after)),allocations=[x[:5] for x in L['events'] if x[0]=='ALLOC'],reclaims=[x for x in L['events'] if x[0]=='RECLAIM'],births=[x[:5] for x in L['events'] if x[0]=='BIRTH'],verified=0,terminal=[[n[0],n[5],sum(v is not None for v in n[3])] for n in S[END]],pc5_loss=next((t for t in S if node(t)[3][68:70]!=[0,2]),None))
    assert res['fact']['after_release'][0]==338 and 2 not in res['fact']['after_release'] and res['veto']['after_release'][2]==332 and 0 not in res['veto']['after_release']
    assert res['fact']['allocations']==[['ALLOC',21541,4,5]] and res['veto']['allocations']==[] and res['fact']['reclaims']==res['veto']['reclaims']==[['RECLAIM',21540,2],['RECLAIM',21694,3]]
    assert all(x['child']==-1 for x in G['trace'] if x['uid']==4 and x['op']==2) and not res['fact']['births'] and not res['veto']['births']
    with (P/'resource131.csv').open('w',newline='') as z:
        w=csv.writer(z,lineterminator='\n');w.writerow(['arm','tick','pc','op','arg','pre_child','post_child','post_occupancy','post_pc5_op0','post_pc5_op1']);w.writerows(rows)
    print(enc(dict(steps=2*len(B),attempt_rows=4*len(B),fact_rows_equal=len(B),fact_ledgers_equal=len(E),fact_terminal_exact=True,common_prestate_exact=True,first_diff=first,common_prefix=first-CUT-1,first_diff_cells=diff,withdrawal=receipt,offline_steps=0,**res)))
if __name__=='__main__':main()
