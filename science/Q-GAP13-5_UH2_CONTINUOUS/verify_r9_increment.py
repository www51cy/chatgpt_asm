"""D targeted R9 checks, zero native. Requires sparse archive independently authenticated by materialize.py."""
import collections as co, gzip, hashlib, importlib.util, json, pathlib, sys, tempfile
W=pathlib.Path('.').resolve();A=W/'audit_r9';arc=A/'verified_archive';mod=A/'replay_repo/science/Q-GAP13-5_UH2_CONTINUOUS';sys.path.insert(0,str(mod))
import c_uh2_mcl1_r9_core as C
assert C.sha(pathlib.Path(C.__file__).read_bytes())=='5a3d5124d8aec030f51e4e53f751b0809e22e0b51ee820a51228245073ab9e29'
C.install_guard()
spec=importlib.util.spec_from_file_location('ref',mod/'c_uh2_minimal_composition_law_v1.py');ref=importlib.util.module_from_spec(spec);spec.loader.exec_module(ref)
for k in ('st','rel','uh','_prepare_composition','_compose_ub1','_latent_history'):setattr(ref,k,getattr(C,k))
st=C.st; rel=C.rel
def event(t):return C.load_event(t,arc)
def setup(e):
 X=tuple(map(tuple,e['pre_rel']));H=tuple(map(tuple,e['history_before']));t=e['tick'];active=tuple(j for j,r in enumerate(X) if r[st.S] in (2,3));occ=tuple(j for j,r in enumerate(X) if r[st.S]);rs=tuple(r for j in active for k in range(0,92,4) if (r:=rel.derive(X,j,k,t,occ,active)) is not None)
 d=sorted((j,k) for j,k,_,_ in C.diff(H,X));di={k:i for i,k in enumerate(d)}
 es={r:C.uh._effective_reads(r) for r in rs};m={r:sum(1<<di[k] for k in v if k in di) for r,v in es.items()};el=tuple(r for r in rs if r.writes and m[r])
 return X,H,t,rs,d,es,m,el
choices=json.load(open(W/'audit_mcl/independent_mcl1_result.json'))['choices'];work=co.Counter();peak={};match=0
for d0 in choices:
 e=event(d0['step']);X,H,t,rs,d,es,m,el=setup(e)
 o=C.compose_optimized_full(X,H,el,t,m);r=ref.compose_candidate(X,H,el,t,ref.RULE_PRIMARY)
 assert o['rows']==r['rows'] and tuple(sorted((a.actor,a.address) for a in o['accepted']))==r['accepted_ids'] and o['cleared']==r['history_cleared'] and o['composition_cost']==r['composition_cost'] and o['chosen_values']==d0['choice'] and o['status']==r['status']
 match+=1;work.update(offered=len(rs),eligible=len(el),eff_returned=sum(map(len,es.values())),mask_bit_set=sum(v.bit_count() for v in m.values()))
 vals={'eligible_D':len(el)*len(d),'offered_D':len(rs)*len(d),'actual_all_mask_bitlength':sum(v.bit_length() for v in m.values()),'offered_eff_cardinalities':sum(map(len,es.values()))}
 for k,v in vals.items():
  if k not in peak or v>peak[k]['value']:peak[k]={'value':v,'step':d0['step'],'O':len(rs),'N':len(el),'D':len(d)}
print('work',work,peak,flush=True)
# 60 archived first fills: inspect all actual target fields independently of post-hoc metric sums.
v=json.load(open(W/'audit_v2/science/Q-GAP13-5_UH2_CONTINUOUS/a_uh2_origin200_v20_40001_cell_causality_v2_result.json'))
print('firstfill example',v['firstfill_relations'][0],flush=True)
ff=[]
for item in v['firstfill_relations']:
 step=item['step'];e=event(step);X,H,t,rs,d,es,m,el=setup(e);o=C.compose_optimized_full(X,H,el,t,m)
 Y=tuple(map(tuple,e['image']['world']['base']['rows']));filled=[k for k in range(st.M,st.BORN) if X[1][k]==3 and Y[1][k] in (0,1,2)]
 for k in filled:
  ff.append((step,k,Y[1][k],o['rows'][1][k]))
ff=sorted(set(ff));assert len(ff)==60 and all(x[2]==x[3] for x in ff)
# Low-level synthetic material+control compatibility (same prior fixed fixture, not reachable provenance).
X,H,t,rs,d,es,m,el=setup(event(1));di={k:i for i,k in enumerate(d)}
synthetic=(rel.Rel(0,8,(0,0,0,0),'WRITE',(),(((0,9),0),)),rel.Rel(1,8,(0,0,0,0),'WRITE',(),(((0,9),2),)))
material=[]
for rr in (synthetic,el+synthetic):
 mm={r:sum(1<<di[k] for k in C.uh._effective_reads(r) if k in di) for r in rr};o=C.compose_optimized_full(X,H,rr,t,mm);r=ref.compose_candidate(X,H,rr,t,ref.RULE_PRIMARY)
 assert o['rows']==r['rows'] and o['cleared']==r['history_cleared'] and o['composition_cost']==r['composition_cost'] and o['status']=='COMMIT' and o['rows'][0][9]==2
 material.append({'case':'material+control' if len(rr)>2 else 'material','cost':o['composition_cost'],'value':o['rows'][0][9]})
# Full model lifecycle reject, not only helper.
p=C.state_from_event_post(event(98));n,i=C.model_step(p,'mcl1_optimized');g=i['raw_total']-1
try:
 n2,i2=C.model_step(p,'mcl1_optimized',grant_override=g,test_mode=True)
 reset=[j for j in range(st.C) if p['history'][j][st.S]==3 and i2['X'][j][st.S]==2]
 life={'status':i2['status'],'grant':g,'reset':reset,'cleared':i2['cleared'],'H_row_equals_X':all(n2['history'][j]==i2['X'][j] for j in reset),'rows_equal_X':n2['rows']==i2['X']};assert reset and life['H_row_equals_X'] and life['status']=='CREDIT_REJECT'
except Exception as ex:life={'error':str(ex),'raw':i['raw_total'],'base':i['base_cost']};raise
# Source proof negative: alter one valid input token in local copy, recompute self-contained gz/CLOSE hashes. Never modify authentic archive.
e=event(1);old=e['image']['world']['base']['tape'][-1];e['image']['world']['base']['tape'][-1]=0 if old!=0 else 1
nm='event_00001.json.gz';d='segment_00001'
with tempfile.TemporaryDirectory() as tmp:
 pth=pathlib.Path(tmp)/d;pth.mkdir();raw=C.canon(e);z=gzip.compress(raw,mtime=0);(pth/nm).write_bytes(z)
 close=json.loads((arc/d/'CLOSE.json').read_bytes());orig=C.sha(C.canon(close));close['files'][nm].update(bytes=len(z),sha256=C.sha(z),raw_sha256=C.sha(raw));(pth/'CLOSE.json').write_bytes(C.canon(close))
 x=C.state_from_event_post(C.load_event(1,tmp))
 origin={'accepted_forged_local_evidence':x['tape'][-1]!=old,'authentic_close_sha':orig,'forged_close_sha':C.sha(C.canon(close))}
# Measure real tape validation visits in one model call.
p=C.state_from_event_post(event(692));orig=st.valid_token;kcnt=[0]
def track(v):kcnt[0]+=1;return orig(v)
st.valid_token=track
try:n,i=C.model_step(p,'mcl1_optimized',work={})
finally:st.valid_token=orig
tape={'length':len(p['tape']),'valid_token_calls':kcnt[0]}
# Actual causal lineage and intervention mechanism for 24402 f9.
q=json.load(open(A/'c_uh2_mcl1_r9_functional_causal_result.json'));prior=[];sup=co.Counter()
for x in q['targets']:
 for b in ('F','C'):
  for w in x['writers'][b]:
   keys=[a[0] for a in w['supply_sources_equal_value']];sup['write_occurrences']+=1;sup['equal_candidates']+=len(keys);sup['multiple_equal_candidates']+=len(keys)>1;sup['R0_actual']+=[w['relation'][0],st.R0] in keys
  for z in x['post_prior_write_consumers'][b]:
   s=x['fixture_step']+z['value_origin_step'];ws=[w for w in x['writers'][b] if w['step']==s]
   ch=any(w['pre_value']!=w['post_value'] for w in ws)
   prior.append({'fixture':x['fixture_step'],'key':x['key'],'branch':b,'consumer_step':z['step'],'relation':z['relation'],'prior_write_step':s,'prior_write_changed_value':ch,'accepted':z['accepted']})
# Four X/H combinations at same frozen post-state; distinguish target value from history-mediated activation.
e=event(24402);f=C.state_from_event_post(e);c,*_=C.candidate_post_state_from_event(e);f,fi=C.model_step(f,'frozen');c,ci=C.model_step(c,'mcl1_optimized')
def replace(s,field,value):
 r=[list(x) for x in s[field]];r[1][9]=value;return dict(s,**{field:tuple(map(tuple,r))})
variants=[]
for xv in (f['rows'][1][9],c['rows'][1][9]):
 for hv in sorted(set([f['history'][1][9],xv,c['history'][1][9],f['rows'][1][9],c['rows'][1][9]])):
  s=replace(replace(f,'rows',xv),'history',hv)
  ns,ii=C.model_step(s,'frozen')
  variants.append({'X':xv,'H':hv,'accepted_ids':[[r.actor,r.address] for r in ii['accepted_obj']],'eligible_ids':[[r.actor,r.address] for r in ii['eligible_obj']],'child_f9_out':ns['rows'][1][9],'child_f10_out':ns['rows'][1][10],'material_changes':ii['metrics']['material_cells_changed'],'cleared_target':[1,9] in [list(k) for k in ii['cleared']]})
out={'native':C.NATIVE_GUARD,'accepted_equivalence':match,'work':dict(work),'storage_peaks':peak,'historical_firstfill_local':ff,'material_fixture':material,'lifecycle_actual_model':life,'origin_negative':origin,'tape_validation':tape,'prior_write_consumers':prior,'supply_equal_match_stats':dict(sup),'24402_f9_XH_variants':variants}
assert not C.NATIVE_GUARD
(A/'d_r9_increment_result.json').write_bytes(C.canon(out));print(json.dumps(out,ensure_ascii=False)[:18000],flush=True)
