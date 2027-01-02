"""Prepare both contributor exits from the original natural checkpoint; no transition."""
import collections as C,gzip,json,hashlib,sys
from pathlib import Path
import relative_kernel as k, prepare_origin as p, verify_natural_once as v
from verify_causal_comparison import effective
H=Path(__file__).resolve().parent;A=H/'g14_parent_exit_11'
def load(p):return json.loads(p.read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def main(src):
 r=load(A/'result.json');a=load(A/'audit_result.json');bridge=load(A/'g16_coproduction_bridge.json')
 assert a['verified_ticks']==r['committed']==33592 and bridge['native_calls']==0
 raw=(A/'end.json').read_bytes();cfg,s=k.restore(raw.decode())
 assert k.checkpoint(cfg,s).encode()==raw and s.tick==s.cursor==287652 and sha(raw)==r['terminal_sha256']=='a5723a4aa306279f9e74f895c525bb5b084f2fe57a35bf32a75cf6bcf84afde2'
 c=load(A/'start.json')['payload']['config'];start=283766;products={};counts=C.Counter();last=None;rows=0
 handles={(0,8),(1,8),(2,9)}
 for seg in r['segments']:
  if seg['first_tick']+seg['count']<start:continue
  fp=A/seg['file'];assert v.sha_file(fp)==seg['gzip_sha256'];h=hashlib.sha256();n=0
  for line in gzip.open(fp,'rb'):
   h.update(line);n+=1;z=json.loads(line)
   if z['tick']<start:continue
   if last:assert z['before_sha']==last
   assert z['tick']==start+rows;rows+=1;last=z['after_sha'];e=z['event'];pre=e['pre_rel'];t=z['tick']+1
   for j,f,x,y in e['input_changes']+e['gate_changes']:
    if x!=y:products.pop((j,pre[j]['epoch'],f//5),None)
   for j,ep in e['releases']:
    for d in list(products):
     if d[:2]==(j,ep):products.pop(d)
   for d,w in effective(c,z).items():
    products.pop(d,None);actors={tuple(q['identity']) for q in w['accepted']}
    for actor in actors&handles:counts[str(actor)]+=1
    if len(actors)==1 and actors<=handles:products[d]=dict(tick=t,**w)
  assert n==seg['count'] and h.hexdigest()==seg['logical_sha256']
 assert rows==s.tick-start and last==sha(raw)
 retained=C.Counter();matrix=C.Counter();c=load(A/'start.json')['payload']['config']
 for d,w in products.items():
  b=z['after']['bodies'][d[0]];assert b['epoch']==d[1] and v.fs(c,b)[d[2]]==w['value']
  actor=tuple(w['accepted'][0]['identity']);retained[str(actor)]+=1;matrix[str((actor,d[:2]))]+=1
 expected=[dict(handle=[j,b.epoch],if_resident_release_tick=b.born+cfg.ttl+1,status=b.status) for j,b in enumerate(s.bodies)]
 assert [q['if_resident_release_tick'] for q in expected]==[323766,290624,291394]
 cap=291394+4096;budget=cap-s.tick
 c2,_,tape,_=p.prepare(src);assert c2==cfg
 offset=s.cursor-4*68488;stop=cap-4*68488
 assert (offset,stop,budget)==(13700,21538,7838)
 seg=tape[offset:stop];assert len(seg)==budget
 out=dict(status='ZERO_TRANSITION_G16_DOUBLE_CONTRIBUTOR_TURNOVER_PREPARED_NOT_AUTHORIZED',start=s.tick,end_cap=cap,budget=budget,
  checkpoint_path='end.json',checkpoint_sha256=sha(raw),candidate_sha256=p.CANDIDATE,original_tape_sha256=p.TAPE,
  input_parts=[dict(cycle=5,start=offset,end=stop)],tape_slice_utf8_sha256=sha(''.join(map(chr,seg)).encode()),
  expected_releases=expected,post_second_contributor_release_opportunity=4096,native_calls=0,authorized=False,arms='natural only; leave counterfactual arms unchanged',
  exact_sole_producer_versions_alive_at_cut=list(products.values()),sole_producer_version_counts=retained,producer_receiver_version_counts=matrix,
  actual_effective_target_counts_after_g16_birth=counts,reference_bridge_sha256=sha((A/'g16_coproduction_bridge.json').read_bytes()),
  scientific_test='G16 was born from G15b using exact G15a-produced versions after G14 departed, and actually used those inherited fields. Test natural transfer after BOTH G15 contributors depart: follow exact current G16/G15 versions, separately track G15 products remaining after departure and newly produced successor relationships, any new birth and exact postbirth consumption. Establish whether G16 is an actual upstream producer of new births, not just present, and whether successors act after both departures. G15a and G15b may allocate before G16; do not assume identity, success, or that old roots persist. No claim of independent mechanisms, necessity, or Stage9 from counts.')
 (A/'next_g16_double_contributor_turnover_seed.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 print('next',s.tick,cap,budget,expected,'versions',retained,'matrix',matrix,'targets',counts,'input',out['tape_slice_utf8_sha256'])
if __name__=='__main__':main(sys.argv[1])
