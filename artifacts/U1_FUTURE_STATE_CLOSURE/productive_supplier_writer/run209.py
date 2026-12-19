"""§209: fixed four-arm material total-effect test, no new physical rule."""
import csv,gzip,hashlib,json,sys
from pathlib import Path
T=Path(__file__).resolve().parent; F=T.parent; R=F.parents[1]
A=F/'coexisting_branch_condition/run200'; V=F/'production_opportunity_closure/interface_v1/projection'; Q=F/'supplier_original_opening/run207/seg01'; O=T/'run209'
sys.path.insert(0,str(F/'generator_supplier_coexistence')); from run206 import exact,row,step,H,load
sys.path.insert(0,str(F/'production_opportunity_closure')); from segment205 import segment,load_end
from checkpoint import capture_checkpoint,verify_checkpoint,_decode,_canonical_bytes
from engineering.candidates.u1_generated_supplier_coexistence import GeneratedSupplierCoexistencePool as C
from production_projection import verify
from asm_core._bootstrap.isa import decode_code
CUT=17289; B=(17289,19337,20008); ARMS={'both':(), 'supplier_revert':((82,0),), 'writer_revert':((87,1),), 'both_revert':((82,0),(87,1))}
def verify_inputs():
 m=json.loads((V/'manifest.json').read_text()); assert verify(A)==m['source_logical_sha256']; assert all(H((V/k).read_bytes())==v for k,v in m['output_sha256'].items())
 cp=load_end(Q); assert cp['sha256']=='ebc729c9835b5c6bf151cbaee689720a4f874503751380e241dedc2936b0cc72'; return cp

def prepare():
 cp=verify_inputs(); p=exact(cp,C); E=load(A/'events.json.gz'); assert p._next_tick==16384 and p.generated_supplier_events==[]
 assert all(json.loads(json.dumps(v))==E[k][:len(v)] for k,v in vars(p).items() if isinstance(v,list) and k!='generated_supplier_events')
 with gzip.open(A/'states.jsonl.gz','rt') as f:
  for line in f:
   t,r=json.loads(line)
   if t==16383:assert row(p)==r;break
 O.mkdir(exist_ok=False)
 c=segment(O/'common',cp,CUT,lambda c:exact(c,C),row,step,limit=2048)
 p=exact(c,C); assert p.generated_supplier_events==[]; assert p.nodes[2].child==3 and not p.nodes[3].live
 assert p.nodes[2].mem[80:84]==[2,0,2,1] and p.nodes[2].mem[84:88]==[0,2,2,0]
 with gzip.open(A/'states.jsonl.gz','rt') as f, gzip.open(O/'common/states.jsonl.gz','rt') as g:
  for line in f:
   t,r=json.loads(line)
   if 16384<=t<CUT: assert json.loads(next(g))==[t,r]
   if t==CUT-1: break
  assert not g.read()
 assert all(json.loads(json.dumps(v))==E[k][:len(v)] for k,v in vars(p).items() if isinstance(v,list) and k!='generated_supplier_events')
 for name,edits in ARMS.items():
  p=exact(c,C)
  for a,v in edits: p.nodes[2].mem[a]=v
  q=capture_checkpoint(p,run_id='209-'+name); exact(q,C); d=O/name;d.mkdir();(d/'start.json.gz').write_bytes(gzip.compress(_canonical_bytes(q),mtime=0))
 print('COMMON',c['sha256'],flush=True)

def arm(name,i):
 d=O/name; previous=d/f'seg{i-1:02d}' if i else None; cp=load_end(previous) if i else load(d/'start.json.gz'); assert cp['payload']['next_tick']==B[i]
 q=segment(d/f'seg{i:02d}',cp,B[i+1],lambda c:exact(c,C),row,step,limit=2048,prior=previous); print(name,i,q['sha256'],flush=True)

if __name__=='__main__':
 if sys.argv[1]=='prepare':prepare()
 else:arm(sys.argv[1],int(sys.argv[2]))
