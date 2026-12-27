#!/usr/bin/env python3
"""Archive audit and conditional row-invariance proof via history-support masks.
No constructed World, no native transition, no extension of the input tape.
"""
import ast,collections,gzip,hashlib,itertools,json,pathlib,sys
HERE=pathlib.Path(__file__).resolve().parent;ROOT=HERE.parents[1]
RAW=ROOT/'artifacts/U1_R_UNIFIED/unified_history_v2/jcc1b_native10_run'
SRC=ROOT/'bases/U1-R/src/u1r'
A=HERE/'jcc1b_native10_complete_effective_state_control_result.json'
R=HERE/'jcc1b_rso1_successor_frontier_result.json'
D=HERE/'jcc1b_native10_mutual_supply_independent_result.json'
def sha(x):return hashlib.sha256(x).hexdigest()
def read(p):return json.loads(p.read_bytes())
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def eq(x,y,label):assert canon(x)==canon(y),label
for f,h in [(A,'3dd389ae935383011d484a8e155c2db09a5517beec9538d4405c89b14a3c0265'),(R,'5476be6f292323b7565d182971da6c65247e1413c4b46730d889d2729d2c16bf'),(HERE/'jcc1b_native10_complete_effective_state_control_analysis.py','9e66bd69ed30f62ce1060533086a8d5de05bf2693eb593d24096012e45da8f9e'),(HERE/'jcc1b_rso1_successor_frontier_analysis.py','2959ffef7e23fa5adec6628ce1ef9bcbc668ee61c03015637f0bc92450dee4b6'),(D,'c796236468c3fda4231c7b87cc3e2a5285b780d827f3cbdbdbfee9150c5132a7')]:
 assert sha(f.read_bytes())==h,f
a,r,d=map(read,(A,R,D));p=read(HERE/'jcc1b_native_acceptance_prereg_v2.json');rd=read(HERE/'jcc1b_native10_raw_readback_result.json')
for f,h in p['locked_files'].items():assert sha((ROOT/f).read_bytes())==h,f
for o in rd['files']:assert sha((RAW/o['filename']).read_bytes())==o['sha256'],o['filename']
manifest=(RAW/'SHA256SUMS').read_text().splitlines()
for line in manifest:
 h,n=line.split('  ',1);f=RAW/n;v=f.read_bytes() if f.exists() else gzip.decompress((RAW/(n+'.gz')).read_bytes());assert sha(v)==h,n
assert len(rd['files'])==45 and len(manifest)==44 and len(p['locked_files'])==18
assert read(RAW/'result.json')['state']=='PASS_JCC1B_NATIVE_10'
assert read(HERE/'JCC1B_NATIVE_ONE_SHOT_CLAIM.json')['state']=='CONSUMED_NO_RETRY'
sys.path.insert(0,str(ROOT/'bases/U1-R/src'))
from u1r import state as st,physics,relations as rel,unified_history_v2 as uh
forbidden=[];helper_counts=collections.Counter()
def guard(frame,event,arg):
 if event!='call' or '/u1r/' not in frame.f_code.co_filename.replace('\\','/'):return
 n=frame.f_code.co_name
 if n.startswith(('step','advance','evolve','_evolve','prepare','_prepare')) or n in ('_successor','physical','_physical'):
  forbidden.append(n);raise RuntimeError(n)
 if n in ('derive','input_one','gate_one','age_one'):helper_counts[n]+=1
def ek(o):return (o.actor,o.address,o.kind,o.word)
def pk(o):return ek(o)+(o.writes,)
def rdct(o):return dict(actor=o.actor,address=o.address,kind=o.kind,word=o.word,reads=o.reads,writes=o.writes)
def rk(o):return (o['actor'],o['address'],o['kind'],tuple(o['word']),tuple((tuple(k),v) for k,v in o['writes']))
def eff(o):
 keys={k for k,v in o.reads}|{(o.actor,0)}
 for (j,k),v in o.writes:
  if 9<=k<101:
   lo=9+4*((k-9)//4);keys|={(j,z) for z in range(lo,lo+4)}
 return keys
def derive_all(G,t):
 active=tuple(j for j,row in enumerate(G) if row[1] in (2,3));occ=tuple(j for j,row in enumerate(G) if row[1])
 offers=[];audits=[]
 for j in active:
  for k in range(0,92,4):
   au={};o=rel.derive(G,j,k,t,occ,active,audit=au);audits.append(au)
   if o is not None:offers.append(o)
 return offers,active,occ,audits
Z=(0,4,'ZERO0',(1,0,2,2),(((0,2),0),))
def coord_changes(X,Y):return [[j,k,u,v] for j,(x,y) in enumerate(zip(X,Y)) for k,(u,v) in enumerate(zip(x,y)) if u!=v]
def sign(R):return sha(canon(R))
sys.setprofile(guard)
try:
 bg=[(RAW/f'boundary_{i:02}.json.gz').read_bytes() for i in range(11)];eg=[(RAW/f'event_{i:02}.json.gz').read_bytes() for i in range(1,11)]
 b=list(map(gzip.decompress,bg));e=list(map(gzip.decompress,eg));ev=list(map(json.loads,e));ws=[uh.restore_uh2(x) for x in b]
 assert all(w.checkpoint()==x for w,x in zip(ws,b))
 for name,vs in [('boundary',b),('event',e)]:eq([sha(x) for x in vs],a[f'source_{name}_decompressed_sha256_NOT_gzip_container'],name)
 for name,vs in [('boundary',bg),('event',eg)]:eq([sha(x) for x in vs],a[f'source_{name}_gzip_container_sha256'],name)
 eq([w.digest() for w in ws],a['complete_boundary_world_digests'],'world digest')
 for i,j in [(0,0),(1,10)]:
  w=ws[j];eq(dict(rows=w.base.rows,history=w.history,tick=w.base.tick,cursor=w.base.cursor,credit=w.base.credit,tape=w.base.tape),r['start_end_digests'][i],'misnamed endpoint objects')
 expr_first={};prop_first={};stage=[];closure_ledger=[];source_ledger=[];fields=0;raw_fields=0;source_actual=[]
 for i,evr in enumerate(ev):
  w=ws[i];G=w.base.rows;H=w.history
  eq(G,evr['pre_rel'],'pre');eq(H,evr['history_before'],'history')
  assert evr['token']==st.ABSENT and not evr['input_changes'] and not evr['age_releases'] and not evr['gate']
  O,active,occ,audits=derive_all(G,w.base.tick);eq([rdct(o) for o in O],evr['offered'],'offers')
  delta={(j,k):(h,G[j][k]) for j,row in enumerate(H) for k,h in enumerate(row) if h!=G[j][k]}
  eq([[k,*v] for k,v in sorted(delta.items())],evr['delta'],'delta')
  eq([rdct(o) for o in O if o.writes and eff(o)&delta.keys()],evr['activated'],'activated')
  raw_fields+=5
  for o in O:expr_first.setdefault(ek(o),i);prop_first.setdefault(pk(o),i)
  writes=[dict(offer=ek(o),target=k,value=v,current_G=G[k[0]][k[1]]) for o in O for k,v in o.writes]
  expected=dict(stage=i,tick=w.base.tick,offers_count=len(O),offer_expressions=[ek(o) for o in O],write_proposals=writes,new_expression_identities_first_seen=sorted(k for k,v in expr_first.items() if v==i),new_proposal_identities_first_seen=sorted([k[:4],k[4]] for k,v in prop_first.items() if v==i),committed_event_expressions=[rk(o)[:4] for o in evr['committed_participating']])
  for k,v in expected.items():eq(v,r['stage_offer_records'][i][k],f'{i} {k}');fields+=1
  stage.append(expected)
  z=next((o for o in O if pk(o)==Z),None);E=eff(z) if z else set();support=E&delta.keys()
  al=a['zero0_control_support_ledger'][i]
  expected_A=dict(zero0_derived_exact=bool(z),exact_word1022_writes_P0_0_ZERO0=bool(z),effective_read_keys=sorted(E),support_keys_eff_intersect_delta=sorted(support),eligible_with_support=bool(z and z.writes and support),committed=any(rk(o)==Z for o in evr['committed_participating']))
  for k,v in expected_A.items():eq(v,al[k],f'{i} {k}');fields+=1
  # Match previous native realization records and actual changed target.
  sources=[]
  if i:
   prev=ev[i-1];rdreal={(x['actor'],x['address']):x['writes'] for x in prev['raw_write_realization']}
   ch={tuple(k):(u,v) for k,u,v in prev['relation_changes']}
   for o in prev['committed_participating']:
    if rk(o)==Z:continue
    for k,v in o['writes']:
     c=tuple(k)
     if c in E and c in ch and ch[c][1]==v:
      assert any(x['field']==list(c) and x['realized'] and x['committed']==v for x in rdreal[o['actor'],o['address']])
      sources.append(dict(stage=i-1,producer=rk(o),coord=c,pre=ch[c][0],value=v))
  eq(sources,al['non_self_prior_stage_realized_writes_into_zero0_eff'],f'{i} source');fields+=1
  source_ledger.append(dict(stage=i,support=sorted(support),realized_nonself_sources=sources))
  if sources:
   assert all(x['coord'] in support for x in sources)
   source_actual.extend(sources)
  if i>=6:closure_ledger.append((G,O,E,audits))
 assert len(source_actual)==2 and source_ledger[4]['realized_nonself_sources'] and all(not x['realized_nonself_sources'] for x in source_ledger[5:])
 counts=[len(x['offer_expressions']) for x in stage];assert counts==[3,4,4,4,4,4,3,4,3,4] and len(expr_first)==6 and len(prop_first)==10
 eq((len(expr_first),len(prop_first)),(r['distinct_offer_expression_count'],r['distinct_offer_proposal_count']),'identity counts')
 assert all(v<=5 for v in expr_first.values()) and all(v<=5 for v in prop_first.values())
 coordvals=collections.defaultdict(set)
 for G,O,E,au in closure_ledger:
  for o in O:
   for k,v in o.writes:coordvals[k].add(v)
 eq({f'{j},{k}':sorted(v) for (j,k),v in sorted(coordvals.items())},r['suffix_local_target_closure']['suffix_target_coords_with_offer_write_values'],'suffix coordinates')
 # t is used in derive only as the value passed to a tick guard. At the
 # two archived rows, no window takes that branch. This is a code-domain
 # argument, not execution at a hypothetical future tick.
 module=ast.parse((SRC/'relations.py').read_text());fn=next(n for n in module.body if isinstance(n,ast.FunctionDef) and n.name=='derive')
 parents={c:n for n in ast.walk(fn) for c in ast.iter_child_nodes(n)}
 uses=[n for n in ast.walk(fn) if isinstance(n,ast.Name) and n.id=='t']
 assert len(uses)==2
 for n in uses:
  par=parents[n];assert isinstance(par,ast.Call) and isinstance(par.func,ast.Name) and par.func.id=='guard' and par.args[0].value=='tick' and par.args[2] is n
 assert all(not any(g[0]=='tick' for g in au['guards']) for G,O,E,aus in closure_ledger for au in aus)
 # Two exact rows, independent finite table composition for every subset.
 # History activation only selects a subset of read-defined offers.
 phases={ws[6].base.rows,ws[7].base.rows};assert len(phases)==2
 assert all(w.base.rows in phases and w.base.profile=='unified' for w in ws[6:])
 assert coord_changes(ws[6].base.rows,ws[7].base.rows)==[[0,9,2,0]]
 records=[];mask_count=0;subsets_count=0
 for s in (6,7):
  G,O,E,audits=closure_ledger[s-6];active=tuple(j for j,row in enumerate(G) if row[1] in (2,3));occ=tuple(j for j,row in enumerate(G) if row[1])
  assert len(active)==len(occ)==3 and all(G[j][st.BORN]==0 for j in occ)
  assert st.legal(G,s)
  X=G
  for j in active:X=physics.input_one(X,j,st.ABSENT,active)
  for j in occ:
   X,kill=physics.age_one(X,j,s,occ);assert not kill
  for j in active:
   X,gate=physics.gate_one(X,j,active);assert gate is None
  assert X==G
  # For any H, each changed coordinate contributes the bitwise OR of all
  # offers whose effective read sets contain that coordinate.  The mask
  # domain is a sound overapproximation, not all H necessarily legal.
  keys=sorted(set().union(*(eff(o) for o in O)))
  coord_mask={k:sum(1<<j for j,o in enumerate(O) if k in eff(o) and o.writes) for k in keys}
  possible={0:()}
  for k,m in coord_mask.items():
   for q,w in list(possible.items()):
    n=q|m;v=w+(k,)
    if n not in possible or (len(v),v)<(len(possible[n]),possible[n]):possible[n]=v
  rows_by_mask={};base=2048+32*3+len(active)*6144+len(occ)*512+3*23*256
  compare=sum(1+len(eff(o)) for o in O);costs=[]
  for mask in range(1<<len(O)):
   selected=[o for j,o in enumerate(O) if mask>>j&1];vals=collections.defaultdict(set)
   for o in selected:
    for k,v in o.writes:vals[k].add(v)
   resolved={};composition=0
   for k,vs in vals.items():
    if len(vs)==1:resolved[k]=next(iter(vs))
    else:
     assert k==(0,9) and vs=={0,2}
     assert G[0][9:13]==(0,2,0,1);resolved[k]=G[0][10];composition+=4+2*len(vs)
   Y=tuple(tuple(resolved.get((j,k),v) for k,v in enumerate(row)) for j,row in enumerate(G))
   assert Y in phases and st.legal(Y,s)
   req=base+612+276+compare+composition;assert req<=st.GRANT
   costs.append(req);rows_by_mask[mask]=dict(mask=mask,selected=[pk(o) for o in selected],changes=coord_changes(G,Y),out_field9=Y[0][9],out_rows_sha256=sign(Y),cost=req,abstract_history_mask_possible=mask in possible)
  # Actual native mask as audit check.
  actual_mask=sum(1<<j for j,o in enumerate(O) if any(pk(o)==rk(x) for x in ev[s]['activated']))
  assert actual_mask in possible and rows_by_mask[actual_mask]['out_rows_sha256']==sign(ws[s+1].base.rows)
  assert rows_by_mask[actual_mask]['cost']==ev[s]['charged_cost']==st.GRANT-ws[s+1].base.credit
  records.append(dict(phase_stage=s,field9=G[0][9],rows_sha256=sign(G),all_windows_checked=len(audits),all_offer_count=len(O),offer_ids=[pk(o) for o in O],all_subset_count=len(rows_by_mask),effective_read_union_count=len(keys),effective_read_coordinate_masks=[[k,m] for k,m in coord_mask.items()],possible_history_activation_masks=[dict(mask=m,one_minimal_unconstrained_delta_witness=possible[m]) for m in sorted(possible)],history_mask_count=len(possible),full_subsets=list(rows_by_mask.values()),actual_activation_mask=actual_mask,min_cost=min(costs),max_cost=max(costs),all_subsets_closed=True))
  mask_count+=len(possible);subsets_count+=len(rows_by_mask)
 assert subsets_count==24 and mask_count<=24
 assert ws[-1].base.cursor==len(ws[-1].base.tape)==10 and ws[-1].base.tick==10
finally:sys.setprofile(None)
assert not forbidden
result=dict(audit='AUD-1027--1030',audited_commit='1925cb4b3103f7bb66288adb87fed691fed1f463',decision='LIMITED_ACCEPTANCE_RSO1_CONDITIONAL_INVARIANCE_NO_NATIVE_ADMISSION',verified_raw_files=45,verified_manifest=44,verified_locked_files=18,checkpoint_restores=11,hash_matches=42,raw_stage_fields=raw_fields,A_fields=fields,native_entry_calls=len(forbidden),helper_counts=dict(helper_counts),previous_D_SHA256=sha(D.read_bytes()),previous_D_paired_comparisons_inherited=d['paired_cut_count'],offer_counts=counts,offer_expression_count=len(expr_first),offer_proposal_count=len(prop_first),source_ledger=source_ledger,stage_offer_records=stage,phase_records=records,unique_phase_offer_subsets=subsets_count,history_mask_overapprox_count=mask_count,derive_tick_use_count=len(uses),actual_window_tick_guard_calls=0,valid_induction_condition='Frozen UH2 unified profile, exact archived row pair, ABSENT token exists, no tick overflow and before all occupied birth+TTL (40000); for any legal H and prior credit, activation selects subset, compose stays in row pair, prepare gate/age/input unchanged. Induction on valid transitions only; no full-state or infinite-period proof.',actual_EOF_tick=10,first_age_threshold_if_hypothetical_same_rows=40000,scope='Math proof via source and finite two-row table enumeration with abstract delta masks; no new World, no new tape, no step, no future execution; legal history may realize fewer masks than overapproximation',frontier_residuals=['RSO1 any_subset and frontier booleans hardcoded; finite content true by D proof, not general gate','start_end_digests stores endpoint dictionaries, not digest or complete checkpoint identity','source prior realized write is descriptive, not necessarily current supporting delta/causal necessity outside this archive'])
(HERE/'jcc1b_rso1_frontier_independent_result.json').write_text(json.dumps(result,sort_keys=True,indent=1)+'\n')
print(json.dumps({k:result[k] for k in ('raw_stage_fields','A_fields','native_entry_calls','helper_counts','unique_phase_offer_subsets','history_mask_overapprox_count','offer_counts','actual_EOF_tick','first_age_threshold_if_hypothetical_same_rows')},sort_keys=True))
for x in records:print(x['phase_stage'],x['field9'],x['all_offer_count'],x['effective_read_union_count'],x['history_mask_count'],[m['mask'] for m in x['possible_history_activation_masks']],x['min_cost'],x['max_cost'])
