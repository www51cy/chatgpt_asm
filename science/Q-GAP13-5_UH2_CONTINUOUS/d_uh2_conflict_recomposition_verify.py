"""Independent D fixed snapshot audit, no native transition. Usage: python -B script WORKSPACE."""
import collections as C, gzip, hashlib, itertools, json, pathlib, sys
W=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve(); A=W/'audit_recomp'; D=W/'audit_v3'; M=W/'audit_v2'; P=W/'audit_increment'; F=W/'audit_v20'
S='science/Q-GAP13-5_UH2_CONTINUOUS'; sha=lambda x:hashlib.sha256(x).hexdigest(); canon=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
files={'analyze_uh2_origin200_conflict_recomposition.py':'4779842c518ae0a465996eaa961022c7badeff30bdc90397a16dcac52a709b21','a_uh2_origin200_conflict_recomposition_result.json':'d138adb5d834c475d61a766d19e6b6d560fc4ea589fb250a0c40508087dde025','analyze_uh2_origin200_v20_40001_supply_organization_v3.py':'f1381b3f21d7e44e6c36445009c78fac4f6b6b53614a71ef95055da09a6a06bd','a_uh2_origin200_v20_40001_supply_organization_v3_result.json':'f5aa37dcdfa4fc4d0c5000e80e1ee0e08b9b50186bdc3cb301dc1e66a771a140','UH2_ORIGIN200_MINIMAL_COMPOSITION_REQUIREMENTS_V1.json':'5c5727a4654ee624015a848577c31372d0f8bdb595d2bd2ea12253c11bf8f48a'}
for name,h in files.items():assert sha((A/name).read_bytes())==h
R=json.loads((A/list(files)[1]).read_bytes());V3=json.loads((A/list(files)[3]).read_bytes());Q=json.loads((A/list(files)[4]).read_bytes()); old=json.loads((D/list(files)[3]).read_bytes());v2=M/S/'a_uh2_origin200_v20_40001_cell_causality_v2_result.json';assert sha(v2.read_bytes())=='ceea29cecdeb0d6882d3762ffcdd9cc938dddf7d090460978ad13fe43915ff67';V=json.loads(v2.read_bytes())
# Verify interface exactness, not just counts.
s=V3['supply_provenance']; ss=s['same_value_firstfill_trace']; assert ss==[x for x in s['all_firstfill_trace'] if not x['latest_supply_effective']] and len(ss)==21 and len(s['all_firstfill_trace'])==60
old['supply_provenance']['same_value_firstfill_trace']=ss
assert old==V3, 'unexpected scientific change to v3 result'
assert len({x['effective_origin_step'] for x in ss if x['effective_origin_step']})==10 and len({x['effective_origin_step'] for x in s['all_firstfill_trace']})==29
assert len(Q['requirements'])==7
seal=json.loads((M/'independent_v2_result.json').read_bytes())['seal_chain'];assert seal[-1]['head']=='88340703cfdc635b09f78e8ef423255d12d26f787bdce74e4eff863d411fee49'
sys.path.insert(0,str(F/'bases/U1-R/src'));from u1r import state as st, relations as rel, unified_history_v2 as uh
from u1r.unified_basis_v1 import _prepare_composition, _compose_ub1
from u1r.combination_v1 import _latent_history
native=[]
def guard(fr,event,arg):
 if event=='call' and '/u1r/' in fr.f_code.co_filename and (fr.f_code.co_name.startswith(('step','advance','evolve','_evolve','prepare')) or fr.f_code.co_name in ('_successor','physical','_physical')):
  native.append(fr.f_code.co_name);raise RuntimeError('native forbidden')
def obj(d,f):
 b=b''
 for h in f['chunks']:
  z=next(p for x in (A,D,M,P,F) if (p:=x/'data'/d/'objects'/h).is_file()).read_bytes();assert sha(z)==h;b+=z
 if not f['path'].endswith('.gz'):b=gzip.decompress(b)
 assert len(b)==f['size'] and sha(b)==f['sha'];return b
segs={}
def event(t):
 n=(t-1)//128+1;d=f'segment_{n:05}'
 if d not in segs:
  m=json.loads((M/'data'/d/'manifest.json').read_bytes());fs={f['path']:f for f in m['files']};raw=obj(d,fs[d+'/CLOSE.json']);cl=json.loads(raw);assert sha(raw)==m['anchor']==seal[n-1]['head'] and canon(cl)==raw;segs[d]=(fs,cl)
 fs,cl=segs[d];nm=f'event_{t:05}.json.gz';gz=obj(d,fs[d+'/'+nm]);raw=gzip.decompress(gz);assert sha(gz)==cl['files'][nm]['sha256'] and sha(raw)==cl['files'][nm]['raw_sha256'];e=json.loads(raw);assert e['tick']==t-1;return e
def ri(r):return dict(actor=r.actor,address=r.address,kind=r.kind,word=r.word,reads=r.reads,writes=r.writes)
def rid(r):return (r.actor,r.address)
def brief(r):return dict(actor=r.actor,address=r.address,kind=r.kind,word=r.word,writes=r.writes)
def diff(x,y):return [[j,k,v,w] for j,(r,s) in enumerate(zip(x,y)) for k,(v,w) in enumerate(zip(r,s)) if v!=w]
def snapshot(X,H,dm,el,t):
 # Use real frozen UH2 composition and latent-history helpers, not A's simplified set-union.
 _,nonmat,nontern,invalid,rej,part,pv,mat,look,cc=_prepare_composition(X,el)
 Y,attempt,commit,_,_,_,_,_,status=_compose_ub1(X,part,pv,mat,look,t)
 clear=set().union(*(uh._effective_reads(r)&dm.keys() for r in commit)) if commit else set()
 HH,ret=_latent_history(H,X,dm,clear)
 return Y,tuple(commit),tuple(sorted(set(nonmat)|set(nontern)|set(invalid))),status,HH,ret,clear,cc
steps=set()
for k in ('change_writer_census','supply_step_groups','hole_pre_p0_events','inactive_child_write_offers'):steps.update(x['step'] for x in V['child'][k])
steps.update(x['step'] for x in V['firstfill_relations'])
for k in ('pointer_rejected_events','supply_rejected_events'):steps.update(x['step'] for x in V['p0']['upstream_control_competition'][k])
assert sorted(steps)==R['validation']['event_steps'] and len(steps)==270
Aconf={x['step']:x for x in R['minimal_conflict_resolution']['events']}; total=C.Counter(); single=C.Counter(); hist=C.Counter(); mini=C.Counter(); combo=C.Counter(); side=[]; witnesses=[]; choice_side=[]
sys.setprofile(guard)
try:
 for t in sorted(steps):
  e=event(t);X=tuple(map(tuple,e['pre_rel']));H=tuple(map(tuple,e['history_before']));tick=t-1
  active=tuple(j for j,r in enumerate(X) if r[st.S] in (2,3));occ=tuple(j for j,r in enumerate(X) if r[st.S]);rels=tuple(r for j in active for k in range(0,92,4) if (r:=rel.derive(X,j,k,tick,occ,active)) is not None)
  assert canon([ri(r) for r in rels])==canon(e['offered'])
  dm={(j,k):(v,w) for j,k,v,w in diff(H,X)};eff={r:uh._effective_reads(r) for r in rels};cost={r:1+len(eff[r]) for r in rels};el=tuple(r for r in rels if r.writes and eff[r]&dm.keys())
  assert canon([[r.actor,r.address,[[k,*dm[k]] for k in sorted(eff[r]&dm.keys())],bool(r.writes and eff[r]&dm.keys())] for r in rels])==canon(e['activation'])
  assert canon([ri(r) for r in el])==canon(e['activated'])
  Y,ac,cf,status,HH,ret,clear,cc=snapshot(X,H,dm,el,tick); aset=set(ac);assert status==e['status']=='COMMIT' and canon([ri(r) for r in ac])==canon(e['accepted'])
  assert canon(cf)==canon(e['conflict']) and canon(Y)==canon(e['image']['world']['base']['rows']) and canon(HH)==canon(e['history_after'])==canon(e['image']['world']['history'])
  assert canon(ret)==canon(e['latent_retained']) and canon(sorted(clear))==canon(e['latent_cleared'])
  assert canon([dict(actor=r.actor,address=r.address) for r in el if r not in aset])==canon(e['rejected_noncomposable_conflict'])
  assert sum(cost.values())==e['compare_cost'] and cc==e['composition_cost_charged']==0
  charged=e['base_cost']+e['history_fixed_cost']+e['latent_retention_cost']+sum(cost.values())+cc
  assert charged==e['charged_cost'] and e['image']['world']['base']['credit']==st.GRANT-charged
  total.update(events=1,offered=len(rels),eligible=len(el),accepted=len(ac),rejected=len(el)-len(ac))
  sc=C.Counter()
  for r in rels:
   if r not in el: cat='inactive';Y2,ac2,cf2,st2,HH2,ret2,clear2,cc2=Y,ac,cf,status,HH,ret,clear,cc
   else:
    Y2,ac2,cf2,st2,HH2,ret2,clear2,cc2=snapshot(X,H,dm,tuple(x for x in el if x!=r),tick)
    cat='accepted' if r in aset else 'rejected'
   ar=set(ac2); added=len(ar-aset); removed=len(aset-ar); row=Y2!=Y; hc=HH2!=HH
   single[cat]+=1;single['added']+=added;single['removed']+=removed
   single['noncommit']+=st2!='COMMIT'
   if cat=='accepted':single['accepted_rows_changed' if row else 'accepted_rows_equal']+=1
   if cat=='rejected':
    single['rejected_relief' if added else 'rejected_still_blocked']+=1
    if added and row:single['rejected_relief_rows_changed']+=1
   if hc:hist[cat+'_history_changed']+=1
   if hc and not row:
    hist[cat+'_rows_equal_history_changed']+=1
    if len(witnesses)<12:witnesses.append(dict(step=t,removed=brief(r),category=cat,history_diff=diff(HH,HH2),row_diff=diff(Y,Y2)))
   if not row and not hc:hist[cat+'_rows_and_history_equal']+=1
   # If removal happens only after offered comparisons, compare already paid. Dropping offer before compare is a separate hypothetical; credit changes in that case.
   assert charged+cc2-cc<=st.GRANT
   sc[cat+('_rows_changed' if row else '_rows_equal')+('_history_changed' if hc else '_history_equal')]+=1
  side.append(dict(step=t,counts=sc,charged=charged))
  if not cf:continue
  combo[','.join(f'{j}:{k}' for j,k in cf)]+=1
  assert all(k in ((0,st.P0),(0,st.R0)) for k in cf)
  groups={k:C.Counter(v for r in el for key,v in r.writes if key==k) for k in cf}
  ce=Aconf[t];assert {f'{j}:{k}':{str(v):n for v,n in g.items()} for (j,k),g in groups.items()}==ce['value_group_sizes']
  options=[]
  # All conflicts are disjoint single-register writes on these snapshots; verify this explicitly, then exact minimum cardinality is sum(n-max n_v).
  assert all(len(r.writes)==1 for r in el if any(k in cf for k,v in r.writes))
  min_formula=sum(sum(g.values())-max(g.values()) for g in groups.values())
  for vv in itertools.product(*(sorted(groups[k]) for k in cf)):
   choose=dict(zip(cf,vv));lose=tuple(r for r in el if any(k in choose and choose[k]!=v for k,v in r.writes))
   left=tuple(r for r in el if r not in lose);Y2,ac2,cf2,st2,HH2,ret2,cle2,cc2=snapshot(X,H,dm,left,tick)
   assert not cf2 and st2=='COMMIT' and cc2==0
   ds=diff(Y,Y2);hs=diff(HH,HH2); child=any(j==1 and st.M<=k<st.BORN for j,k,*_ in ds)
   o=dict(chosen_values={f'{j}:{k}':v for (j,k),v in choose.items()},removed_count=len(lose),removed_compare_cost=sum(cost[r] for r in lose),removed_relations=[brief(r) for r in lose],accepted_count=len(ac2),accepted_added=len(set(ac2)-aset),accepted_removed=len(aset-set(ac2)),new_p0=Y2[0][st.P0],new_r0=Y2[0][st.R0],pre_p0=Y[0][st.P0],pre_r0=Y[0][st.R0],control_changes=[dict(field=[j,k],old=u,new=v) for j,k,u,v in ds if j==0 and k<9],cell_material_changes=[dict(slot=j,cell=k-st.M,old=u,new=v) for j,k,u,v in ds if st.M<=k<st.BORN],child_material_changed=child,state_changed=bool(ds),legal=True)
   options.append((o,hs,len(cle2-clear),len(clear-cle2)))
  assert len(options)==ce['choices_total'];mini['choices']+=len(options)
  n=min(o['removed_count'] for o,*_ in options);assert n==min_formula==ce['minimal_removed'];mins=[z for z in options if z[0]['removed_count']==n]
  assert len(mins)==ce['minimal_choices']; by={canon(x['chosen_values']):x for x in ce['minimal_outcomes']}
  for o,hs,newclear,lostclear in mins:
   assert canon(o)==canon(by[canon(o['chosen_values'])])
   mini['outcomes']+=1;mini['removed_across_alternatives']+=o['removed_count'];mini['hypothetical_compare_excluded_across_alternatives']+=o['removed_compare_cost'];mini['row_changed']+=o['state_changed'];mini['p0_changed']+=o['new_p0']!=o['pre_p0'];mini['r0_changed']+=o['new_r0']!=o['pre_r0'];mini['child_changed']+=o['child_material_changed'];mini['history_changed']+=bool(hs);mini['rows_equal_history_changed']+=not o['state_changed'] and bool(hs);mini['rows_and_history_equal']+=not o['state_changed'] and not hs
   choice_side.append(dict(step=t,choice=o['chosen_values'],removed=o['removed_count'],row_changed=o['state_changed'],history_diff=hs,additional_cleared=newclear,lost_cleared=lostclear,post_compare_cost=charged,hypothetical_pre_compare_cost=charged-o['removed_compare_cost']))
  mini['removed_one_per_event']+=n;mini['min_hypothetical_compare_one_per_event']+=min(o['removed_compare_cost'] for o,*_ in mins);mini['max_hypothetical_compare_one_per_event']+=max(o['removed_compare_cost'] for o,*_ in mins)
  mini['tied_events']+=len(mins)>1
finally:sys.setprofile(None)
B=R['single_relation_removal']; assert (total['offered'],total['eligible'],total['accepted'],total['rejected'])==(3999,3171,2152,1019)
assert (single['inactive'],single['accepted_rows_equal'],single['accepted_rows_changed'],single['rejected_relief'],single['rejected_relief_rows_changed'],single['rejected_still_blocked'],single['removed'],single['added'])==tuple(B[k] if k!='rejected_still' else B['categories']['rejected_removal_conflict_still_blocked'] for k in ('ineligible_single_removals','accepted_removal_state_unchanged_local_covered','accepted_removal_state_changed','rejected_removal_conflict_relieved','rejected_removal_conflict_relieved_state_changed','rejected_still','accepted_set_occurrences_removed','accepted_set_occurrences_added'))
assert (mini['choices'],mini['outcomes'],mini['row_changed'],mini['p0_changed'],mini['r0_changed'],mini['child_changed'],mini['removed_across_alternatives'],mini['hypothetical_compare_excluded_across_alternatives'])==(570,296,259,198,118,0,639,5950)
assert not native
print(json.dumps(dict(status='LIMITED_ACCEPTANCE_WITH_HISTORY_AND_COST_SCOPE_CORRECTIONS',reviewed='ef5a704d7bf4539cb3c303c75ea77c58b7fbacb8',production='430d3dad4ca6251c861843ed886789826e62d8ec',inputs_sha256=files,corrected_v3_same_value=21,corrected_v3_all=60,baseline=total,single=single,history=hist,conflict_combo=combo,minimal=mini,single_by_event=side,same_rows_changed_history_witnesses=witnesses,minimal_choices_with_history=choice_side,native_calls=native),sort_keys=True,indent=2))
