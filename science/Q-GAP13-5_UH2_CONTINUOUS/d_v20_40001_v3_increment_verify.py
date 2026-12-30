"""D incremental read-only verification; no machine transition. Run from workspace."""
import collections, gzip, hashlib, json, pathlib, sys, bisect
W=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve()
A=W/'audit_v3'; M=W/'audit_v2'; P=W/'audit_increment'; F=W/'audit_v20'
S='science/Q-GAP13-5_UH2_CONTINUOUS'
sha=lambda b:hashlib.sha256(b).hexdigest()
canon=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
files={'analyze_uh2_origin200_v20_40001_supply_organization_v3.py':'2f9698e9055eb06dd6085a523ba95893981d26f7f524fa4e30c7c368705f550f','a_uh2_origin200_v20_40001_supply_organization_v3_result.json':'4f0c9eada055332d78a4da5634e9224dbc4ee3a383992b9cd6f8425c9ed48aa0','UH2_ORIGIN200_MINIMAL_COMPOSITION_REQUIREMENTS_V1.json':'188350ebc04f37a11090d5d94bf6b3186a8712a589bad433e278231f50faaefe'}
for f,h in files.items():assert sha((A/f).read_bytes())==h
v2=M/S/'a_uh2_origin200_v20_40001_cell_causality_v2_result.json'; assert sha(v2.read_bytes())=='ceea29cecdeb0d6882d3762ffcdd9cc938dddf7d090460978ad13fe43915ff67'
V=json.loads(v2.read_bytes()); R=json.loads((A/list(files)[1]).read_bytes()); Q=json.loads((A/list(files)[2]).read_bytes())
D=json.loads((M/'independent_v2_result.json').read_bytes()); assert D['close_head313']=='88340703cfdc635b09f78e8ef423255d12d26f787bdce74e4eff863d411fee49'
sys.path.insert(0,str(F/'bases/U1-R/src')); from u1r import state as st, relations as rel
native=[]
def guard(fr,event,arg):
 if event=='call' and '/u1r/' in fr.f_code.co_filename and (fr.f_code.co_name.startswith(('step','advance','evolve','_evolve','prepare')) or fr.f_code.co_name in ('_successor','physical','_physical')):
  native.append(fr.f_code.co_name);raise RuntimeError('native forbidden')
def read_obj(d,f):
 b=b''
 for h in f['chunks']:
  candidates=[i/'data'/d/'objects'/h for i in (A,M,P,F)]
  z=next(p for p in candidates if p.is_file()).read_bytes();assert sha(z)==h;b+=z
 if not f['path'].endswith('.gz'):b=gzip.decompress(b)
 assert sha(b)==f['sha'] and len(b)==f['size'];return b
cache={};close={};manifest={}
def segment(d):
 if d not in manifest:
  m=json.loads((M/'data'/d/'manifest.json').read_bytes());f={x['path']:x for x in m['files']};raw=read_obj(d,f[d+'/CLOSE.json']);c=json.loads(raw)
  n=int(d.split('_')[1]); assert sha(raw)==m['anchor']==D['seal_chain'][n-1]['head'] and canon(c)==raw
  manifest[d]=f;close[d]=c
 return manifest[d],close[d]
def event(t):
 if t not in cache:
  d=f'segment_{(t-1)//128+1:05}';m,c=segment(d);nm=f'event_{t:05}.json.gz'; b=read_obj(d,m[d+'/'+nm]); raw=gzip.decompress(b)
  assert sha(b)==c['files'][nm]['sha256'] and sha(raw)==c['files'][nm]['raw_sha256'];e=json.loads(raw);assert e['tick']==t-1;cache[t]=e
 return cache[t]
def derive(e,r):
 X=tuple(map(tuple,e['pre_rel']));audit={};o=tuple(j for j,x in enumerate(X) if x[st.S]);a=tuple(j for j,x in enumerate(X) if x[st.S] in (2,3));rr=rel.derive(X,r['actor'],r['address'],e['tick'],o,a,audit=audit)
 assert rr is not None and rr.kind==r['kind'] and list(rr.word)==r['word']
 assert [[list(k),v] for k,v in rr.reads]==r['reads'] and [[list(k),v] for k,v in rr.writes]==r['writes']
 return {'actual_GET':[[list(k),v] for k,v in audit['consumed']],'old_only':[[list(k),v] for k,v in audit['old_only']]}
def rows(e):return e['image']['world']['base']['rows']
def supply(e):
 return [r for r in e['accepted'] if r['actor']==0 and r['kind'] in ('READ','LOAD') and any(k==[0,st.R0] for k,v in r['writes'])]
def projection(rs):return [dict(kind=r['kind'],address=r['address'],word=r['word'],value=next(v for k,v in r['writes'] if k==[0,st.R0])) for r in rs]
sp=R['supply_provenance'];timeline=[];counts=collections.Counter();all_steps=[];groups=V['child']['supply_step_groups'];refer={r['r0_supply_step'] for r in V['firstfill_relations']}
# root verification from the immutable prior directly retrieved root
m1=json.loads((F/'data/segment_00001/manifest.json').read_bytes());root=json.loads(gzip.decompress(read_obj('segment_00001',next(f for f in m1['files'] if f['path']=='boundary_00000.json.gz'))))
assert root['sha256']==sha(canon(root['image']))=='4bd77a2f9d7c390e042c1ad381e029d1ff0a873d5390333efb0e012bec4d1ce4'
r0=root['image']['world']['base']['rows'][0][st.R0];assert r0==sp['root_r0_initial']==V['founder']['initial_r0']
origin=0; origin_group=[]; supply_witness={x['step']:x for x in sp['supply_witness_with_actual_get']}
sys.setprofile(guard)
try:
 for g in groups:
  t=g['step'];assert not all_steps or t>all_steps[-1];all_steps.append(t);e=event(t);rs=supply(e);p=projection(rs);assert p==g['co_suppliers'] and p
  pre=e['pre_rel'][0][st.R0];post=rows(e)[0][st.R0];assert pre==r0 and post==g['value'] and all(x['value']==post for x in p)
  effective=pre!=post
  if effective:origin=t;origin_group=p
  ww=[]
  for rr in rs:
   z=derive(e,rr);ww.append(dict(kind=rr['kind'],address=rr['address'],word=rr['word'],**z));counts['all_supply_relations']+=1
  if t in refer:
   a=supply_witness[t];assert (a['before'],a['after'],a['effective'])==(pre,post,effective)
   assert all({k:x[k] for k in ('kind','address','word','actual_GET','old_only')}==y for x,y in zip(a['group'],ww)) and len(a['group'])==len(ww)
   counts['refer_effective' if effective else 'refer_same']+=1
  counts['all_effective' if effective else 'all_same']+=1
  timeline.append(dict(step=t,before=pre,after=post,effective=effective,origin=origin,origin_group=origin_group,group=ww));r0=post
 traces={x['cell']:x for x in sp['all_firstfill_trace']};seen=[];origins=[]
 for f in V['firstfill_relations']:
  t=f['step']; e=event(t); idx=bisect.bisect_left(all_steps,t)-1;assert idx>=0;g=timeline[idx];a=traces[f['cell']]
  assert g['step']==f['r0_supply_step']==a['latest_supply_step'] and g['after']==e['pre_rel'][0][st.R0]==f['value']==a['value']
  assert (g['before'],g['after'],g['effective'],g['origin'],g['origin_group'])==(a['latest_supply_before'],a['latest_supply_after'],a['latest_supply_effective'],a['effective_origin_step'],a['effective_origin_suppliers'])
  assert a['effective_origin_kind']==('ROOT' if g['origin']==0 else 'PAYLOAD_SUPPLY')
  assert a['firstfill_step']==t and a['gap_steps']==t-g['origin']
  seen.append(dict(cell=f['cell'],firstfill=t,latest=g['step'],effective=g['effective'],origin=g['origin'],value=f['value']))
  if not g['effective']:origins.append(g['origin'])
 assert len(origins)==21 and sorted(set(origins))==sp['same_value_firstfill_origin_steps']
 # independent fixed-set cover by actual write projection, enumerate single removals
 dist=collections.Counter();split=collections.Counter();allw=0;removable=0;essential=0
 ff_keys={(x['step'],x['cell']) for x in V['firstfill_relations']}
 v3changes={(x['step'],x['cell']):x for x in R['co_production_fixed_set']['per_change']}
 for item in V['child']['change_writer_census']:
  t,c=item['step'],item['cell'];e=event(t);k=[1,st.M+c];rs=[r for r in e['accepted'] if r['actor']==0 and r['kind']=='WRITE' and [k,item['new']] in r['writes']]
  assert e['pre_rel'][1][st.M+c]==item['old'] and rows(e)[1][st.M+c]==item['new']; a=v3changes[t,c];n=len(rs);assert n==a['writer_count'] and n>=1 and a['writer_addresses']==[r['address'] for r in rs]
  rem=[r['address'] for i,r in enumerate(rs) if any([k,item['new']] in r2['writes'] for j,r2 in enumerate(rs) if i!=j)]
  assert rem==a['locally_removable_writers'];allw+=n;removable+=len(rem);essential+=n-len(rem);dist[n]+=1;split['firstfill' if (t,c) in ff_keys else 'overwrite']+=1
 assert allw==273 and removable==181 and essential==92 and len(v3changes)==163
 # fresh raw observations of 7 upstream events, using actual accepted/offered/rejected
 controls=[]
 for a in R['upstream_control_events']['events']:
  e=event(a['step']);pre=e['pre_rel'][0];post=rows(e)[0];assert [pre[st.P0],post[st.P0],pre[st.R0],post[st.R0]]==[a['pre_p0'],a['post_p0'],a['pre_r0'],a['post_r0']]
  ptr=[r for r in e['accepted'] if r['kind'] in ('NEXT0','SET0','ZERO0') and any(k==[0,st.P0] for k,v in r['writes'])]
  assert [dict(address=r['address'],kind=r['kind'],word=r['word'],new_p0=next(v for k,v in r['writes'] if k==[0,st.P0])) for r in ptr]==a['accepted_pointer']
  rej={(r['actor'],r['address']) for r in e['rejected_noncomposable_conflict']}
  def rejected(kinds):return [dict(actor=r['actor'],address=r['address'],kind=r['kind'],word=r['word'],writes=[[k[0],k[1],v] for k,v in r['writes']]) for r in e['offered'] if (r['actor'],r['address']) in rej and r['kind'] in kinds]
  assert rejected(('NEXT0','SET0','ZERO0'))==a['rejected_pointer'] and rejected(('READ','LOAD'))==a['rejected_supply']
  assert not supply(e) and not any(r['actor']==0 and r['kind']=='WRITE' and (3*r['word'][2]+r['word'][3])%2==0 for r in e['offered'])
  assert pre[st.R0]==post[st.R0] and a['conflict_fields']==e['conflict'] and a['gate']==e['gate']
  controls.append(dict(step=a['step'],pre_p0=pre[st.P0],post_p0=post[st.P0],r0=post[st.R0],pointer_rejected=len(a['rejected_pointer']),supply_rejected=len(a['rejected_supply'])))
finally:sys.setprofile(None)
assert not native
print(json.dumps(dict(status='LIMITED_ACCEPTANCE_V3_WITH_CONSUMER_SCHEMA_CORRECTIONS',reviewed='163783c289c6b9e8b7de7e64a48e96beda285bae',production='430d3dad4ca6251c861843ed886789826e62d8ec',root_r0=sp['root_r0_initial'],group_events=len(groups),counters=counts,verified_event_count=len(cache),origin_steps=sorted(set(origins)),payload_origin_count=sum(x!=0 for x in origins),distinct_payload_origins=len(set(x for x in origins if x)),root_origin_count=origins.count(0),firstfills=seen,same_value_firstfills=[x for x in seen if not x['effective']],timeline=timeline,coverage=dict(distribution=dist,split=split,relations=allw,removable=removable,essential=essential),controls=controls,consumer_defects=dict(same_value_named_field_actual_size=len(sp['same_value_firstfill_trace']),actual_same_value_size=len(origins),all_origin_steps=len({x['origin'] for x in seen}),r3_statement=Q['requirements'][2]['statement'],r1_statement=Q['requirements'][0]['statement']),native_calls=native),sort_keys=True,indent=2))
