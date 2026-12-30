"""D zero-native audit of corrected R17 -> R18 manifest; no model imports.
Arguments are exact prior/current manifests and evidence from reviewed commit.
Records semantic consumer-state inconsistency without modifying A-owned files.
"""
import argparse,collections,gzip,hashlib,json,pathlib
p=argparse.ArgumentParser()
for arg in ('before','after','d-result','d-script','d-report','c-result','out'):
 p.add_argument('--'+arg,required=True,type=pathlib.Path)
a=p.parse_args()
def sha(x):return hashlib.sha256(x).hexdigest()
def load(b):
 def unique(pairs):
  o={}
  for k,v in pairs:
   if k in o:raise ValueError('duplicate JSON key '+k)
   o[k]=v
  return o
 return json.loads(b,object_pairs_hook=unique)
A=load(a.before.read_bytes());B=load(a.after.read_bytes());Z=a.d_result.read_bytes();raw=gzip.decompress(Z);D=load(raw);C=load(a.c_result.read_bytes())
assert sha(a.after.read_bytes())=='9b2fb79ff9fbbdde3d23a30f85c90aca43b9a2a75f539e408b9cd57b4686e95d'
hashes={'d_r17_audit_report':sha(a.d_report.read_bytes()),'d_r17_verify_script':sha(a.d_script.read_bytes()),'d_r17_result_gz':sha(Z),'d_r17_result_uncompressed':sha(raw)}
assert all(B['input_hashes'][k]==v for k,v in hashes.items())
assert len(A['requirements'])==len(B['requirements'])==18 and A['requirements'][:17]==B['requirements'][:17]
assert A['validation_protocol']==B['validation_protocol']
changed=sorted(k for k in B if B[k]!=A.get(k));assert changed==['input_hashes','r17_submission_review','requirements']
assert all(B['input_hashes'][k]==v for k,v in A['input_hashes'].items())
r=D['records'];stats=collections.Counter()
for x in r:
 assert len(x['rowdiff'])==1 and x['rowdiff'][0][:2]==x['parent_target'] and x['parent_target']!=x['child_target']
 assert not x['aliases']
 stats.update(edges=1,final=x['step']-x['fixture']==4,observed_next=x['step']-x['fixture']<4,documented_continuations=len(x['true_next_children']),credit_changed=x['removed_credit']!=x['baseline_credit'],history_changed=bool(x['historydiff']))
 for k,v in x['rescues'].items():
  stats[k+'_accepted']+=v['accepted_exact_epoch'];stats[k+'_target']+=v['matches_target'];stats[k+'_rows']+=v['full_next_rows_match'];stats[k+'_H']+=v['full_next_H_match']
 assert x['rescues']['removed']['target']==x['rescues']['H_only']['target']
t=B['r17_submission_review']['temporal_join_correction']
assert (stats['edges'],stats['final'],stats['observed_next'],stats['documented_continuations'])==(t['input_edges'],t['right_censored_at_final_step'],t['observable_next_step_edges'],t['true_temporal_edges'])==(23,19,4,2)
assert t['with_documented_continuation']==2 and not t['independent_mechanisms']
assert stats['X_only_accepted']==23 and stats['X_only_target']==23 and stats['X_only_rows']==23 and stats['X_only_H']==22
assert stats['H_only_accepted']==0 and stats['H_only_target']==4
assert all(stats['XH_credit_matched_'+k]==23 for k in ('accepted','target','rows','H'))
assert len(D['true_triples'])==2 and {x['fixture'] for x in D['true_triples']}=={28309} and {x['branch'] for x in D['true_triples']}=={'F','C'}
for z in D['true_triples']:
 assert z['baseline_target']==2
 for k,v in z['cases'].items():
  good=k in ('X_only','XH_credit_matched')
  assert v['grandchild_accepted']==good and v['grandchild_target']==(2 if good else 1)
own={x['code']:x for x in D['matched_dynamic_alias_tests'] if x['arm']=='RWEL_OWN'}
assert [(own[c]['accepted'],own[c]['target'],own[c]['output']) for c in (0,12,1)]==[(True,[1,19],1),(True,[1,19],1),(True,[1,20],1)]
assert len(D['matched_dynamic_alias_tests'])==6 and all(x['status']=='COMMIT' for x in D['matched_dynamic_alias_tests'])
same_step=sum(s==x['child_step'] for x in C['edge_records'] for s in x['child_successor_steps_existing_horizon'])
assert same_step==31 and sum(len(x['child_successor_steps_existing_horizon']) for x in C['edge_records'])==31
assert not D['native_calls'] and not C['native_calls']
r18=B['requirements'][-1];assert r18['id']=='R18_POST_RWEL_MINIMAL_COMPOSITION_STRUCTURE_PIVOT'
flags=r18['cases']['authorization'];assert all(v is False for v in flags.values())
assert len(r18['cases']['d_r17_required_acceptance'])==4
old_status=B['r17_submission_review']['review_status'];old_lim=B['r17_submission_review']['limitation']
findings=[]
if old_status=='A_PRELIMINARY_REVIEW_PENDING_INDEPENDENT_D_AUDIT' and 'D R17 audit not yet received' in old_lim:
 findings.append({'id':'R17_STALE_REVIEW_STATE','severity':'consumer_schema_nonblocking_scientific_but_correct_before_R18_consumption','observed':{'review_status':old_status,'limitation':old_lim},'recommended':{'review_status':'A_ACCEPTED_D_LIMITED_R17_WITH_TEMPORAL_JOIN_CORRECTION','limitation':'D R17 accepted limited corrected fixed-window evidence; not autonomous restoration/cross-generation reproduction; no D04/source admission','d_audit_commit':'b3e7e82511c83cbae2a2d590df9e08d98a82970b','d_verdict':'LIMITED_ACCEPTANCE_R17_MATERIAL_MEDIATION_WITH_TEMPORAL_JOIN_CORRECTION'}})
out={'reviewed_commit':'43ae84ab6175dbbdc9536303531fccf6900c9dc2','before_sha256':sha(a.before.read_bytes()),'after_sha256':sha(a.after.read_bytes()),'D_hashes_verified':hashes,'changed_top_level':changed,'R1_R17_unchanged':True,'validation_protocol_unchanged':True,'corrected_counts_actual':dict(stats),'rejected_same_step_count':same_step,'R18_authorization':flags,'findings':findings,'native_calls':[]}
a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps(out,indent=2))
