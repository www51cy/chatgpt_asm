"""Zero-transition seed for natural arm only: replacement of the matched G12 collaborator."""
import json,sys,hashlib
from pathlib import Path
import relative_kernel as k
import prepare_origin as p
H=Path(__file__).resolve().parent;O=H/'paired_turnover_05';F=O/'natural'
def load(p):return json.loads(p.read_text())
def sha(x):return hashlib.sha256(x).hexdigest()
raw=(F/'end.json').read_text();c,s=k.restore(raw)
assert s.tick==s.cursor==213656 and sha(raw.encode())==load(F/'result.json')['terminal_sha256']
assert load(O/'comparison.json')['status']=='PAIRED_TURNOVER_VERIFIED'
assert load(O/'recursive_bridge.json')['natural']['second_birth_fields']==[]
assert [(i,b.epoch) for i,b in enumerate(s.bodies) if b.status]==[(0,6),(1,7),(2,8)]
releases=[dict(handle=[j,b.epoch],if_present_release_tick=b.born+c.ttl+1) for j,b in enumerate(s.bodies)]
release=releases[0]['if_present_release_tick'];assert release==243034
end=release+4096;budget=end-s.tick;offset=s.cursor-3*68488
assert end==247130 and budget==33474 and offset==8192
c2,_,t,_=p.prepare(sys.argv[1]);assert c2==c
segment=t[offset:offset+budget];assert len(segment)==budget
out=dict(status='ZERO_TRANSITION_NATURAL_LAST_COLLABORATOR_TURNOVER_PREPARED_NOT_AUTHORIZED',start=s.tick,end_cap=end,budget=budget,
 checkpoint_path='natural/end.json',checkpoint_sha256=sha(raw.encode()),candidate_sha256=p.CANDIDATE,
 original_tape_sha256=p.TAPE,tape_start_offset=offset,tape_end_exclusive=offset+budget,tape_slice_utf8_sha256=sha(''.join(map(chr,segment)).encode()),
 expected_releases=releases,post_release_opportunity=4096,native_calls=0,authorized=False,arms='natural only; previous intervened endpoint preserved, not continued automatically',
 scientific_test='Last original collaborator (0,6), middle writer of all final held return paths in both newly born bodies in observed natural pair segment, exits. Test actual role transfer to new identities, production of a complete next child after absence of collaborator, and child final birth organization plus own effective consumption; trace exact pre-existing postbirth production into next birth, distinguish replacement from accumulation. No intervention, no reset or rerun. If no birth, limited opportunity only.')
(O/'next_natural_turnover_seed.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps(out,sort_keys=True))
