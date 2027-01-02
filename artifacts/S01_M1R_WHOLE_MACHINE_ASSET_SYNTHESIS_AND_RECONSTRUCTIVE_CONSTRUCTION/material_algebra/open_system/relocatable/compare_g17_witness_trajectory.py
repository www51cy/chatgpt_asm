"""Compare predeclared birth-to-birth-to-use conditional DAG with actual intervention.
No candidate transitions; exact tick/actor/word/operands and effective-version status are distinct."""
import collections as C,gzip,json,hashlib
from pathlib import Path
import verify_natural_once as v
from verify_causal_comparison import effective
H=Path(__file__).resolve().parent;F=H/'g16_double_exit_12';A=H/'g17_continuity_causal_13'
def load(p):return json.loads(p.read_text())
def key(k):return ':'.join(map(str,k))
def scan(folder,cut,end,expected):
 r=load(folder/'result.json');out={};last=expected
 for seg in r['segments']:
  if seg['first_tick']+seg['count']<cut or seg['first_tick']>=end:continue
  p=folder/seg['file'];assert v.sha_file(p)==seg['gzip_sha256'];h=hashlib.sha256();n=0
  for line in gzip.open(p,'rb'):
   h.update(line);n+=1;z=json.loads(line);t=z['tick']+1
   if cut<t<=end:
    assert z['before_sha']==last;last=z['after_sha'];out[t]=z
  assert n==seg['count'] and h.hexdigest()==seg['logical_sha256']
 assert len(out)==end-cut
 return out,last
def actor_word(q):
 return {k:x for k,x in q.items() if k not in ('value','reads')}|{'read_addresses':[ad for ad,_ in q['reads']]}
def main():
 seed=load(F/'next_g17_birth_continuity_causal_seed.json');b=load(F/'g17_birth_continuity.json');a=load(A/'comparison.json')
 cut=seed['cut_tick'];end=seed['end_tick'];c=seed['factual_checkpoint']['payload']['config'];nodes=b['witnessed_nodes']
 assert a['verified_factual']==a['verified_alternative']==994
 f,fh=scan(F,cut,end,seed['factual_checkpoint_sha256']);alt,ah=scan(A,cut,end,seed['alternative_checkpoint_sha256']);assert fh==seed['factual_terminal_sha256'] and ah==a['terminal']['alternative_sha256']
 # Specifically all ancestors of selected actual second-offspring output.
 goal=next(k for k in b['second_own_consumers'] if k[-1]==17);selected={key(goal)};stack=[key(goal)]
 while stack:
  for p in nodes[stack.pop()]['parents']:
   k=key(p)
   if k not in selected:selected.add(k);stack.append(k)
 results={};count=C.Counter()
 for k in sorted(selected,key=lambda k:tuple(map(int,k.split(':')))):
  n=nodes[k];t=n['tick'];dst=tuple(n['target'])
  if t==cut:
   assert dst==(1,9,17);results[k]=dict(tick=t,target=dst,root=True,exact_version_chain=True,actual=5,alternative=3);continue
  w=effective(c,f[t])[dst];assert w['value']==n['actual'] and v.canon(w['accepted'])==v.canon(n['accepted'])
  z=alt[t];pre=z['event']['pre_rel'];after=z['after']['bodies'];addr=dst[0]*40+dst[2]
  qs=[dict(q,identity=(q['actor'],pre[q['actor']]['epoch'])) for q in z['event']['accepted'] if q['kind']=='WRITE' and q['target']==addr and pre[dst[0]]['epoch']==dst[1]]
  expected_parent_values={nodes[key(p)]['target'][0]*40+nodes[key(p)]['target'][2]:nodes[key(p)]['alternative'] for p in n['parents']}
  # Match all accepted factual actor/words/operand addresses, with precise root-derived conditional values at the operands.
  expected=[dict(q,reads=[[ad,expected_parent_values.get(ad,x)] for ad,x in q['reads']],value=n['alternative']) for q in w['accepted']]
  def canon_sort(qs):return sorted(v.canon(q) for q in qs)
  same_word=canon_sort([actor_word(q) for q in qs])==canon_sort([actor_word(q) for q in w['accepted']])
  same_reads=canon_sort(qs)==canon_sort(expected)
  output=v.fs(c,after[dst[0]])[dst[2]] if after[dst[0]]['epoch']==dst[1] else None
  aw=effective(c,z).get(dst);eff=aw is not None and aw['value']==n['alternative']
  parents_match=all(results[key(p)]['exact_version_chain'] for p in n['parents'])
  chain=bool(same_reads and eff and parents_match)
  count['nonroot_nodes']+=1;count['same_word_and_addresses']+=same_word;count['all_expected_accepted_operands_and_values']+=same_reads;count['target_post_value_matches_conditional']+=output==n['alternative'];count['matching_effective_write']+=eff;count['exact_version_chain']+=chain
  results[k]=dict(tick=t,target=dst,actual=n['actual'],predicted=n['alternative'],alternative_post_value=output,alternative_accepted=qs,alternative_effective=aw,same_word_and_addresses=same_word,all_expected_accepted_operands_and_values=same_reads,matching_effective_write=eff,parents_match=parents_match,exact_version_chain=chain,parents=n['parents'])
 out=dict(status='ACTUAL_MATCHED_TRAJECTORY_VS_PREDECLARED_CONDITIONAL_WITNESS',additional_native_calls=0,selected_terminal_node=goal,counts=count,nodes=results,
  first_nonmatching_node=next((x for x in results.values() if not x['exact_version_chain']),None),boundary='Same-tick matching is a strict test of the predeclared realized path, not an exhaustive search of alternative causal routes. Conditional expected values and writes are distinct from actual effective writes and identities.')
 (A/'witness_trajectory_comparison.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 print('DAG',count,'first nonmatching',out['first_nonmatching_node'])
if __name__=='__main__':main()
