#!/usr/bin/env python3
"""Read-only archive audit: actual producer/consumer chain and bounded paired cut comparisons."""
import collections,gzip,hashlib,itertools,json,pathlib,sys
HERE=pathlib.Path(__file__).resolve().parent
ROOT=HERE.parents[1];RAW=ROOT/'artifacts/U1_R_UNIFIED/unified_history_v2/jcc1b_native10_run'
A=HERE/'jcc1b_native10_complete_effective_state_control_result.json'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def eq(x,y,label):assert canon(x)==canon(y),label
def coords(x,y,lo=0,hi=102):return [[j,k,u,v] for j,(a,b) in enumerate(zip(x,y)) for k,(u,v) in enumerate(zip(a,b)) if lo<=k<hi and u!=v]
assert sha(A.read_bytes())=='a66454da8952defe513261a1e999d7cf7620aaf0c5866bab99d3907b22458952'
assert sha((HERE/'jcc1b_native10_complete_effective_state_control_analysis.py').read_bytes())=='3d85afb2187211dfc2fd68cc00c76899523428eb0e7710e9b907e82ca60c8514'
prior=HERE/'jcc1b_native10_reactivation_gap_independent_result.json'
assert sha(prior.read_bytes())=='2c0f04581a0d8684d0cbb75a9ebf87ec7470e36e506bba8ca2d4936ecae2de82'
a=read(A);pr=read(prior);p=read(HERE/'jcc1b_native_acceptance_prereg_v2.json')
d=read(HERE/'jcc1b_native10_raw_readback_result.json')
for f,h in p['locked_files'].items():assert sha((ROOT/f).read_bytes())==h,f
for r in d['files']:assert sha((RAW/r['filename']).read_bytes())==r['sha256'],r['filename']
manifest=(RAW/'SHA256SUMS').read_text().splitlines()
for line in manifest:
 h,n=line.split('  ',1);f=RAW/n;v=f.read_bytes() if f.exists() else gzip.decompress((RAW/(n+'.gz')).read_bytes());assert sha(v)==h,n
assert len(d['files'])==45 and len(manifest)==44 and len(p['locked_files'])==18
assert read(RAW/'result.json')['state']=='PASS_JCC1B_NATIVE_10'
assert read(HERE/'JCC1B_NATIVE_ONE_SHOT_CLAIM.json')['state']=='CONSUMED_NO_RETRY'
sys.path.insert(0,str(ROOT/'bases/U1-R/src'))
from u1r import state as st,physics,relations as rel,unified_history_v2 as uh
forbidden=[];helper_counts=collections.Counter()
def guard(frame,event,arg):
 if event!='call' or '/u1r/' not in frame.f_code.co_filename.replace('\\','/'):return
 n=frame.f_code.co_name
 if n.startswith(('step','advance','evolve','_evolve','prepare','_prepare')) or n in ('_successor','physical','_physical'):
  forbidden.append(n);raise RuntimeError(n)
 if n in ('derive','input_one','age_one','gate_one'):helper_counts[n]+=1
def mapkey(r):return (r.actor,r.address,r.kind,r.word,r.writes)
def jsonkey(r):return (r["actor"],r["address"],r["kind"],tuple(r["word"]),tuple((tuple(k),v) for k,v in r["writes"]))
def rdict(r):return {"actor":r.actor,"address":r.address,"kind":r.kind,"word":r.word,"reads":r.reads,"writes":r.writes}
def eff(r):
 keys={k for k,v in r.reads}|{(r.actor,0)}
 for (j,k),v in r.writes:
  if 9<=k<101:
   f=9+4*((k-9)//4);keys|={(j,z) for z in range(f,f+4)}
 return keys

def prep(X,H,t,tok):
 active=tuple(j for j,r in enumerate(X) if r[1] in (2,3));occ=tuple(j for j,r in enumerate(X) if r[1])
 inp=X
 for j in active:inp=physics.input_one(inp,j,tok,active)
 age=inp;releases=[]
 for j in occ:
  age,kill=physics.age_one(age,j,t,occ);releases+=list(kill)
 G=age;gates=[]
 for j in active:
  G,g=physics.gate_one(G,j,active)
  if g is not None:gates.append(g)
 offers=[];gets={}
 for j in active:
  for addr in range(0,92,4):
   audit={};r=rel.derive(G,j,addr,t,occ,active,audit=audit)
   if r is not None:
    for (a,b),v in r.reads:assert G[a][b]==v
    offers.append(r);gets[mapkey(r)]=dict(audit["consumed"])
 dm={(j,k):(H[j][k],G[j][k]) for j in range(3) for k in range(102) if H[j][k]!=G[j][k]}
 eligible=[r for r in offers if r.writes and eff(r)&dm.keys()]
 base=2048+32*3+len(active)*6144+len(occ)*512+(2048*len(active) if tok!=st.ABSENT else 0)+3*23*256
 compare=sum(1+len(eff(r)) for r in offers)
 return dict(before=X,H=H,t=t,token=tok,after_input=inp,after_age=age,pre=G,releases=releases,gates=gates,offers=offers,gets=gets,delta=dm,eligible=eligible,base=base,compare=compare)

def vals(rs):
 d=collections.defaultdict(set)
 for r in rs:
  for k,v in r.writes:d[k].add(v)
 return d
def table(G,k,vs):
 j,f=k;base=9+4*((f-9)//4);w=G[j][base:base+4]
 idx={(0,1):0,(0,2):1,(1,2):2,(0,1,2):3}[tuple(sorted(vs))]
 return w[idx]
# Independent frozen composition and latent H' formula; does not call ub compose or latent helper.
def finish(q,remove=frozenset()):
 G,H,t,dm=q["pre"],q["H"],q["t"],q["delta"]
 eligible=[r for r in q["eligible"] if mapkey(r) not in remove]
 v=vals(eligible);blocked={}
 for k,vs in v.items():
  if len(vs)<=1:continue
  if not 9<=k[1]<101:blocked[k]="nonmaterial"
  elif not vs<={0,1,2}:blocked[k]="nonternary"
  elif table(G,k,vs) not in (0,1,2):blocked[k]="invalid_table"
 rejected=[r for r in eligible if any(k in blocked for k,_ in r.writes)]
 commit=[r for r in eligible if r not in rejected]
 u=vals(commit);resolved={};cc=0;lookups=[]
 for k,vs in sorted(u.items()):
  if len(vs)==1:resolved[k]=next(iter(vs))
  else:
   resolved[k]=table(G,k,vs);cc+=4+2*len(vs)
   lookups.append([list(k),sorted(vs),resolved[k]])
 req=q["base"]+612+276+q["compare"]+cc
 assert req<=st.GRANT,"only claimed finite affordable domain"
 Y=[list(r) for r in G]
 for (j,k),v in resolved.items():Y[j][k]=v
 Y=tuple(map(tuple,Y));assert st.legal(Y,t)
 cleared=set().union(*(eff(r)&dm.keys() for r in commit))
 HH=[list(r) for r in G];retained=[]
 for j,(h,x) in enumerate(zip(H,G)):
  if x[1]==0 or h[1]==0 or h[0]!=x[0] or h[1]!=x[1]:continue
  for k in range(9,101):
   if (j,k) in dm and (j,k) not in cleared:HH[j][k]=h[k];retained.append((j,k))
 HH=tuple(map(tuple,HH))
 return dict(q=q,Y=Y,Hn=HH,requested_cost=req,eligible=eligible,commit=commit,blocked=blocked,rejected=rejected,lookups=lookups,cleared=sorted(cleared),retained=retained,
             mat=coords(G,Y,9,101),ctrl=coords(G,Y,0,9),all_changes=coords(G,Y),status="COMMIT")

Z=(0,4,'ZERO0',(1,0,2,2),(((0,2),0),))
def locate(rs,loc):return next((r for r in rs if (r.actor,r.address)==loc),None)
def changes(z):return {(j,k):(u,v) for j,k,u,v in z['all_changes']}
def characterize(q,z,loc):
 r=locate(q['offers'],loc)
 return dict(offer=mapkey(r) if r else None,eligible=r in q['eligible'] if r else False,committed=r in z['commit'] if r else False,actual_outputs=[[k,q['pre'][k[0]][k[1]],z['Y'][k[0]][k[1]]] for k,v in r.writes if r in z['commit'] and q['pre'][k[0]][k[1]]!=z['Y'][k[0]][k[1]] and v==z['Y'][k[0]][k[1]]] if r else [])
sys.setprofile(guard)
try:
 bg=[(RAW/f'boundary_{i:02}.json.gz').read_bytes() for i in range(11)];eg=[(RAW/f'event_{i:02}.json.gz').read_bytes() for i in range(1,11)]
 b=list(map(gzip.decompress,bg));er=list(map(gzip.decompress,eg));ev=list(map(json.loads,er));ws=[uh.restore_uh2(x) for x in b]
 assert all(w.checkpoint()==v for w,v in zip(ws,b))
 resident_ids=[[(r[0],r[101]) for r in w.base.rows] for w in ws];assert all(x==resident_ids[0] for x in resident_ids)
 for name,v in [('boundary',b),('event',er)]:eq([sha(x) for x in v],a[f'source_{name}_decompressed_sha256_NOT_gzip_container'],name)
 for name,v in [('boundary',bg),('event',eg)]:eq([sha(x) for x in v],a[f'source_{name}_gzip_container_sha256'],name)
 eq([w.digest() for w in ws],a['complete_boundary_world_digests'],'world digests')
 exact_pairs=[[i,j] for i,j in itertools.combinations(range(6,11),2) if b[i]==b[j]]
 eq(exact_pairs,a['NCS1_constraint_evaluation']['complete_checkpoint_world_equal_pairs_post_stage5'],'post5 equality')
 assert not a['NCS1_constraint_evaluation']['complete_future_state_period_after_stage5_proved']
 base=[];ledger=[];raw_fields=0;a_fields=0;expr_first={};prod_nodes=[]
 for i,e in enumerate(ev):
  w,y=ws[i],ws[i+1];q=prep(w.base.rows,w.history,w.base.tick,e['token']);z=finish(q);base.append(z)
  assert e['token']==st.ABSENT and not q['gates'] and not q['releases'] and q['pre']==w.base.rows
  exp={'pre_rel':q['pre'],'history_before':q['H'],'history_after':z['Hn'],'offered':[rdict(r) for r in q['offers']],'activated':[rdict(r) for r in q['eligible']],'committed_participating':[rdict(r) for r in z['commit']],'delta':[[k,*v] for k,v in sorted(q['delta'].items())],'relation_changes':[[[j,k],u,v] for j,k,u,v in z['all_changes']],'latent_cleared':z['cleared'],'latent_retained':z['retained'],'requested_cost':z['requested_cost'],'charged_cost':z['requested_cost'],'status':'COMMIT'}
  for k,v in exp.items():eq(v,e[k],f'{i} {k}');raw_fields+=1
  eq(z['Y'],y.base.rows,'Y');eq(z['Hn'],y.history,'H');eq(st.GRANT-z['requested_cost'],y.base.credit,'credit')
  assert w.base.cursor+1==y.base.cursor and w.base.tape==y.base.tape and w.base.tick+1==y.base.tick
  exact=next((r for r in q['offers'] if mapkey(r)==Z),None);E=eff(exact) if exact else set();nonself=[r for r in q['offers'] if mapkey(r)!=Z]
  written=[];changed=[];nsw=[];nsc=[]
  for r in q['offers']:
   for k,v in r.writes:
    if k not in E:continue
    row=[r.actor,r.address,r.kind,k,v,q['pre'][k[0]][k[1]]];written.append(row)
    if mapkey(r)!=Z:nsw.append(row)
    if v!=q['pre'][k[0]][k[1]]:
     changed.append(row)
     if mapkey(r)!=Z:nsc.append(row)
  new=dict(stage=i,all_derived_offers_count=len(q['offers']),self_zero0_offers_count=int(exact is not None),non_self_offers_count=len(nonself),offers_writing_zero0_eff_coords=written,offers_changing_zero0_eff_coords=changed,non_self_offers_writing_zero0_eff_coords=nsw,non_self_offers_changing_zero0_eff_coords=nsc)
  ar=a['zero0_control_support_ledger'][i];eq(bool(exact),ar['exact_word1022_writes_P0_0_ZERO0'],'exact word');a_fields+=1
  for k,v in new.items():eq(v,ar['support_closure_all_offers'][k],f'{i} {k}');a_fields+=1
  ledger.append(new)
  for r in z['commit']:
   k=mapkey(r);expr_first.setdefault(k[:4],i)
   cut=finish(q,{k})
   # Actual changed coordinates whose realized value depends on this producer
   # in its same-preimage single cut; record all, even composition effects.
   actual=[[j,f,u,v,cut['Y'][j][f]] for j,f,u,v in z['all_changes'] if cut['Y'][j][f]!=v]
   if actual:prod_nodes.append(dict(stage=i,identity=k,actual_cut_sensitive_outputs=actual,first_expression_stage=expr_first[k[:4]]))
 summ=a['zero0_support_closure_offers_stages6_9'];suf=ledger[6:]
 expected={'stages':[6,7,8,9],'all_derived_offers_counts':[v['all_derived_offers_count'] for v in suf],'all_derived_offers_total':sum(v['all_derived_offers_count'] for v in suf),'self_zero0_offers_total':sum(v['self_zero0_offers_count'] for v in suf),'non_self_offers_total':sum(v['non_self_offers_count'] for v in suf)}
 for k in ('offers_writing_zero0_eff_coords','offers_changing_zero0_eff_coords','non_self_offers_writing_zero0_eff_coords','non_self_offers_changing_zero0_eff_coords'):expected[k+'_total']=sum(len(v[k]) for v in suf)
 for k,v in expected.items():eq(v,summ[k],k);a_fields+=1
 # All producer subsets over each actual <=3-commit source stage, then
 # rederive every next-stage relation with unchanged token and fixed physics.
 # Never extend the archive or use native step/advance/prepare.
 cuts=[];lookup={};alternate_gate_count=0
 for i in range(9):
  q=base[i]['q'];z=base[i];actual_next=base[i+1];rs=z['commit'];allks=[mapkey(r) for r in rs]
  for mask in range(1<<len(rs)):
   rm={k for j,k in enumerate(allks) if (mask>>j)&1}
   alt=finish(q,rm)
   pre=prep(alt['Y'],alt['Hn'],i+1,ev[i+1]['token']);n=finish(pre)
   if pre['gates']:alternate_gate_count+=1
   assert not pre['releases']
   if not rm:assert n['Y']==actual_next['Y'] and n['Hn']==actual_next['Hn'] and n['requested_cost']==actual_next['requested_cost']
   out={'source_stage':i,'consumer_stage':i+1,'removed':sorted(rm,key=repr),'source_changed_vs_actual':coords(z['Y'],alt['Y']),'next_G_changed_vs_actual':coords(actual_next['q']['pre'],pre['pre']),'next_H_changed_vs_actual':coords(actual_next['q']['H'],pre['H']),'next_gate':pre['gates'],'next_commit':[mapkey(r) for r in n['commit']],'next_actual_changes':n['all_changes'],'next_output_difference':coords(actual_next['Y'],n['Y']),'next_history_after_difference':coords(actual_next['Hn'],n['Hn']),'next_source_cost':alt['requested_cost'],'next_consumer_cost':n['requested_cost'],'next_consumer_loci':{f'{loc[0]}:{loc[1]}':characterize(pre,n,loc) for loc in ((0,0),(0,4),(1,48),(2,48))}}
   cuts.append(out);lookup[i,tuple(sorted((k[:2] for k in rm)))]=(alt,pre,n,out)
 # Explicit tests of finite productive inter-supply in prior history.
 tests=[]
 for i,producer,consumer,target in [(1,(0,0),(0,4),(0,2)),(2,(0,4),(0,0),(0,16)),(3,(0,0),(0,4),(0,2)),(4,(0,4),(0,0),(0,9)),(5,(0,0),(1,48),(0,9)),(6,(1,48),(0,0),(0,9)),(7,(0,0),(1,48),(0,9)),(8,(1,48),(0,0),(0,9))]:
  src=base[i];dest=base[i+1];r=locate(src['commit'],producer);s=locate(dest['commit'],consumer);assert r and s
  alt,pre,n,record=lookup[i,(producer,)]
  f=target;source_changes=changes(src);source_support=sorted(k for k in source_changes if k in eff(s) and alt['Y'][k[0]][k[1]]!=src['Y'][k[0]][k[1]])
  assert target in changes(dest), (i,consumer)
  actual_change=changes(dest)[target]; alt_change=changes(n).get(target)
  assert alt_change!=actual_change,(i,producer,consumer,record)
  assert source_support
  # Consumer contributes to observed downstream output via single cut from
  # its *actual* preimage; no claim of isolated mediation path.
  consumer_cut=finish(dest['q'],{mapkey(s)})
  assert consumer_cut['Y'][f[0]][f[1]]!=dest['Y'][f[0]][f[1]],(i,consumer)
  tests.append(dict(source_stage=i,producer=mapkey(r),consumer_stage=i+1,consumer=mapkey(s),actual_support_changed_by_source_cut=source_support,consumer_target=f,actual_consumer_value=dest['Y'][f[0]][f[1]],producer_cut_next_value=n['Y'][f[0]][f[1]],consumer_cut_value=consumer_cut['Y'][f[0]][f[1]],actual_target_change=actual_change,producer_cut_target_change=alt_change,endpoint_difference_after_producer_cut=dest['Y'][f[0]][f[1]]!=n['Y'][f[0]][f[1]],actual_consumer=characterize(dest['q'],dest,consumer),after_producer_cut=characterize(pre,n,consumer),producer_first_expression_stage=expr_first[mapkey(r)[:4]],consumer_first_expression_stage=expr_first[mapkey(s)[:4]],next_gate=pre['gates'],next_rows_equal_after_producer_cut=n['Y']==dest['Y'],next_history_equal_after_producer_cut=n['Hn']==dest['Hn']))
 # Actual stage0 old producer double-source control, not a new formation finding.
 seed_cuts=[]
 for loci in (((1,48),),((2,48),),((1,48),(2,48))):
  alt,pre,n,out=lookup[0,loci]
  assert locate(pre['offers'],(0,0)) is None and n['Y'][0][15]==1
  seed_cuts.append(dict(removed_loci=loci,actual_field15=base[1]['Y'][0][15],cut_field15=n['Y'][0][15],new_WRITE_derived=False))
 assert [x['endpoint_difference_after_producer_cut'] for x in tests]==[True]*4+[False]*4
 # Test weak endogenous flag against actual stage 4 data (not its time gate).
 # Actual nonself writers of Eff=0, yet the candidate's logic body true.
 l4=a['zero0_control_support_ledger'][4];c4=l4['support_closure_all_offers']
 flawed_body=bool(l4['eligible_with_support'] and c4['non_self_offers_count']>0 and c4['offers_changing_zero0_eff_coords'])
 assert flawed_body and not c4['non_self_offers_changing_zero0_eff_coords']
 # The last condition is merely existence of *any* changing proposal and
 # does not identify the previous producer or actual realized effect.
finally:sys.setprofile(None)
assert not forbidden
result=dict(audit='AUD-1023--1026',audited_commit='95676bb0f57ce50903737cf5d0fd43ecbe14add4',decision='LIMITED_ACCEPTANCE_MPS1_PARTIAL_EXISTING_MUTUAL_SUPPLY_NO_NATIVE_ADMISSION',verified_raw_files=45,verified_manifest=44,verified_locked_sources=18,checkpoint_restores=11,raw_stage_fields=raw_fields,new_A_ledger_fields=a_fields,physical_helper_counts=dict(helper_counts),native_entry_calls=len(forbidden),earlier_D_asset_SHA256=sha(prior.read_bytes()),old_D48_subsets_inherited=pr['conditional_offer_subset_count'],recomputed_support_summary=expected,actual_productive_nodes=prod_nodes,all_two_stage_cut_pairs=cuts,paired_cut_count=len(cuts),paired_nonempty_cut_count=sum(bool(x['removed']) for x in cuts),alternate_gate_count=alternate_gate_count,resident_epoch_birth_identity=resident_ids[0],stage0_old_producer_source_controls=seed_cuts,causal_supply_edges=tests,nonself_flag_logic_body_stage4=dict(eligible=True,nonself_offer_count=c4['non_self_offers_count'],all_changing_offers=c4['offers_changing_zero0_eff_coords'],nonself_changing_offers=c4['non_self_offers_changing_zero0_eff_coords'],flawed_predicate_body=flawed_body,scope='counterexample to Boolean inference excluding stage filter; stage4 has real earlier nonself support, current later-window negative not falsified'),scope='actual raw archive, same-preimage removals, frozen single-actor helpers and independent finite composition; next stage rederived with matched existing tape index, no native transition or new budget; total source-cut effect not exclusive mediation')
(HERE/'jcc1b_native10_mutual_supply_independent_result.json').write_text(json.dumps(result,sort_keys=True,indent=1)+'\n')
print(json.dumps({k:result[k] for k in ('raw_stage_fields','new_A_ledger_fields','native_entry_calls','paired_cut_count','paired_nonempty_cut_count','alternate_gate_count','physical_helper_counts')},sort_keys=True))
for x in tests:print(x['source_stage'],x['producer'][:4],'=>',x['consumer_stage'],x['consumer'][:4],x['actual_support_changed_by_source_cut'],x['consumer_target'],x['actual_consumer_value'],x['producer_cut_next_value'],x['consumer_cut_value'])
