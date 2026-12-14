"""Single matched engineering suffix, native control placement; no retry."""
import sys,json,gzip,hashlib,csv
from pathlib import Path
T=Path(__file__).resolve().parent; R=T.parents[2]; F=T.parent; O=T/'run208'; A=F/'coexisting_branch_condition/run200'; V=F/'production_opportunity_closure/interface_v1/projection'
sys.path.insert(0,str(F/'generator_supplier_coexistence')); from run206 import exact,row,step,H,load
sys.path.insert(0,str(F/'production_opportunity_closure')); from segment205 import segment,load_end
from checkpoint import capture_checkpoint,verify_checkpoint,_decode,_canonical_bytes
from engineering.candidates.u1_coexisting_branch_condition import CoexistingBranchPool as Base
from engineering.candidates.u1_recipient_control_organization import RecipientControlOrganizationPool as C,choose_placement,reachable
from production_projection import verify
SRC=R/'engineering/candidates/u1_recipient_control_organization.py'; SEG=F/'production_opportunity_closure/segment205.py'
B=[27422,29470,31518,33566,35614,37662,39710,40960]
def prepare():
 p0=load(R/'common203.json.gz'); p=exact(p0,Base);assert p._next_tick==B[0] and p0['sha256']=='3ec35fe08f51f36bcf844e2e022f18844fff0a20b5a94c0558c3b951a7875964'
 assert p.relative_flow and p.local_next and p.normalize_operands
 control=verify(A); m=json.loads((V/'manifest.json').read_text());assert all(H((V/k).read_bytes())==v for k,v in m['output_sha256'].items())
 with gzip.open(A/'states.jsonl.gz','rt') as f:
  for line in f:
   t,r=json.loads(line)
   if t==B[0]-1:assert row(p)==r;break
 e=load(A/'events.json.gz');assert all(json.loads(json.dumps(v))==e[k][:len(v)] for k,v in vars(p).items() if isinstance(v,list))
 p.__class__=C;p.generated_supplier_events=[];cp=capture_checkpoint(p,run_id='208-control-placement');exact(cp,C)
 s0=_decode(p0['payload']['pool_state']);s1=_decode(cp['payload']['pool_state']);assert s1.pop('generated_supplier_events')==[] and s1==s0 and cp['payload']['nodes']==p0['payload']['nodes'] and cp['payload']['rng_state']==p0['payload']['rng_state']
 O.mkdir(exist_ok=False);(O/'start.json.gz').write_bytes(gzip.compress(_canonical_bytes(cp),mtime=0))
 spec=dict(input_head='34ca21757e46adbb6337eac50882a7591f1de09b',base=p0['sha256'],start=cp['sha256'],tape=cp['payload']['input_tape_sha256'],mro=cp['payload']['pool_mro'],candidate_sha256=H(SRC.read_bytes()),runner_sha256=H(Path(__file__).read_bytes()),segment_sha256=H(SEG.read_bytes()),control=control,projection=m['output_sha256'],bounds=B,budget=B[-1]-B[0],acceptance='one fixed suffix; candidate routes existing real supplier writes to first reachable unreserved recipient word, keeping currently reachable reserved PCs reachable in static full-word trial; no forced PC, added resources, new source or UID/tick target. Need native birth and old roles, actual inherited complete-word consumption, subsequent productive contribution; absent latter no accumulation. Compare all nodes, births, native source and write chains to §200 and §207 confirmed overlap. No retry or extension; not original opening or causal isolation of later mediator.')
 (T/'protocol208.json').write_text(json.dumps(spec,sort_keys=True,indent=2)+'\n');print(json.dumps(dict(start=cp['sha256'],candidate=spec['candidate_sha256'],runner=spec['runner_sha256'],protocol=H((T/'protocol208.json').read_bytes()),bounds=B,budget=spec['budget'])),flush=True)
def main(i):
 spec=json.loads((T/'protocol208.json').read_text());assert H(SRC.read_bytes())==spec['candidate_sha256'] and H(Path(__file__).read_bytes())==spec['runner_sha256'] and H(SEG.read_bytes())==spec['segment_sha256']
 a,b=spec['bounds'][i:i+2]; prev=O/f'seg{i-1:02d}' if i else None;cp=load_end(prev) if prev else load(O/'start.json.gz');assert cp['payload']['next_tick']==a
 if not i:assert cp['sha256']==spec['start']
 result=segment(O/f'seg{i:02d}',cp,b,lambda c:exact(c,C),row,step,limit=2048,prior=prev);print(json.dumps(dict(end=b,checkpoint=result['sha256'],routes=len(_decode(result['payload']['pool_state'])['generated_supplier_events']))),flush=True)
if __name__=='__main__':
 if sys.argv[1]=='prepare':prepare()
 else:main(int(sys.argv[1]))
