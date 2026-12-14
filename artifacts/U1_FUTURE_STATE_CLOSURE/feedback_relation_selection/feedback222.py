"""Read-only reconstruction of relation builder from actual check receipts.
No physical state is changed and no machine is instantiated.  Selection at an
unborn endpoint is a conditional projection, not a predicted or observed birth.
"""
import collections as C, csv, gzip, hashlib, json, math, pathlib, sys, copy
P=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve(); R=P/'inputs'; O=P/'outputs'; O.mkdir(exist_ok=True)
H=lambda x:hashlib.sha256(x).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def dec(v):
 if not isinstance(v,dict) or '__asm_type__' not in v:return v
 t=v['__asm_type__']; a=v['items']
 if t in ('dict','counter'):return {dec(k):dec(x) for k,x in a}
 if t=='tuple':return tuple(map(dec,a))
 if t in ('list','set','frozenset'):return list(map(dec,a))
 raise ValueError(t)
def cp(p):
 c=json.loads(gzip.decompress(p.read_bytes())); assert H(canon(c['payload']))==c['sha256'],p
 a=c['payload'];return a,dec(a['pool_state']),[dec(x) for x in a['nodes']]
def ev(p):return json.loads(gzip.decompress(p.read_bytes()))
def normalized(x):return json.loads(json.dumps(x))
def save(n,h,r):
 with (O/n).open('w',newline='') as f:w=csv.writer(f,lineterminator='\n');w.writerow(h);w.writerows(r)
def check_scope_manifest(d):
 out=[]
 for l in (d/'SHA256SUMS').read_text().splitlines():
  h,n=l.split();p=d/n
  if p.exists():b=p.read_bytes()
  elif pathlib.Path(str(p)+'.gz').exists():b=gzip.decompress(pathlib.Path(str(p)+'.gz').read_bytes())
  else:continue
  assert H(b)==h,(d,n,H(b),h);out.append(n)
 return out
D=R/'feedback_future_contribution/run186'; L=R/'environment_certificate_causal/run191'; W=R/'old_delivery_causal/run192'
files={d.name:check_scope_manifest(d) for d in (D,L,W)}
assert {k:len(v) for k,v in files.items()}=={'run186':19,'run191':6,'run192':4}
# Confirm actual fixed class chain contains source normalization and builder filter.
for name,patterns in {'u1_recursive_delivery.py':['max(candidates)','gcd(stride, N) == 1','builder.pop(ptr, None)'],'u1_effective_source_inheritance.py':['effective_source_address(check, self.trace)','actual_read=(address == destination)'],'u1_product_feedback_consumer.py':["get('feedback_product')","check=dict(check,source=None,actual_read=False)",'(a + b) % 3']}.items():
 s=(P/'engineering/candidates'/name).read_text(); assert all(x in s for x in patterns)
# All three withdrawal start payloads differ only in run_id and removal of one product.
for n in ('67824','67978','67985'):
 c,cs,cn=cp(D/'keep'/f'cut{n}.json.gz'); a,ps,pn=cp(D/n/'start.json.gz'); assert c['next_tick']==a['next_tick']==int(n)+1
 assert {k:v for k,v in c.items() if k not in ('pool_state','run_id')}=={k:v for k,v in a.items() if k not in ('pool_state','run_id')}
 assert {k:v for k,v in cs.items() if k!='feedback_products'}=={k:v for k,v in ps.items() if k!='feedback_products'}
 assert list(cs['feedback_products'])==[(13,14)] and not ps['feedback_products'];assert cs['feedback_products'][(13,14)]['tick']==int(n)
c,cs,cn=cp(L/'start.json.gz');a,ps,pn=cp(W/'start.json.gz');assert c['next_tick']==a['next_tick']==57344
assert {k:v for k,v in c.items() if k not in ('pool_class','pool_mro','pool_state','run_id')}=={k:v for k,v in a.items() if k not in ('pool_class','pool_mro','pool_state','run_id')}
assert a['pool_mro'][1:]==c['pool_mro'] and {k:v for k,v in ps.items() if k not in ('withdrawal','withdrawal_hits')}==cs and ps['withdrawal']=={'pair':[13,14]}
arms=[('186keep',D/'keep','end'),*[(f'186{n}',D/n,'end') for n in ('67824','67978','67985')],('191keep',L,'seg01/end'),('192withdraw',W,'end')]
def winner(b):return max(((t,j,s,r) for j,(t,s,r) in b.items()),default=None)
def srcaddr(c,idx):
 s=c['source']
 if not s or s.get('op') not in (1,6) or s.get('feedback_product'):return None
 key=(c['writer'],s['tick'],s['pc'],s['op'],s['ptr']); hits=idx[key];assert hits,key
 # If several indistinguishable native receipt slots exist, require identical effective addresses.
 addrs={x['arg'] if x['op']==6 and x['arg']!=8 else x['ptr'] for x in hits};assert len(addrs)==1,(key,hits)
 a=addrs.pop();return a if 0<=a<92 else None
summary=[];steps=[];grants=[];feedback=[];hist={};endpoints={};projections={}
for arm,d,end in arms:
 a,ps,pn=cp(d/'start.json.gz');z,pe,nn=cp(d/(end+'.json.gz'));E=ev(d/'events.json.gz');lo,hi=a['next_tick'],z['next_tick'];assert hi==68488
 for k,v in E.items():
  assert normalized(pe[k])==v,(arm,k)
  assert v[:len(ps[k])]==normalized(ps[k]),(arm,k,'prefix')
 idx=C.defaultdict(list)
 for t in E['trace']:idx[(t['uid'],t['tick'],t['pc'],t['op'],t['ptr'])].append(t)
 B=copy.deepcopy(ps['relation_builders']); stride=copy.deepcopy(ps['delivery_stride']); count=copy.deepcopy(ps['delivery_counts']); A=C.defaultdict(list); G=C.defaultdict(list); V=C.defaultdict(list)
 for i,x in enumerate(E['copy_checks'][len(ps['copy_checks']):],len(ps['copy_checks'])):A[x['tick']].append((i,x))
 for x in E['events'][len(ps['events']):]:G[x[1]].append(x)
 for x in E['delivery_events'][len(ps['delivery_events']):]:V[x['tick']].append(x)
 observed_grants=[]; actual=[]; nchecks=0; composite=0; hist[arm]={}
 for t in range(lo,hi):
  for i,q in A[t]:
   j=q['ptr'];key=(q['writer'],q['recipient']);
   if not 48<=j<92:continue
   nchecks+=1;b=B.setdefault(key,{});before=winner(b);s=srcaddr(q,idx);r=None if s is None else (j-s)%92; old=b.get(j)
   iscomp=bool((q['source'] or {}).get('feedback_product'));composite+=iscomp
   if r is not None and math.gcd(r,92)==1:b[j]=(t,s,r)
   else:b.pop(j,None)
   after=winner(b)
   steps.append([arm,t,i,*key,j,s,r,int(iscomp),str(old),str(b.get(j)),str(before),str(after)])
  for q in V[t]:
   if q['kind']=='advance':
    p=tuple(q['pair']);assert q['stride']==stride[p[0]] and q['target']==(q['address']+q['stride'])%92
    count[p]=count.get(p,0)+1
  for e in G[t]:
   if e[0]=='BIRTH':
    p,ch=e[2:4];key=(p,ch);b=B.pop(key,{});w=winner(b);g=[q for q in V[t] if q['kind']=='grant' and q['uid']==ch]
    if w:
     assert len(g)==1 and (g[0]['relation_tick'],g[0]['destination'],g[0]['source'],g[0]['stride'])==w,(arm,e,w,g)
     stride[ch]=w[-1];observed_grants.append(g[0]);grants.append([arm,t,p,ch,len(b),*w,'actual_birth'])
    elif p in stride and count.get(key,0):
     assert len(g)==1 and g[0]['origin']=='completed_delivery_relation' and g[0]['stride']==stride[p]
     stride[ch]=stride[p];observed_grants.append(g[0]);grants.append([arm,t,p,ch,len(b),'','','',stride[p],'actual_birth_fallback'])
    else:assert not g
  # Reclaim/TTL removes residents permanently; use logged release to prune strides.
  for q in V[t]:
   if q['kind']=='release':assert stride.pop(q['uid'])==q['stride']
  hist[arm][t]=winner(B.get((13,14),{}))
 # No UID reuse. Prune maps of absent residents at the endpoint (not at birth).
 ids={n['uid'] for n in nn};B={p:b for p,b in B.items() if set(p)<=ids};count={p:v for p,v in count.items() if set(p)<=ids}
 assert B==pe['relation_builders'],(arm,B,pe['relation_builders']);assert stride==pe['delivery_stride'] and count==pe['delivery_counts'],arm
 assert observed_grants==[q for q in E['delivery_events'][len(ps['delivery_events']):] if q['kind']=='grant']
 endpoints[arm]=(z,pe,nn,E); b=B.get((13,14),{});w=winner(b);n14=next((x for x in nn if x['uid']==14),None)
 for q in E['feedback_events'][len(ps['feedback_events']):]:
  if q['kind']!='consume':continue
  assert q['result']==(q['native']+q['product']['value'])%3
  p=q['product'];matches=[c for c in E['copy_checks'] if (c['source'] or {}).get('feedback_product')==q]
  # Confirm actual composite receipt was consumed by a later write; not necessarily a program write.
  for m in matches:assert m['source']['value']==q['result'] and m['source']['tick']==q['tick']
  feedback.append([arm,p['tick'],q['tick'],p['address'],p['value'],q['native'],q['result'],len(matches),';'.join(str(m['ptr']) for m in matches)])
 summary.append([arm,lo,hi,nchecks,composite,len(observed_grants),len(b),str(w),sum(v is not None for v in n14['mem']) if n14 else None,sum(x['changed'] and x['band']=='program' and x['writer']==13 and x['tick']>=65097 for x in E['selfwrites_all']) if arm.startswith(('191','192')) else None])
 # verify first true advance and source backed actual WRITE for each grant-related pair in the two delivery arms
 for pair in [(12,13),(13,14),(14,15)]:
  adv=[q for q in E['delivery_events'] if q['kind']=='advance' and tuple(q['pair'])==pair and q['tick']>=lo]
  wr=[q for q in E['trace'] if (q['uid'],q['child'])==pair and (q['op'],q['arg'])==(2,0) and q['tick']>=lo]
  for q in adv:
   assert any(x['tick']==q['tick'] and x['ptr']==q['address'] and x['reg']==q['source']['value'] for x in wr),(arm,q)
  if arm.startswith(('191','192')):projections[arm,pair]=[len(adv),len(wr),len({x['ptr'] for x in wr}),sum(e[0]=='BIRTH' and tuple(e[2:4])==pair and e[1]>=lo for e in E['events'])]
# Difference in provisional selector after completed checks; not an actual grant until birth.
compare=[]
for n in ('67824','67978','67985'):
 arm='186'+n; a=hist[arm];b=hist['186keep'];ds=[t for t in a if a[t]!=b[t]]
 compare.append([n,len(ds),min(ds) if ds else None,max(ds) if ds else None,str(a[68487]),str(b[68487])]);assert a[68487]==b[68487]
# Endpoint nodes/actual delivery target and native control comparison. Grant formation is not a selfwrite.
a=endpoints['191keep'][3];b=endpoints['192withdraw'][3]
for q in b['withdrawal_hits']:
 assert any(x['tick']==q['tick'] and x['uid']==13 and x['child']==14 and x['op']==2 and x['arg']==0 and x['ptr']==q['native_ptr'] for x in b['trace'])
assert len(b['withdrawal_hits'])==332
x,y=[next(x for x in e['trace'] if x['uid']==13 and x['tick']==65097 and x['pc']==5) for e in (a,b)];assert {k:v for k,v in x.items() if k!='ptr'}=={k:v for k,v in y.items() if k!='ptr'}
# Full native trace comparison after removing delivery target address, through first change in control/op/reg.
pa=[(x['tick'],x['pc'],x['op'],x['arg'],x['reg']) for x in a['trace'] if x['uid']==13 and x['tick']>=65097];pb=[(x['tick'],x['pc'],x['op'],x['arg'],x['reg']) for x in b['trace'] if x['uid']==13 and x['tick']>=65097];i=next(i for i,(x,y) in enumerate(zip(pa,pb)) if x!=y)
selfs=[]
for arm in ('191keep','192withdraw'):
 E=endpoints[arm][3]
 for q in E['selfwrites_all']:
  if q['writer']==13 and q['tick']>=65097 and q['band']=='program' and q['changed']:selfs.append([arm,q['tick'],q['pc'],q['ptr'],q['old'],q['new']])
# Zero operand deletion causes no endpoint node or RNG change, but a real builder entry change.
_,k,kn,_=endpoints['186keep'];_,w,wn,_=endpoints['18667824'];assert kn==wn and endpoints['186keep'][0]['rng_state']==endpoints['18667824'][0]['rng_state'];assert w['relation_builders'][(13,14)][58]==(67828,41,17) and 58 not in k['relation_builders'][(13,14)]
save('builder_updates222.csv',['arm','tick','check_index','writer','recipient','destination','effective_source','stride','composite','old_entry','new_entry','winner_before','winner_after'],steps)
save('actual_grants222.csv',['arm','birth_tick','producer','child','candidate_count','source_tick','destination','source','stride','kind'],grants)
save('feedback_receipts222.csv',['arm','capture_tick','consume_tick','product_address','product_value','native','result','write_receipts','destinations'],feedback)
save('arms222.csv',['arm','start','end_exclusive','program_checks','composite_checks','actual_grants','pending_builder_size','pending_provisional_winner','resident14_coverage','uid13_changed_self_program'],summary)
save('selector_comparison222.csv',['withdraw_capture_tick','different_completed_tick_provisional_winner','first','last','withdraw_end','keep_end'],compare)
save('delivery_pairs222.csv',['arm','parent','child','advances','native_child_write_trace','distinct_native_targets','births'],[[arm,*pair,*v] for (arm,pair),v in projections.items()]);save('new_selfwrites222.csv',['arm','tick','pc','address','old','new'],selfs)
result={'scope':'archival projection, no machine steps, no independent full dynamic replay','input_head':'59fa2b68005d09afdd9fe506e0df4c7eb42bd5fd','manifest_files':files,'verified_original_entries':sum(map(len,files.values())),'arms':summary,'program_checks':len(steps),'actual_grants':grants,'selector_comparison':compare,'delivery_pairs':[[arm,*pair,*v] for (arm,pair),v in projections.items()],'native_trace_without_ptr_common_prefix':i,'first_different_projected_trace':[pa[i],pb[i]],'selfwrites':selfs}
(O/'verified222.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n');print(json.dumps(result,indent=2,ensure_ascii=False))
