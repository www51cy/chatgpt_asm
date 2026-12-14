"""One fixed original-opening trajectory of unchanged §206 candidate, using §205 segments."""
import gzip,json,hashlib,sys
from pathlib import Path
T=Path(__file__).resolve().parent; F=T.parent; R=T.parents[2]; O=T/'run207'; A=F/'coexisting_branch_condition/run200'; V=F/'production_opportunity_closure/interface_v1/projection'
sys.path.insert(0,str(F/'generator_supplier_coexistence'))
from run206 import exact,row,step,load,H,C,Base
from checkpoint import capture_checkpoint,verify_checkpoint,_decode,_canonical_bytes
from segment205 import segment,load_end
from production_projection import verify
BOUNDS=list(range(0,68488,8192))+[68488]
SOURCE=R/'engineering/candidates/u1_generated_supplier_coexistence.py'
def prepare():
    hashes=verify(A); base=load(A/'start.json.gz'); p=exact(base,Base); assert p._next_tick==0
    s=_decode(base['payload']['pool_state']); assert len(s['_input_tape'])==68488
    m=json.loads((V/'manifest.json').read_text()); assert all(H((V/k).read_bytes())==v for k,v in m['output_sha256'].items())
    p.__class__=C;p.generated_supplier_events=[];cp=capture_checkpoint(p,run_id='207-original-opening');exact(cp,C)
    q=_decode(cp['payload']['pool_state']);assert q.pop('generated_supplier_events')==[] and q==s and cp['payload']['nodes']==base['payload']['nodes'] and cp['payload']['rng_state']==base['payload']['rng_state']
    O.mkdir(exist_ok=False);(O/'start.json.gz').write_bytes(gzip.compress(_canonical_bytes(cp),mtime=0))
    files=[*sorted((R/'bases/U1/G14J/source').rglob('*.py')),*sorted((R/'engineering/candidates').glob('*.py')),*[R/'engineering/interfaces'/n for n in ('checkpoint.py','state_matrix.py','state_runtime.py','streaming.py','production_projection.py')],F/'generator_supplier_coexistence/run206.py',F/'production_opportunity_closure/segment205.py']
    dependencies={str(x.relative_to(R)):H(x.read_bytes()) for x in files}
    spec=dict(input_head='55b3b44c0395c44768ebebdd105de107b1ebdff1',source_sha256=H(SOURCE.read_bytes()),runner_sha256=H(Path(__file__).read_bytes()),dependencies=dependencies,base=base['sha256'],start=cp['sha256'],tape=cp['payload']['input_tape_sha256'],mro=cp['payload']['pool_mro'],bounds=BOUNDS,budget=68488,control=hashes,projection=m['output_sha256'],acceptance='one natural original-opening trajectory; no intervention/retry/extension; preserve old complete births and production/material roles and actual contributions; identify generated supplier native routes, birth words, subsequent actual source consumption, child writes, birth and autonomous distinct rule formation; material co-presence not functional accumulation; loss of old function or no downstream consumption/production not recursive PASS; independent causal arms not authorized')
    (T/'protocol207.json').write_text(json.dumps(spec,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in spec.items() if k not in ('dependencies','mro','control','projection')},ensure_ascii=False),flush=True);print('dependencies',len(dependencies))
def run(i):
    spec=json.loads((T/'protocol207.json').read_text());assert H(Path(__file__).read_bytes())==spec['runner_sha256'] and all(H((R/k).read_bytes())==v for k,v in spec['dependencies'].items());a,b=spec['bounds'][i:i+2]; prev=O/f'seg{i-1:02d}' if i else None;cp=load_end(prev) if prev else load(O/'start.json.gz');assert cp['payload']['next_tick']==a and cp['payload']['input_tape_sha256']==spec['tape'];assert i or cp['sha256']==spec['start']
    end=segment(O/f'seg{i:02d}',cp,b,lambda c:exact(c,C),row,step,limit=8192,prior=prev);s=_decode(end['payload']['pool_state']);print(json.dumps(dict(end=b,checkpoint=end['sha256'],routes=len(s['generated_supplier_events']),births=sum(x[0]=='BIRTH' for x in s['events']))),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare()
    else:run(int(sys.argv[1]))
