#!/usr/bin/env python3
"""D-method audit of corrected A archive analysis; no native transition, no new state."""
import collections,gzip,hashlib,itertools,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
RAW=ROOT/'artifacts/U1_R_UNIFIED/unified_history_v2/jcc1b_native10_run'
A=HERE/'jcc1b_native10_complete_effective_state_control_result.json'
P=HERE/'jcc1b_native_acceptance_prereg_v2.json'
D=HERE/'jcc1b_native10_raw_readback_result.json'
OLD=HERE/'jcc1b_native10_control_successor_independent_result.json'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def norm(x):return json.loads(json.dumps(x,sort_keys=True))
def eq(x,y,label):assert norm(x)==norm(y),label
assert sha(A.read_bytes())=='c1fae27be260b19bcf25cabdf1203f9713180ece07ea53eb0c534d6ba47541f1'
assert sha((HERE/'jcc1b_native10_complete_effective_state_control_analysis.py').read_bytes())=='8ddff57f22d85c70dd1edfcf4dbb4cd9f2b4bac7d9cd250c89c1907806a3bdd5'
assert sha(OLD.read_bytes())=='2c03c9b396fddb1134f3f558cba7da8a85804628d5fbfb624e92bf4dd6e0b6d9'
a,p,d,old=map(read,(A,P,D,OLD))
for f,h in p['locked_files'].items():assert sha((ROOT/f).read_bytes())==h,f
for rec in d['files']:assert sha((RAW/rec['filename']).read_bytes())==rec['sha256'],rec['filename']
lines=(RAW/'SHA256SUMS').read_text().splitlines()
for line in lines:
 h,n=line.split('  ',1);f=RAW/n;b=f.read_bytes() if f.exists() else gzip.decompress((RAW/(n+'.gz')).read_bytes())
 assert sha(b)==h,n
assert len(d['files'])==45 and len(lines)==44 and len(p['locked_files'])==18
assert read(RAW/'result.json')['state']=='PASS_JCC1B_NATIVE_10'
assert read(HERE/'JCC1B_NATIVE_ONE_SHOT_CLAIM.json')['state']=='CONSUMED_NO_RETRY'
sys.path.insert(0,str(ROOT/'bases/U1-R/src'))
from u1r import state as st,relations as rel,unified_history_v2 as uh
forbidden=[];calls=0
def guard(frame,event,arg):
 global calls
 if event!='call' or '/u1r/' not in frame.f_code.co_filename.replace('\\','/'):return
 n=frame.f_code.co_name
 if n.startswith(('step','advance','evolve','_evolve','prepare','_prepare')) or n in ('physical','_physical','_successor'):
  forbidden.append(n);raise RuntimeError(n)
 if n=='derive':calls+=1
def eff(r):
 keys={tuple(k) for k,v in r['reads']}|{(r['actor'],0)}
 for (j,k),v in r['writes']:
  if 9<=k<101:
   lo=9+4*((k-9)//4);keys|={(j,i) for i in range(lo,lo+4)}
 return keys
def key(r):return (r['actor'],r['address'],r['kind'],tuple(r['word']),tuple((tuple(k),v) for k,v in r['writes']))
def rdict(r):return dict(actor=r.actor,address=r.address,kind=r.kind,word=r.word,reads=r.reads,writes=r.writes)
Z=(0,4,'ZERO0',(1,0,2,2),(((0,2),0),))
P0=(0,2)
sys.setprofile(guard)
try:
 bg=[(RAW/f'boundary_{i:02}.json.gz').read_bytes() for i in range(11)]
 eg=[(RAW/f'event_{i:02}.json.gz').read_bytes() for i in range(1,11)]
 b=[gzip.decompress(x) for x in bg];er=[gzip.decompress(x) for x in eg];ev=list(map(json.loads,er))
 for label,seq in [('boundary',b),('event',er)]:
  eq(a[f'source_{label}_decompressed_sha256_NOT_gzip_container'],[sha(x) for x in seq],label+' unpacked SHA')
 for label,seq in [('boundary',bg),('event',eg)]:
  eq(a[f'source_{label}_gzip_container_sha256'],[sha(x) for x in seq],label+' packed SHA')
 ws=[uh.restore_uh2(x) for x in b]
 assert all(w.checkpoint()==x for w,x in zip(ws,b))
 eq([w.digest() for w in ws],a['complete_boundary_world_digests'],'world digests')
 assert ws[0].digest()==a['start_digest'] and ws[-1].digest()==a['end_digest']
 pairs=[];all_equal=[];pair_details={}
 for i,j in itertools.combinations(range(11),2):
  x,y=ws[i],ws[j]
  if b[i]==b[j]:all_equal.append([i,j])
  if (x.base.rows,x.history)==(y.base.rows,y.history):
   pairs.append([i,j]);pair_details[f'{i}-{j}']=dict(ticks=[x.base.tick,y.base.tick],cursors=[x.base.cursor,y.base.cursor],credits=[x.base.credit,y.base.credit],remaining_tape=[len(w.base.tape)-w.base.cursor for w in (x,y)],world_digests=[x.digest(),y.digest()],complete_world_equal=x.image()==y.image())
 eq(pairs,a['complete_rows_history_equal_boundary_pairs'],'projected pairs')
 eq(pair_details,a['rows_hist_equal_pair_complete_difference_details'],'complete difference')
 eq(all_equal,a['summary']['complete_world_equal_pairs'],'full equality')
 eq([len(w.base.tape)-w.base.cursor for w in ws],a['boundary_remaining_tape'],'remaining tape')
 eq([[w.base.tick,[r[2] for r in w.base.rows]] for w in ws],a['summary']['control_path_p0_sequence_boundaries'],'P0')
 assert ws[-1].base.cursor==len(ws[-1].base.tape)
 ledger=[];expr=collections.defaultdict(list);ident=collections.defaultdict(list);suffix=[];support_union=set();matches=0;raw_matches=0
 for i,e in enumerate(ev):
  w,y=ws[i],ws[i+1];G=w.base.rows;H=w.history
  assert e['token']==st.ABSENT and not e['input_changes'] and not e['gate'] and not e['age_releases']
  eq(G,e['pre_rel'],'raw pre');eq(H,e['history_before'],'raw H');eq(y.history,e['history_after'],'raw H next')
  delta={(j,k):(v,G[j][k]) for j,r in enumerate(H) for k,v in enumerate(r) if v!=G[j][k]}
  eq([[k,*v] for k,v in sorted(delta.items())],e['delta'],'raw delta')
  active=tuple(j for j,r in enumerate(G) if r[1] in (2,3));occ=tuple(j for j,r in enumerate(G) if r[1])
  offers=[rdict(r) for j in active for k in range(0,92,4) if (r:=rel.derive(G,j,k,w.base.tick,occ,active)) is not None]
  eq(offers,e['offered'],'raw complete offer')
  acts=[r for r in offers if r['writes'] and eff(r)&delta.keys()]
  eq(acts,e['activated'],'raw activation')
  eq([[r['actor'],r['address'],[[k,*delta[k]] for k in sorted(eff(r)&delta.keys())],bool(r['writes'] and eff(r)&delta.keys())] for r in offers],e['activation'],'raw full support')
  raw_matches+=7
  commit=e['committed_participating'];committed={key(r) for r in commit}
  for r in commit:
   k=key(r);ident[k].append(i);expr[k[:4]].append(i)
  rr=[r for r in offers if key(r)==Z];assert len(rr)<=1
  exact=bool(rr);r=rr[0] if rr else None
  E=eff(r) if exact else set();support=E&delta.keys();support_union|=E
  got=dict(stage=i,tick=w.base.tick,zero0_derived_exact=exact,word=r['word'] if exact else None,effective_read_keys=sorted(E),delta_keys=sorted(delta),support_keys_eff_intersect_delta=sorted(support),eligible_with_support=bool(exact and r['writes'] and support),committed=Z in committed,actual_p0_control_change=Z in committed and G[0][2]!=y.base.rows[0][2])
  for k,v in got.items():eq(v,a['zero0_control_support_ledger'][i][k],f'stage {i} {k}');matches+=1
  ledger.append(got)
  if i>=6:
   # All real offered maps (not just commits), distinguish nonself production
   # and same-value write. No intervention and no extended token tape.
   entries=[]
   for r in offers:
    ks=key(r);targets={tuple(k) for k,v in r['writes']}
    entries.append(dict(identity=ks,eligible=r in acts,committed=ks in committed,targets=sorted(targets),support_target_overlap=sorted(targets&E),proposed_value_changes_on_support=[[k,G[k[0]][k[1]],v] for k,v in r['writes'] if tuple(k) in E and G[k[0]][k[1]]!=v]))
   actual={tuple(k) for r in commit for k,v in r['writes']}
   eq(sorted(actual&E),a['zero0_activation_counts']['future_committed_write_targets_intersect_zero0_eff_after_stage5'][str(i)],'actual targets')
   suffix.append(dict(stage=i,P0_pre=G[0][2],ZERO0_support=sorted(support),offers=entries,nonself_offer_support_overlap=sorted({k for r in entries if r['identity']!=Z for k in r['support_target_overlap']}),nonself_offer_P0_nonzero=any(tuple(k)==P0 and v!=0 for r in offers if key(r)!=Z for k,v in r['writes']),actual_support_write_targets=sorted(actual&E)))
 eq(len(ident),a['submitted_proposal_identity_count_including_writes'],'proposal count')
 eq(len(expr),a['expression_identity_count_actor_address_kind_word'],'expression count')
 eq({repr(k):min(v) for k,v in expr.items()},a['expression_identity_first_stages'],'expression first')
 eq(len({k[:3] for k in expr}),a['locus_kind_identity_count'],'locus count')
 counts=dict(derived=[x['stage'] for x in ledger if x['zero0_derived_exact']],eligible=[x['stage'] for x in ledger if x['eligible_with_support']],committed=[x['stage'] for x in ledger if x['committed']],actual=[x['stage'] for x in ledger if x['actual_p0_control_change']],later=[x['stage'] for x in ledger if x['stage']>5 and (x['eligible_with_support'] or x['committed'])])
 ax=a['zero0_activation_counts']
 for k,l in [('derived','derived_exact_stages'),('eligible','eligible_support_stages'),('committed','committed_stages'),('actual','actual_control_change_stages'),('later','post_stage5_effective_reactivation_stages')]:eq(counts[k],ax[l],k)
 eq(sorted(support_union),ax['effective_read_key_union'],'support union')
 assert counts==dict(derived=[4,5,6,7,8,9],eligible=[4,5],committed=[4,5],actual=[4],later=[])
 assert len(suffix)==4 and sum(len(x['offers']) for x in suffix)==14
 assert all(x['P0_pre']==0 and not x['nonself_offer_support_overlap'] and not x['nonself_offer_P0_nonzero'] for x in suffix)
 assert all(not e['proposed_value_changes_on_support'] for x in suffix for e in x['offers'])
 # Conditional finite closure over *all subsets* of the frozen derived
 # offers, including dormant ZERO0, at each of the two archived material
 # preimages. This is set/coordinate algebra, not a legal activation claim.
 phase_rows={ws[6].base.rows,ws[7].base.rows}
 assert len(phase_rows)==2
 subset_records=[]
 for i in range(6,10):
  G=ws[i].base.rows;offers=ev[i]['offered']
  assert G in phase_rows
  for mask in range(1<<len(offers)):
   rs=[r for j,r in enumerate(offers) if (mask>>j)&1]
   vals=collections.defaultdict(set)
   for r in rs:
    for k,v in r['writes']:vals[tuple(k)].add(v)
   # In this exact domain no nonmaterial conflicts; the only multivalued
   # material coordinate is (0,9), whose aligned table is 0201 in its phase.
   assert all(len(vs)==1 or k==(0,9) and vs=={0,2} for k,vs in vals.items())
   resolved={k:next(iter(vs)) if len(vs)==1 else G[k[0]][9+4*((k[1]-9)//4)+1] for k,vs in vals.items()}
   Y=tuple(tuple(resolved.get((j,k),v) for k,v in enumerate(row)) for j,row in enumerate(G))
   assert Y in phase_rows and Y[0][2]==0
   assert all(Y[j][k]==G[j][k] for j,k in support_union)
   changes=[[j,k,v,Y[j][k]] for j,row in enumerate(G) for k,v in enumerate(row) if v!=Y[j][k]]
   subset_records.append(dict(stage=i,mask=mask,chosen_loci=[(r['actor'],r['address']) for r in rs],changes=changes,output_phase_field9=Y[0][9],support_value_changes=0))
   if [key(r) for r in rs]==[key(r) for r in ev[i]['committed_participating']]:eq(Y,ws[i+1].base.rows,'actual commit subset')
 assert len(subset_records)==48
 # Provenance of stage4/5 supported deltas. Only actual previous
 # changed output (not simply target coordinates) is counted.
 origins=[]
 for i in (4,5):
  for k in ledger[i]['support_keys_eff_intersect_delta']:
   u,v=map(int,(ws[i].history[k[0]][k[1]],ws[i].base.rows[k[0]][k[1]]))
   e=ev[i-1];assert [list(k),u,v] in e['relation_changes']
   producers=[key(r) for r in e['committed_participating'] if any(tuple(c)==tuple(k) and n==v for c,n in r['writes'])]
   assert len(producers)==1
   origins.append(dict(consumer_stage=i,coord=k,from_value=u,to_value=v,producer_stage=i-1,producer=producers[0]))
 # Symbolic finite enumeration of ZERO0's exact write semantics.
 # No hypothetical machine state or physical step. P0 domain 0..91.
 # Simultaneous distinct nonmaterial writes block all writers on that key.
 law=[dict(P0_pre=v,ZERO0_target=0,actual_change=v!=0) for v in range(92)]
 conflict=[dict(other_P0_value=v,proposed_values=[0,v],nonmaterial_conflict=True,all_writers_on_key_rejected=True) for v in range(1,92)]
 # ZERO0 kind alone does not identify exact word: decoded op=3, arg%3=2.
 zero_words=[list(w) for w in itertools.product(range(3),repeat=4) if 3*w[0]+w[1]==3 and (3*w[2]+w[3])%3==2]
 assert zero_words==[[1,0,0,2],[1,0,1,2],[1,0,2,2]]
 assert old['bounded_zero0_removal_arms'][0]['arm']=='baseline' and len(old['bounded_zero0_removal_arms'])==4
finally:sys.setprofile(None)
assert not forbidden
result=dict(audit='AUD-1019--1022',audited_commit='1f65630a1b5065764ffa3d20f60de8b421c15d2a',decision='LIMITED_ACCEPTANCE_REACTIVATION_GAP__PRODUCTIVE_RESET_PRECONDITION__NO_NATIVE_ADMISSION',source_hashes=dict(A_source='8ddff57f22d85c70dd1edfcf4dbb4cd9f2b4bac7d9cd250c89c1907806a3bdd5',A_result=sha(A.read_bytes()),previous_D=sha(OLD.read_bytes())),verified_raw_files=45,verified_manifest=44,verified_locked_sources=18,checkpoint_restores=11,source_packed_and_unpacked_hash_matches=42,raw_stage_fields=raw_matches,new_A_support_ledger_fields=matches,full_pair_comparisons=55,derive_calls=calls,native_entry_calls=len(forbidden),ZERO0_counts=counts,exact_support_ledger=ledger,old_and_new_comparison=dict(previous_D_arms_inherited=4,previous_D_stages_inherited=24),support_provenance=origins,suffix_all_offer_ledger=suffix,suffix_total_offers=14,suffix_nonself_offers=10,suffix_nonself_support_intersections=0,suffix_support_value_changing_offers=0,conditional_offer_subset_count=len(subset_records),conditional_offer_subset_ledger=subset_records,law_only_P0_domain_table=law,law_only_nonmaterial_conflict_table=conflict,ZERO0_kind_words=zero_words,scope='Actual archived data, read-only derivation and symbolic value-domain enumeration; no hypothetical World, no step, no new natural transition, no frozen-law change; not a general reachability proof',necessary_condition='Exact ZERO0 has only P0:=0. Productive effective renewal must find P0_pre != 0, besides source-causal support, legal eligibility and commit. When P0=0, support alone does not suffice; a distinct producer/physical transition must previously make P0 nonzero, and simultaneous conflicting nonmaterial writes cannot do so while ZERO0 commits.',remaining_boundary='Nonself write targets of all actually derived offers miss exact Eff in t6..9; not exhaustive over alternate future inputs or full state domain. For future acceptance, reactivation != endogenous reactivation != actual output change != contribution; actor epoch and functional effect require separate evidence.')
(HERE/'jcc1b_native10_reactivation_gap_independent_result.json').write_text(json.dumps(result,sort_keys=True,indent=1)+'\n')
print(json.dumps({k:result[k] for k in ('audit','verified_raw_files','checkpoint_restores','source_packed_and_unpacked_hash_matches','raw_stage_fields','new_A_support_ledger_fields','full_pair_comparisons','derive_calls','native_entry_calls','ZERO0_counts','suffix_total_offers','suffix_nonself_offers','suffix_nonself_support_intersections','suffix_support_value_changing_offers','conditional_offer_subset_count','support_provenance')},sort_keys=True))
