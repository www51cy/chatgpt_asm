"""Fixed matched candidate suffix. No replay or dynamic budget adjustment."""
import gzip,json,hashlib,sys
from pathlib import Path
T=Path(__file__).resolve().parent; F=T.parent; R=F.parents[1]; A=F/'coexisting_branch_condition/run200'; V=F/'production_opportunity_closure/interface_v1/projection'; Q=F/'productive_supplier_writer/run209/common'; O=T/'run212'
sys.path.insert(0,str(F/'generator_supplier_coexistence'));from run206 import exact,row,step,H,load
sys.path.insert(0,str(F/'production_opportunity_closure'));from segment205 import segment,load_end
from checkpoint import capture_checkpoint,verify_checkpoint,_decode,_canonical_bytes
from engineering.candidates.u1_generated_supplier_coexistence import GeneratedSupplierCoexistencePool as B
from engineering.candidates.u1_generator_blank_delivery import GeneratorBlankDeliveryPool as C
from production_projection import verify
BOUNDS=(16384,18432,20480,20556)
def preflight():
 m=json.loads((V/'manifest.json').read_text());assert verify(A)==m['source_logical_sha256'];assert all(H((V/k).read_bytes())==v for k,v in m['output_sha256'].items())
 cp=load(Q/'start.json.gz');p=exact(cp,B);assert p._next_tick==BOUNDS[0] and p.generated_supplier_events==[]
 e=load(A/'events.json.gz');assert all(json.loads(json.dumps(v))==e[k][:len(v)] for k,v in vars(p).items() if isinstance(v,list) and k!='generated_supplier_events')
 with gzip.open(A/'states.jsonl.gz','rt') as f:
  for line in f:
   t,r=json.loads(line)
   if t==BOUNDS[0]-1:assert row(p)==r;break
 p.__class__=C;p.generator_blank_events=[];c=capture_checkpoint(p,run_id='212-generator-blank');exact(c,C)
 s0=_decode(cp['payload']['pool_state']);s1=_decode(c['payload']['pool_state']);assert s1.pop('generator_blank_events')==[] and s1==s0 and c['payload']['nodes']==cp['payload']['nodes'] and c['payload']['rng_state']==cp['payload']['rng_state']
 return c,cp

def run(i):
 spec=json.loads((T/'PREREG212.json').read_text());assert H(Path(__file__).read_bytes())==spec['runner_sha256'];assert H((R/'engineering/candidates/u1_generator_blank_delivery.py').read_bytes())==spec['candidate_sha256'];assert tuple(spec['bounds'])==BOUNDS
 if i==0:
  c,cp=preflight();assert cp['sha256']==spec['source_checkpoint'] and c['sha256']==spec['candidate_checkpoint'];O.mkdir(exist_ok=False)
  prev=None
 else:
  prev=O/f'seg{i-1:02d}';c=load_end(prev)
 assert c['payload']['next_tick']==BOUNDS[i]
 r=segment(O/f'seg{i:02d}',c,BOUNDS[i+1],lambda q:exact(q,C),row,step,limit=2048,prior=prev);print(json.dumps(dict(end=BOUNDS[i+1],sha=r['sha256'],routes=len(_decode(r['payload']['pool_state'])['generator_blank_events']))),flush=True)
if __name__=='__main__':
 if sys.argv[1]=='preflight':
  c,cp=preflight();print(json.dumps(dict(source_checkpoint=cp['sha256'],candidate_checkpoint=c['sha256'],tape=c['payload']['input_tape_sha256'],mro=c['payload']['pool_mro']),ensure_ascii=False))
 else:run(int(sys.argv[1]))
