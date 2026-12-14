"""One fixed original-opening candidate; no retry or installation mid-run."""
import gzip, hashlib, json, sys
from pathlib import Path
T=Path(__file__).resolve().parent; F=T.parent; R=T.parents[2]
for d in ('generator_supplier_coexistence','production_opportunity_closure'):
    sys.path.insert(0,str(F/d))
from run206 import exact, load, row, step, Base
from segment205 import segment, load_end
from checkpoint import capture_checkpoint, _decode, _canonical_bytes
from engineering.candidates.u1_production_product_selfwrite import ProductionProductSelfwritePool as C
A=F/'coexisting_branch_condition/run200'; O=T/'run216'; H=lambda b:hashlib.sha256(b).hexdigest()

def prepare(protocol):
    for l in (A/'SHA256SUMS').read_text().splitlines():
        h,name=l.split(None,1); q=A/name
        assert H(q.read_bytes() if q.exists() else gzip.decompress(Path(str(q)+'.gz').read_bytes()))==h
    cp=load(A/'start.json.gz'); assert cp['sha256']==protocol['base_checkpoint']; p=exact(cp,Base); assert p._next_tick==0
    p.__class__=C; p.product_selfwrite_events=[]
    start=capture_checkpoint(p,run_id='216-product-selfwrite-opening'); exact(start,C)
    s0=_decode(cp['payload']['pool_state']);s1=_decode(start['payload']['pool_state']);assert s1.pop('product_selfwrite_events')==[] and s1==s0
    assert start['payload']['nodes']==cp['payload']['nodes'] and start['payload']['rng_state']==cp['payload']['rng_state']
    assert start['sha256']==protocol['start_checkpoint']
    O.mkdir(exist_ok=False);(O/'start.json.gz').write_bytes(gzip.compress(_canonical_bytes(start),mtime=0))
    print(json.dumps(dict(start=start['sha256'],mro=start['payload']['pool_mro'])),flush=True)

if __name__=='__main__':
    protocol=json.loads((T/'PREREG216.json').read_text())
    assert H(Path(__file__).read_bytes())==protocol['runner_sha256']
    assert H((R/'engineering/candidates/u1_production_product_selfwrite.py').read_bytes())==protocol['candidate_sha256']
    if sys.argv[1]=='prepare': prepare(protocol)
    else:
        i=int(sys.argv[1]);bounds=protocol['bounds'];a,b=bounds[i:i+2]
        prev=O/f'seg{i-1:02d}' if i else None;cp=load_end(prev) if prev else load(O/'start.json.gz')
        assert cp['payload']['next_tick']==a
        if not i:assert cp['sha256']==protocol['start_checkpoint']
        end=segment(O/f'seg{i:02d}',cp,b,lambda c:exact(c,C),row,step,limit=4096,prior=prev)
        print(json.dumps(dict(end=b,checkpoint=end['sha256'],products=len(_decode(end['payload']['pool_state'])['product_selfwrite_events']))),flush=True)
