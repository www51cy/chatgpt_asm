"""Prepare original natural continuation across G16 expiry, with new two-producer-own-use criterion. No advance."""
import collections as C,json,hashlib,sys
from pathlib import Path
import relative_kernel as k,prepare_origin as p,verify_natural_once as v
H=Path(__file__).resolve().parent;F=H/'g16_double_exit_12';A=H/'g17_continuity_causal_13'
def load(p):return json.loads(p.read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def main(src):
 raw=(F/'end.json').read_bytes();c,s=k.restore(raw.decode());cfg,_,tape,_=p.prepare(src);assert c==cfg
 r=load(F/'result.json');a=load(F/'audit_result.json');b=load(F/'g17_production_bridge.json');cmp=load(A/'comparison.json');base=load(A/'joint_source_natural_baselines.json')
 assert r['committed']==a['verified_ticks']==7838 and cmp['verified_factual']==cmp['verified_alternative']==994 and cmp['factual_natural_terminal_preserved']
 assert sha(raw)==r['terminal_sha256']==a['terminal_sha256']==b['terminal_sha256']=='a8ad4fb28c54c4f183b7f201bc0325db116203769d234167d39ec0711f10ede7'
 assert k.checkpoint(c,s).encode()==raw and s.tick==s.cursor==295490
 expected=[dict(handle=[j,x.epoch],if_resident_release_tick=x.born+c.ttl+1,status=x.status) for j,x in enumerate(s.bodies)]
 assert [x['handle'] for x in expected]==[[0,8],[1,9],[2,10]] and [x['if_resident_release_tick'] for x in expected]==[323766,331141,332091]
 products=b['terminal_exact_versions'];counts=C.Counter();c0=load(F/'start.json')['payload']['config'];seen=set()
 for w in products:
  d=tuple(w['target']);assert d not in seen;seen.add(d);body=a['terminal']['bodies'][d[0]]
  assert body['epoch']==d[1] and body['status'] and v.fs(c0,body)[d[2]]==w['value']
  actors={tuple(q['identity']) for q in w['accepted']};assert len(actors)==1;counts[str(next(iter(actors)))]+=1
 assert counts==C.Counter({'(0, 8)':25,'(1, 9)':23,'(2, 10)':24})
 cap=323766+4096;budget=cap-s.tick;first=s.cursor-4*68488;last=cap-4*68488
 assert (s.tick,cap,budget,first,last)==(295490,327862,32372,21538,53910)
 seg=tape[first:last];assert len(seg)==budget
 baselines={k:base[k]['counts'] for k in ('G16','G17')}
 assert all(x['fresh_own_consumers']==0 for x in baselines.values())
 out=dict(status='ZERO_TRANSITION_G18_DISTINCT_WRITER_JOINT_BIRTH_OWN_USE_PREPARED_NOT_AUTHORIZED',start=s.tick,end_cap=cap,budget=budget,checkpoint_path='../g16_double_exit_12/end.json',checkpoint_sha256=sha(raw),candidate_sha256=p.CANDIDATE,original_tape_sha256=p.TAPE,input_parts=[dict(cycle=5,start=first,end=last)],tape_slice_utf8_sha256=sha(''.join(map(chr,seg)).encode()),expected_releases=expected,post_g16_release_opportunity=4096,native_calls=0,authorized=False,arms='natural only; preserve all counterfactual arms',exact_sole_producer_versions_alive_at_cut=products,sole_producer_version_counts=counts,baseline=baselines,baseline_evidence_sha256=sha((A/'joint_source_natural_baselines.json').read_bytes()),
  primary_scientific_acceptance='After actual G16 release, require a new offspring born from ordinary production. Locate an actual effective pending write with two distinct operand addresses rooted in separately and freshly produced exact versions by the two surviving G17 identities, both produced after G16 exits, each locally sensitive under actual words/remaining reads. Require exact jointly contributed version retained at birth AND later actually read by that offspring to make effective output with propagated local sensitivity to each upstream operand. A count >0 is new evidence compared with both audited natural windows (zero), not proof of independent mechanisms or whole trajectory causality. Birth alone, mere joint provision, a same-value write, or numerical similarity does not pass. Report conditional joint use, no actual claim of intervention. If no fresh two-source use, bounded negative; also track prior production role continuity separately, not infer mechanism absence from missing labels.')
 (A/'next_g18_joint_source_natural_seed.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 print('next',s.tick,cap,budget,'tape',first,last,out['tape_slice_utf8_sha256'],'counts',counts,'baselines',baselines)
if __name__=='__main__':main(sys.argv[1])
