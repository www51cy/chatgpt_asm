"""Zero-transition next test: compare actual factual and intervened endpoints across next resource turnover; no new authorization."""
import json,sys,hashlib
from pathlib import Path
import relative_kernel as k
import prepare_origin as p
HERE=Path(__file__).resolve().parent;F=HERE/'natural_continue_03';A=HERE/'causal_g12_04'
def load(x):return json.loads(x.read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
f=(F/'end.json').read_text();a=(A/'end.json').read_text()
cf,sf=k.restore(f);ca,sa=k.restore(a);assert cf==ca and sf.tick==sa.tick==sf.cursor==sa.cursor==205464
assert sha(f.encode())==load(F/'result.json')['terminal_sha256'] and sha(a.encode())==load(A/'result.json')['terminal_sha256']
assert [(i,b.epoch,b.parent) for i,b in enumerate(sf.bodies)]==[(i,b.epoch,b.parent) for i,b in enumerate(sa.bodies)]
_,_,tape,_=p.prepare(sys.argv[1]);assert len(tape)==68488
# Bounded new opportunity: both scheduled shared old releases, plus >4k ticks after second release.
budget=8192;cap=sf.tick+budget
release_f=[dict(handle=[j,b.epoch],if_present_release_tick=b.born+cf.ttl+1) for j,b in enumerate(sf.bodies) if b.status]
release_a=[dict(handle=[j,b.epoch],if_present_release_tick=b.born+cf.ttl+1) for j,b in enumerate(sa.bodies) if b.status]
assert [r['if_present_release_tick'] for r in release_f if r['handle'] in ([1,6],[2,7])]==[208774,209404]
assert [r['if_present_release_tick'] for r in release_a if r['handle'] in ([1,6],[2,7])]==[208774,209404]
assert cap-209404==4252
out=dict(status='ZERO_TRANSITION_PAIRED_TURNOVER_PREPARED_NOT_AUTHORIZED',start=205464,end_cap=cap,per_arm_max=budget,total_max=2*budget,
factual_checkpoint_path=str((F/'end.json').relative_to(HERE)),factual_sha256=sha(f.encode()),counterfactual_checkpoint_path=str((A/'end.json').relative_to(HERE)),counterfactual_sha256=sha(a.encode()),
future_input='first 8192 Unicode characters of original §200 tape (next cycle); identical in both arms, no novel input claim',tape_slice_utf8_sha256=sha(''.join(map(chr,tape[:budget])).encode()),
factual_release_if_present=release_f,counterfactual_release_if_present=release_a,
scientific_test='Do otherwise materially divergent G12 descendants actually generate complete offspring and productive cross-body organizations after the same two older producer releases? Compare actual identities, entire birth material, causal input versions, birth-final return paths, and own postbirth consumption. Same operation class or birth count alone insufficient. Fixed 8192 per arm is a limited opportunity ending 4252 after the second scheduled release, not universal fertility guarantee. No additional edits. Natural and intervened histories never merged.',
native_calls=0,authorized=False)
(A/'next_paired_turnover_seed.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps(out,sort_keys=True))
