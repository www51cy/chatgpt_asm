#!/usr/bin/env python3
"""D: independent second-round material feedback and target-switch audit.
Fixed ten-index projections only. No native machine transition."""
import ast,collections,gzip,hashlib,json,pathlib,sys
HERE=pathlib.Path(__file__).resolve().parent;ROOT=HERE.parents[1]
RAW=ROOT/'artifacts/U1_R_UNIFIED/unified_history_v2/jcc1b_native10_run'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def same(a,b):return canon(a)==canon(b)
locks={
'verify_jcc1b_set0_inherited_seed_boundary_revision.py':'29ad28ffc7508ef9e5fe464f5ef56c27fad4722f43362e0d5d1f4cbb7747d997',
'JCC1B_CROSSROW_FEEDBACK_STARTUP_INDEPENDENT_AUDIT.md':'7f827c757feac05a9ecfbd04d7611a3af23f15e6c869d53e020b0dc02ca7b2af',
'verify_jcc1b_crossrow_feedback_startup_independent.py':'76d58e9b09f8eec01c510058d33b8d0360354cd0c629e06882984315e9bc5821',
'jcc1b_crossrow_feedback_startup_independent_result.json':'a6af7b71f49b5594942c47f2bea3b984e12e7a22183ba137beb5205b9b6b7c6b',
'jcc1b_multirule_crossrow_feedback_analysis_result.json':'3b09ebef566feadd100c233d423c3635b7c35b69caba45f648106741cfe7fbca',
'jcc1b_synced_widechar_startup_analysis.py':'d9383b396ec4e61606b49e3e39136912cebe0434eae1e67453246b775eadab8b',
'jcc1b_second_round_material_feedback_analysis.py':'7ddc991c29fbbc1c1cd9b593c204edd839a3a8ddc8f7163388f6c2a2ea76c66f',
'jcc1b_second_round_material_feedback_analysis_result.json':'39611c32829aa7b22abb6e5d1285dbf9a750760e58ab283ad4b361a034673420',
'jcc1b_parity_target_switch_necessity_analysis.py':'f4a34944e31b762934d8192ea659df7185e27965ddef9cb4fb2180e2b54818aa',
'jcc1b_parity_target_switch_necessity_result.json':'c00c23e3a26cb1840ab4fbc7b62be69d696387e15a86fc9f974c6ea2990d52d9'}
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
A=read(HERE/'jcc1b_second_round_material_feedback_analysis_result.json')
B=read(HERE/'jcc1b_parity_target_switch_necessity_result.json')
sys.setprofile(guard)
raw=[gzip.decompress((RAW/f'boundary_{i:02}.json.gz').read_bytes()) for i in range(11)]
ws=[uh.restore_uh2(x) for x in raw]
X0,H0,tape=ws[0].base.rows,ws[0].history,ws[0].base.tape
assert tape==(st.ABSENT,)*10
X,H=patch(X0,A['initial']['patch']),patch(H0,A['initial']['patch'])
XP,HP=patch(X0,B['initial']['patch']),patch(H0,B['initial']['patch'])
assert coords(H,X)==coords(HP,XP)==[[1,2,1,0],[2,2,2,3]]
assert same(coords(X0,X),A['initial']['X_patch_delta']) and same(coords(X0,XP),B['initial']['X_delta'])
assert len(coords(X0,X,9,101))==11 and len(coords(X0,XP,9,101))==12
assert coords(X,XP)==coords(H,HP)==[[2,55,0,1]]
assert coords(X0,X,0,9)==coords(X0,XP,0,9)==[[0,7,0,517]]
def run(start,tokens=tape,cut=lambda t,m:False):
 x,h=start;out=[]
 for t in range(10):
  q=prep(x,h,t,tokens[t]);remove={mapkey(r) for r in q['eligible'] if cut(t,mapkey(r))}
  z=finish(q,remove);x,h=z['Y'],z['Hn'];assert st.legal(h,t)
  counts['projected_phases']+=1;out.append(z)
 return out
def phase(z):return [s['Y'][0][9] for s in z]
def mapset(z):return {(t,mapkey(r)) for t,s in enumerate(z) for r in s['commit']}
def mat(z):return [[t,*m] for t,s in enumerate(z) for m in s['mat']]
def arr(z,c):return [s['Y'][c[0]][c[1]] for s in z]
def expr(z,e):return [t for t,m in sorted(mapset(z)) if m[:4]==e]
def summarizes(z,ref):
 return dict(field9=phase(z),f54=arr(z,(0,54)),f55=arr(z,(0,55)),r2f9=arr(z,(2,9)),r2f15=arr(z,(2,15)),r2f16=arr(z,(2,16)),r2f17=arr(z,(2,17)),r2P0=arr(z,(2,2)),r2R0=arr(z,(2,4)),r0word44=[s['q']['pre'][0][53:57] for s in z],new_maps=[(t,m) for t,m in sorted(mapset(z)) if m[:4] not in prefix],material_events=mat(z),final_X_diff=coords(ref[-1]['Y'],z[-1]['Y']),final_H_diff=coords(ref[-1]['Hn'],z[-1]['Hn']),all_xh_equal_per_stage=[s['Y']==r['Y'] and s['Hn']==r['Hn'] for s,r in zip(z,ref)],requested_costs=[s['requested_cost'] for s in z],cost_equal_per_stage=[s['requested_cost']==r['requested_cost'] for s,r in zip(z,ref)])
starts={'RAW':(X0,H0),'SECOND':(X,H),'PARITY':(XP,HP)}
main={k:run(v) for k,v in starts.items()}
base=sorted(mapset(main['RAW']));assert len(base)==23
prefix=set()
for w in ws:
 y=w.base.rows;active=tuple(j for j,r in enumerate(y) if r[1] in (2,3));occ=tuple(j for j,r in enumerate(y) if r[1])
 for j in active:
  for addr in range(0,92,4):
   r=rel.derive(y,j,addr,w.base.tick,occ,active)
   if r is not None:prefix.add(mapkey(r)[:4])
cps={}
for key,z in main.items():
 assert phase(z)==[0,0,0,0,0,2,0,2,0,2]
 cps[key]=[]
 for t,s in enumerate(z):
  q=s['q'];w,cp=checkpoint(s['Y'],s['Hn'],t+1,tape,t+1,st.GRANT-s['requested_cost']);cps[key].append(sha(cp))
  if key=='RAW':
   assert cp==raw[t+1]
   e=json.loads(gzip.decompress((RAW/f'event_{t+1:02}.json.gz').read_bytes()))
   assert same([mapkey(r) for r in s['commit']],[(r['actor'],r['address'],r['kind'],r['word'],r['writes']) for r in e['committed_participating']])
  elif key=='SECOND':
   r=A['stage_records'][t]
   assert sha(cp)==r['checkpoint_sha256'] and same(w.image(),r['checkpoint_image'])
   assert r['requested_cost']==s['requested_cost'] and same(s['mat'],r['material_changes']) and same(s['ctrl'],r['control_changes'])
   assert same([mapkey(r) for r in s['commit']],r['commits']) and same([mapkey(r) for r in q['offers']],r['offers']) and same([mapkey(r) for r in q['eligible']],r['eligible'])
   support=[dict(map=mapkey(r),support=sorted(eff(r)&q['delta'].keys()),actual_gets=sorted(q['gets'][mapkey(r)].items())) for r in s['commit']]
   assert same(support,r['support'])
   assert same(q['gates'],r['gate_changes'])
  else:
   r=B['stage_records'][t]
   assert r['cost']==s['requested_cost'] and same(s['mat'],r['material_changes']) and same(s['ctrl'],r['control_changes']) and same([mapkey(r) for r in s['commit']],r['commits'])
   assert (s['Y'][0][9],s['Y'][0][55],s['Y'][2][55])==(r['field9'],r['row0_field55'],r['row2_field55'])
assert same(mat(main['SECOND']),A['new_structure']['relation_material_events'])
necessary={};old_cuts={};present={}
for key,z in main.items():
 present[key]=len(set(base)&mapset(z));rows=[]
 for t,m in base:
  if (t,m) not in mapset(z):rows.append(dict(stage=t,map=m,present=False));continue
  alt=run(starts[key],cut=lambda i,n:i==t and n==m)
  rows.append(dict(stage=t,map=m,present=True,F_changed=phase(alt)[5:]!=phase(z)[5:],field9=phase(alt),final_X_diff=coords(z[-1]['Y'],alt[-1]['Y']),final_H_diff=coords(z[-1]['Hn'],alt[-1]['Hn'])))
 necessary[key]={(t,m) for (t,m),r in zip(base,rows) if r.get('F_changed')}
 old_cuts[key]=rows
assert len(necessary['RAW'])==11 and necessary['SECOND']==necessary['RAW']
old9=next(m for t,m in base if t==9 and m[:3]==(0,0,'WRITE'))
assert necessary['PARITY']==necessary['RAW']-{(9,old9)}
assert set(base)&mapset(main['SECOND'])==set(base)&mapset(main['PARITY'])
missing=set(base)-mapset(main['SECOND']);assert len(missing)==5
assert phase(run(starts['RAW'],cut=lambda t,m:(t,m) in missing))==phase(main['RAW'])
def ismap(t,actor,addr):return lambda u,m:u==t and m[0]==actor and m[1]==addr
preds={
'suppress_all_non_old_relations':lambda t,m:not ((m[0]==0 and m[1] in (0,4)) or (m[0] in (1,2) and m[1]==48)),
'single_cut_stage1_field54_producer':ismap(1,2,48),
'cut_W44_stage5_row2_field9':ismap(5,0,44),
'cut_W44_stage2_first_row2_field15':ismap(2,0,44),
'cut_SET0_stage6_retarget':ismap(6,2,12),
'cut_LOAD4_stage7_new_target_read':ismap(7,2,4),
'cut_LOAD4_all':lambda t,m:m[:3]==(2,4,'LOAD'),
'cut_actor2_stage7_field55':ismap(7,2,48),
'cut_actor2_stage8_field55':ismap(8,2,48)}
author={}
for n,pred in preds.items():
 z=run(starts['SECOND'],cut=pred);ss=summarizes(z,main['SECOND']);r=A['causal_diagnostics'][n]
 assert same(ss['field9'],r['field9']) and same(ss['material_events'],r['material_events']) and same([m for m in ss['final_X_diff'] if m[1]>=9],r['final_material_diff']) and same([m for m in ss['final_X_diff'] if m[1]<9],r['final_control_diff']) and same(ss['final_H_diff'],r['final_H_diff']),n
 assert same(sorted({m[:4] for t,m in mapset(z) if m[:4] not in prefix}),r['new_exprs'])
 author[n]=ss
# Independent exact stage9 same-value group and upstream causal removal.
new9=next(m for t,m in mapset(main['PARITY']) if t==9 and m[:3]==(0,44,'WRITE'))
assert new9[4]==old9[4]==(((0,9),2),)
parity_preds={'old_single_cut':lambda t,m:t==9 and m==old9,'new_single_cut':lambda t,m:t==9 and m==new9,'both_group_cut':lambda t,m:t==9 and m in (old9,new9)}
parity={}
for n,pred in parity_preds.items():
 z=run(starts['PARITY'],cut=pred);ss=summarizes(z,main['PARITY'])
 assert same(ss['field9'],B['stage9_group'][n+'_field9']) and same(ss['final_X_diff'],B['stage9_group'][n+'_final_diff'])
 parity[n]=ss
assert not parity['old_single_cut']['final_H_diff'] and not parity['new_single_cut']['final_H_diff']
# All new nonexact-old commits in both arms, including same-value and retargeted old WRITE.
newcuts={}
for key in ('SECOND','PARITY'):
 rows=[]
 for t,m in sorted(mapset(main[key])-set(base)):
  z=run(starts[key],cut=lambda i,n:i==t and n==m)
  rows.append(dict(stage=t,map=m,**summarizes(z,main[key])))
 newcuts[key]=rows
# Verify source vs consumer: intervene on stage7 transient or stage8 correction independently;
# then on both, and on word consumer independently.  No forced material substitution.
extra={}
for key in ('SECOND','PARITY'):
 pds={'write55_both_7_8':lambda t,m:m[:2]==(2,48) and t in (7,8),
      'write55_all':lambda t,m:m[:2]==(2,48) and any(c==(0,55) for c,v in m[4]),
      'LOAD7_and_write55_7':lambda t,m:t==7 and m[:2] in ((2,4),(2,48)),
      'write55_stage8_and_old9':lambda t,m:(t==8 and m[:2]==(2,48)) or (t==9 and m==old9),
      'LOAD7_and_old9':lambda t,m:(t==7 and m[:2]==(2,4)) or (t==9 and m==old9),
      'W44_stage8_9':lambda t,m:t in (8,9) and m[:2]==(0,44)}
 extra[key]={n:summarizes(run(starts[key],cut=pred),main[key]) for n,pred in pds.items()}
# Compare actual reads/outputs for key stages (word GET vs data GET vs same-value write).
footprints={}
for key in ('SECOND','PARITY'):
 recs=[]
 for t,z in enumerate(main[key]):
  q=z['q']
  for r in z['commit']:
   m=mapkey(r)
   if m[:2] in ((0,44),(2,4),(2,12),(2,48)):
    recs.append(dict(stage=t,map=m,gets=sorted(q['gets'][m].items()),support=sorted(eff(r)&q['delta'].keys()),pre_X_values=[(list(c),q['pre'][c[0]][c[1]]) for c,v in m[4]],post_X_values=[(list(c),z['Y'][c[0]][c[1]]) for c,v in m[4]]))
 footprints[key]=recs
# Fixed established inputs only; diagnostic not a new search or a native run.
startup={}
for key in ('SECOND','PARITY'):
 x,h=starts[key];rows={}
 for tok in (st.ABSENT,65,26126):
  tl=(tok,)+(st.ABSENT,)*9
  z=run((x,x),tl);ss=summarizes(z,main[key])
  ss.update(token=tok,first_input_changes=coords(z[0]['q']['before'],z[0]['q']['after_input']),old_necessary_present=len(mapset(z)&necessary['RAW']),checkpoint_hashes=[sha(checkpoint(s['Y'],s['Hn'],t+1,tl,t+1,st.GRANT-s['requested_cost'])[1]) for t,s in enumerate(z)])
  rows[str(tok)]=ss
 z=run((patch(x,[(0,7,0)]),patch(h,[(0,7,0)])))
 rows['remove_external_child']=summarizes(z,main[key])
 startup[key]=rows
# Explicitly bind decisive new findings; these are counterfactual observations, not new authorization.
s=extra['SECOND']['write55_all'];assert s['f55']==[0]*10 and s['r2R0']==arr(main['SECOND'],(2,4))
assert not s['final_X_diff'] and not s['final_H_diff'] and s['field9']==phase(main['SECOND'])
for k in ('SECOND','PARITY'):
 assert all(extra[k]['W44_stage8_9']['all_xh_equal_per_stage'])
 assert extra[k]['write55_stage8_and_old9']['field9'][9]==0
 assert extra[k]['LOAD7_and_old9']['field9'][9]==0
 assert all(startup[k][str(t)]['field9'][5:]!=[2,0,2,0,2] for t in (st.ABSENT,65,26126))
 # The phase7 LOAD data operand is row2.field55, never the new row0.field55.
 rr=next(r for r in footprints[k] if r['stage']==7 and r['map'][:2]==(2,4))
 gets=dict(rr['gets']);assert (2,55) in gets and (0,55) not in gets
 rr=next(r for r in footprints[k] if r['stage']==8 and r['map'][:2]==(0,44))
 assert dict(rr['gets'])[(0,55)]==2 and rr['map'][4]==(((2,9),2),)
sys.setprofile(None)
reference={str(c):dict(raw_initial=X0[c[0]][c[1]],raw_final=main['RAW'][-1]['Y'][c[0]][c[1]],second_initial=X[c[0]][c[1]],second_final=main['SECOND'][-1]['Y'][c[0]][c[1]],parity_initial=XP[c[0]][c[1]],parity_final=main['PARITY'][-1]['Y'][c[0]][c[1]]) for c in ((0,54),(0,55),(2,9),(2,15),(2,16),(2,17),(2,55))}
result=dict(subject='b4c04d7f9eaa75ce16d72d844412e7c2a0ebecf8',locks=locks,locked_physics=18,raw_objects=45,manifest=44,complete_checkpoint_matches=20,parity_stage_records_matches=10,main_checkpoint_hashes=cps,old_map_presence=present,old_map_necessity={k:len(v) for k,v in necessary.items()},old_map_cuts=old_cuts,author_cuts=author,parity_group=parity,new_single_map_cuts=newcuts,additional_cuts=extra,actual_gets=footprints,startup=startup,reference_values=reference,main={k:summarizes(v,v) for k,v in main.items()},helper_counts=dict(counts),native_calls=len(forbidden))
(HERE/'jcc1b_second_round_parity_independent_result.json').write_bytes(canon(result)+b'\n')
print('COUNTS',dict(counts),'old',present,{k:len(v) for k,v in necessary.items()},'new cuts',{k:len(v) for k,v in newcuts.items()})
print('REFERENCE',reference)
for key in ('SECOND','PARITY'):
 for r in newcuts[key]:
  if r['stage']>=5 and r['map'][:2] in ((0,44),(2,4),(2,12),(2,48)):
   print('CUT',key,r['stage'],r['map'][:4],r['map'][4],'F',r['field9'][5:],'55',r['f55'],'P0',r['r2P0'],'R0',r['r2R0'],'X',r['final_X_diff'],'H',r['final_H_diff'])
 for n,r in extra[key].items():print('EXTRA',key,n,'F',r['field9'][5:],'55',r['f55'],'R0',r['r2R0'],'X',r['final_X_diff'],'H',r['final_H_diff'])
 for n,r in startup[key].items():print('START',key,n,'F',r['field9'][5:],'f54',r['f54'],'f55',r['f55'],'r2f9',r['r2f9'],'old',r.get('old_necessary_present'),'input',len(r.get('first_input_changes',[])))
