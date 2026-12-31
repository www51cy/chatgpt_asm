"""D M1 zero-legacy-native audit. Fixed candidate tests, trace interventions, algebraic folded control."""
import argparse, pathlib, sys, json, itertools, hashlib, inspect
p=argparse.ArgumentParser();p.add_argument('--repo',type=pathlib.Path,required=True);p.add_argument('--out',type=pathlib.Path,required=True);a=p.parse_args()
folder=a.repo/'artifacts/M1_MACHINE_SYNTHESIS';sys.path.insert(0,str(folder))
import m1_candidate as M
import evaluate_m1_candidate as C
st=M.st
native=[]
def guard(frame,event,arg):
 if event=='call' and frame.f_globals.get('__name__','').startswith('u1r') and frame.f_code.co_name in ('step','advance_state','evolve_history','step_uh2','advance_uh2'):
  native.append(frame.f_code.co_name);raise RuntimeError('legacy native entry forbidden')
sys.setprofile(guard)
# Capture actual unmodified evaluator before it invokes any legacy replay.
class StopLegacy(Exception):pass
legacy_line=next(i for i,l in enumerate(inspect.getsource(C.run_eval).splitlines(),C.run_eval.__code__.co_firstlineno) if 'proc = subprocess.run' in l)
capt={}
def tracer(frame,event,arg):
 if frame.f_code is C.run_eval.__code__ and event=='line' and frame.f_lineno==legacy_line:
  capt.update(frame.f_locals['result']);raise StopLegacy
 return tracer
sys.settrace(tracer)
try:C.run_eval()
except StopLegacy:pass
finally:sys.settrace(None)
original=json.loads((folder/'m1_capability_result.json').read_text())
assert len(capt)==8 and all(capt[k]==original[k] for k in capt),list(capt)
hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (a.repo/'bases/U1-R/src/u1r').glob('*.py')}
assert hashes==original['inherited_legacy_u1r']['source_hashes']
stage_f_line=next(i for i,l in enumerate(inspect.getsource(M.FFFMachine.step).splitlines(),M.FFFMachine.step.__code__.co_firstlineno) if 'events_f = []' in l)
def event_count(ev,kind):return sum(e['kind']==kind for e in ev)
def edit(m,changes,history=None,tape=None,credit=None,slot=1):
 b=m.state.base;rows=list(map(list,b.rows))
 for k,v in changes.items():rows[slot][st.M+k]=v
 rows=tuple(map(tuple,rows))
 w=st.World(b.profile,rows,b.tick,b.tape if tape is None else tape,b.cursor,b.credit if credit is None else credit)
 return M.FFFMachine(st.HistoryWorld(w,m.state.history if history is None else history))
def run_intervention(m,keys,vals):
 seen=[]
 def tr(frame,event,arg):
  if frame.f_code is M.FFFMachine.step.__code__ and event=='line' and frame.f_lineno==stage_f_line:
   for k,v in zip(keys,vals):frame.f_locals['mat'][k]=v
   seen.append(True)
  return tr
 sys.settrace(tr)
 try:n,e=m.step()
 finally:sys.settrace(None)
 assert len(seen)==1
 return n,e
def counts(n,e):
 return {'tick':n.tick,'credit':n.state.base.credit,'token':n.material[0],'P':event_count(e,'M1_PRODUCE'),'F':event_count(e,'M1_FEEDBACK'),'outputs':list(n.material[80:83])}
# Exhaust all ternary output and payload contexts for same-pair feedback.
words=list(itertools.product(range(3),repeat=3));out_tests=signal_tests=folded=0;nonmatching_out_acks=signal_blocks=0
for payload in words:
 m=M.make_fixture(pair_bases=(0,),producer_word=(1,)+payload)
 y=tuple((v+d)%3 for v,d in zip(payload,(1,2,1)))
 for alt in words:
  n,e=run_intervention(m,M.OUTPUT_CELLS,alt);assert tuple(n.material[80:83])==alt and n.material[0]==1 and event_count(e,'M1_FEEDBACK')==1
  out_tests+=1;nonmatching_out_acks+=alt!=y
  n,e=run_intervention(m,(5,6,7),alt)
  assert n.material[0]==int(alt==y) and event_count(e,'M1_FEEDBACK')==int(alt==y)
  signal_tests+=1;signal_blocks+=alt!=y
  # One atomic assignment; no intermediate F reader; same final complete state and charge.
  for blocked in (False,True):
   m2=M.make_fixture(pair_bases=(0,),producer_word=(1,)+payload,feedback_word=(1,)+alt,output_init=alt)
   n,e=m2.step(block_feedback=(0,) if blocked else ())
   mat=list(m2.material);mat[80:83]=y;mat[5:8]=y;mat[0]=0 if blocked else 1
   b=m2.state.base;rows=list(b.rows);r=list(rows[1]);r[st.M:st.BORN]=mat;rows[1]=tuple(r)
   w=st.World(b.profile,tuple(rows),b.tick+1,b.tape,b.cursor+1,b.credit-(4 if blocked else 6))
   expected=st.HistoryWorld(w,b.rows)
   assert expected.checkpoint()==n.checkpoint();folded+=1
# B already operational without A; no producer material ever forms in holes.
m=M.make_fixture(pair_bases=(8,));ma=M.make_fixture(pair_bases=(0,8));no=M.make_fixture(pair_bases=(0,))
no_b=[]
for _ in range(4):
 no,ev=no.step(suppress_positions=(0,4));no_b.append(event_count(ev,'M1_PRODUCE'))
 m,ev=m.step();ma,eva=ma.step(suppress_positions=(0,4));assert C.map_from_events(ev)[0]==C.map_from_events(eva)[0]
# U1-R legacy schema state and actual M1 transitions; budget record bug.
budget={}
for rec in (True,False):
 z=M.make_fixture(pair_bases=(0,),credit=5)
 try:n,e=z.step(record=rec);budget[str(rec)]={'unchanged':n.checkpoint()==z.checkpoint(),'events':e}
 except Exception as exc:budget[str(rec)]={'exception':type(exc).__name__,'message':str(exc)}
m=M.make_fixture(pair_bases=(0,));n,e=m.step(pair_bases=(0,0));dup=counts(n,e)
# Noncanonical b=1, overlaps standard b=0 and moves source suppression guard.
m=M.make_fixture(pair_bases=(0,8),producer_words={0:(1,1,0,0),8:(1,0,0,0)},feedback_words={0:(1,1,0,0),8:(1,0,0,0)})
n,e=m.step(suppress_positions=(0,4),pair_bases=(1,));offcanonical=counts(n,e)
# History-reset in purported single-cell rescue; preserve H as matched control.
m=M.make_fixture(pair_bases=(0,));n,e=m.step(block_feedback=(0,));r=n.with_material_cell(0,1);x=edit(n,{0:1})
history_changed=sum(a!=b for ra,rb in zip(n.state.history,r.state.history) for a,b in zip(ra,rb));assert x.state.history==n.state.history
r1,re=r.step();x1,xe=x.step();assert r1.checkpoint()==x1.checkpoint() and re==xe
# Measure actual committed X changes and canonical fixed-point after first step.
m=M.make_fixture();material_change_counts=[];output_change_counts=[];signal_change_counts=[]
for stepno in range(4):
 n,e=m.step();material_change_counts.append(sum(x!=y for x,y in zip(m.material,n.material)));output_change_counts.append(sum(m.material[k]!=n.material[k] for k in M.OUTPUT_CELLS));signal_change_counts.append(sum(m.material[k]!=n.material[k] for k in (5,6,7,13,14,15)));m=n
# Legal active row1 (S=2) rather than allocated row1 (S=1) still executes.
m=M.make_fixture(pair_bases=(0,));b=m.state.base;rows=list(map(list,b.rows));rows[1][st.S]=2;rows[1][st.M:st.BORN]=[0 if v==3 else v for v in rows[1][st.M:st.BORN]];rows=tuple(map(tuple,rows));w=st.World(b.profile,rows,b.tick,b.tape,b.cursor,b.credit);m=M.FFFMachine(st.HistoryWorld(w,rows));n,e=m.step();active_row1_counts=counts(n,e)
# Same state material, different valid input tokens: same rows/history/credit and events.
m=M.make_fixture(pair_bases=(0,));v=edit(m,{},tape=(0x10ffff,)*64);n,e=m.step();nv,ev=v.step();assert n.rows==nv.rows and n.state.history==nv.state.history and n.state.base.credit==nv.state.base.credit and e==ev
# All complete pairs with p0=0, ack1 and matching signals cannot self-start.
m=M.make_fixture(pair_bases=(0,),producer_word=(0,0,0,0),feedback_word=(1,1,2,1));n,e=m.step()
res={'reviewed':'8baca55dc0281b82a9f3c221bd868013299853e0','evaluator_candidate_sections_exact':list(capt),'source_hash_match_count':len(hashes),'out_channel_interventions':out_tests,'wrong_out_feedback_passes':nonmatching_out_acks,'local_signal_interventions':signal_tests,'wrong_signal_feedback_blocked':signal_blocks,'atomic_folded_complete_checkpoint_matches':folded,'without_preinstalled_B_producer_events':no_b,'budget_record_modes':budget,'duplicate_pair_base':dup,'noncanonical_pair_override':offcanonical,'single_cell_helper_history_differences':history_changed,'history_preserving_rescue_same_result':True,'distinct_tape_tokens_same_material_events':True,'matching_signal_no_token_events':e,'default_material_boundary_change_counts':material_change_counts,'default_output_boundary_change_counts':output_change_counts,'default_signal_boundary_change_counts':signal_change_counts,'legal_active_row1_executes':active_row1_counts,'native_calls':native,'legacy_replay_skipped':True}
sys.setprofile(None)
a.out.write_text(json.dumps(res,indent=2,sort_keys=True)+'\n');print(json.dumps(res,indent=2))
