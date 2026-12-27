#!/usr/bin/env python3
"""Fixed synchronized raw rows, no added material/control, no new token or native calls.
Exact single-preimage subset envelope is an external diagnostic, not a scheduler.
No chained alternative trajectories; ten pre-existing stages only.
"""
from pathlib import Path
import hashlib
HERE=Path(__file__).resolve().parent
S=HERE/'jcc1b_synced_widechar_startup_analysis.py'
locks={
 S.name:'d9383b396ec4e61606b49e3e39136912cebe0434eae1e67453246b775eadab8b',
 'jcc1b_synced_widechar_startup_analysis_result.json':'e7f923bb277e54762c4de28d9e042e32e568521a0b038d954a1258e54a567477',
 'JCC1B_SECOND_ROUND_PARITY_INDEPENDENT_AUDIT.md':'e3838b8a7c95f2e56f5231aaaf8a95737eaabf3973d56027e1c073b7216b6b63',
 'jcc1b_second_round_parity_independent_result.json':'23a38ccc9bddb3af10a2ec0474b944323a76c7be9629b01d0c7b9e8cfc956341',
}
for f,h in locks.items():assert hashlib.sha256((HERE/f).read_bytes()).hexdigest()==h,f
exec(compile(S.read_text().split('sys.setprofile(guard)')[0],str(S),'exec'))
def sid(x,h):return sha(canon([x,h]))
def summarize(q,pool):
    # Enumerate all 2^n inclusion masks (including empty/full).  Preserve base
    # physical preimage and history, disable only eligibility in the separate
    # offer envelope.  No resultant state is fed into any next phase.
    qq=dict(q,eligible=pool); keys=[mapkey(r) for r in pool]
    results={};target_values=collections.defaultdict(set);counts=collections.Counter();f9=collections.Counter()
    digest=hashlib.sha256();changed=set();life=set()
    for mask in range(1<<len(keys)):
        remove=frozenset(k for i,k in enumerate(keys) if not (mask>>i)&1)
        z=project(qq,remove);counts[z['status']]+=1
        k=sid(z['Y'],z['Hn']);results.setdefault(k,mask);f9[z['Y'][0][9]]+=1
        for j,f,x,y in z['mat']+z['ctrl']:
            changed.add((j,f));target_values[j,f].add(y)
        for j,r in enumerate(z['Y']):
            if any(r[f]!=q['pre'][j][f] for f in (st.S,st.E,st.CHILD,st.PARENT,st.BORN)):
                life.add(j)
        digest.update(canon([mask,k,z['cost'],z['status'],[mapkey(r) for r in z['commit']]])+b'\n')
    return dict(pool=keys,masks=1<<len(keys),status=dict(counts),distinct_XH=len(results),
        endpoints_sha256=digest.hexdigest(),field9_values=sorted(f9.items()),
        possible_changed_values=[[j,f,sorted(target_values[j,f])] for j,f in sorted(changed)],
        lifecycle_changes=sorted(life),first_mask_per_XH=[[k,results[k]] for k in sorted(results)])
def handles(R):
    return [[j,r[st.E],r[st.S],r[st.PARENT],r[st.CHILD],st.resolve(R,r[st.CHILD]),r[st.BORN]] for j,r in enumerate(R)]
def fixed_point(q,z):
    return q['token']==st.ABSENT and q['before']==q['after_input']==q['after_age']==q['pre']==z['Y'] and q['H']==z['Hn']
sys.setprofile(guard)
try:
    raw=gzip.decompress((RAW/'boundary_00.json.gz').read_bytes());w=uh.restore_uh2(raw);assert w.checkpoint()==raw
    X=w.base.rows;initial=handles(X);assert [r[st.S] for r in X]==[2,2,2]
    previous=read(HERE/'jcc1b_synced_widechar_startup_analysis_result.json')
    arms=[]
    for a in previous['arms'][:3]:
        token=a['token'];assert a['arm']=='archived_rows_syncH'
        tape=(token,)+(st.ABSENT,)*9
        Y=H=X;step=[];fixed=None
        for t,tok in enumerate(tape):
            q=prep(Y,H,t,tok);z=project(q);Y,H=z['Y'],z['Hn']
            ww,cp=checkpoint(Y,H,t+1,tape,t+1,st.GRANT-z['cost'])
            assert sha(cp)==a['stage_records'][t]['checkpoint_sha256']
            assert handles(Y)==handles(q['pre'])==initial and not q['releases']
            life=[dict(map=mapkey(r),writes=len(r.writes)) for r in q['offers'] if r.kind in ('ALLOC','HALT','SEAL')]
            assert all(x['writes']==0 for x in life)
            assert not any(r.kind=='HALT' for r in q['offers'])
            # Resolved child targets, not material-address or actor aliases.
            cross=[dict(map=mapkey(r),targets=[list(k) for k,v in r.writes if k[0]!=r.actor]) for r in q['offers'] if any(k[0]!=r.actor for k,v in r.writes)]
            assert all(r['map'][0] in (1,2) and all(k[0]==0 for k in r['targets']) for r in cross)
            envelope=summarize(q,q['eligible'])
            assert not envelope['lifecycle_changes']
            point=fixed_point(q,z)
            if point and fixed is None:
                # Additional relaxation: allow every nonempty offer even without
                # history support, but without changing any material, controls or laws.
                # This is a separate snapshot diagnostic, not a legal UH2 arm.
                offers=[r for r in q['offers'] if r.writes]
                relax=summarize(q,offers)
                assert not relax['lifecycle_changes']
                fixed=dict(stage=t,XH=sid(Y,H),deltas=len(q['delta']),
                    effective_support_count=len(q['eligible']),
                    blocked=z['blocked'],nonempty_offers=len(offers),
                    history_relaxation=relax,earliest_age=min(r[st.BORN]+st.TTL for r in Y if r[st.S]))
            if fixed is not None:
                assert point and sid(Y,H)==fixed['XH'] and not q['gates']
            step.append(dict(stage=t,token=tok,XH=sid(Y,H),checkpoint_sha256=sha(cp),delta=len(q['delta']),
                lifecycle_offers=life,crossrow_offers=cross,full_commit=[mapkey(r) for r in z['commit']],
                actual_material=z['mat'],actual_control=z['ctrl'],gates=q['gates'],blocked=z['blocked'],
                eligible_subset_envelope=envelope,fixed_XH=point))
        assert fixed
        arms.append(dict(token=token,stages=step,fixed_boundary=fixed))
        print(token,'fixed',fixed['stage'],'history',fixed['deltas'],'relax',fixed['history_relaxation']['masks'],'f9',fixed['history_relaxation']['field9_values'],'subset',sum(s['eligible_subset_envelope']['masks'] for s in step),flush=True)
finally:sys.setprofile(None)
assert not forbidden
result=dict(base_sha256=sha(raw),source_locks=locks,initial_handles=initial,arms=arms,
 scope='three existing fixed synchronized unpatched arms; 30 pure stages; all local eligible subsets at each of 30 exact preimages; separate all nonempty offer subsets at first fixed preimage; no chained alternative transitions, no future extension',
 independent_COMMIT_crosschecks=crosschecks,Q_REJECT_cases=q_rejects,native_calls=len(forbidden),
 helper_counts=dict(helper_counts),prior_checkpoint_matches=30,
 proof_conditions=['ABSENT identity','no age release before min(BORN+TTL)','gate depends only on materials/status','no nonempty lifecycle map (including no HALT); full occupancy blocks ALLOC','identical X,H imply same offers/effective support/composition/latent retention; tick not otherwise used in these maps','legal t monotonic for fixed rows under BORN<=t','conditional if further ABSENT available; no additional actual ticks evaluated'])
(HERE/'jcc1b_unpatched_startup_obstruction_result.json').write_bytes(canon(result)+b'\n')
