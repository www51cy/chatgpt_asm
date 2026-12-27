#!/usr/bin/env python3
"""D: independent causal retention audit at 7c7aeeb38c9a3114bf67961a339ea4df1df7a398.
Only frozen phase helpers and prior independently implemented composition. No native step."""
import ast,collections,gzip,hashlib,json,pathlib,sys,itertools
HERE=pathlib.Path(__file__).resolve().parent;ROOT=HERE.parents[1]
RAW=ROOT/'artifacts/U1_R_UNIFIED/unified_history_v2/jcc1b_native10_run'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def same(a,b):return canon(a)==canon(b)
locks={
 'verify_jcc1b_set0_inherited_seed_boundary_revision.py':'29ad28ffc7508ef9e5fe464f5ef56c27fad4722f43362e0d5d1f4cbb7747d997',
 'jcc1b_endogenous_load_formation_analysis.py':'8d148878a4a99f6b25f7dbd0b196408e36adecbed7485338f672d5619ca70bbc',
 'jcc1b_endogenous_load_formation_analysis_result.json':'69e999826b4cc2510c21198804d020c25eff3788845ddfe1c7925338df4c60b4',
 'jcc1b_material_rule_consumption_analysis.py':'021a42cb3673afd89d1ebff4e2d99240f2e9389441cf87669e92a2fc0cdcb6f7',
 'jcc1b_material_rule_consumption_analysis_result.json':'53ed39d1f197c152a92039ff4fcd90dac3fb1fefc7a6e807921e09abb4177297'}
for n,h in locks.items():assert sha((HERE/n).read_bytes())==h,n
p=read(HERE/'jcc1b_native_acceptance_prereg_v2.json');d=read(HERE/'jcc1b_native10_raw_readback_result.json')
for path,h in p['locked_files'].items():assert sha((ROOT/path).read_bytes())==h,path
for r in d['files']:assert sha((RAW/r['filename']).read_bytes())==r['sha256'],r['filename']
manifest=(RAW/'SHA256SUMS').read_text().splitlines()
for line in manifest:
 h,n=line.split('  ',1);x=RAW/n;v=x.read_bytes() if x.exists() else gzip.decompress((RAW/(n+'.gz')).read_bytes());assert sha(v)==h,n
assert len(d['files'])==45 and len(manifest)==44 and len(p['locked_files'])==18
assert read(HERE/'JCC1B_NATIVE_ONE_SHOT_CLAIM.json')['state']=='CONSUMED_NO_RETRY'
sys.path.insert(0,str(ROOT/'bases/U1-R/src'))
from u1r import state as st,physics,relations as rel,unified_history_v2 as uh
from u1r.state import HistoryWorld
D=HERE/'verify_jcc1b_set0_inherited_seed_boundary_revision.py'
names={'coords','mapkey','eff','prep','vals','table','finish','patch','checkpoint'}
nodes=[n for n in ast.parse(D.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in names]
assert {n.name for n in nodes}==names
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(D),'exec'))
counts=collections.Counter();forbidden=[]
def guard(frame,event,arg):
 if event!='call' or '/u1r/' not in frame.f_code.co_filename.replace('\\','/'):return
 n=frame.f_code.co_name
 if n.startswith(('step','advance','evolve','_evolve','prepare','_prepare')) or n in ('_successor','physical','_physical'):
  forbidden.append(n);raise RuntimeError(n)
 if n in ('derive','input_one','age_one','gate_one'):counts[n]+=1
a=read(HERE/'jcc1b_endogenous_load_formation_analysis_result.json')
b=read(HERE/'jcc1b_material_rule_consumption_analysis_result.json')
sys.setprofile(guard)
raw=[gzip.decompress((RAW/f'boundary_{i:02}.json.gz').read_bytes()) for i in range(11)]
ws=[uh.restore_uh2(x) for x in raw]
X0,H0,tape=ws[0].base.rows,ws[0].history,ws[0].base.tape
assert tape==(st.ABSENT,)*10
L=(0,8,'LOAD',(2,0,0,0));S=(2,12,'SET0',(1,0,0,1));R20=(0,20,'READ',(0,1,0,0));R8=(0,8,'READ',(0,1,0,0))
arms={'RAW':(X0,H0),'LOAD':(patch(X0,a['initial']['patch_cells']),patch(H0,a['initial']['patch_cells'])),'READ':(patch(X0,b['initial']['patches']),patch(H0,b['initial']['patches']))}
for X,H in arms.values():assert coords(H,X)==[[1,2,1,0],[2,2,2,3]]
def run(start,cut=lambda t,m:False):
 X,H=start;out=[]
 for t in range(10):
  q=prep(X,H,t,tape[t]);remove={mapkey(r) for r in q['eligible'] if cut(t,mapkey(r))}
  z=finish(q,remove);X,H=z['Y'],z['Hn'];assert st.legal(H,t)
  counts['projected_phases']+=1;out.append(z)
 return out
def phase(z):return [x['Y'][0][9] for x in z]
def mapset(z):return {(t,mapkey(r)) for t,s in enumerate(z) for r in s['commit']}
def expr(z,e):return [t for t,s in enumerate(z) for r in s['commit'] if mapkey(r)[:4]==e]
def summary(z,ref):
 return dict(field9=phase(z),f30=[s['Y'][0][30] for s in z],f17=[s['Y'][0][17] for s in z],R0=[s['Y'][0][4] for s in z],P0_row2=[s['Y'][2][2] for s in z],LOAD=expr(z,L),SET0=expr(z,S),READ20=expr(z,R20),READ8=expr(z,R8),final_X_diff=coords(ref[-1]['Y'],z[-1]['Y']),final_H_diff=coords(ref[-1]['Hn'],z[-1]['Hn']))
main={k:run(v) for k,v in arms.items()}
for k,z in main.items():assert phase(z)==[0,0,0,0,0,2,0,2,0,2]
for k,z in main.items():
 for t,s in enumerate(z):
  w,cp=checkpoint(s['Y'],s['Hn'],t+1,tape,t+1,st.GRANT-s['requested_cost'])
  if k=='RAW':
   assert cp==raw[t+1],t
   ev=json.loads(gzip.decompress((RAW/f'event_{t+1:02}.json.gz').read_bytes()))
   ms=[(r['actor'],r['address'],r['kind'],r['word'],r['writes']) for r in ev['committed_participating']]
   assert same([mapkey(r) for r in s['commit']],ms)
  else:
   rec=(a['candidate']['stage_records'] if k=='LOAD' else b['stage_records'])[t]
   assert sha(cp)==rec['checkpoint_sha256'] and same(w.image(),rec['checkpoint_image']),(k,t)
   assert same([mapkey(r) for r in s['commit']],rec['committed_maps' if k=='LOAD' else 'commits'])
   assert same(s['mat'],rec['material_changes']) and same(s['ctrl'],rec['control_changes'])
   assert rec['requested_cost']==s['requested_cost']
base=sorted(mapset(main['RAW']));assert len(base)==23
cuts={}
for k,z in main.items():
 have=mapset(z);rows=[]
 for t,m in base:
  if (t,m) not in have:rows.append(dict(stage=t,map=m,present=False));continue
  alt=run(arms[k],lambda i,n:i==t and n==m)
  rows.append(dict(stage=t,map=m,present=True,phase_necessary=phase(alt)[5:]!=phase(z)[5:],**summary(alt,z)))
 cuts[k]=rows
need={(r['stage'],tuple_index) for tuple_index,r in enumerate(cuts['RAW']) if r['phase_necessary']}
necessary=[base[i] for t,i in sorted(need)]
assert len(necessary)==11
assert same(sorted(necessary),sorted([(t,(m[0],m[1],m[2],tuple(m[3]),tuple((tuple(c),v) for c,v in m[4]))) for t,m in b['archived_baseline']['necessary_old_maps']]))
for k in ('LOAD','READ'):assert set(necessary)<=mapset(main[k])
missing=set(base)-mapset(main['READ']);redundant=set(base)-set(necessary);assert len(missing)==6 and missing<=redundant
groups={n:summary(run(arms['RAW'],lambda i,m:(i,m) in group),main['RAW']) for n,group in [('missing_six',missing),('all_individually_phase_unnecessary',redundant)]}
def producer(t,m):return m[0]==2 and m[1]==48 and ((0,30),1) in m[4]
tests={}
for k,tests_k in [('LOAD',{'load_all':lambda t,m:m[:4]==L,'load6':lambda t,m:t==6 and m[:4]==L,'load8':lambda t,m:t==8 and m[:4]==L,'source4':lambda t,m:t==4 and ((0,17),2) in m[4]}),('READ',{'SET0_all':lambda t,m:m[:4]==S,'producer_all':producer,'producer_stage1':lambda t,m:t==1 and producer(t,m),'READ20_3':lambda t,m:t==3 and m[:4]==R20,'READ20_4':lambda t,m:t==4 and m[:4]==R20,'READ20_all':lambda t,m:m[:4]==R20,'READ8_all':lambda t,m:m[:4]==R8,'READ20_6':lambda t,m:t==6 and m[:4]==R20,'READ8_6':lambda t,m:t==6 and m[:4]==R8,'both_6':lambda t,m:t==6 and m[:4] in (R20,R8)})]:
 tests[k]={n:summary(run(arms[k],cut),main[k]) for n,cut in tests_k.items()}
# Actual GET versus word identity, independent source attribution.
chains={}
for k,z in main.items():
 chains[k]=[]
 for t,s in enumerate(z):
  q=s['q']
  for r in s['commit']:
   m=mapkey(r)
   if m[:4] in (L,S,R20,R8) or any(c in ((0,30),(0,17)) for c,v in m[4]):
    chains[k].append(dict(stage=t,map=m,gets=sorted(q['gets'][m].items()),support=sorted(eff(r)&q['delta'].keys()),mat=s['mat'],ctrl=s['ctrl']))
# Bounded 160 word scan, old target vs coordinate repertoire; no causal-scan replication needed here.
fields={c[1] for t,m in base for c,v in m[4] if 9<=c[1]<101}
scan={}
for site in (8,12):
 rows=[]
 for word in itertools.product(range(3),repeat=4):
  if word==X0[0][9+site:13+site]:continue
  pp=[(0,9+site+i,v) for i,v in enumerate(word)]
  z=run((patch(X0,pp),patch(H0,pp)))
  outside=sorted({f for s in z for j,f,u,v in s['mat'] if f not in fields})
  rows.append(dict(word=word,old_phase=phase(z)[5:]==[2,0,2,0,2],outside=outside,all_old_maps=set(base)<=mapset(z)))
 scan[str(site)]=rows
 assert sum(r['old_phase'] for r in rows)==a['finite_single_word_scan'][str(site)]['old_phase_count']
 assert sum(bool(r['outside']) for r in rows)==a['finite_single_word_scan'][str(site)]['novel_material_outside_count']
 assert not any(r['old_phase'] and r['outside'] for r in rows)
# Cross-check explicit causal claims, not just main-trajectory presence.
assert [sum(r.get('phase_necessary',False) for i,r in enumerate(cuts[k]) if base[i] in necessary) for k in ('RAW','LOAD','READ')]==[11,11,11]
new_necessary=[base[i] for i,r in enumerate(cuts['READ']) if base[i] not in necessary and r.get('phase_necessary')]
assert len(new_necessary)==1 and new_necessary[0][0]==3 and new_necessary[0][1][:3]==(0,4,'NEXT0')
assert all(g['field9']==phase(main['RAW']) for g in groups.values())
assert tests['READ']['producer_stage1']==tests['READ']['producer_all']
assert tests['READ']['producer_stage1']['f30']==[0]*10 and not tests['READ']['producer_stage1']['READ20'] and not tests['READ']['producer_stage1']['READ8']
assert tests['READ']['READ20_3']['final_X_diff']==[[0,17,0,2]]
assert tests['READ']['READ20_4']['field9']==[0]*10
assert not tests['READ']['READ8_all']['final_X_diff'] and tests['READ']['READ8_all']['final_H_diff']==[[0,17,0,2]]
assert tests['READ']['READ20_6']['final_X_diff']==tests['READ']['READ8_6']['final_X_diff']==[]
assert tests['READ']['both_6']['field9'][7]==0
actual_word=list(main['READ'][4]['q']['pre'][0][17:21]);next_word=list(main['READ'][5]['q']['pre'][0][17:21])
reported_word=b['new_material_and_rules']['stage4_word_addr8']
assert actual_word==[2,1,0,0] and reported_word==next_word==[0,1,0,0]
assert X0[0][30]==1 and main['RAW'][-1]['Y'][0][30]==1 and arms['READ'][0][0][30]==0
sys.setprofile(None)
result=dict(metadata_error=dict(field='new_material_and_rules.stage4_word_addr8',reported=reported_word,actual_preimage=actual_word,next_preimage=next_word),new_necessary_old_maps=new_necessary,field30_reference=dict(archived_initial=X0[0][30],candidate_initial=arms['READ'][0][0][30],archived_final=main['RAW'][-1]['Y'][0][30],candidate_final=main['READ'][-1]['Y'][0][30]),subject='7c7aeeb38c9a3114bf67961a339ea4df1df7a398',locks=locks,locked_physics=18,raw_objects=45,manifest=44,checkpoint_matches=30,phase_counts=dict(RAW=23,LOAD=len(set(base)&mapset(main['LOAD'])),READ=len(set(base)&mapset(main['READ']))),necessary_counts={k:sum(r.get('phase_necessary',False) for i,r in enumerate(rows) if base[i] in necessary) for k,rows in cuts.items()},old_map_cuts=cuts,group_cuts=groups,chain_cuts=tests,actual_gets=chains,main={k:summary(z,main['RAW']) for k,z in main.items()},scan=scan,helper_counts=dict(counts),native_calls=len(forbidden))
(HERE/'jcc1b_material_rule_formation_independent_result.json').write_bytes(canon(result)+b'\n')
print('RESULT',result['phase_counts'],result['necessary_counts'],dict(counts))
print('GROUPS',{k:v['field9'] for k,v in groups.items()})
print('LOST NECESSITY',[(k,r['stage'],r['map'],r['field9']) for k in ('LOAD','READ') for i,r in enumerate(cuts[k]) if base[i] in necessary and not r.get('phase_necessary')])
print('PRODUCER1',tests['READ']['producer_stage1'])
