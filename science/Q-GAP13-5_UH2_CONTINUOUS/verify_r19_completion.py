"""D R19 completion: reconcile original independent replay, full finite domain and
new C records; independently execute remaining alternate-old causal probes.
Usage from audit workspace: python audit_r21/verify_r19_completion.py [--dynamic]
Never calls native transition. Keep original archive/root from prior D audits."""
import pathlib,sys,json,hashlib,itertools,collections,concurrent.futures
W=pathlib.Path('.').resolve();A=W/'audit_r21';D=W/'audit_r20'
root=D/'replay_repo/science/Q-GAP13-5_UH2_CONTINUOUS'
sys.path.insert(0,str(root))
import c_uh2_r19_independent_roles_material_exchange as P
C=P.C;st=C.st
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def key(c):return (tuple(c['wnew']),c['j'],c['old'],tuple(c['wB']),c['bB'])
def sk(c):return (tuple(c['wnew']),c['j'],tuple(c['wB']),c['bB'])
def reader(i,identity):
 return next((r for r in i['accepted_token_obj'] if (r.actor,r.address-st.M,tuple(r.word),r.kind)==identity),None)
def value(s,k):return s['rows'][k[0]][k[1]]
def patch(s,k,v):
 r=[list(x) for x in s['rows']];r[k[0]][k[1]]=v;return dict(s,rows=tuple(map(tuple,r)))
def dyn(c):
 c={**c,'wB':tuple(c['wB']),'wold':tuple(c['wold']),'wnew':tuple(c['wnew'])}
 s=P._build_grid_state(c);assert C.is_legal_state(s)
 p,i=P.model_step(s)
 wi=(1,c['bB'],c['wB'],'ICR_B');ri=(1,c['bA'],c['wnew'],'ICR_A')
 k=(1,st.M+c['key_off']);q=(1,st.M+c['tA'])
 n,j=P.model_step(p);r=reader(j,ri);w=reader(i,wi)
 assert r and w and dict(r.reads)[k]==value(p,k) and k in j['gets'][r]
 assert j['X'][k[0]][st.E]==i['X'][k[0]][st.E]
 assert sum(k in dict(z.writes) for z in i['accepted_obj'])==1
 assert dict(w.writes)[k]==value(p,k)!=i['X'][k[0]][k[1]]
 d,di=P.model_step(s,'ICR',{wi})
 h=dict(d,history=p['history']);assert C.is_legal_state(h);hn,hi=P.model_step(h)
 rd,rdi=P.model_step(p,'ICR',{ri})
 rows_diff=C.diff(d['rows'],p['rows'])
 assert len(rows_diff)==1 and tuple(rows_diff[0][:2])==k
 alts=[]
 for nv in range(4):
  if nv==value(p,k):continue
  z=patch(p,k,nv);assert C.is_legal_state(z);z1,zi=P.model_step(z)
  matches=[x for x in zi['accepted_token_obj'] if x.actor==1 and x.address-st.M==c['bA']]
  alts.append({'new_value':nv,'same_reader_present':reader(zi,ri) is not None,'target_value':value(z1,q),'reader_at_offset':[{'kind':x.kind,'word':list(x.word),'write_key':[x.writes[0][0][0],x.writes[0][0][1]-st.M],'write_value':x.writes[0][1]} for x in matches],'legal_output':C.is_legal_state(z1)})
 assert not C.NATIVE_GUARD
 return {'cfg':c,'target_pre':value(p,q),'target_post':value(n,q),'H_only_reader':reader(hi,ri) is not None,'H_only_target':value(hn,q),'reader_removed_target':value(rd,q),'legal_reader_removed':C.is_legal_state(rd),'alts':alts,'actual_changed_material_read':True,'epoch_equal':True}
def main():
 f=A/'c_uh2_r19_completion_full_dynamic_result.json';d=read(f);orig=read(D/'reproduced.json');prior=read(D/'d_r19_independent_result.json')
 assert sha(D/'reproduced.json')==sha(root/'c_uh2_r19_independent_roles_material_exchange_result.json')==d['inputs']['r19_result_sha256']
 assert (D/'reproduced.json').read_bytes()==(root/'c_uh2_r19_independent_roles_material_exchange_result.json').read_bytes()
 assert not orig['native_calls'] and not prior['native_calls']
 words=list(itertools.product(range(3),repeat=4))
 a=lambda w:(w[0]+w[1])%3==0
 b=lambda w:not a(w) and (w[2]+w[3])%3==0
 code=lambda w:sum(v*3**i for i,v in enumerate(w))
 val=lambda w:(2*w[2]+w[3]+2)%3
 domain=set()
 for w,j,o,z in itertools.product(words,range(4),range(3),words):
  if not a(w) or not b(z) or o==w[j] or val(z)!=w[j]:continue
  old=list(w);old[j]=o
  if a(old) or b(old):continue
  r=(16+j-7*code(z)-23)%92
  if 0<=r<=85 and (r+3<16 or 19<r):domain.add((w,j,o,z,r))
 records=d['records'];by={key(x['cfg']):x for x in records}
 assert len(records)==len(by)==len(domain)==384 and set(by)==domain
 oldb={key(r['cfg']):r for r in orig['isolated_exchange_grid_baseline_records']}
 oldc={key(r['cfg']):r for r in orig['isolated_exchange_grid_causal_records']}
 ind={key(r['cfg']):r for r in prior['alternate_old_grid_records']}
 assert set(oldb)==set(oldc) and set(oldb).isdisjoint(ind) and set(oldb)|set(ind)==domain
 stats=[collections.Counter(),collections.Counter()]
 issues=[];pair=collections.defaultdict(list)
 for k,rec in by.items():
  c=rec['cfg'];w,j,o,z,r=k;ba=rec['baseline'];ca=rec['causal'];idx=c['old_rank'];s=stats[idx];pair[sk(c)].append(rec)
  choices=sorted(x[2] for x in domain if x[:2]==(w,j) and x[3:]==(z,r))
  assert c['old_choices']==choices and c['old']==choices[idx] and len(choices)==2 and c['bA']==16
  assert c['key_off']==16+j==c['tB'] and c['tA']==(16+4*code(w)+9)%92 and c['wold']==list(w[:j]+(o,)+w[j+1:])
  assert (k in oldb)==(idx==0)
  assert ba['key_pre']==o and ba['key_post']==w[j] and ba['reader_write_value']==(w[0]+2*w[1]+1)%3
  assert ba['legal_input'] and ba['legal_postA'] and ba['legal_postB'] and ba['status1']==ba['status2']=='COMMIT'
  assert ba['writer_accepted'] and ba['reader_accepted'] and ba['valid'] and ba['key_changed']
  assert ba['writers_on_key']==[{'actor':1,'kind':'ICR_B','offset':r,'value':w[j],'word':list(z)}]
  assert not ca['native_calls']
  t=ba['downstream_target_post'];pre=ba['downstream_target_pre'];same=lambda rs:any(x['kind']=='ICR_A' and x['word']==list(w) for x in rs)
  assert ba['strong_changed_downstream']==ba['downstream_target_changed']==(t!=pre)
  s.update(total=1,strong=int(t!=pre))
  wr=ca['writer_removal'];rr=ca['reader_removal']
  assert wr['legal'] and wr['key_changed'] and wr['key_value']==o and not wr['same_reader_present'] and not wr['reader_present']
  assert wr['target_changed_vs_baseline']==(wr['target_value']!=t)
  assert rr['legal'] and rr['target_changed_vs_baseline']==(rr['removed_target']!=t) and rr['pre_target']==pre and rr['baseline_target']==t
  assert ca['X_only']['legal'] and ca['H_only']['legal'] and same(ca['X_only']['at_reader']) and not same(ca['H_only']['at_reader'])
  assert ca['X_only']['target']==t
  s.update(writer_target=int(wr['target_value']!=t),reader_target=int(rr['removed_target']!=t),X_rescue=1)
  assert {x['new_value'] for x in ca['value_tests']}==set(range(4))-{w[j]} and len(ca['value_tests'])==3
  for x in ca['value_tests']:
   assert x['legal'] and x['legal_output'] and x['same_reader_present']==same(x['reader_at_offset'])
   assert not x['same_reader_present'] and x['target_changed_vs_baseline']==(x['target_value']!=t)
   s.update(value_tests=1,version_absent=1,target_changes=int(x['target_value']!=t),hole_absent=int(x['new_value']==3))
  if idx==0:
   ob=dict(oldb[k]);ob.pop('cfg');ob['accepted_role_count_step1']=ob.pop('role_count_step1');ob['accepted_role_count_step2']=ob.pop('role_count_step2')
   assert ba==ob
   oc=dict(oldc[k]);oc.pop('cfg');oc.pop('baseline_reader');oc.pop('baseline_target_pre');oc.pop('baseline_target_post')
   assert ca==oc,(k,ca,oc)
  else:
   z=ind[k];assert z['valid'] and z['legal'] and z['removed_reader_absent'] and z['single_key_rescue'] and z['single_key_diff_only'] and z['target_rescued']
   assert z['strong']==(t!=pre) and z['removed_target_changed']==(wr['target_value']!=t)
 assert len(pair)==192 and all(len(x)==2 for x in pair.values())
 # Actual output equality across alternate old values, not merely aggregate symmetry.
 symmetric=collections.Counter()
 for rs in pair.values():
  u,v=sorted(rs,key=lambda x:x['cfg']['old_rank'])
  for f1 in ('downstream_target_pre','downstream_target_post','strong_changed_downstream'):
   symmetric[f1]+=u['baseline'][f1]==v['baseline'][f1]
  def sig(z):
   ca=z['causal'];return (ca['writer_removal']['target_value'],ca['reader_removal']['removed_target'],ca['H_only']['target'],[(x['new_value'],x['target_value']) for x in ca['value_tests']])
  symmetric['causal_output_values_equal']+=sig(u)==sig(v)
 out={'reviewed':'072c08d8ed22d949b1cb18e7aa263dd621a34618','c_result_sha256':sha(f),'independent_original_replay_sha256':sha(D/'reproduced.json'),'independent_original_byte_equal':True,'independent_alternate_result_sha256':sha(D/'d_r19_independent_result.json'),'domain_total':len(domain),'rank0_full_record_semantic_equal':len(oldb),'rank1_independent_baseline_removal_single_key_rescue_equal':len(ind),'rank_counts':[dict(s) for s in stats],'paired_old_value_symmetry':dict(symmetric),'prior_native_calls':prior['native_calls']}
 (A/'d_r19_completion_record_audit.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out),flush=True)
 if '--dynamic' not in sys.argv:return
 # Complete omitted old-domain missing H-only/removal/three value probes independently, no C summarizer.
 with concurrent.futures.ProcessPoolExecutor(max_workers=9,initializer=P.init_worker,initargs=(str(W/'audit_r9/verified_archive'),)) as ex,open(A/'d_r19_completion_extra_dynamic.jsonl','w') as fo:
  for n,z in enumerate(ex.map(dyn,[r['cfg'] for r in records if r['cfg']['old_rank']==1],chunksize=2),1):
   rec=by[key(z['cfg'])];ba=rec['baseline'];ca=rec['causal'];assert z['target_pre']==ba['downstream_target_pre'] and z['target_post']==ba['downstream_target_post']
   assert not z['H_only_reader'] and z['H_only_target']==ca['H_only']['target'] and z['reader_removed_target']==ca['reader_removal']['removed_target'] and z['legal_reader_removed']
   for u,v in zip(z['alts'],ca['value_tests']):
    assert all(u[k]==v[k] for k in ('new_value','same_reader_present','target_value','reader_at_offset','legal_output'))
   fo.write(json.dumps(z,sort_keys=True)+'\n');fo.flush()
   if n%32==0:print('independent alternate full remaining probes',n,flush=True)
 print('192/192 full additional alternate probes matched; native guard clear',flush=True)
if __name__=='__main__':main()
