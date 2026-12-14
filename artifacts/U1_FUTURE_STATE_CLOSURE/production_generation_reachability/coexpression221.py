"""§221 read-only archival analysis. No machine step or new physical rule.
Verify §200/201/202 logical files and full checkpoint payloads, then compare
actual native control reachability and later changed selfwrites on matched arms.
Root labels from §220 are observational, not counterfactual causal identities.
"""
import collections as C, csv, gzip, hashlib, json, pathlib, sys, tempfile, subprocess
P=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve(); D=P/'inputs'; O=P/'outputs'; O.mkdir(exist_ok=True)
H=lambda b:hashlib.sha256(b).hexdigest()
def raw(d,n):
 p=d/n
 return p.read_bytes() if p.exists() else gzip.decompress(pathlib.Path(str(p)+'.gz').read_bytes())
def manifest(d):
 rs=[l.split() for l in (d/'SHA256SUMS').read_text().splitlines()]
 for h,n in rs:assert H(raw(d,n))==h,(d,n)
 return len(rs)
def cp(d,n):
 c=json.loads(raw(d,n)); assert H(json.dumps(c['payload'],sort_keys=True,separators=(',',':'),ensure_ascii=False).encode())==c['sha256'];return c['payload']
def decode(v):
 if not isinstance(v,dict):return v
 if v['__asm_type__'] in ('dict','counter'):return {k:decode(x) for k,x in v['items']}
 if v['__asm_type__'] in ('list','tuple','set','frozenset'):return [decode(x) for x in v['items']]
 raise ValueError(v)
fields=['uid','parent','gen','mem','born','live','pc','ptr','reg','child','halt','fault']
def nodes(p):return sorted([[n[k] for k in fields] for n in map(decode,p['nodes'])])
def states(d):return dict(json.loads(l) for l in raw(d,'states.jsonl').splitlines())
def arm_edit(c,s,expected):
 assert {k:v for k,v in c.items() if k not in ('nodes','run_id')}=={k:v for k,v in s.items() if k not in ('nodes','run_id')}
 a,b=nodes(c),nodes(s);assert len(a)==len(b);dif=[]
 for x,y in zip(a,b):
  assert x[:3]==y[:3] and x[4:]==y[4:]
  dif.extend((x[0],j,v,w) for j,(v,w) in enumerate(zip(x[3],y[3])) if v!=w)
 assert dif==[(2,*x) for x in expected],dif
 return dif
def row(e):return e['tick'] if isinstance(e,dict) else e[1]
def interval(e,k,lo,hi):return [x for x in e[k] if lo<=row(x)<hi]
def n2(ns,u=2):return next((x for x in ns if x[0]==u),None)
def word(n,pc):return tuple(n[3][48+4*pc:52+4*pc])
def text(w):return ''.join(map(str,w))
def norm(w):
 a,b,c,d=w;op=3*a+b;arg=3*c+d
 return op,arg%2 if op==2 else (0,2,3)[arg%3] if op==3 else arg

def save(n,h,r):
 with (O/n).open('w',newline='') as f:w=csv.writer(f,lineterminator='\n');w.writerow(h);w.writerows(r)
N,X,Y=D/'run200',D/'run201',D/'run202';counts=[manifest(x) for x in (N,X,Y)];assert counts==[6,7,12],counts
assert json.loads((D/'protocol201.json').read_text())['end_exclusive']==22132
assert json.loads((D/'protocol202.json').read_text())['cut']==15359
E=json.loads(raw(N,'events.json')); S=states(N);assert list(S)==list(range(68488))
c=cp(X,'common.json'); assert c['next_tick']==15359 and nodes(c)==S[15358]
assert c['pool_class']==cp(N,'start.json')['pool_class']
# Match native prefix for all list-valued event fields using exact checkpoint offsets,
# including classes whose records do not share a tick representation.
pool=dict(c['pool_state']['items']);keys=[k for k,v in E.items() if isinstance(v,list) and isinstance(pool.get(k),dict) and pool[k].get('__asm_type__') in ('list','tuple')];cs={k:decode(pool[k]) for k in keys}
assert len(keys)==49,keys
for k in keys:assert E[k][:len(cs[k])]==cs[k],k
arms=[('11',N,None,[]),('10',X,'withdrawal.json',[(57,2,0)]),('01',Y/'old_removed','start.json',[(68,0,2)]),('00',Y/'both_removed','start.json',[(57,2,0),(68,0,2)])]
summary=[];gates=[];epochs=[];timeline=[];first=[];formed=[];native_slots=[];matches={};slot_counts={};formation_detail=[];effect=[]
for arm,d,startfile,edits in arms:
 F=E if arm=='11' else json.loads(raw(d,'events.json')); st=S if arm=='11' else states(d); start=c if arm=='11' else cp(d,startfile); ed=arm_edit(c,start,edits)
 assert start['next_tick']==15359
 if arm=='10':assert list(st)==list(range(22132)) and all(st[t]==S[t] for t in range(15359))
 if arm in ('01','00'):assert list(st)==list(range(15359,22132))
 if arm!='11':
  end=cp(d,'end.json');assert end['next_tick']==22132 and nodes(end)==st[22131]
  ep=dict(end['pool_state']['items']);es={k:decode(ep[k]) for k in keys};assert all(es[k]==F[k] for k in keys)
  assert all(F[k][:len(cs[k])]==cs[k] for k in keys)
  a=[json.loads(l) for l in raw(d,'attempts.jsonl').splitlines()]
  lo=0 if arm=='10' else 15359
  assert a==[[kind,t] for t in range(lo,22132) for kind in ('attempt','done')],(arm,a[:4])
 # 4, mutually exclusive archived native trace/flow sources: PC9 WRITE cannot be
 # executed by the LocalFlow relative-flow branch; include flow and special branch
 # records in the control-path projection, not merely trace counts.
 T=C.defaultdict(list); Q=C.defaultdict(list); G=C.defaultdict(list); W=C.defaultdict(list)
 for i,z in enumerate(F['trace']):
  if z['uid']==2 and 15359<=z['tick']<22132:T[z['tick']].append((i,z))
 for k in ('flow_events','relation_branch_events','alternate_branch_events'):
  for i,z in enumerate(F[k]):
   if z['uid']==2 and 15359<=z['tick']<22132:Q[z['tick']].append((k,i,z))
 for i,z in enumerate(F['generic_writes']):
  if z['uid']==2 and 84<=z['address']<88 and 15359<=z['tick']<22132:G[z['tick']].append((i,z))
 for i,z in enumerate(F['provenance']):
  if z['recipient']==2 and 84<=z['ptr']<88 and 15359<=z['tick']<22132:W[z['tick']].append((i,z))
 # UID2's parent is already reclaimed at this cut, so all writes to the PC9
 # word are gate changes or its own native writes. No hidden ancestral channel.
 assert all(z['writer']==2 and z['selfwrite'] for v in W.values() for i,z in v)
 old=n2(nodes(start));assert old and old[5];w=list(word(old,9));prev=n2(nodes(start));av=0;av_live=0;pre_av=0;ss=0;cs9=0;flow9=0;prior9=0;allrows=0;changes=[];p9=[];first9=None;rec=[];sem_intervals=[];last_sem=None;word_tick0=None;pre_reclaim=None;post_reclaim=None;last_word=None
 for t in range(15359,22132):
  n=n2(st[t]); prevword=w.copy()
  if not n:
   assert not G[t] and not W[t] and not any(z['pc']==9 for _,z in T[t]) and not any(z['pc']==9 for _,_,z in Q[t]),(arm,t)
   if prev is not None:
    assert ['RECLAIM',t,2] in F['events'];post_reclaim=t
   else:assert not T[t] and not Q[t]
   prev=None;continue
  assert prev is not None
  for i,g in G[t]:
   j=g['address']-84;assert w[j]==g['old'];before=text(w);w[j]=g['new'];assert text(w)==g['program_after'][36:40]
   if before!=text(w):gates.append([arm,t,'gate',i,g['address'],before,text(w),g['state_sha256']]);changes.append((t,'gate',before,text(w)))
  # Gate-updated word before actual native instruction. For UID2 only one
  # traced native instruction per tick in this data; check rather than assume.
  assert len(T[t])<=1,(arm,t,T[t]);assert len(W[t])<=1
  pre9=norm(w); pre_av+=int(pre9==(2,1) and prev[5])
  for i,z in T[t]:
   if z['pc']==9:
    assert pre9==(z['op'],z['arg']),(arm,t,w,z)
    if first9 is None:first9=t
    p9.append([arm,t,i,text(w),z['op'],z['arg'],z['ptr'],z['reg'],int(pre9==(2,1))]);ss+=int(pre9==(2,1));cs9+=int(pre9==(2,0));prior9+=int(t<20831)
  for k,i,z in Q[t]:
   if z['pc']==9:
    flow9+=1;prior9+=int(t<20831)
    if first9 is None:first9=t
    # In this corpus PC9 flow events exist only for a different normalized op.
    assert pre9[0]!=2,(arm,t,k,z,w)
  for i,z in W[t]:
   j=z['ptr']-84;assert w[j]==z['old'];before=text(w);w[j]=z['new'];assert T[t] and T[t][0][1]['pc']==z['instruction_pc'];
   if before!=text(w):gates.append([arm,t,'selfwrite',i,z['ptr'],before,text(w),'']);changes.append((t,'selfwrite',before,text(w)))
  assert tuple(w)==word(n,9),(arm,t,w,word(n,9));allrows+=1
  sem=norm(w);av+=int(sem==(2,1));av_live+=int(sem==(2,1) and n[5] and not n[10] and not n[11])
  if last_sem!=sem or last_word!=text(w):
   if last_word is not None:sem_intervals.append([arm,word_tick0,t,last_word,*last_sem])
   word_tick0=t;last_sem=sem;last_word=text(w)
  if 15369<=t<=15377 or t in (16183,16315,16393,16579,16933,17288,20830,20831,21770,21771):
   timeline.append([arm,t,prev[6],n[6],text(word(prev,5)),text(word(n,5)),text(w),';'.join(f'{z["pc"]}:{z["op"]}:{z["arg"]}' for _,z in T[t]),';'.join(f'{k}:{z["pc"]}:{z.get("next_pc")}' for k,_,z in Q[t])])
  prev=n
 if last_word is not None:sem_intervals.append([arm,word_tick0,post_reclaim or 22132,last_word,*last_sem])
 epochs.extend(sem_intervals);native_slots.extend(p9)
 # Actual changed program selfwrites and child writes, with exact corresponding
 # provenance/check/source trace (if native READ/LOAD, no ambiguous receipt).
 tr=C.defaultdict(list)
 for i,z in enumerate(F['trace']):tr[(z['uid'],z['tick'],z['pc'],z['op'],z['ptr'])].append((i,z))
 assert len(F['provenance'])==len(F['copy_checks'])
 g=[];p=[]
 for i,(z,q) in enumerate(zip(F['provenance'],F['copy_checks'])):
  if z['writer']!=2 or not (15359<=z['tick']<22132) or not z['changed']:continue
  assert (z['tick'],z['writer'],z['recipient'],z['ptr'],z['instruction_pc'])==(q['tick'],q['writer'],q['recipient'],q['ptr'],q['pc'])
  trr=tr[(2,z['tick'],z['instruction_pc'],2,z['ptr'])];assert len(trr)==1 and trr[0][1]['arg']==z['selfwrite'];ti=trr[0][0]
  src=q.get('source') or {};si='';
  if src.get('op') in (1,6):
   sx=tr[(2,src['tick'],src['pc'],src['op'],src['ptr'])];assert len(sx)==1 and sx[0][0]<ti and src['value']==z['new'];si=sx[0][0]
  if z['selfwrite']:
   g.append(z);formed.append([arm,i,z['tick'],z['instruction_pc'],z['ptr'],z['old'],z['new'],ti,si,src.get('tick',''),src.get('op',''),src.get('pc',''),src.get('ptr',''),src.get('value','')])
  else:p.append(z)
 assert len(g)==sum(z['writer']==2 and z['band']=='program' and z['changed'] and 15359<=z['tick']<22132 for z in F['selfwrites_all'])
 b=[e for e in F['events'] if e[0]=='BIRTH' and 15359<=e[1]<22132]
 f72=[(i,z) for i,z in T[15372] if z['pc']==5];q72=[(k,i,z) for k,i,z in Q[15372] if z['pc']==5];assert len(f72)+len(q72)==1
 j=n2(st[15372]);assert j is not None
 first.append([arm,text(word(n2(nodes(start)),5)),text(word(n2(nodes(start)),9)),2 if f72 else q72[0][2]['op'],j[6],int(any(z['pc']==9 and z['op']==2 and z['arg']==1 for _,z in T[15376])),first9,prior9,ss,cs9,flow9])
 assert first[-1][4]==(6 if arm[0]=='1' else 1)
 assert first[-1][5]==int(arm[0]=='1')
 if arm[0]=='0':assert first9==21771 and prior9==ss==len(g)==0 and av>0
 summary.append([arm,allrows,av,av_live,pre_av,ss,cs9,flow9,first9,len(g),len(p),len(b),sum(z['instruction_pc']==2 for z in p),sum(z['instruction_pc']==5 for z in p),sum(z['instruction_pc']==9 for z in p),';'.join(str(e[1]) for e in b)])
 slot_counts[arm]={'native_trace':sum(map(len,T.values())),'flow_and_branch':sum(map(len,Q.values()))}
assert [r[9:12] for r in summary]==[[3,62,3],[7,66,1],[0,648,0],[0,648,0]],summary
assert [r[5] for r in summary]==[9,16,0,0]
for j,n in [(5,'actual_PC9_WRITE1'),(9,'changed_self_program'),(10,'changed_child_program'),(11,'new_births')]:
 y=[r[j] for r in summary];effect.append([n,*y,y[0]-y[1]-y[2]+y[3],y[0]-y[2],y[1]-y[3],y[0]-y[1],y[2]-y[3]])
# Re-extract §220 root observations from raw archive with its existing program.
# Only compare input projections needed in this study, no dependency on chat.
with tempfile.TemporaryDirectory() as td:
 subprocess.run([sys.executable,str(P/'analysis/lineage220.py'),str(N),td],check=True,stdout=subprocess.DEVNULL)
 for p in (D/'derived220').glob('*.csv'):assert p.read_bytes()==(pathlib.Path(td)/p.name).read_bytes(),p.name
R={x['root']:x for x in csv.DictReader((D/'derived220/roots220.csv').open())}; FF=list(csv.DictReader((D/'derived220/formation220.csv').open())); Ff={(x['root'],x['trace_index']):x for x in csv.DictReader((D/'derived220/self_fetches220.csv').open())}; PP=list(csv.DictReader((D/'derived220/self_products220.csv').open()))
for x in FF:
 if x['prior_root'].startswith('self:'):
  f=Ff.get((x['prior_root'],x['trace_index']));formation_detail.append([x['prior_root'],x['new_root'],x['uid'],x['tick'],x['in_executed_word'],x['in_supply'],f['local_semantic_diff'] if f else '',x['prior_still_in_program'],x['cross']])
# Follow the generation -> production -> renewed generation sequence at UID2.
# Continuous primitive availability is explicitly NOT asserted: two gate role flips.
root=R['self:463'];assert root['uid']=='2' and root['tick']=='15358'
p=[x for x in PP if x['root']=='self:463' and x['writer']=='2']; assert len(p)==12 and all(Ff[(x['root'],x['trace_index'])]['local_semantic_diff']=='1' for x in p)
natural_new=[z for z in formed if z[0]=='11']; assert [z[2] for z in natural_new]==[16579,16933,17288]
co=[]
for z in natural_new:
 t=z[2];before=[int(q['tick']) for q in p if int(q['tick'])<t];after=[int(q['tick']) for q in p if int(q['tick'])>t];assert before and after
 co.append(['self:463',t,z[1],z[4],max(before),min(after),len(before),len(after),int(any(x['prior_root']=='self:463' and x['new_root']==f'self:{z[1]}' for x in FF))])
# Natural late UID9 and UID12: separate postbirth new selfwrites from continuous
# expression of previously inherited generator. §220 root775 does not enter the
# later UID9 generator; UID12 self:1425 does enter both instruction and source of 1426.
late=[]
for u,cut in [(9,32624),(12,64964)]:
 births=[e for e in E['events'] if e[0]=='BIRTH' and e[2]==u and e[1]==cut];assert len(births)==1
 for i,z in enumerate(E['provenance']):
  if z['writer']!=u or not z['changed'] or z['tick']<=cut:continue
  if not z['selfwrite'] and z['recipient']!=births[0][3]:continue
  q=E['copy_checks'][i];s=q['source'] or {};r=f'self:{i}';orig=[f['prior_root'] for f in FF if f['new_root']==r and f['prior_root'].startswith('self:')]
  late.append([u,cut,z['tick'],i,z['instruction_pc'],z['selfwrite'],z['recipient'],z['ptr'],z['old'],z['new'],s.get('tick',''),s.get('op',''),s.get('ptr',''),';'.join(orig)])
assert any(r[0]==9 and r[2]==33084 and r[-1]=='' for r in late)
assert any(r[0]==12 and r[2]==65089 and r[-1]=='self:1425' for r in late)
# Actual semantically meaningful root -> generator edges versus mere presence.
assert len(formation_detail)==25
# Source-derived local control relation, with actual archived first-slot path.
# For a successful primitive WRITE next_pc=pc+1; relative JUMP next_pc=(pc+1+raw)%11.
# This conditional model deliberately does not predict unobserved later branches.
paths=[];agreement=[]
for a in ('11','10','01','00'):
    rows={r[1]:r for r in timeline if r[0]==a}
    q=rows[15372];op,arg=norm(tuple(map(int,q[4])));assert (op,arg) in ((2,0),(8,6))
    pred=q[2]+1 if op==2 else (q[2]+1+arg)%11
    assert pred==q[3]
    actual_path=[rows[t][3] for t in range(15372,15376)]
    assert actual_path==([6,7,8,9] if a[0]=='1' else [1,2,3,4]),(a,actual_path)
    expected_first_generator=int(pred==6 and norm(tuple(map(int,rows[15376][6])))==(2,1))
    actual=next(r[5] for r in first if r[0]==a);assert expected_first_generator==actual
    paths.append([a,op,arg,pred,q[3],';'.join(map(str,actual_path)),expected_first_generator,actual])
for t in (16183,16315,16393,20831):
    records=[r for r in gates if r[1]==t and r[2]=='gate'];assert len(records)==4
    assert len({(r[4],r[7]) for r in records})==1
    agreement.append([t,records[0][4],records[0][7],';'.join(r[5]+'>'+r[6] for r in records),int(len({(r[5],r[6]) for r in records})==1)])
assert [r[-1] for r in agreement]==[1,1,1,0]
save('first_path_model221.csv',['arm','PC5_op','PC5_arg','predicted_next_PC','actual_next_PC','actual_PC_path_15372_to_15375','conditional_first_generator','actual_first_generator'],paths)
save('gate_agreement221.csv',['tick','address','gate_input_sha256','actual_words_11_10_01_00','all_full_word_transitions_equal'],agreement)
save('arm_summary221.csv',['old_kept_new_kept','uid2_state_rows','PC9_WRITE1_word_posttick','PC9_WRITE1_live_nonfault_nonhalt_posttick','PC9_WRITE1_after_gate_prior_live','PC9_native_WRITE1','PC9_native_WRITE0','PC9_flow_branch','first_PC9_logged','changed_self_program','changed_child_program','new_births','changed_child_PC2','changed_child_PC5','changed_child_PC9','birth_ticks'],summary)
save('control_path221.csv',['arm','tick','prior_pc','post_pc','prior_PC5_word','post_PC5_word','post_PC9_word','native_trace','flow_or_branch'],timeline)
save('first_reachability221.csv',['arm','start_PC5_word','start_PC9_word','actual_PC5_op_15372','post_pc_15372','actual_PC9_WRITE1_15376','first_PC9_logged','PC9_events_before_20831','PC9_native_WRITE1','PC9_native_WRITE0','PC9_flow_branch'],first)
save('generator_word_epochs221.csv',['arm','start_tick','end_exclusive','word','op','arg'],epochs)
save('generator_word_changes221.csv',['arm','tick','source','event_index','address','before','after','gate_input_sha256'],gates)
save('generator_native_slots221.csv',['arm','tick','trace_index','word','op','arg','ptr','reg','generator_role'],native_slots)
save('new_formation221.csv',['arm','provenance_index','tick','pc','address','old','new','trace_index','source_trace_index','source_tick','source_op','source_pc','source_ptr','source_value'],formed)
save('factorial_effects221.csv',['outcome','Y11','Y10','Y01','Y00','interaction','old_effect_if_new','old_effect_if_no_new','new_effect_if_old','new_effect_if_no_old'],effect)
save('coexpression221.csv',['new_production_root','renewed_selfwrite_tick','provenance_index','new_target','previous_root_product_tick','next_root_product_tick','prior_root_products','later_root_products','production_root_in_renewed_formation_receipt'],co)
save('formation_semantics221.csv',['prior_root','new_root','uid','tick','in_word','in_supply','local_primitive_semantic_diff','prior_still_in_program','cross'],formation_detail)
save('postbirth_formation221.csv',['uid','birth_tick','tick','provenance_index','pc','selfwrite','recipient','address','old','new','source_tick','source_op','source_ptr','prior_self_roots_in_formation'],late)
out={'manifest_items':counts,'checkpoint_prefix_event_classes':len(keys),'checkpoint_prefix_events':sum(len(cs[k]) for k in keys),'matched_arms':4,'matched_window_per_arm':6773,'new_machine_steps':0,'state_rows_uid2_by_arm':{r[0]:r[1] for r in summary},'slot_counts':slot_counts,'factorial':effect,'root463_products':len(p),'root463_interleaved_renewed_generation_events':len(co),'all_self_root_formation_edges':len(formation_detail),'locally_semantically_different':sum(r[6]=='1' for r in formation_detail),'local_primitive_neutral':sum(r[6]=='0' for r in formation_detail),'conditional_first_path_checks':len(paths),'common_gate_address_and_input_hash_checks':len(agreement),'scope':'Actual native and flow event observations; posttick availability and gate-before-slot word are not universal execution reachability. Single-trit interventions have bounded total effects, not isolated mediation by material products. Re-extraction of inherited CSV is not new dynamics.'}
(O/'verified221.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,indent=2))
