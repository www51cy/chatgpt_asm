#!/usr/bin/env python3
"""D independent audit of cross-row causal production and synchronization failure.
Pure phase projections in a fixed ten-index window, no native transition."""
import ast,collections,gzip,hashlib,json,pathlib,sys
HERE=pathlib.Path(__file__).resolve().parent;ROOT=HERE.parents[1]
RAW=ROOT/'artifacts/U1_R_UNIFIED/unified_history_v2/jcc1b_native10_run'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def same(a,b):return canon(a)==canon(b)
locks={
'verify_jcc1b_set0_inherited_seed_boundary_revision.py':'29ad28ffc7508ef9e5fe464f5ef56c27fad4722f43362e0d5d1f4cbb7747d997',
'jcc1b_material_rule_consumption_analysis_result.json':'53ed39d1f197c152a92039ff4fcd90dac3fb1fefc7a6e807921e09abb4177297',
'JCC1B_MATERIAL_RULE_FORMATION_INDEPENDENT_AUDIT.md':'479768c5726b48b57dce4443439c7304a9685197e794c07e25d0e02a0fe01a0f',
'jcc1b_material_rule_formation_independent_result.json':'b0348369f577dacd3ef96e00b41cd88e42a3b4e3e4684d1b93cf29af7e476b38',
'jcc1b_material_rule_metadata_correction.py':'195ba2cf88a4926bd4e81c1e713ca0b8df56b697f222f25b9cdab26482a4594f',
'jcc1b_material_rule_metadata_correction.json':'7f40d6a1656baeeef938be752163bc6d0cce036dcb87882d833bef078953a990',
'jcc1b_multirule_crossrow_feedback_analysis.py':'611e426f0a80abf808820274c6d3bdd1074696f5c720bff35ee70953e428e094',
'jcc1b_multirule_crossrow_feedback_analysis_result.json':'3b09ebef566feadd100c233d423c3635b7c35b69caba45f648106741cfe7fbca',
'jcc1b_sync_startup_crossrow_test.py':'6b6a84234ee57c2b29fa5fa6f5e623aa91388552be79e29add462371135b452b',
'jcc1b_sync_startup_crossrow_test_result.json':'7e9d8b55d7bdeacb5f7901e6d158da6b2aa9c57128aa3d7ee6b6aac995105d8e',
'jcc1b_synced_widechar_startup_analysis.py':'d9383b396ec4e61606b49e3e39136912cebe0434eae1e67453246b775eadab8b'}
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
A=read(HERE/'jcc1b_multirule_crossrow_feedback_analysis_result.json')
B=read(HERE/'jcc1b_sync_startup_crossrow_test_result.json')
C=read(HERE/'jcc1b_material_rule_metadata_correction.json')
old=read(HERE/'jcc1b_material_rule_consumption_analysis_result.json')
assert C['corrected_metadata']['stage4_pre_word_addr8']==old['stage_records'][4]['word_addr8']==[2,1,0,0]
assert C['corrected_metadata']['stage5_pre_word_addr8']==old['stage_records'][5]['word_addr8']==[0,1,0,0]
assert C['corrected_metadata']['stage4_after_field17_write_word_addr8']==[0,1,0,0] and [0,17,2,0] in old['stage_records'][4]['material_changes']
sys.setprofile(guard)
raw=[gzip.decompress((RAW/f'boundary_{i:02}.json.gz').read_bytes()) for i in range(11)]
ws=[uh.restore_uh2(x) for x in raw]
X0,H0,tape=ws[0].base.rows,ws[0].history,ws[0].base.tape
assert tape==(st.ABSENT,)*10
X,H=patch(X0,A['initial']['patch']),patch(H0,A['initial']['patch'])
assert same(coords(X0,X),A['initial']['X_patch_delta']) and coords(H,X)==[[1,2,1,0],[2,2,2,3]]
assert len(coords(X0,X,9,101))==8 and coords(X0,X,0,9)==[[0,7,0,517]]
def run(start,tokens=tape,cut=lambda t,m:False):
 x,h=start;out=[]
 for t in range(10):
  q=prep(x,h,t,tokens[t]);remove={mapkey(r) for r in q['eligible'] if cut(t,mapkey(r))}
  z=finish(q,remove);x,h=z['Y'],z['Hn'];assert st.legal(h,t)
  counts['projected_phases']+=1;out.append(z)
 return out
def phase(z):return [s['Y'][0][9] for s in z]
def mapset(z):return {(t,mapkey(r)) for t,s in enumerate(z) for r in s['commit']}
def vals_at(z,c):return [s['Y'][c[0]][c[1]] for s in z]
def eventlist(z):return [[t,*m] for t,s in enumerate(z) for m in s['mat']]
def summarize(z,ref):
 return dict(field9=phase(z),field46=vals_at(z,(0,46)),row2_15=vals_at(z,(2,15)),row2_16=vals_at(z,(2,16)),row2_17=vals_at(z,(2,17)),R0_0=vals_at(z,(0,4)),R0_2=vals_at(z,(2,4)),P0_2=vals_at(z,(2,2)),new_commits=[(t,m) for t,m in sorted(mapset(z)) if m[:4] not in prefix],new_events=[m for m in eventlist(z) if tuple(m[1:3]) not in old_coords],final_X_diff=coords(ref[-1]['Y'],z[-1]['Y']),final_H_diff=coords(ref[-1]['Hn'],z[-1]['Hn']))
def expr(z,e):return [t for t,m in sorted(mapset(z)) if m[:4]==e]
baseline=run((X0,H0));cand=run((X,H))
assert phase(baseline)==phase(cand)==[0,0,0,0,0,2,0,2,0,2]
base=sorted(mapset(baseline));have=mapset(cand);assert len(base)==23
old_coords={tuple(c) for _,m in base for c,v in m[4] if 9<=c[1]<101}
prefix=set()
for w in ws:
 y=w.base.rows;active=tuple(j for j,r in enumerate(y) if r[1] in (2,3));occ=tuple(j for j,r in enumerate(y) if r[1])
 for j in active:
  for addr in range(0,92,4):
   r=rel.derive(y,j,addr,w.base.tick,occ,active)
   if r is not None:prefix.add(mapkey(r)[:4])
for t,s in enumerate(baseline):
 w,cp=checkpoint(s['Y'],s['Hn'],t+1,tape,t+1,st.GRANT-s['requested_cost']);assert cp==raw[t+1]
 e=json.loads(gzip.decompress((RAW/f'event_{t+1:02}.json.gz').read_bytes()))
 assert same([mapkey(r) for r in s['commit']],[(r['actor'],r['address'],r['kind'],r['word'],r['writes']) for r in e['committed_participating']])
for t,s in enumerate(cand):
 rec=A['stage_records'][t];q=s['q'];w,cp=checkpoint(s['Y'],s['Hn'],t+1,tape,t+1,st.GRANT-s['requested_cost'])
 assert sha(cp)==rec['checkpoint_sha256'] and same(w.image(),rec['checkpoint_image'])
 assert rec['requested_cost']==s['requested_cost'] and same(s['mat'],rec['material_changes']) and same(s['ctrl'],rec['control_changes'])
 assert same([mapkey(r) for r in s['commit']],rec['commits']) and same([mapkey(r) for r in q['offers']],rec['offers']) and same([mapkey(r) for r in q['eligible']],rec['eligible'])
 support=[dict(map=mapkey(r),support=sorted(eff(r)&q['delta'].keys()),actual_gets=sorted(q['gets'][mapkey(r)].items())) for r in s['commit']]
 assert same(support,rec['support'])
assert same(summarize(cand,cand)['new_events'],A['new_relations_and_materials']['new_material_events'])
assert set(m[:4] for t,m in have if m[:4] not in prefix)=={(x[0],x[1],x[2],tuple(x[3])) for x in A['new_relations_and_materials']['all_new_committed_expressions']}
# Necessary old-map identity and causal persistence separately.
actual_old={};cuts={}
for k,st0,z in [('raw',(X0,H0),baseline),('candidate',(X,H),cand)]:
 rows=[]
 for t,m in base:
  if (t,m) not in mapset(z):rows.append(dict(stage=t,map=m,present=False));continue
  alt=run(st0,cut=lambda i,n:i==t and n==m)
  rows.append(dict(stage=t,map=m,present=True,F_changed=phase(alt)[5:]!=phase(z)[5:],field9=phase(alt),final_X_diff=coords(z[-1]['Y'],alt[-1]['Y']),final_H_diff=coords(z[-1]['Hn'],alt[-1]['Hn'])))
 actual_old[k]={(t,m) for (t,m),r in zip(base,rows) if r.get('F_changed')};cuts[k]=rows
assert len(actual_old['raw'])==11 and actual_old['raw']==actual_old['candidate']
assert len(set(base)&have)==18 and len(set(base)-have)==5
assert phase(run((X0,H0),cut=lambda t,m:(t,m) in set(base)-have))==phase(baseline)
# Independently re-evaluate all author diagnostic cuts and EVERY nonexact-old committed map.
W=(0,36,'WRITE',(0,2,0,0));R=(0,36,'READ',(0,1,0,0));LA=(2,4,'LOAD',(2,0,2,0));LB=(2,4,'LOAD',(2,0,2,2));S=(2,12,'SET0',(1,0,0,1))
preds={
'suppress_all_non_old_relations':lambda t,m:not ((m[0]==0 and m[1] in (0,4)) or (m[0] in (1,2) and m[1]==48)),
'single_cut_stage1_field46_producer':lambda t,m:t==1 and m[0]==2 and m[1]==48 and ((0,46),2) in m[4],
'cut_W36_stage2':lambda t,m:t==2 and m[:4]==W,
'cut_LOAD4_all':lambda t,m:m[:3]==(2,4,'LOAD'),
'cut_READ36_stage8':lambda t,m:t==8 and m[:4]==R,
'cut_READ36_all':lambda t,m:m[:4]==R,
'suppress_SET0_only':lambda t,m:m[:4]==S}
author={}
for n,pred in preds.items():
 alt=run((X,H),cut=pred);ss=summarize(alt,cand);r=A['causal_diagnostics'][n]
 assert same(ss['field9'],r['field9']) and same([m for m in ss['final_X_diff'] if m[1]>=9],r['final_material_diff']) and same([m for m in ss['final_X_diff'] if m[1]<9],r['final_control_diff']) and same(ss['final_H_diff'],r['final_H_diff']),n
 assert same(sorted({m[:4] for t,m in mapset(alt) if m[:4] not in prefix}),r['new_committed_expressions'])
 author[n]=ss
newcuts=[]
for t,m in sorted(have-set(base)):
 alt=run((X,H),cut=lambda i,n:i==t and n==m)
 newcuts.append(dict(stage=t,map=m,**summarize(alt,cand)))
# Group-level necessity, separate from stage-local delay/recovery.
group_preds={'LOAD_B_all':lambda t,m:m[:4]==LB,'LOAD_B_stages4_5':lambda t,m:t in (4,5) and m[:4]==LB,'WRITE36_all':lambda t,m:m[:4]==W}
groups={n:summarize(run((X,H),cut=p),cand) for n,p in group_preds.items()}
# Fixed synchronized-history tests plus inherited-control ablations and same-token paired controls.
def startup(name,start,tok,author_arm=None):
 tokens=(tok,)+(st.ABSENT,)*9;z=run(start,tokens)
 w,b=checkpoint(start[0],start[1],0,tokens,0,st.GRANT)
 cp_hashes=[]
 for t,s in enumerate(z):
  q=s['q'];ww,bb=checkpoint(s['Y'],s['Hn'],t+1,tokens,t+1,st.GRANT-s['requested_cost']);cp_hashes.append(sha(bb))
  if author_arm:
   r=author_arm['stage_records'][t]
   assert same(s['mat'],r['material_changes']) and same(s['ctrl'],r['control_changes']) and s['requested_cost']==r['requested_cost']
   assert same([mapkey(x) for x in s['commit']],r['committed_maps']) and same(coords(q['before'],q['after_input']),r['input_changes']) and same(sorted(q['delta']),r['delta_coords'])
 if author_arm:assert sha(b)==author_arm['start_checkpoint_sha256'] and same((z[-1]['Y'],z[-1]['Hn']),author_arm['final_state'])
 q=z[0]['q'];word_diffs={f'{j}:{addr}':dict(pre=list(q['before'][j][9+addr:13+addr]),post_input=list(q['after_input'][j][9+addr:13+addr])) for j,addr in ((0,36),(2,4),(2,8),(2,12))}
 return dict(token=tok,initial_delta=coords(start[1],start[0]),initial_cp=sha(b),checkpoint_sha256=cp_hashes,old_necessary_present=len(mapset(z)&actual_old['raw']),first_input_changes=coords(q['before'],q['after_input']),input_word_changes=word_diffs,input_summary_row2=[q['before'][2][9:14],q['after_input'][2][9:14]],all_commits=sorted(mapset(z)),**summarize(z,cand))
startup_arms={}
for tok in (st.ABSENT,65,26126):
 k=str(tok);startup_arms['sync_'+k]=startup('sync_'+k,(X,X),tok,B['arms'][k])
 if tok!=st.ABSENT:startup_arms['inherited_'+k]=startup('inherited_'+k,(X,H),tok)
# Individual existing history differences, not added external seeds.
startup_arms['row1_delta_only']=startup('row1_delta_only',(X,patch(H,[(2,2,X[2][2])])),st.ABSENT)
startup_arms['row2_delta_only']=startup('row2_delta_only',(X,patch(H,[(1,2,X[1][2])])),st.ABSENT)
# Remove externally preinstalled cross-row child link, retaining all other material cells.
startup_arms['no_child_handle']=startup('no_child_handle',(patch(X,[(0,7,X0[0][7])]),patch(H,[(0,7,H0[0][7])])),st.ABSENT)
sys.setprofile(None)
reference={f'{j},{k}':dict(raw_initial=X0[j][k],candidate_initial=X[j][k],raw_final=baseline[-1]['Y'][j][k],candidate_final=cand[-1]['Y'][j][k]) for j,k in [(0,46),(2,15),(2,16),(2,17)]}
result=dict(subject='2e4ef69e88c32b1e545c16dc5dfbca3484c5cc41',locks=locks,raw_objects=45,manifest=44,locked_physics=18,checkpoint_main_matches=20,sync_phase_records_matches=30,old_maps_present=len(have&set(base)),necessary_old_count={k:len(v) for k,v in actual_old.items()},old_map_cuts=cuts,author_cuts=author,new_single_map_cuts=newcuts,additional_group_cuts=groups,startup=startup_arms,reference_values=reference,main=summarize(cand,cand),helper_counts=dict(counts),native_calls=len(forbidden))
(HERE/'jcc1b_crossrow_feedback_startup_independent_result.json').write_bytes(canon(result)+b'\n')
print('COUNTS',counts,'old',result['old_maps_present'],result['necessary_old_count'],'reference',reference)
for r in newcuts:print('CUT',r['stage'],r['map'][:4],r['map'][4], 'F',r['field9'][5:],'END',r['final_X_diff'],'H',r['final_H_diff'])
for k,r in groups.items():print('GROUP',k,'F',r['field9'][5:],'46',r['field46'],'END',r['final_X_diff'],'H',r['final_H_diff'])
for k,r in startup_arms.items():print('START',k,'F',r['field9'][5:],'new',r['new_events'],'old',r['old_necessary_present'],'input',len(r['first_input_changes']))
