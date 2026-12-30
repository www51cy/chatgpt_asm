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
import importlib.util
N=W/'audit_mcl'
expected={'c_uh2_minimal_composition_law_v1.py':'6b12e9a6f7717c6fafcd6343051b3cc3dd7e86d47fd2efca60ba4b4a99e0b41a','c_uh2_minimal_composition_law_v1_result.json':'8e5249fde4bf0a2c1e4b640a2dcaaeed574ce83e58d60e58ed7cd38574bce5aa','UH2_MINIMAL_COMPOSITION_LAW_V1.md':'d3e2a2e87a53916ce95592fe88738737c4dc1a3b28d7fd4e817067229bceb918','UH2_ORIGIN200_MINIMAL_COMPOSITION_REQUIREMENTS_V1.json':'48512e8617a2c969777fdd38c6ef5ca516752eea4d85d1b6dca52599602e02c7','a_uh2_origin200_conflict_history_check_result.json':'336c83ba7742a09ad896fd4fecf6a32c9cb19dc44f441002c9212c03cf40f54d','analyze_uh2_origin200_conflict_history_check.py':'50e44416f2b45a31678889ecd092adab681398852295ae9d9782ab107a203cce'}
for p,h in expected.items():assert sha((N/p).read_bytes())==h
assert sha((A/'independent_conflict_result.json.gz').read_bytes())=='1c7f01ac90535d9cf89020dd239066e24657509fdc5b5564703ee1dbc20be86a'
DD=json.loads(gzip.decompress((A/'independent_conflict_result.json.gz').read_bytes())); Dchoices={(x['step'],canon(x['choice'])):x for x in DD['minimal_choices_with_history']}
B=json.loads((N/'c_uh2_minimal_composition_law_v1_result.json').read_bytes())
spec=importlib.util.spec_from_file_location('mcl_candidate',N/'c_uh2_minimal_composition_law_v1.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
for k,v in dict(st=st,rel=rel,uh=uh,_prepare_composition=_prepare_composition,_compose_ub1=_compose_ub1,_latent_history=_latent_history).items():setattr(mod,k,v)
def derive(t):
 e=event(t);X=tuple(map(tuple,e['pre_rel']));H=tuple(map(tuple,e['history_before']));d={(j,k):(v,w) for j,k,v,w in diff(H,X)}
 active=tuple(j for j,r in enumerate(X) if r[st.S] in (2,3));occ=tuple(j for j,r in enumerate(X) if r[st.S]);rels=[];gets={}
 for j in active:
  for k in range(0,92,4):
   aud={};r=rel.derive(X,j,k,t-1,occ,active,audit=aud)
   if r is not None:rels.append(r);gets[r]={key for key,v in aud['consumed']}
 rels=tuple(rels);el=tuple(r for r in rels if r.writes and uh._effective_reads(r)&d.keys())
 return e,X,H,d,rels,el,gets
def cost(r):return 1+len(uh._effective_reads(r))
rules=mod.RULES; counts={k:C.Counter() for k in rules}; base=C.Counter(); extras=C.Counter(); detail=[]; preserve=0; choice_map={}; history_score_work=C.Counter(); firstfill={f['step'] for f in V['firstfill_relations']}; supply={f['r0_supply_step'] for f in V['firstfill_relations']}
sys.setprofile(guard)
try:
 for t in sorted(steps):
  e,X,H,dm,rels,el,gets=derive(t);Y,ac,cf,status,HH,ret,clear,cc=snapshot(X,H,dm,el,t-1)
  assert canon([ri(r) for r in rels])==canon(e['offered']) and canon([ri(r) for r in el])==canon(e['activated'])
  assert canon([ri(r) for r in ac])==canon(e['accepted']) and canon(Y)==canon(e['image']['world']['base']['rows']) and canon(HH)==canon(e['history_after']) and canon(sorted(clear))==canon(e['latent_cleared']) and canon(ret)==canon(e['latent_retained']) and canon(cf)==canon(e['conflict'])
  compare=sum(map(cost,rels));raw=e['base_cost']+e['history_fixed_cost']+compare+e['latent_retention_cost'];assert raw==e['charged_cost'] and compare==e['compare_cost'] and cc==0 and status=='COMMIT'
  base.update(events=1,offered=len(rels),eligible=len(el),accepted=len(ac),conflicts=bool(cf),compare=compare,raw=raw)
  if not cf:
   z=mod.compose_candidate(X,H,el,t-1);assert (z['rows'],z['history_after'],z['history_cleared'],set(z['accepted']),z['composition_cost'],z['status'])==(Y,HH,clear,set(ac),0,'COMMIT');preserve+=1
   continue
  assert all(k in ((0,st.P0),(0,st.R0)) for k in cf)
  G={k:C.defaultdict(set) for k in cf}
  for r in el:
   for k,v in r.writes:
    if k in G:assert len(r.writes)==1;G[k][v].add(r)
  # Independent direct argmin over every value tuple, with history derived by frozen snapshot after filtering (not candidate implementation).
  opts=[]
  for vv in itertools.product(*(sorted(G[k]) for k in cf)):
   choose=dict(zip(cf,vv));lose={r for k in cf for v,rs in G[k].items() if v!=choose[k] for r in rs}
   Y2,ac2,cf2,st2,H2,ret2,clear2,cc2=snapshot(X,H,dm,tuple(r for r in el if r not in lose),t-1)
   assert not cf2 and st2=='COMMIT' and cc2==0
   opts.append((vv,lose,Y2,ac2,H2,ret2,clear2))
   history_score_work['effective_key_visits_per_tuple_model']+=sum(len(uh._effective_reads(r)) for r in ac2)
   history_score_work['accepted_relation_visits_per_tuple_model']+=len(ac2)
  ctrl=sum(4+2*len(G[k])+sum(map(len,G[k].values())) for k in cf)+len(opts)
  minimum=min(len(z[1]) for z in opts);extras['tied_events']+=sum(len(z[1])==minimum for z in opts)>1
  chosen_by={}
  for rule in rules:
   key=lambda z: (len(z[1]),-len(z[6]),z[0]) if rule==mod.RULE_PRIMARY else ((len(z[1]),z[0]) if rule==mod.RULE_SUPPORT_ONLY else (-len(z[6]),len(z[1]),z[0]))
   vv,lose,Y2,ac2,H2,ret2,clear2=min(opts,key=key);ch={f'{j}:{k}':v for (j,k),v in zip(cf,vv)}
   o=mod.compose_candidate(X,H,el,t-1,rule)
   assert o['chosen_values']==ch and o['rows']==Y2 and set(o['accepted'])==set(ac2) and o['history_after']==H2 and o['latent_retained']==ret2 and o['history_cleared']==clear2 and o['removed_conflict_writers']==len(lose) and o['control_arbitration_cost']==ctrl and o['status']=='COMMIT'
   c=counts[rule];req=raw+ctrl;assert req<=st.GRANT
   c.update(events=1,requested_cost_sum=req,control_arbitration_cost_sum=ctrl,composition_cost_sum=ctrl,row_changed=Y2!=Y,history_changed=H2!=HH,clear_changed=clear2!=clear,additional_cleared=len(clear2-clear),lost_cleared=len(clear-clear2),accepted_added=len(set(ac2)-set(ac)),accepted_removed=len(set(ac)-set(ac2)),child_material_changed=any(j==1 and st.M<=k<st.BORN for j,k,*_ in diff(Y,Y2)),p0_changed=Y2[0][st.P0]!=Y[0][st.P0],r0_changed=Y2[0][st.R0]!=Y[0][st.R0],row_same_history_changed=Y2==Y and H2!=HH,row_and_history_same=Y2==Y and H2==HH,removed_one_per_event=len(lose),rows_changed_from_pre=Y2!=X)
   c['max_requested_cost']=max(c['max_requested_cost'],req);c['max_remaining_credit']=max(c['max_remaining_credit'],st.GRANT-req)
   chosen_by[rule]=(ch,clear2,H2)
   if rule==mod.RULE_HISTORY_FIRST:extras['history_first_nonminimal']+=len(lose)>minimum
   if rule==mod.RULE_PRIMARY:
    sd=Dchoices[t,canon(ch)];assert sd['removed']==len(lose) and sd['history_diff']==diff(HH,H2) and sd['additional_cleared']==len(clear2-clear) and sd['lost_cleared']==len(clear-clear2)
    new=clear2-clear;newrs=set(ac2)-set(ac);realget=set().union(*(gets[r] for r in newrs));material_new={k for k in new if st.M<=k[1]<st.BORN};actual_history={(j,k) for j,k,*_ in diff(HH,H2)}
    extras.update(new_clears_actual_get=len(new&realget),new_clears_effective_only=len(new-realget),new_clears_material=len(material_new),new_clears_nonmaterial=len(new-material_new),new_clears_change_H=len(new&actual_history),new_clears_change_H_actual_get=len(new&actual_history&realget),new_clears_change_H_effective_only=len((new&actual_history)-realget))
    choice_map[t]=dict(step=t,choice=ch,added=[list(rid(r)) for r in sorted(newrs,key=rid)],additional_cleared=sorted(new),actual_GET_clears=sorted(new&realget),effective_only_clears=sorted(new-realget),history_diff=diff(HH,H2),row_diff=diff(Y,Y2),cost=ctrl)
  a,b,c=chosen_by[rules[0]],chosen_by[rules[1]],chosen_by[rules[2]];extras['primary_vs_support_different']+=a[0]!=b[0]
  if a[0]!=b[0]:
   da=len(diff(HH,a[2]));db=len(diff(HH,b[2]));extras['tie_history_actual_H_less']+=da<db;extras['tie_history_actual_H_equal']+=da==db;extras['tie_history_actual_H_more']+=da>db
 # exact claimed fixtures, including provenance/eligibility and duplicate relation id assessment
 e,X,H,dm,rels,el,gets=derive(1);fx=(rel.Rel(0,8,(0,0,0,0),'WRITE',(),(((0,9),0),)),rel.Rel(1,8,(0,0,0,0),'WRITE',(),(((0,9),2),)))
 f=snapshot(X,H,dm,fx,0);o=mod.compose_candidate(X,H,fx,0);assert o['rows']==f[0] and o['rows'][0][9]==2 and o['material_composition_cost']==8 and o['control_arbitration_cost']==0 and o['status']=='COMMIT'
 combined=mod.compose_candidate(X,H,el+fx,0);assert combined['material_lookups'] and combined['control_detail'] and combined['status']=='COMMIT'
 # independent pair with disjoint synthetic IDs to see whether mechanism coexistence survives collision removal
 distinct=tuple(rel.Rel(2,k,r.word,r.kind,r.reads,r.writes) for k,r in zip((0,4),fx))
 distinct_o=mod.compose_candidate(X,H,el+distinct,0)
 # actual provenance test: synthetic writers intentionally not derived; record identity collisions and actor occupancy
 fixture=dict(material_table=o['material_lookups'],combined_cost=combined['composition_cost'],combined_choice=combined['chosen_values'],synthetic_not_offered=sum(r not in rels for r in fx),synthetic_actor_nonlive=[r.actor for r in fx if X[r.actor][st.S]!=2],duplicate_ids=[list(k) for k,v in C.Counter(rid(r) for r in el+fx).items() if v>1],distinct_synthetic_ids_combined_status=distinct_o['status'],distinct_synthetic_material_lookups=len(distinct_o['material_lookups']))
 # Independently exercise declared fallback with synthetic low-level inputs on same archived X.
 def syn(address, writes):return rel.Rel(0,address,(0,0,0,0),'TEST',(),tuple(writes))
 fallback=[]
 for label,rs in [
  ('other_nonmaterial_S',(syn(0,[((0,st.S),2)]),syn(4,[((0,st.S),3)]))),
  ('multi_key_P0_writer',(syn(0,[((0,st.P0),1),((0,9),0)]),syn(4,[((0,st.P0),2)]))),
  ('mixed_P0_and_other_S',(syn(0,[((0,st.P0),1)]),syn(4,[((0,st.P0),2)]),syn(8,[((0,st.S),2)]),syn(12,[((0,st.S),3)]))),
 ]:
  fr=snapshot(X,H,dm,rs,0);c=mod.compose_candidate(X,H,rs,0)
  if label!='mixed_P0_and_other_S': assert c['rows']==fr[0] and c['history_after']==fr[4] and set(c['accepted'])==set(fr[1]) and not c['resolved_fields'] and c['control_arbitration_cost']==0
  else: assert c['resolved_fields']==((0,st.P0),) and c['fallback_nonmaterial']==((0,st.S),) and c['rows'][0][st.P0]==1 and c['rows'][0][st.S]==fr[0][0][st.S]
  c_rev=mod.compose_candidate(X,H,tuple(reversed(rs)),0); assert c_rev['rows']==c['rows'] and c_rev['chosen_values']==c['chosen_values'] and c_rev['history_after']==c['history_after']
  fallback.append(dict(name=label,chosen=c['chosen_values'],fallback=c['fallback_nonmaterial'],status=c['status'],reverse_invariant=True))
 fixture['fallback_synthetic']=fallback

finally:sys.setprofile(None)
assert not native and preserve==79 and base['events']==270
for rule in rules:
 ref=B['candidate_primary']['conflict_events'] if rule==mod.RULE_PRIMARY else B['ablations'][rule]
 # Counters in submitted JSON include only fields touched by C; zero values also checked.
 assert all(counts[rule][k]==v for k,v in ref.items()), (rule,counts[rule],ref)
assert extras['tied_events']==83 and extras['primary_vs_support_different']==38 and extras['history_first_nonminimal']==28
assert len(choice_map)==191
print(json.dumps(dict(status='LIMITED_ACCEPTANCE_MCL1_FIXED_FIXTURE_ONLY',reviewed='53e7442c65fb9c126f23e2cf76a39dba8fe0133c',production='430d3dad4ca6251c861843ed886789826e62d8ec',hashes=expected,base=base,nonconflict_preserved=preserve,rules=counts,extra=extras,history_score_work=history_score_work,fixture=fixture,choices=list(choice_map.values()),native_calls=native),sort_keys=True,indent=2))
