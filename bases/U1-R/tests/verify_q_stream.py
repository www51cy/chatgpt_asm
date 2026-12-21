"""Finite ownership projection and structural-Q/streaming stress, not natural."""
import collections,itertools,json,pathlib,random,sys,tracemalloc
from dataclasses import replace
from unittest.mock import patch
if not __debug__:raise RuntimeError('acceptance requires enabled assertions')
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from verify_unified import archive,st,u1r
from u1r import continuity as co, physics as ph, transition as tr
def main():
    stats=collections.Counter();rng=random.Random(44);examples=[]
    # Exhaustive finite status/ownership projection. Nonpending parents fixed
    # zero here; arbitrary live parent/cycle data is not covered by this projection.
    t=st.TTL
    for statuses in itertools.product(range(4),repeat=st.C):
        live=[i for i,s in enumerate(statuses) if s in (2,3)]
        pending=[i for i,s in enumerate(statuses) if s==1]
        for owners in itertools.product(live,repeat=len(pending)):
            if len(set(owners))!=len(owners):continue
            links=dict(zip(owners,pending))
            for children in itertools.product(range(-1,st.C),repeat=len(live)):
                if any(j in links and c!=links[j] for j,c in zip(live,children)):continue
                for aged in itertools.product((0,t),repeat=sum(bool(s) for s in statuses)):
                    aa=iter(aged);rows=[]
                    for j,s in enumerate(statuses):
                        r=list(st.free(1))
                        if s:
                            r[st.S]=s;r[st.BORN]=next(aa)
                            if s==1:r[st.PARENT]=st.handle(owners[pending.index(j)],1)
                            else:
                                r[st.M:st.BORN]=[0]*92
                                c=children[live.index(j)]
                                if c!=-1:r[st.CHILD]=st.handle(c,1)
                        rows.append(tuple(r))
                    rows=tuple(rows)
                    if not st.legal(rows,t):continue
                    occ=tuple(j for j,r in enumerate(rows) if r[st.S])
                    after=rows
                    for j in occ:
                        after,_=ph.age_one(after,j,t,occ)
                        assert st.legal(after,t)
                    stats['age_ownership_projection_exact']+=1
                    if pending and len(examples)<120:examples.append(rows)
    # Actual full transitions including pending and TTL fixtures, plus random
    # material/controls, epoch saturation and live cyclic parent references.
    for i,rows in enumerate(examples):
        row=list(rows)
        for j,r in enumerate(row):
            a=list(r)
            if a[st.S] in (2,3):
                a[st.M:st.BORN]=[rng.randrange(3) for _ in range(92)]
                a[st.P0]=rng.randrange(92);a[st.R0]=rng.randrange(4)
                a[st.PARENT]=st.handle(j,a[st.E]) # structurally legal cyclic, NOT reachable assertion
            if a[st.S]==0:a=list(st.free(st.MAX_EPOCH))
            row[j]=tuple(a)
        # Some self/cross historical handles would be invalid after changing epoch;
        # use only complete structurally legal inputs.
        if not st.legal(tuple(row),t):continue
        w=u1r.World.from_base(st.World('unified' if i%2 else 'compat',tuple(row),t,(st.ABSENT,65)))
        for _ in range(2):
            after,e=u1r.step(w);assert st.legal(after.base.rows,after.base.tick)
            assert all(0<=a[st.E]-b[st.E]<=1 for a,b in zip(after.base.rows,w.base.rows))
            assert after.history==tuple(e['pre_rel']) and after==u1r.step(w,True)[0]
            stats['actual_pending_ttl_successors']+=1;w=after
    # Conditional budget rejection test, explicitly not proof of reachability
    # under the fixed 53248 grant. Real prepared archive relation set, lowered
    # test-only transition grant so required comparison cannot be funded.
    groups,_,_=archive('G1')
    for rs in groups.values():
        a=rs[0];w=u1r.World.from_base(st.World(a['profile'],tuple(map(tuple,a['history'])),a['tick'],tuple(r['token'] for r in rs)))
        after,*trace=tr.evolve_history(w)
        if trace[2]:
            with patch.object(tr,'GRANT',trace[1]+tr.FIXED_HISTORY_COST):
                n,*t0=tr.evolve_history(w)
                assert t0[0].status=='CREDIT_REJECT' and n.base.rows==t0[0].pre_rel and not t0[0].accepted
            stats['conditional_credit_reject']+=1
    # Long immutable tape, bounded synthetic empty engineering state. Compare
    # stream with collector; no new natural opening, no physical active body.
    root=u1r.World.from_base(st.World('unified',(st.free(0),)*3,0,(st.ABSENT,)*68488))
    pin=root.digest();law=co.physics_id()
    count=2048
    tracemalloc.start()
    for end,rec,event,head in co.iter_generate(root,pin,law,count):pass
    _,stream_peak=tracemalloc.get_traced_memory();tracemalloc.stop()
    tracemalloc.start()
    end2,recs,events,head2=co.generate(root,pin,law,count)
    _,collect_peak=tracemalloc.get_traced_memory();tracemalloc.stop()
    assert end==end2 and head==head2 and len(recs)==len(events)==count
    assert stream_peak<collect_peak
    stats['stream_exact_steps']=count
    print(json.dumps({'checks':dict(stats),'host_memory':{'stream_peak':stream_peak,'collector_peak':collect_peak,
        'scope':'tracemalloc includes one full root digest, 2048 synthetic empty-world steps on 68488-symbol tape; not RSS or physical memory'},'boundary':'Finite engineering projection, no global reachability claim. Credit-reject harness lowers test grant only; production grant unchanged.'},indent=2,sort_keys=True))
if __name__=='__main__':main()
