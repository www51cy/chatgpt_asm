"""Prepare new natural carry+fresh acceptance, not a rerun or new origin.
The positive one-use G18 witness is extinct under conservative conditional tracking.
A separate authenticated terminal cohort tests later co-use; not identity of that old mechanism."""
import collections as C,gzip,hashlib,json,sys
from pathlib import Path
import relative_kernel as k
import prepare_origin as p
import verify_natural_once as v
from verify_causal_comparison import effective
H=Path(__file__).resolve().parent;F=H/'g18_joint_source_natural_14';A=H/'g18_joint_factorial_15'
def load(p):return json.loads(p.read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def main(source):
 r=load(F/'result.json');a=load(F/'audit_result.json');j=load(F/'joint_source_trace.json');tail=load(A/'g18_consumed_output_tail.json');cf=load(A/'comparison.json')
 assert cf['status']=='FULL_G18_FOUR_ARM_JOINT_FACTORIAL_RECONSTRUCTED' and cf['verified_ticks']==1000
 assert tail['conditional_terminal']==[] and tail['last_signal']=={'7':324311,'9':324311} and tail['first_overwrite']['tick']==324311
 raw=(F/'end.json').read_text();c,s=k.restore(raw);term=sha(raw.encode())
 assert term==r['terminal_sha256']==a['terminal_sha256']==tail['terminal_sha256']=='52eee09c18d1356379d745322e96aeccc1b64cffbc55fb3e642ba98ae37ac27f'
 assert k.checkpoint(c,s)==raw and s.tick==s.cursor==327862
 assert [(b.status,b.epoch) for b in s.bodies]==[(3,9),(3,9),(3,10)]
 deadlines={str((slot,b.epoch)):b.born+c.ttl+1 for slot,b in enumerate(s.bodies)}
 assert deadlines=={'(0, 9)':364308,'(1, 9)':331141,'(2, 10)':332091}
 cut=s.tick;end=deadlines['(2, 10)']+4096;assert end-cut==8325
 conf=json.loads(raw)['payload']['config'];roots=[x for x in j['terminal_exact_versions'] if x['writers']==[[0,9]]]
 assert len(roots)==32 and all(x['before'] is not None and x['before']!=x['value'] for x in roots)
 by={tuple(x['target']):x for x in roots};assert len(by)==32
 counts=C.Counter(str(d[:2]) for d in by);assert counts=={'(0, 9)':10,'(1, 9)':13,'(2, 10)':9}
 first=min(x['tick'] for x in roots);assert first==327772
 verified=set();last=None;h=hashlib.sha256();n=0
 for seg in r['segments']:
  if seg['first_tick']+seg['count']<first:continue
  fp=F/seg['file'];assert sha(fp.read_bytes())==seg['gzip_sha256'];dh=hashlib.sha256();num=0
  for line in gzip.open(fp,'rb'):
   dh.update(line);num+=1;z=json.loads(line);t=z['tick']+1
   if t<first:continue
   assert t==first+n;n+=1;h.update(line)
   if last:assert z['before_sha']==last
   last=z['after_sha'];e=z['event'];eff=effective(conf,z)
   for d,x in by.items():
    slot,ep,f=d
    if t==x['tick']:
     assert v.canon(eff[d])==v.canon({q:x[q] for q in ('target','before','value','accepted')})
     verified.add(d)
    if t>x['tick']:
     assert d not in eff and [slot,ep] not in e['releases']
     assert all(not(jj==slot and g//5==f and a!=b) for jj,g,a,b in e['input_changes']+e['gate_changes'])
    if t>=x['tick']:assert z['after']['bodies'][slot]['epoch']==ep and v.fs(conf,z['after']['bodies'][slot])[f]==x['value']
  assert dh.hexdigest()==seg['logical_sha256'] and num==seg['count']
 assert last==term and verified==set(by) and n==cut-first+1
 cc,_,tape,_=p.prepare(source);assert cc==c
 off=cut-4*68488;stop=end-4*68488;assert (off,stop)==(53910,62235)
 future=tape[off:stop];assert len(future)==8325
 out=dict(status='ZERO_TRANSITION_G18_CARRY_FRESH_TURNOVER_PREPARED_NOT_AUTHORIZED',checkpoint=json.loads(raw),checkpoint_sha256=term,start=cut,end=end,budget=end-cut,deadlines=deadlines,tape_cycle=5,tape_start_offset=off,tape_end_exclusive=stop,tape_slice_utf8_sha256=sha(''.join(map(chr,future)).encode()),fixed_tape_sha256=p.TAPE,candidate_sha256=p.CANDIDATE,exact_prior_g18_versions=roots,root_count_by_holder=dict(counts),root_suffix_first_tick=first,root_suffix_sha256=h.hexdigest(),root_suffix_rows=n,additional_native_calls=0,
 primary_acceptance={'old':'Track each of the 32 actual sole G18 writer versions of fixed cut, with its real prior value. Require a surviving exact version or a conservative operand-sensitive descendant along actual effective writes, with explicit phase invalidation and no code-overlap assumption. A carried value alone is not functional persistence.',
 'fresh':'After actual release of both G17 identities, require a new effective sole-writer source at a different address, produced by a different extant writer from the old G18 root; for the tested old root, no retained exact or tracked conditional signal on that fresh version. This is bounded distinct evidence, not proof of causal independence.',
 'joint':'In a naturally produced pending descendant after both G17 release, require both carried and fresh sources read by the same actual effective write; with fixed actual word and other actual operands each old-root and fresh prior alternative independently changes the output. Track that exact jointly produced version to actual birth and self effective operand use, with separately sensitive downstream alternatives. Count each pair and failure reason, including missing birth, overwrite, conflict, absent consumption and word overlap.',
 'secondary':'Track actual post-release role recurrence (G18 or descendant effective outputs used by another actor and returned, actual pending production, birth and self consumption) and terminal cohort fate separately; fresh-only recurrence does not pass carry+fresh. If carried signals vanish or no adequate birth/use by cap, bounded negative, no extended window.'},
 boundary='The 32 roots are later G18 outputs, not the extinct 324310 output or its proven persistent mechanism. No modified fields, reset or branch continuation. Need new authorization: one natural 8325 transitions; no intervention or rerun. Fixed-cut root conditional alternatives are not native causal alternatives and the role criterion is not independent mechanism identity.')
 (A/'next_g18_carry_fresh_turnover_seed.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 print({q:out[q] for q in ('status','start','end','budget','deadlines','root_count_by_holder','root_suffix_rows','checkpoint_sha256','tape_slice_utf8_sha256')})
if __name__=='__main__':main(sys.argv[1])
