"""One fixed matched engineering suffix, no retry; reuse §203 common cut and §200 natural control."""
import gzip,json,hashlib,sys,csv
from pathlib import Path
T=Path(__file__).resolve().parent; R=T.parents[2]; F=T.parent; O=T/'run206'; A=F/'coexisting_branch_condition/run200'; V=F/'production_opportunity_closure/interface_v1/projection'
from checkpoint import capture_checkpoint,restore_checkpoint,verify_checkpoint,_decode,_canonical_bytes
from state_matrix import capture_node_tables,memory_rows_to_matrix
from engineering.candidates.u1_coexisting_branch_condition import CoexistingBranchPool as Base
from engineering.candidates.u1_generated_supplier_coexistence import GeneratedSupplierCoexistencePool as C
from asm_core._bootstrap.isa import decode_code
sys.path.insert(0,str(F/'production_opportunity_closure'));from segment205 import segment,load_end
H=lambda b:hashlib.sha256(b).hexdigest()
def load(p):return json.load(gzip.open(p,'rt'))
def row(p):return [[n.uid,n.parent,n.gen,list(n.mem),n.born,n.live,n.pc,n.ptr,n.reg,n.child,n.halt,n.fault] for _,n in sorted(p.nodes.items())]
def exact(cp,cls):
 s=_decode(verify_checkpoint(cp)['pool_state']);p=cls(s['initial_state'],capacity=s['capacity'],ttl=s['ttl'],budget=s['budget'],input_law=s['input_law'],reference=s['reference'],input_tape=s['_input_tape']);p.pair_only=s['pair_only'];restore_checkpoint(p,cp)
 assert _canonical_bytes(capture_checkpoint(p,run_id=cp['payload']['run_id']))==_canonical_bytes(cp)
 rr,_=capture_node_tables(p,run_id=cp['payload']['run_id'],tick=max(0,p._next_tick-1),phase='post_tick');assert [list(x) for x in memory_rows_to_matrix(rr)[1]]==[n.mem for _,n in sorted(p.nodes.items())];assert _canonical_bytes(capture_checkpoint(p,run_id=cp['payload']['run_id']))==_canonical_bytes(cp);return p
def prepare():
 p0=load(R/'common203.json.gz');p=exact(p0,Base);assert p._next_tick==27422
 # Match the recovered checkpoint to the factual archived node row and all native list prefixes.
 e=load(A/'events.json.gz'); assert all(json.loads(json.dumps(v))==e[k][:len(v)] for k,v in vars(p).items() if isinstance(v,list))
 with gzip.open(A/'states.jsonl.gz','rt') as f:
  for line in f:
   t,r=json.loads(line)
   if t==27421: assert r==row(p);break
 # Use all six prior functional projections as fixed regression inputs, not physical rules.
 m=json.loads((V/'manifest.json').read_text());assert all(H((V/k).read_bytes())==v for k,v in m['output_sha256'].items())
 with (V/'generator_matrix.csv').open(encoding='utf-8-sig') as f: g=list(csv.DictReader(f));assert any(z['origin_tick']=='27715' and z['post_effective_op']=='6' for z in g)
 with (V/'production_matrix.csv').open(encoding='utf-8-sig') as f: tx=list(csv.DictReader(f));assert any(z['parent_uid']=='9' and z['child_uid']=='11' and z['filled_92']=='92' for z in tx)
 p.__class__=C;p.generated_supplier_events=[];cp=capture_checkpoint(p,run_id='206-supplier-candidate');exact(cp,C)
 s0=_decode(p0['payload']['pool_state']);s1=_decode(cp['payload']['pool_state']);assert s1.pop('generated_supplier_events')==[] and s1==s0 and cp['payload']['nodes']==p0['payload']['nodes'] and cp['payload']['rng_state']==p0['payload']['rng_state']
 O.mkdir(exist_ok=False);(O/'start.json.gz').write_bytes(gzip.compress(_canonical_bytes(cp),mtime=0))
 print(json.dumps(dict(start=cp['sha256'],base=p0['sha256'],tape=cp['payload']['input_tape_sha256'],mro=cp['payload']['pool_mro'],projection=m['output_sha256'])),flush=True)
def step(p,t):
 before=len(p.trace)+len(p.flow_events);p.step(t);assert len(p.nodes)<=p.capacity and len(p.trace)+len(p.flow_events)-before<=p.capacity
if __name__=='__main__':
 if sys.argv[1]=='prepare':prepare()
 else:
  protocol=json.loads((T/'protocol206.json').read_text());assert H(Path(__file__).read_bytes())==protocol['runner_sha256'] and H((R/'engineering/candidates/u1_generated_supplier_coexistence.py').read_bytes())==protocol['candidate_sha256']
  i=int(sys.argv[1]);bounds=protocol['bounds'];a,b=bounds[i:i+2];prev=O/f'seg{i-1:02d}' if i else None;cp=load_end(prev) if prev else load(O/'start.json.gz');assert cp['payload']['next_tick']==a
  if not i:assert cp['sha256']==protocol['start']
  result=segment(O/f'seg{i:02d}',cp,b,lambda c:exact(c,C),row,step,limit=max(y-x for x,y in zip(bounds,bounds[1:])),prior=prev);print(json.dumps(dict(end=b,checkpoint=result['sha256'],routes=len(_decode(result['payload']['pool_state'])['generated_supplier_events']))),flush=True)
