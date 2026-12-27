#!/usr/bin/env python3
"""A: exact archived ALLOC origin, remaining tape projections and optimistic X closure.
No invocation of native transitions; no new token, row patch, or amended tape."""
from pathlib import Path
import hashlib,csv
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
P=ROOT/'artifacts/U1_R_UNIFIED/unified_history_v2'
I=ROOT/'artifacts/D09_I08_ORIGIN144/science_inheritance'
S=HERE/'jcc1b_synced_widechar_startup_analysis.py'
def sha(b):return hashlib.sha256(b).hexdigest()
locks={
 S:'d9383b396ec4e61606b49e3e39136912cebe0434eae1e67453246b775eadab8b',
 HERE/'jcc1b_unpatched_startup_obstruction_result.json':'c86e3c01192c31707770691b1574ba94e3e1a3ac792f4fa3cf66cf4f46162862',
 P/'widechar_prereg.json':'8887fc4b9b095d9078340ce065587959acbdc4fdaedb03e2a1f8fcf3d3fb61ad',
 P/'UH2_WIDECHAR_EXECUTION_FINAL_STATUS.json':'6b14953e9ec1a91f58268d0f4cca32a6333422fdeeb664df833cb934e0e7bb7c',
 P/'widechar_validation_6_result.json':'c60295eb9dca0259b551db91afb7aca5d3cd33e71159835cd3f0f0092956c831',
 P/'validation_8_result.json':'837a4ef760865cd6a9385e01a1e8b3efc3dbbf5cfd6e586fa0457758e0e58381',
 P/'continuous_validation_8_result.json':'a77fab973f0756eb2f4dac41fb09b7d18a5e9d69260bf55f11c7f939148ac4e9',
 I/'births.csv':'71eb39b5aecc14e38e33e00b0a194e3ddf808e6b50a6f74ef121a3f9f1d9ad4f',
 I/'firstfills.csv':'6049cdc972381f3e1c27f53b5f3661fb11c095dc6cf042de13db0b2b3211a632',
 I/'RESULT.md':'18c04f54f723b5cb27ad32a0ba493f72c2225e0840da4a2d235e93d4ba2de48a',
 HERE/'WIDECHAR_POST_RUN_AUDIT.md':'44c23c66f049c85f0c33613e585cd8c3796077ad281b117849a6a3327d8fa4b9',
}
for f,h in locks.items():assert sha(f.read_bytes())==h,f
exec(compile(S.read_text().split('sys.setprofile(guard)')[0],str(S),'exec'))
def rows(x):return tuple(map(tuple,x))
def key(r):return (r['actor'],r['address'],r['kind'],tuple(r['word']),tuple((tuple(k),v) for k,v in r['writes']))
def ids(X):return [list(r[:9])+[r[st.BORN]] for r in X]
def fill(X,j=1):return [k for k in range(92) if X[j][st.M+k]!=st.HOLE] if X[j][st.S] else []
def mkimage(e):
    im=e['image'];d=sha(canon(im))
    cp=canon(dict(image=im,sha256=d))
    w=uh.restore_uh2(cp);assert w.checkpoint()==cp and w.digest()==e['after']
    return w
def summary(z):
    q=z['q'];return dict(t=q['t'],token=q['token'],eligible=[mapkey(r) for r in q['eligible']],committed=[mapkey(r) for r in z['commit']],
      ctrl=ids(z['Y']),child_filled=fill(z['Y']),child_material=[c for c in z['mat'] if c[0]==1],
      changes=z['mat']+z['ctrl'],gates=q['gates'],delta=len(q['delta']),cost=z['cost'],XH=sha(canon([z['Y'],z['Hn']])))
def static_X_closure(X,t):
    # Relax history and allow every nonempty offer subset. Only X matters
    # to the resulting relation writes; real UH2 chooses a subset here.
    # All reachable X nodes checked at a symbolic tick where no age releases.
    seen={X};queue=[X];nodes=[]
    while queue:
        G=queue.pop(0);q=prep(G,G,t,st.ABSENT)
        assert q['pre']==G and not q['releases'] and not q['gates']
        pool=[r for r in q['offers'] if r.writes]
        assert all(r.kind not in ('ALLOC','SEAL') for r in pool)
        assert all(not any(k[1]==st.BORN for k,v in r.writes) for r in pool)
        qq=dict(q,eligible=pool)
        edges=[]
        for mask in range(1<<len(pool)):
            rm=frozenset(mapkey(r) for i,r in enumerate(pool) if not mask>>i&1)
            z=project(qq,rm);Y=z['Y'];assert z['status']=='COMMIT'
            assert Y[0][st.P0]==X[0][st.P0]
            assert Y[0][st.M:st.BORN]==X[0][st.M:st.BORN]
            assert Y[1][st.S]==X[1][st.S] and Y[0][st.CHILD]==X[0][st.CHILD]
            assert tuple(r[st.BORN] for r in Y)==tuple(r[st.BORN] for r in X)
            edges.append(dict(mask=mask,to=sha(canon(Y)),child_filled=fill(Y),cost=z['cost']))
            if Y not in seen:
                seen.add(Y);queue.append(Y)
        nodes.append(dict(Xsha=sha(canon(G)),X=G,offers=[mapkey(r) for r in pool],edges=edges))
        assert len(seen)<=16, 'unexpected structure; no unbounded search'
    return dict(nodes=nodes,distinct_X=len(seen),masks=sum(len(n['edges']) for n in nodes),
                max_filled=max(map(lambda r:len(fill(r)),seen)),possible_filled=sorted(set(k for r in seen for k in fill(r))),
                min_first_AGE=min(r[st.BORN]+st.TTL for r in X if r[st.S]),closure_complete=True)
sys.setprofile(guard)
try:
    # Census all archived UH2 candidate native calls (legacy excluded).
    ev=[]
    for name in ('validation_8_result.json','continuous_validation_8_result.json','widechar_validation_6_result.json'):
        d=read(P/name);assert d['executed'] and d['calls_attempted']==d['total_calls']
        for seed,arms in d['events'].items():
            for e in arms['candidate']:ev.append((name,seed,e))
    for f in sorted((P/'jcc1b_native10_run').glob('event_*.json.gz')):
        ev.append((f.name,'JCC1b_native10',json.loads(gzip.decompress(f.read_bytes()))))
    census=[]
    for fn,seed,e in ev:
        w=mkimage(e);X=w.base.rows;G=rows(e['pre_rel'])
        assert rows(e['history_after'])==w.inner.history
        lifecycle=[key(r) for r in e['committed_participating'] if r['kind'] in ('ALLOC','HALT','SEAL')]
        census.append(dict(file=fn,seed=seed,t=e['tick'],after=e['after'],lifecycle=lifecycle,age=e['age_releases'],
            status_changes=[[j,G[j][st.S],X[j][st.S]] for j in range(3) if G[j][st.S]!=X[j][st.S]],
            child_handles_changed=[[j,G[j][st.CHILD],X[j][st.CHILD]] for j in range(3) if G[j][st.CHILD]!=X[j][st.CHILD]]))
    assert len(census)==21 and sum(len(c['lifecycle']) for c in census)==2 and all(not c['age'] for c in census)
    wide=read(W);p=read(P/'widechar_prereg.json');f=read(P/'UH2_WIDECHAR_EXECUTION_FINAL_STATUS.json')
    assert f['one_shot_consumed'] and f['calls_completed']==6 and f['prereg_sha256']==sha((P/'widechar_prereg.json').read_bytes()) and f['result_sha256']==sha(W.read_bytes())
    arms=[]
    for seed,ss in p['seeds'].items():
        X,H=rows(ss['rows']),rows(ss['history_rows']);tape=tuple(ss['tape']);assert H==X and tape[1:]==(st.ABSENT,st.ABSENT) and ss['planned_steps']==1
        w0,b0=checkpoint(X,H,0,tape,0,ss['credit']);e=wide['events'][seed]['candidate'][0]
        assert w0.digest()==ss['candidate_world_digest']==e['before']
        q=prep(X,H,0,tape[0]);z=project(q)
        actual=mkimage(e);assert q['pre']==rows(e['pre_rel']) and z['Y']==actual.base.rows and z['Hn']==actual.inner.history
        assert tuple(map(mapkey,z['commit']))==tuple(map(key,e['committed_participating'])) and z['cost']==e['charged_cost']
        w1,cp1=checkpoint(z['Y'],z['Hn'],1,tape,1,st.GRANT-z['cost']);assert cp1==actual.checkpoint()
        alloc=[r for r in z['commit'] if r.kind=='ALLOC']
        cut=None
        if alloc:
            assert len(alloc)==1 and not X[0][st.CHILD] and z['Y'][0][st.CHILD]==st.handle(1,1)
            assert z['Y'][1][st.S]==1 and len(fill(z['Y']))==0
            r=alloc[0];support=sorted(eff(r)&q['delta'].keys())
            assert support and all(k[0]==0 and k[1]>=st.M for k in support)
            assert all(q['before'][j][k]!=q['after_input'][j][k] for j,k in support)
            cz=project(q,frozenset([mapkey(r)]));assert cz['Y'][0][st.CHILD]==0 and cz['Y'][1][st.S]==0
            realq=prep(z['Y'],z['Hn'],1,tape[1]);cutq=prep(cz['Y'],cz['Hn'],1,tape[1])
            readers=[r for r in realq['eligible'] if any(k[0]==1 and st.M<=k[1]<st.BORN for k,v in r.writes)]
            for rd in readers:
                assert realq['gets'][mapkey(rd)][(0,st.CHILD)]==515
                assert not any((rr.actor,rr.address)==(rd.actor,rd.address) for rr in cutq['offers'])
            cut_follow=project(cutq)
            cut=dict(cut_first_suffix=summary(cut_follow),alloc=mapkey(r),input_support=[[k,*q['delta'][k]] for k in support],
                actual_target=515,cut_target=0,actual_first_readers=[dict(map=mapkey(rd),GET=[[k,v] for k,v in sorted(realq['gets'][mapkey(rd)].items())]) for rd in readers],
                cut_crossrow_writers=[mapkey(rd) for rd in cutq['offers'] if any(k[0]==1 and st.M<=k[1]<st.BORN for k,v in rd.writes)])
        # Pure projections of the two existing unused ABSENT tokens, not authorized native calls.
        suffix=[];n=z
        for t in (1,2):
            n=project(prep(n['Y'],n['Hn'],t,tape[t]));suffix.append(summary(n))
        relax=static_X_closure(z['Y'],1)
        # A strict relation cut from exact postimage: actual target value
        # consumes the new handle, independent of original ALLOC cut.
        if cut and cut['actual_first_readers']:
            qq=prep(z['Y'],z['Hn'],1,tape[1]);nn=project(qq)
            for rr in cut['actual_first_readers']:
                rd=next(r for r in qq['eligible'] if mapkey(r)==rr['map'])
                zz=project(qq,frozenset([mapkey(rd)]))
                rr['target_cut']=[[k,nn['Y'][k[0]][k[1]], zz['Y'][k[0]][k[1]]] for k,v in rd.writes if k[0]==1]
        arms.append(dict(seed=seed,token=tape[0],actual_checkpoint_sha=sha(cp1),actual=summary(z),source_cut=cut,
                         projected_suffix=suffix,optimistic_X_closure=relax))
        print(seed,'native ALLOC',len(alloc),'suffix fills',[len(o['child_filled']) for o in suffix],'closure',relax['distinct_X'],relax['masks'],relax['max_filled'],flush=True)
finally:sys.setprofile(None)
assert not forbidden
# Cross-version reference only. These are prior audited derived CSV, not raw
# U1 replay, nor a UH2 history. Check unique 92 fills before each actual birth.
births=list(csv.DictReader((I/'births.csv').open()));fills=list(csv.DictReader((I/'firstfills.csv').open()))
by=collections.defaultdict(list)
for r in fills:by[int(r['child'])].append(r)
rows_ref=[]
for b in births:
    uid=int(b['uid']);fr=by[uid]
    assert len(fr)==92 and {int(x['address']) for x in fr}==set(range(92)) and all(int(x['parent'])==int(b['parent']) and int(x['tick'])<=int(b['birth']) for x in fr)
    tick_counts=collections.Counter(int(x['tick']) for x in fr);assert len(tick_counts)==92 and max(tick_counts.values())==1
    rows_ref.append(dict(distinct_firstfill_ticks=len(tick_counts),max_firstfills_per_tick=max(tick_counts.values()),seal_gap=int(b['birth'])-max(tick_counts),uid=uid,parent=int(b['parent']),birth=int(b['birth']),first_fill=min(int(x['tick']) for x in fr),last_fill=max(int(x['tick']) for x in fr),distinct_addresses=92,postbirth_productive_firstfills=int(b['productive_firstfills'])))
assert len(rows_ref)==14 and len(fills)==1290
result=dict(scope='21 prior native UH2 candidate calls census; three exact initial one-call reconstructions, two stored unused ABSENT token model projections per arm; all nonempty offer subsets relaxed X closure before age, no native or new tape; U1 previously audited derived CSV cross-version reference only',locks={str(k.relative_to(ROOT)):v for k,v in locks.items()},census=census,widechar=arms,
 U1_derived_reference=dict(births=rows_ref,total_firstfills=len(fills),full_births=len(rows_ref)),
 formation_lower_bound=dict(child_holes=92,max_distinct_firstfills_per_transition=1,min_distinct_fill_transitions=92,min_post_alloc_to_seal_transitions=93,min_inclusive_alloc_to_seal_transitions=94,conditions=['same live allocated handle and epoch','pending child not active in INPUT/GATE/derive','only matching parent child-target WRITE may fill pending material','all writers read shared parent P0 preimage','ALLOC cannot be read by a same-preimage child write; SEAL requires already complete preimage','no release or host mutation','lower bound not a sufficient reachability proof or new run authorization']),crosschecks=crosschecks,Q_rejects=q_rejects,native_calls=len(forbidden),helper_counts=dict(helper_counts))
(HERE/'uh2_allocated_child_productivity_boundary_result.json').write_bytes(canon(result)+b'\n')
