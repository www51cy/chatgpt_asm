"""R1 fixed actual-cut engineering tests. No U1/I08 natural execution."""
import argparse,collections,hashlib,importlib.util,json,pathlib,sys,gzip
from dataclasses import replace
P=pathlib.Path(__file__).resolve().parent
def load_file(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
r0v=load_file('r0verify',P.parent/'U1_R_R0/verify.py')
r1=load_file('r1kernel',P.parents[1]/'bases/U1-R/R1/relations.py')
State=r1.State;derive=r1.derive;discover=r1.discover;step=r1.round_step
def key(r):return (r.actor,r.location)
def change(s,t):return [(a,b,x,y) for a,(r,q) in enumerate(zip(s.rows,t.rows)) for b,(x,y) in enumerate(zip(r,q)) if x!=y]
def edit(s,mapping):
    rows=[list(r) for r in s.rows]
    for (a,b),v in mapping.items():rows[a][b]=v
    return State(tuple(map(tuple,rows)),s.credit,s.revision)
def logrel(r):
    return {'actor':r.actor,'location':r.location,'word':r.word,'kind':r.kind,'reads':r.reads,'writes':r.writes,'cost':r.cost}
def loground(s,x):
    return {'before':s.digest(),'after':x.after.digest(),'credit_before':s.credit,'credit_after':x.after.credit,
            'scan':x.scan,'commit':x.commit,'status':x.status,'contested':x.contested,
            'accepted':[logrel(r) for r in x.accepted],'rejected':[logrel(r) for r in x.rejected],
            'changed':change(s,x.after)}
def fill(s,t):
    return [(a,b-9,y) for a,b,x,y in change(s,t) if s.rows[a][1]==1 and b>=9 and x==3 and y!=3]
def deletion(s,rels):
    return edit(s,{(r.actor,9+k):0 for r in rels for k in range(r.location,r.location+4)})
def validate_round(s,x,counts):
    assert x==r1.compose(s,reversed(x.offered))
    counts['order_invariant']+=1
    assert x.after.credit==s.credit-x.scan-x.commit
    assert x.after.revision==s.revision+1
    assert x.scan==len(s.rows)*11
    assert x.commit==sum(r.cost for r in x.accepted)
    writes={}
    for r in x.accepted:
        for k,v in r.reads: assert s.get(k)==v
        for k,v in r.writes:
            assert k not in writes or writes[k]==v
            writes[k]=v
    assert x.after.rows==edit(s,writes).rows
    counts['exact_atomic_union']+=1
    cont={k for k,v in x.contested}
    for r in x.rejected:
        assert x.status=='budget' or r.write_keys&cont
    for r in x.accepted:assert not r.write_keys&cont
    counts['contested_fields']+=len(cont)
    counts['rejected_relations']+=len(x.rejected)
    counts['accepted_relations']+=len(x.accepted)
    counts['same_value_merged_writes']+=sum(len(r.writes) for r in x.accepted)-len(writes)
    # Every old read/write overlap allowed by snapshot, not an ordered serial replay.
    for i,r in enumerate(x.accepted):
        for q in x.accepted[:i]:
            if r.write_keys&q.read_keys or q.write_keys&r.read_keys:counts['accepted_rw_overlap_pairs']+=1
    if x.status=='blocked': counts['blocked_rounds']+=1
    if x.status=='budget': counts['budget_rounds']+=1
def run():
    ap=argparse.ArgumentParser()
    ap.add_argument('--segments',type=pathlib.Path,nargs='+',required=True)
    ap.add_argument('--old',type=pathlib.Path,required=True)
    ap.add_argument('--out',type=pathlib.Path,required=True)
    ap.add_argument('--ledger',type=pathlib.Path,required=True)
    args=ap.parse_args()
    groups=r0v.verify_raw(args.segments)
    hist=r0v.verify_old(args.old)
    assert hist['changed_payload_exact']==273
    g=groups['D04_data_replay'];cuts=[];counts=collections.Counter();case_counts=collections.defaultdict(collections.Counter)
    for u,(r,actual) in sorted(g.items()):
        if u-1 not in g:continue
        pre_r,s=g[u-1];assert r['before']==pre_r['after']
        for f in (e for e in r['events'] if e['op']=='FETCH'):
            actor=f['slot'];loc=48+4*f['pc']
            if 3*f['word'][0]+f['word'][1] not in (1,2,3,6):continue
            rel=derive(s,actor,loc)
            if f['result']!='advance':
                assert rel is None;counts['soft_guard_rejected']+=1;continue
            assert rel and rel.word==tuple(f['word'])
            assert r0v.execute(s,[rel]).rows==actual.rows
            counts['r0_singleton_exact']+=1
            cuts.append(('historical',u,r,s,actual,rel))
    g=groups['W11_allocated_cut']
    for u,(r,actual) in sorted(g.items()):
        if u-1 not in g or not any(e['op']=='FETCH' and e['slot']==1 and e['result']=='halt' for e in r['events']):continue
        if not 695060<u<718123:continue
        _,s=g[u-1]
        assert s.rows[0][0:2]==(2,1) and s.rows[1][0:2]==(1,2)
        assert all(x==3 for x in s.rows[0][9:]) and all(x==3 for x in actual.rows[0][9:])
        cuts.append(('W11',u,r,s,actual,None))
    assert len(cuts)==97 and counts['r0_singleton_exact']==82 and counts['soft_guard_rejected']==7
    results=[]; interventions=[]; causal=[];firstfill_causes=[]
    with gzip.GzipFile(filename=str(args.ledger),mode='wb',mtime=0) as fh:
        def emit(o):fh.write(json.dumps(o,separators=(',',':'),sort_keys=True).encode()+b'\n')
        for cls,u,r,initial,actual,oldrel in cuts:
            s=initial
            row={'class':cls,'unit':u,'tick':r['tick'],'rounds':[]}
            stat=case_counts[cls]
            for i in range(3):
                if s.credit<len(s.rows)*11:counts['scan_stop']+=1;break
                x=step(s);validate_round(s,x,counts);stat['rounds']+=1
                filled=fill(s,x.after)
                row['rounds'].append({'round':i+1,'accepted':len(x.accepted),'rejected':len(x.rejected),'credit_after':x.after.credit,'fills':filled,'state_sha':x.after.digest(),'changed_fields':len(change(s,x.after))})
                emit({'class':cls,'unit':u,'round':i+1,**loground(s,x)})
                if i==0:
                    if oldrel:
                        k=oldrel.kind; preserved=oldrel in x.accepted
                        value_preserved=all(x.after.get(f)==v for f,v in oldrel.writes)
                        stat['old_relation_accepted']+=preserved
                        stat['old_effect_present']+=value_preserved
                        stat['old_full_projection_match']+=x.after.rows==actual.rows
                        counts['old_'+k+'_total']+=1;counts['old_'+k+'_accepted']+=preserved
                        row['old']={'kind':k,'location':oldrel.location,'accepted':preserved,'effect_present':value_preserved,'full_projection_match':x.after.rows==actual.rows}
                        if k=='WRITE' and oldrel.evidence[3]==3:
                            stat['old_firstfill_total']+=1
                            stat['old_firstfill_preserved']+=preserved and value_preserved
                            row['old']['firstfill']=True
                    stat['first_round_fill_cuts']+=bool(filled)
                    stat['first_round_filled_cells']+=len(filled)
                    # systematic exact source removal on all first-round fills; single and coalition.
                    for a,b,v in filled:
                        producers=[q for q in x.accepted if ((a,b+9),v) in q.writes]
                        assert producers
                        for kind,rs in [('single',[q]) for q in producers]+[('coalition',producers)]:
                            cf=deletion(s,rs);cx=step(cf)
                            assert all(derive(cf,q.actor,q.location) is None for q in rs)
                            restored=step(s);assert restored==x
                            lost=cx.after.rows[a][b+9]==3
                            z={'class':cls,'unit':u,'target':[a,b],'value':v,'kind':kind,'sources':[list(key(q)) for q in rs],
                               'factual':x.after.rows[a][b+9],'withdrawn':cx.after.rows[a][b+9],'restored':restored.after.rows[a][b+9],'loss':lost}
                            interventions.append(z)
                            stat[kind+'_source_trials']+=1;stat[kind+'_source_loss']+=lost
                            emit({'test':'source_withdrawal',**z,'counterfactual':loground(cf,cx)})
                    # Legacy four from R0 exact word/address withdrawal independently of R1 output.
                    if cls=='W11' and u in (704665,704903,705532,707198):
                        q=derive(s,1,56);assert q and q.word==(0,2,2,0)
                        cf=deletion(s,[q]);cx=step(cf)
                        z={'class':cls,'unit':u,'target':[0,29],'value':0,'kind':'legacy_R0_single','sources':[[1,56]],
                           'factual':x.after.rows[0][38],'withdrawn':cx.after.rows[0][38],'restored':step(s).after.rows[0][38]}
                        z['loss']=z['factual']==z['restored']==0 and z['withdrawn']==3
                        interventions.append(z);stat['legacy_R0_trials']+=1;stat['legacy_R0_loss']+=z['loss']
                        emit({'test':'source_withdrawal',**z,'counterfactual':loground(cf,cx)})
                # For every real changed field from prior round test matching next-round causal loss/change.
                if i>0:
                    accepted={key(q):q for q in x.accepted}
                    for a,b,old,new in prior_changes:
                        cf=edit(s,{(a,b):old});cx=step(cf)
                        cfaccepted={key(q):q for q in cx.accepted}
                        stat['intermediate_reverts']+=1;counts['intermediate_reverts']+=1
                        emit({'test':'intermediate_revert_attempt','class':cls,'unit':u,'round':i+1,'field':[a,b],'old':old,'produced':new,'counterfactual':loground(cf,cx)})
                        for kk,q in accepted.items():
                            if (a,b) not in q.read_keys:continue
                            stat['actual_consumer_relations']+=1
                            alt=cfaccepted.get(kk)
                            # Nontrivial actual committed outputs must be altered (or no longer supplied).
                            changed_outputs=[]
                            for field,v in q.writes:
                                if v==s.get(field):continue
                                # exclude reverted field itself to avoid trivial self-value comparison
                                if field==(a,b):continue
                                if cx.after.get(field)!=v:
                                    changed_outputs.append([list(field),v,cx.after.get(field)])
                            if changed_outputs:
                                stat['functional_consumer_witnesses']+=1
                                z={'class':cls,'unit':u,'round':i+1,'producer_field':[a,b],'old':old,'produced':new,
                                   'consumer':list(kk),'consumer_kind':q.kind,'counterpart_accepted':alt is not None,'changed_outputs':changed_outputs}
                                causal.append(z);emit({'test':'intermediate_revert',**z})
                                if any(s.rows[f[0][0]][1]==1 and f[0][1]>=9 and s.get(tuple(f[0]))==3 for f in changed_outputs):
                                    stat['productive_consumer_witnesses']+=1;firstfill_causes.append(z)
                prior_changes=change(s,x.after)
                s=x.after
            row['final_pending_nonhole']=sum(v!=3 for rr in s.rows if rr[1]==1 for v in rr[9:])
            row['new_pending_cells']=row['final_pending_nonhole']-sum(v!=3 for rr in initial.rows if rr[1]==1 for v in rr[9:])
            stat['three_round_fill_cuts']+=row['new_pending_cells']>0
            stat['three_round_new_cells']+=row['new_pending_cells']
            # No stale or incomplete proposals, and real budget controls on each initial cut.
            off=discover(initial)
            if off:
                for s2,rs in [(initial,off[:-1]),(replace(initial,revision=1),off),(initial,off+(off[0],))]:
                    try:r1.compose(s2,rs)
                    except ValueError:counts['rejected_invalid_proposals']+=1
                    else:raise AssertionError('invalid relation set accepted')
                low=replace(initial,credit=len(initial.rows)*11);y=step(low)
                assert y.after.rows==low.rows and y.after.credit==0 and not y.accepted
                counts['scan_only_budget_controls']+=1
            low=replace(initial,credit=len(initial.rows)*11-1)
            try:step(low)
            except ValueError:counts['no_scan_budget_controls']+=1
            else:raise AssertionError('insufficient scan accepted')
            results.append(row)
    summary={'status':'FINITE_ENGINEERING_ONLY','raw_segments':20,'raw_rows':sum(map(len,groups.values())),
             'fixed_cuts':len(cuts),'counts':dict(counts),'classes':{k:dict(v) for k,v in case_counts.items()},
             'source_interventions':interventions,'causal_witnesses':causal,'productive_causal_witnesses':firstfill_causes,
             'causal_distinct_cuts':len({(z['class'],z['unit']) for z in causal}),
             'productive_distinct_cuts':len({(z['class'],z['unit']) for z in firstfill_causes}),
             'cuts':results,'ledger_sha256_uncompressed':hashlib.sha256(gzip.decompress(args.ledger.read_bytes())).hexdigest(),
             'boundary':'R1 bounded strictly synchronous data projection; unsupported lifecycle, control, INPUT/GATE, actual physical costs, complete state and autonomous natural runs are excluded. Explicit engineering interventions.'}
    args.out.write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({k:v for k,v in summary.items() if k not in ('cuts','source_interventions','causal_witnesses','productive_causal_witnesses')},indent=2))
if __name__=='__main__':run()
