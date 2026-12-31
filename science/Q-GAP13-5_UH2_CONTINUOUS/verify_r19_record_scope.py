"""Independent arithmetic/schema audit of R19's Git-bound submitted records.
Does not execute any transition or attest the recorded outcomes.
Usage: python verify_r19_record_scope.py PATH_TO_C_RESULT PATH_TO_D_RESULT.
"""
import sys,hashlib,json,collections,itertools
from pathlib import Path
p=Path(sys.argv[1]); data=p.read_bytes(); assert hashlib.sha256(data).hexdigest()=='faa92e90782a386a1f95b800a66b6a119181cf717a7645c6e20498d19ade2b67'
d=json.loads(data)
words=list(itertools.product(range(3),repeat=4))
a=lambda w:(w[0]+w[1])%3==0
b=lambda w:(w[2]+w[3])%3==0 and not a(w)
code=lambda w:sum(v*3**i for i,v in enumerate(w))
val=lambda w:(2*w[2]+w[3]+2)%3
counts=collections.Counter('A' if a(w) else 'B' if b(w) else 'neither' for w in words)
assert counts=={'A':27,'B':18,'neither':36}
domain=set()
for w,j,o,z in itertools.product(words,range(4),range(3),words):
 if not a(w) or not b(z) or o==w[j] or val(z)!=w[j]:continue
 old=list(w);old[j]=o
 if a(old) or b(old):continue
 r=(16+j-7*code(z)-23)%92
 if 0<=r<=85 and (r+3<16 or 19<r):
  domain.add((w,j,o,z,r))
def cfg(c):return(tuple(c['wnew']),c['j'],c['old'],tuple(c['wB']),c['bB'])
base=d['isolated_exchange_grid_baseline_records'];causal=d['isolated_exchange_grid_causal_records']; rec={cfg(r['cfg']) for r in base}
assert len(domain)==384 and len(rec)==192 and rec<=domain and rec=={cfg(r['cfg']) for r in causal}
assert all(o==min(z[2] for z in domain if z[:2]==(w,j) and z[3:]==(wb,r)) for w,j,o,wb,r in rec)
def occurrence(x,k):r=x[k];return(x['fixture'],x['branch'],x[k+'_step'],r['actor'],r['kind'],r['offset'],tuple(r['word']))
edges=d['natural_exchange_causal_records']
writers={occurrence(e,'writer') for e in edges};readers={occurrence(e,'reader') for e in edges}
strong=[e for e in edges if e['baseline']['downstream_target_pre']!=e['baseline']['downstream_target_post']]
assert (len(edges),len(writers),len(readers),len(strong),len({occurrence(e,'reader') for e in strong}))==(10,8,5,2,1)
ts=d['step_records_trajectory'];assert len(ts)==72 and all(e['status']=='COMMIT' and e['legal_next'] for e in ts)
assert sum(e['generated_tokens'] for e in ts)==186 and sum(e['accepted_tokens'] for e in ts)==75
assert all(e['charged_cost']<=53248 and e['requested_cost']<=53248 for e in ts)
grid_strong=sum(e['strong_changed_downstream'] for e in base)
grid_target=sum(t['target_value']!=e['baseline_target_post'] for e in causal for t in e['value_tests'])
edge_target=sum(t['target_value']!=e['baseline']['downstream_target_post'] for e in edges for t in e['output_value_replacement_blocking'])
assert (grid_strong,grid_target,edge_target)==(124,372,6)
reg=d['regression_records'];assert len(reg)==26 and sum(r['nontarget_diff_keys'] for r in reg)==63
out={'scope':'submitted record reaggregation and independent finite-domain enumeration, not dynamics','source_sha256':hashlib.sha256(data).hexdigest(),'predicates':dict(counts),'grid_defined_domain':len(domain),'grid_recorded_domain':len(rec),'grid_omitted_old_values':len(domain-rec),'grid_strong_records':grid_strong,'grid_target_differences':grid_target,'edge_count':len(edges),'unique_writer_occurrences':len(writers),'unique_reader_occurrences':len(readers),'strong_edges':len(strong),'strong_unique_reader_occurrences':len({occurrence(e,'reader') for e in strong}),'edge_target_differences':edge_target,'steps_reaggregated':len(ts),'offered_reaggregated':sum(e['generated_tokens'] for e in ts),'accepted_reaggregated':sum(e['accepted_tokens'] for e in ts),'max_charged':max(e['charged_cost'] for e in ts),'regression_nonidentical_cases':len(reg),'regression_nontarget_change_count':sum(r['nontarget_diff_keys'] for r in reg),'native_calls':[]}
Path(sys.argv[2]).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(out)
