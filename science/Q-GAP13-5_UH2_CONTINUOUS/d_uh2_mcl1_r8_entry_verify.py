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
import subprocess, shutil
N=W/'audit_r8'; K=W/'audit_mcl'
expected={'analyze_uh2_mcl1_get_check.py':'7888572c6374f83db544f2a62231ef160611b2b78b479a9c652c0998dab4d8cd','a_uh2_mcl1_get_check_result.json':'7e6004a1a06e0398aa00e21f083b290b1ba3b17a0f7c6bc43427b406610bcc4b','UH2_ORIGIN200_MINIMAL_COMPOSITION_REQUIREMENTS_V1.json':'2d93decd632e09609e8a88ad5b194ab5180319009478220ce427f0c6646e00c4','A_UH2_ORIGIN200_MCL1_FIXED_FIXTURE_AUDIT_ADJUDICATION.md':'2048ee641730311a03d0aa2a471ae53eb8091ad36922d9e6673392a70b040d35'}
for name,h in expected.items():assert sha((N/name).read_bytes())==h
Dfile=K/'independent_mcl1_result.json.gz';assert sha(Dfile.read_bytes())=='c8c930cb796df7de0124ca156e2bc5b17e4b089f470b341ca7df2bc9b08e062c';raw=gzip.decompress(Dfile.read_bytes());assert sha(raw)=='3e329c3ed4fd4d972bc16fcb64ed1266d4ea8f9a0f466005a7f8eeea6bbc9b09';DS=json.loads(raw)
AA=json.loads((N/'a_uh2_mcl1_get_check_result.json').read_bytes());q=json.loads((N/'UH2_ORIGIN200_MINIMAL_COMPOSITION_REQUIREMENTS_V1.json').read_bytes());oldq=json.loads((K/'UH2_ORIGIN200_MINIMAL_COMPOSITION_REQUIREMENTS_V1.json').read_bytes())
assert q['requirements'][:7]==oldq['requirements'] and len(q['requirements'])==8
assert all(q['input_hashes'][k]==v for k,v in oldq['input_hashes'].items())
assert q['input_hashes']['a_mcl1_get_check_script']==expected['analyze_uh2_mcl1_get_check.py'] and q['input_hashes']['a_mcl1_get_check_result']==expected['a_uh2_mcl1_get_check_result.json']
audit=q['mcl1_fixed_fixture_audit'];assert audit['verdict']==DS['status']
for k in ('ready_to_run','natural_run_authorized','stage9_passed','stage10_passed'):assert q['requirements'][-1]['cases'][k] is False
assert q['validation_protocol']['next_stage_mcl1_fixed_fixture']['source_audit'].startswith('793c5318')
# Materialize exact original gzip events and CLOSE for A's independently authored script.
archive=N/'verified_archive';root=N/'replay_repo';script=root/S/'analyze_uh2_mcl1_get_check.py';script.parent.mkdir(parents=True,exist_ok=True)
script.write_bytes((N/script.name).read_bytes());assert sha(script.read_bytes())==expected[script.name]
if not (root/'bases').exists():(root/'bases').symlink_to(F/'bases',target_is_directory=True)
counts=C.Counter();causes=C.Counter();by_status=C.Counter();details=[];seen=set();native=[]
sys.setprofile(guard)
try:
 for ch in DS['choices']:
  t=ch['step'];assert t not in seen;seen.add(t);e=event(t);n=(t-1)//128+1;d=f'segment_{n:05}';fs,cl=segs[d];Path=archive/d;Path.mkdir(parents=True,exist_ok=True)
  nm=f'event_{t:05}.json.gz';Path.joinpath(nm).write_bytes(obj(d,fs[d+'/'+nm]));Path.joinpath('CLOSE.json').write_bytes(canon(cl))
  X=tuple(map(tuple,e['pre_rel']));H=tuple(map(tuple,e['history_before']));dm={(j,k):(u,v) for j,k,u,v in diff(H,X)}
  active=tuple(j for j,r in enumerate(X) if r[st.S] in (2,3));occ=tuple(j for j,r in enumerate(X) if r[st.S]);rels=[];gets={}
  for j in active:
   for k in range(0,92,4):
    a={};r=rel.derive(X,j,k,t-1,occ,active,audit=a)
    if r is not None:rels.append(r);gets[r]={key for key,v in a['consumed']}
  el=tuple(r for r in rels if r.writes and uh._effective_reads(r)&dm.keys())
  assert canon([ri(r) for r in rels])==canon(e['offered']) and canon([ri(r) for r in el])==canon(e['activated'])
  Y,ac,cf,status,HH,ret,clear,cc=snapshot(X,H,dm,el,t-1)
  assert canon(Y)==canon(e['image']['world']['base']['rows']) and canon(HH)==canon(e['history_after']) and canon(sorted(clear))==canon(e['latent_cleared']) and canon([ri(r) for r in ac])==canon(e['accepted'])
  selected={tuple(map(int,k.split(':'))):v for k,v in ch['choice'].items()}
  assert set(selected)==set(cf)
  kept=tuple(r for r in el if not any(k in selected and v!=selected[k] for k,v in r.writes))
  Y2,ac2,cf2,status2,H2,ret2,clear2,cc2=snapshot(X,H,dm,kept,t-1);assert status2=='COMMIT' and not cf2
  new=set(ac2)-set(ac);cs=clear2-clear;gt=set().union(*(gets[r] for r in new));hd={(j,k) for j,k,*_ in diff(HH,H2)}
  assert canon(sorted(rid(r) for r in new))==canon(ch['added']) and canon(sorted(cs))==canon(ch['additional_cleared']) and canon(sorted(cs&gt))==canon(ch['actual_GET_clears']) and canon(sorted(cs-gt))==canon(ch['effective_only_clears']) and diff(HH,H2)==ch['history_diff'] and diff(Y,Y2)==ch['row_diff']
  counts.update(events=1,new_accepted_relations=len(new),new_clears=len(cs),new_clears_actual_get=len(cs&gt),new_clears_effective_only=len(cs-gt),new_clears_change_H=len(cs&hd),new_clears_change_H_actual_get=len(cs&hd&gt),new_clears_change_H_effective_only=len((cs&hd)-gt),new_clears_material=sum(st.M<=k<st.BORN for j,k in cs),new_clears_nonmaterial=sum(not st.M<=k<st.BORN for j,k in cs))
  ed=C.Counter()
  for j,k in cs:
   assert st.M<=k<st.BORN and (j,k) in dm
   reasons=[]
   if not X[j][st.S]:reasons.append('X_free')
   if not H[j][st.S]:reasons.append('H_free')
   if X[j][st.E]!=H[j][st.E]:reasons.append('epoch_change')
   if X[j][st.S]!=H[j][st.S]:reasons.append('status_change')
   if (j,k) in hd:
    assert not reasons and HH[j][k]==H[j][k] and H2[j][k]==X[j][k];tag='material_retention_changed'
   else:
    assert reasons and HH[j][k]==H2[j][k]==X[j][k];tag='+'.join(reasons)
    by_status[f'H{H[j][st.S]}_X{X[j][st.S]}']+=1
   causes[tag]+=1;ed[tag]+=1
  details.append(dict(step=t,choice=ch['choice'],causes=ed))
finally:sys.setprofile(None)
assert len(seen)==191 and not native and dict(counts)==AA['counts']
out=N/'a_reproduced.json'
cmd=[sys.executable,'-B',str(script),'--ds',str(Dfile),'--archive',str(archive),'--out',str(out)]
p=subprocess.run(cmd,capture_output=True,text=True,check=True)
assert out.read_bytes()==(N/'a_uh2_mcl1_get_check_result.json').read_bytes()
print(json.dumps(dict(status='ACCEPT_R8_ENTRY_ONLY',reviewed='5f1ef063354a7fe86c600dce366956e3a3f0a49f',production='430d3dad4ca6251c861843ed886789826e62d8ec',hashes=expected,a_exact_replay_sha256=sha(out.read_bytes()),r1_r7_unchanged=True,r8_natural_run_authorized=False,r8_ready_to_run=False,counts=counts,clear_causes=causes,reset_status_pairs=by_status,per_event=details,native_calls=native),sort_keys=True,indent=2))
