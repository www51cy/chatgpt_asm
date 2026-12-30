"""D R18: exact pair ablation, formula-derived single relation fusion counterexample,
full regression scope and next consumer check; fixed fixtures only, no native."""
import sys,pathlib,json,collections,itertools,hashlib
W=pathlib.Path('.').resolve(); A=W/'audit_r19';sys.path.insert(0,str(A/'replay_repo/science/Q-GAP13-5_UH2_CONTINUOUS'))
import c_uh2_r18_dual_role_conflict_composition as P
C=P.C;R=P.R;st=C.st;arc=W/'audit_r9/verified_archive'
C.ARCHIVE_DEFAULT=arc
d=json.loads((A/'replay_repo/science/Q-GAP13-5_UH2_CONTINUOUS/c_uh2_r18_dual_role_conflict_composition_result.json').read_bytes())
ff=json.loads((W/'audit_r9/d_r9_increment_result.json').read_bytes())['historical_firstfill_local']
# cross-authenticate actual source events against prior production root/head
src=(W/'audit_recomp/verify_conflict_increment.py').read_text().split('sys.setprofile(guard)\ntry:')[0].replace('(A,D,M,P,F)','(A,D,M,P,F,W/"audit_r8v",W/"audit_r9")')
ns={'__name__':'__audit_archive__'};exec(src,ns)
events={}
for f in sorted(set(P.FIXTURES)|{x[0] for x in ff}):
 e=C.load_event(f,arc);assert C.canon(e)==C.canon(ns['event'](f));events[f]=e
C.install_guard()
# Independent frozen table index formula, not result lookup.
idx={(0,1):0,(0,2):1,(1,2):2}
def formula(w,b,X,u):
 a=(w[0]+2*w[1]+1)%3; bb=(2*w[2]+w[3]+2)%3
 if bb==a:bb=(bb+1)%3
 t=(b+2*sum(v*3**i for i,v in enumerate(w))+13)%92
 k=(u,st.M+t); tab=tuple(X[u][st.M+4*(t//4):st.M+4*(t//4)+4]);j=tab[idx[tuple(sorted((a,bb)))]]
 return k,a,bb,j,tab
def test(s,e,typ):
 u=e.get('u',1);b=e.get('b',e.get('off'));w=tuple(e['word'])
 n,i,pre=P.model_step(s);base,H,t,X,active,occ,br,bg,bc=pre
 k,a,bb,j,tab=formula(w,b,X,u);assert j==e['joint'] and k[1]==st.M+e['t']
 tokens=i['token_relations'];pair=[r for r in tokens if r.actor==u and r.address==st.M+b and r.word==w]
 assert len(pair)==2 and pair[0].reads==pair[1].reads and R.uh._effective_reads(pair[0])==R.uh._effective_reads(pair[1]) and all(r in i['accepted_obj'] for r in pair)
 assert {v for r in pair for _,v in r.writes}=={a,bb}
 rem=tuple(r for r in tokens if r not in pair)
 bothdrop=P.compose(X,H,t,br,bg,bc,rem,[])
 ra=P.compose(X,H,t,br,bg,bc,rem+(pair[0],),[])
 rb=P.compose(X,H,t,br,bg,bc,rem+(pair[1],),[])
 # Alternative one word -> one relation, table index determined by word,
 # explicit reads of table window; no fixture target/result preselection.
 reads=dict(pair[0].reads)
 for o,val in enumerate(tab):reads[(u,st.M+4*(e['t']//4)+o)]=val
 fused=R.make_rel(u,st.M+b,w,'DRC_FUSED',reads,{k:j})
 fr=P.compose(X,H,t,br,bg,bc,rem+(fused,),[])
 rowmatch=fr['rows_out']==i['rows_out'];hmatch=fr['history_out']==i['history_out'];clear=fr['cleared']==i['cleared']
 assert all(z['status']=='COMMIT' for z in (bothdrop,ra,rb,fr))
 # actual table lookup influences source index, not merely requested raw relations.
 return {'type':typ,'fixture':e.get('fixture'),'branch':e.get('branch'),'k':e.get('k'),'word':list(w),'b':b,'target':list(k),'table':list(tab),'raw':[a,bb],'joint':j,'old':X[k[0]][k[1]],'both_removed':bothdrop['rows_out'][k[0]][k[1]],'single_outputs':[ra['rows_out'][k[0]][k[1]],rb['rows_out'][k[0]][k[1]]],'fused_accepted':fused in fr['accepted_obj'],'fused_target':fr['rows_out'][k[0]][k[1]],'fused_rows_equal':rowmatch,'fused_H_equal':hmatch,'fused_clear_equal':clear,'cost':[i['charged_cost'],fr['charged_cost']]}
records=[]; nexts=[]; counted=collections.Counter()
for f in P.FIXTURES:
 for branch in ('F','C'):
  s=P.candidate_start(f,branch,arc)
  for off in range(1,5):
   n,i,_=P.model_step(s);cl=P.clean_events_in_res(i)
   counted.update(steps=1,offered=len(i['token_relations']),accepted=len(i['accepted_token_obj']),clean=len(cl))
   for e in cl:
    e.update(fixture=f,branch=branch,k=off)
    records.append(test(s,e,'archive_fixture'))
    nn,ni,_=P.model_step(n)
    k=tuple(e['target_key']);hits=[r for r in ni['accepted_obj'] if k in ni['gets'][r]]
    tab_reads=[r for r in ni['accepted_obj'] if k in R.uh._effective_reads(r) and k not in ni['gets'][r]]
    nexts.append({'fixture':f,'branch':branch,'k':off,'b':e['b'],'target':list(k),'prior_output':e['joint'],'next_pre_value':ni['X'][k[0]][k[1]],'next_value':nn['rows'][k[0]][k[1]],'next_actual_declared_read_count':len(hits),'next_base_declared_read_count':sum(r.kind not in ('DRC_A','DRC_B') for r in hits),'next_effective_only_count':len(tab_reads),'next_target_writers':sum(any(kk==k for kk,v in r.writes) for r in ni['accepted_obj'])})
   s=n
assert dict(counted)=={'steps':72,'offered':844,'accepted':338,'clean':11}
print('fixture',dict(counted),flush=True)
P._WORKER_BASE=P.candidate_start(5448,'C',arc)
# Independent enumeration on the three published target windows. Test formulas on
# all 237 valid source/window cases, and fused relation on every clean occurrence.
grid=collections.Counter()
for pat in ((0,1,2,0),(2,0,1,2),(1,2,0,1)):
 for code in range(81):
  w=tuple(code//3**i%3 for i in range(4));t=(16+2*code+13)%92
  if t//4*4==16:continue
  s,_,_=P.isolated_state(w,16,pat);n,i,_=P.model_step(s);k,a,b,j,tab=formula(w,16,i['X'],1)
  pair=[r for r in i['accepted_token_obj'] if r.actor==1 and r.address==st.M+16 and r.word==w]
  assert len(pair)==2;actual=n['rows'][k[0]][k[1]]
  wr=[r for r in i['accepted_obj'] if k in dict(r.writes)]
  clean=len(wr)==2 and actual not in (a,b,i['X'][k[0]][k[1]])
  grid.update(tested=1,formula_output_match=actual==j,clean=clean)
  if clean:records.append(test(s,dict(word=w,off=16,t=t,joint=j),'synthetic_grid'))
print('grid',dict(grid),flush=True)
# Compare complete historical regression outputs, base accepted and write results.
reg=[]
for step,field,expected,_ in ff:
 e=events[step];X=tuple(map(tuple,e['pre_rel']));H=tuple(map(tuple,e['history_before']));t=e['tick']
 active=tuple(j for j,r in enumerate(X) if r[st.S] in (2,3));occ=tuple(j for j,r in enumerate(X) if r[st.S]);br=[];bg={}
 for j in active:
  for k in range(0,92,4):
   au={};r=C.rel.derive(X,j,k,t,occ,active,audit=au)
   if r is not None:br.append(r);bg[r]={tuple(k) for k,v in au['consumed']}
 bc=C.resources.work_cost(active,occ,e['token'],range(0,92,4))
 f=P.compose(X,H,t,br,bg,bc,(),[]);tokens,dt=P.build_tokens(X,H);c=P.compose(X,H,t,br,bg,bc,tokens,dt)
 assert f['rows_out']==C.state_from_event_post(e)['rows'] and f['history_out']==C.state_from_event_post(e)['history']
 assert f['rows_out'][1][field]==c['rows_out'][1][field]==expected
 fr=set(f['accepted_obj']);cr=set(c['accepted_obj'])-set(c['token_relations'])
 def wr(z,rels):return {(k,v,z['rows_out'][k[0]][k[1]]) for r in rels for k,v in r.writes}
 reg.append({'step':step,'field':field,'mat_diff':[x for x in C.diff(f['rows_out'],c['rows_out']) if st.M<=x[1]<st.BORN],'H_diff':C.diff(f['history_out'],c['history_out']),'base_relations_equal':fr==cr,'base_outputs_equal':wr(f,fr)==wr(c,cr)})
# Parse perturbation novelty separating new word identity from changed old/output of old identity.
baseline=collections.defaultdict(set)
for e in d['summary']['fixture_clean_events']:baseline[e['fixture'],e['branch'],e['k']].add((e['u'],e['b'],tuple(e['word']),e['t']))
nov=collections.Counter()
for e in d['fixture_word_perturb_records']:
 for t in e['tests']:
  for x in t['novel_clean_composites']:
   key=(x['u'],x['b'],tuple(x['word']),x['t'])
   nov['novel_clean_occurrences']+=1;nov['already_clean_identity']+=key in baseline[e['fixture'],e['branch'],e['k']]
   nov['new_clean_identity']+=key not in baseline[e['fixture'],e['branch'],e['k']]
assert not C.NATIVE_GUARD
out=dict(authenticated_events=sorted(events),fixture=dict(counted),grid=dict(grid),test_records=records,next_consumer=nexts,regression=reg,novelty=dict(nov),native_calls=[])
(A/'d_r18_independent_result.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print('fusion',collections.Counter((x['type'],x['fused_rows_equal'],x['fused_H_equal'],x['fused_clear_equal'],x['fused_accepted']) for x in records),flush=True)
print('regression',sum(bool(x['mat_diff']) for x in reg),sum(len(x['mat_diff']) for x in reg),sum(bool(x['H_diff']) for x in reg),sum(not x['base_relations_equal'] for x in reg),sum(not x['base_outputs_equal'] for x in reg),flush=True)
print('nexts',nexts,'novel',dict(nov),flush=True)
