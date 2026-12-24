#!/usr/bin/env python3
"""Zero-transition preregistration for U1-R-UH-2 (effective table-window reads)."""
if not __debug__: raise RuntimeError("assertions required")
import hashlib,json,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parents[3]; SRC=ROOT/'bases/U1-R/src/u1r'; HERE=pathlib.Path(__file__).resolve().parent
CANDIDATE=SRC/'unified_history_v2.py'
FROZEN={'__init__.py':'c359377aab7371acfc99ce37dd5cdca28d90ddfbf7d38600a543c7679633b686','state.py':'aa20dec2b941997ad3fd67b4aa14b88fe9a32c3e08f2a459c3900dd8a221e1c9','physics.py':'2814b5ae1523ec64feb053beef6c67d6b6bf9040f8ecdeda04dab9e5d999c1ca','relations.py':'431f3f6e51f93496fbaab65633b286a5345ba695ee580feb408c70097df24eeb','resources.py':'64ea91b41d8c6b044f673a1301c47c1e373817f52363d9bd6e211f550929ce59','transition.py':'fde052e5802c4b6ae91d1b385fe8557b4ab693182412fafac5348d9cd0f28a05','observe.py':'ff3adbdb87454ca6c39cc388e3f7b37060b46d4fd0b736d73531a17118d377f4'}
DEPS={'unified_basis_v1.py':'6d29d53d905734f4f379a0689808b459194c6fc67f24e670eddce5088fb8d63c','combination_v1.py':'6b4306a8b3297bad335e204a4c8f136bee9ee592dd06345f3fd7b542bfcfec18'}
ROM={'artifacts/D09_I08_ORIGIN144/unified/candidate/D04_MICROPROGRAM_CONTRACT.json':'10c07c4bf98bc32165f97db5b9d0e94d84ef0ee5fcda4a402f4812da34a12d4d','design/D04_SHA48_MICROPROGRAM.json':'bb536f149291990824f22defcac6333af5b151636073141d8ef1e3155037b27f'}
FILTER=[2,1,0,0]; WRITE_CHILD=[0,2,0,2]
def active_row(st,p0=0,r0=0,child=0,window0=FILTER,window48=FILTER,epoch=1):
    r=[0]*102; r[st.E]=epoch; r[st.S]=2; r[st.P0]=p0; r[st.R0]=r0; r[st.CHILD]=child
    cells=[]
    for _ in range(23): cells.extend(FILTER)
    cells[0:4]=list(window0); cells[48:52]=list(window48)
    for i,v in enumerate(cells): r[st.M+i]=v
    return tuple(r)
def seeds_spec(st,ub):
    specs={}
    a=active_row(st,p0=6,r0=2,window0=FILTER,window48=FILTER)
    b=active_row(st,p0=1,r0=0,child=st.handle(0,1),window48=WRITE_CHILD)
    c=active_row(st,p0=1,r0=1,child=st.handle(0,1),window48=WRITE_CHILD)
    rows=[a,b,c]; hist=[list(r) for r in rows]; hist[0][st.M+0]=1  # base cell0=2, hist=1
    specs['S_uh2_table_history_trigger']=(rows,hist,1)
    p=json.loads((ROOT/'artifacts/U1_R_UNIFIED/unified_substrate_v1/candidate_prereg.json').read_text())
    s=p['seeds']['S_recombine_both']
    rows=[[int(x) for x in r] for r in s['rows']]; hist=[[int(x) for x in r] for r in s['history_rows']]
    specs['S_uh2_rule_chain']=(rows,hist,2)
    a2=active_row(st,p0=1,r0=1,window0=FILTER,window48=FILTER)
    rows2=[a2,st.free(0),st.free(0)]
    hist2=[list(r) for r in rows2]; hist2[0][st.M+0]=1
    specs['S_uh2_latent_retain']=(rows2,hist2,1)
    return specs
def preview(st,tr,ub,clr,profile,rows,hist,tick,tape,cursor,cred,arm):
    base=st.World(profile,tuple(tuple(r) for r in rows),tick,tuple(tape),cursor,cred)
    hw=st.HistoryWorld(base,tuple(tuple(r) for r in hist))
    X,token,active,occ,after_input,releases,gates,rels,base_cost=tr.prepare(base,False)
    offered=tuple(sorted(rels,key=lambda r:(r.actor,r.address)))
    delta={ (j,k):(h,x) for j in range(st.C) for k,(h,x) in enumerate(zip(hw.history[j],X[j])) if h!=x}
    if arm=='candidate':
        def eff(r):
            reads={k for k,_ in r.reads}
            for k,_ in r.writes:
                if st.M<=k[1]<st.BORN:
                    baseoff=((k[1]-st.M)//4)*4
                    reads|={(k[0],st.M+baseoff+i) for i in range(4)}
            reads.add((r.actor,st.E)); return reads
        compare=sum(1+len(eff(r)) for r in rels)
        raw=base_cost+tr.FIXED_HISTORY_COST+compare+clr.LATENT_RETENTION_COST
        support=[]; eligible=[]
        composed_a=[];composed_c=[];lookups=[];cwrites=[];realization=[]; conflict=[]; cleared=frozenset()
        if raw>st.GRANT: raise ValueError('envelope')
        for r in rels:
            keys=eff(r).intersection(delta); dec=bool(r.writes and keys)
            support.append((r.actor,r.address,tuple((key,*delta[key]) for key in sorted(keys)),dec))
            if dec: eligible.append(r)
        (_,nonmat,nontern,invalid,rejected,participating,pvalues,mconf,lookups,compcost)=ub._prepare_composition(X,eligible)
        conflict=sorted(set(nonmat)|set(nontern)|set(invalid))
        requested=raw+compcost
        if requested>st.GRANT:
            charged=base_cost+tr.FIXED_HISTORY_COST+clr.LATENT_RETENTION_COST; rows_out=X; status='CREDIT_REJECT'; attempted=participating; committed=(); compare_charged=False; comp_charged=0
        else:
            charged=requested; compare_charged=True; comp_charged=compcost
            (rows_out,attempted,committed,composed_a,composed_c,lookups,cwrites,realization,status)=ub._compose_ub1(X,participating,pvalues,mconf,tuple(lookups),tick)
            if status=='COMMIT':
                cleared=frozenset(key for r in committed for key in eff(r) if key in delta)
        h_new,retained=clr._latent_history(hw.history,X,delta,cleared)
        costmeta={'base_cost':int(base_cost),'history_fixed_cost':int(tr.FIXED_HISTORY_COST),'compare_cost':int(compare if compare_charged else 0),'latent_retention_cost':int(clr.LATENT_RETENTION_COST),'composition_cost':int(comp_charged)}
        latency=int(clr.LATENT_RETENTION_COST)
    else:
        compare=sum(1+len(r.reads) for r in rels); requested=base_cost+tr.FIXED_HISTORY_COST+compare; charged=requested
        support=[]; eligible=[]
        for r in rels:
            reads={k for k,_ in r.reads}|{(r.actor,st.E)}; keys=reads.intersection(delta); dec=bool(r.writes and keys)
            support.append((r.actor,r.address,tuple((key,*delta[key]) for key in sorted(keys)),dec))
            if dec: eligible.append(r)
        rows_out,committed,conflict,status=__import__('u1r.relations',fromlist=['_compose_derived'])._compose_derived(X,eligible,tick)
        attempted=committed; composed_a=[];composed_c=[];lookups=[];cwrites=[];realization=[];cleared=frozenset(); h_new=X; retained=()
        compare_charged=True; comp_charged=0; costmeta={'base_cost':int(base_cost),'history_fixed_cost':int(tr.FIXED_HISTORY_COST),'compare_cost':int(compare),'latent_retention_cost':0,'composition_cost':0}; latency=0
    changes=[[[j,k],int(x),int(y)] for j in range(st.C) for k,(x,y) in enumerate(zip(X[j],rows_out[j])) if x!=y]
    def rb(r): return {'actor':int(r.actor),'address':int(r.address),'kind':r.kind,'reads':[[[int(k[0]),int(k[1])],int(v)] for k,v in r.reads],'writes':[[[int(k[0]),int(k[1])],int(v)] for k,v in r.writes]}
    return {'status':status,'offered':[rb(r) for r in offered],'activation':[[int(a),int(b),[[[int(k[0]),int(k[1])],int(h),int(x)] for k,h,x in cs],bool(d)] for a,b,cs,d in support],
      'committed_count':len(committed),'accepted':[rb(r) for r in sorted(committed,key=lambda r:(r.actor,r.address))],'conflict':[[int(k[0]),int(k[1])] for k in conflict],
      'composed_attempted':[dict(x) for x in composed_a],'composed_committed':[dict(x) for x in composed_c],'table_lookups':[dict(x) for x in lookups],
      'committed_writes':[{'field':[int(k[0]),int(k[1])],'value':int(v)} for k,v in cwrites],'raw_realization':[dict(x) for x in realization],
      'latent_cleared':[[int(k[0]),int(k[1])] for k in sorted(cleared)],'latent_retained':[[int(k[0]),int(k[1])] for k in retained],
      'relation_changes':changes,'requested_cost':int(requested),'charged_cost':int(charged),'cost_components':costmeta,'latent_cost':int(latency),
      'tokens_out':{'rows':[list(r) for r in rows_out],'history':[list(r) for r in h_new]},'credit_after':int(st.GRANT-charged)}
def main():
    for n,e in FROZEN.items():
        a=hashlib.sha256((SRC/n).read_bytes()).hexdigest(); assert a==e,(n,a)
    for n,e in DEPS.items():
        a=hashlib.sha256((SRC/n).read_bytes()).hexdigest(); assert a==e,(n,a)
    for r,e in ROM.items():
        a=hashlib.sha256((ROOT/r).read_bytes()).hexdigest(); assert a==e,(r,a)
    csha=hashlib.sha256(CANDIDATE.read_bytes()).hexdigest()
    sys.path.insert(0,str(ROOT/'bases/U1-R/src'))
    from u1r import state as st, transition as tr, unified_basis_v1 as ub, combination_v1 as clr, unified_history_v2 as uh
    specs=seeds_spec(st,ub); seeds={}; preds={}
    for sid,(rows,hist,steps) in specs.items():
        rows=[[int(x) for x in r] for r in rows]; hist=[[int(x) for x in r] for r in hist]
        base=st.World('unified',tuple(tuple(r) for r in rows),0,(st.ABSENT,)*3,0,0)
        hw=st.HistoryWorld(base,tuple(tuple(r) for r in hist)); cw=uh.UH2World(hw)
        assert uh.restore_uh2(uh.checkpoint_uh2(cw))==cw,sid
        seeds[sid]={'seed_id':sid,'profile':'unified','tick':0,'cursor':0,'credit':0,'tape':[st.ABSENT]*3,'rows':rows,'history_rows':hist,
                    'candidate_world_digest':cw.digest(),'legacy_inner_digest':hw.digest(),'checkpoint_roundtrip':True,'planned_steps':steps}
        preds[sid]={}
        for arm in ('candidate','legacy'):
            preds[sid][arm]=[]; cur_rows=rows; cur_hist=hist; tick=0; cur=0; credit=0
            for _ in range(steps):
                p=preview(st,tr,ub,clr,'unified',cur_rows,cur_hist,tick,[st.ABSENT]*3,cur,credit,arm)
                preds[sid][arm].append(p); cur_rows=p['tokens_out']['rows']; cur_hist=p['tokens_out']['history']; tick+=1; cur+=1; credit=p['credit_after']
    # hand checks
    c=preds['S_uh2_table_history_trigger']['candidate'][0]
    l=preds['S_uh2_table_history_trigger']['legacy'][0]
    assert c['status']=='COMMIT' and c['committed_count']==2 and c['relation_changes']==[[[0,10],1,2]]
    assert c['composed_committed'] and c['composed_committed'][0]['result']==2
    assert l['committed_count']==0 and l['relation_changes']==[]
    c1,c2=preds['S_uh2_rule_chain']['candidate']; l1,l2=preds['S_uh2_rule_chain']['legacy']
    assert c1['relation_changes'] and c2['relation_changes']
    assert l1['relation_changes'] and l2['relation_changes']
    r=preds['S_uh2_latent_retain']['candidate'][0]; rl=preds['S_uh2_latent_retain']['legacy'][0]
    assert r['latent_retained']==[[0,9]] and rl['latent_retained']==[]
    prereg={'schema':'u1r-uh2-effective-read-prereg-v1','candidate_id':uh.CANDIDATE_ID,'law_name':uh.LAW_NAME,'status':'CONSTRUCTED_NO_TRANSITION_EXECUTED_PENDING_INDEPENDENT_D_AND_USER',
      'candidate_source':{'path':'bases/U1-R/src/u1r/unified_history_v2.py','sha256':csha,'deps':DEPS},'frozen_source_sha256':FROZEN,'fixed_rom_sha256':ROM,'law_spec':uh.law_spec(),'candidate_checkpoint_schema':uh.CANDIDATE_CHECKPOINT_SCHEMA,'current_u1r_step_unchanged':True,
      'zero_transition_method':'seeds/checkpoint + pure preview; no step_uh2/advance_uh2 called','candidate_transition_calls_executed':0,'natural_transition_calls_executed':0,
      'seeds':seeds,'static_predictions':preds,'fixed_budget_calls':8,'budget_breakdown':'table_trigger1+rule_chain2+latent_retain1=4 per arm x2=8',
      'audit_boundaries':{'AUD-310':'all seeds same fixed profile=unified','AUD-313':'effective reads include actor E and aligned table-window cells for every material write target; table cell delta can trigger and is cleared','AUD-316':'abstract cost base+fixed+effective-compare+latent276+table composition; not D04','AUD-342/343':'history baseline one prior row; cleared by exact coordinate key not stack pop; no history stack truncation','AUD-346':'rule content still frozen U1-R derive; unified material windows; no new host F'}}
    (HERE/'candidate_prereg.json').write_text(json.dumps(prereg,sort_keys=True,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({'candidate_sha256':csha,'seeds':list(seeds),'budget':prereg['fixed_budget_calls']},sort_keys=True))
if __name__=='__main__': main()
