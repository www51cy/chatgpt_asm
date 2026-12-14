"""§210 fixed birth-cut product material test, no new physics, no old budget restart."""
import csv, gzip, hashlib, json, sys
from pathlib import Path
T=Path(__file__).resolve().parent; F=T.parent; O=T/'run210'
sys.path.insert(0,str(F/'productive_supplier_writer'))
from run209 import A,V,C,exact,row,step,H,load,load_end,segment,verify_inputs
from checkpoint import capture_checkpoint,_canonical_bytes
from asm_core._bootstrap.isa import decode_code
from production_projection import verify
CUT,END=20008,20556
ARMS={'keep':(), 'restore54':((54,1),), 'restore61':((61,1),), 'restore_both':((54,1),(61,1))}
CP=F/'productive_supplier_writer/run209/both/seg01'
def inputs():
 m=json.loads((V/'manifest.json').read_text()); assert verify(A)==m['source_logical_sha256']; assert all(H((V/k).read_bytes())==v for k,v in m['output_sha256'].items())
 q=load_end(CP); assert q['sha256']=='de12dd96486cdb6d08e1426d15561d5b3184ed7b585633aa0be0d127faa90d81'; p=exact(q,C); assert p._next_tick==CUT and p.nodes[3].live and p.nodes[3].child==-1 and not p.generated_supplier_events
 e=load(A/'events.json.gz'); assert all(json.loads(json.dumps(v))==e[k][:len(v)] for k,v in vars(p).items() if isinstance(v,list) and k!='generated_supplier_events')
 with gzip.open(A/'states.jsonl.gz','rt') as f:
  for line in f:
   t,r=json.loads(line)
   if t==CUT-1: assert row(p)==r; break
 with (F/'productive_supplier_writer/chains209.csv').open() as f:
  a=[x for x in csv.DictReader(f) if x['arm']=='both' and x['changed']=='1' and x['last_changed_provenance']=='1' and x['final_match']=='1' and x['source_word']=='2021' and x['writer_word']=='0220']
 assert [(int(x['destination']),int(x['write_tick'])) for x in a]==[(54,17730),(61,18378)]
 for addr,t in ((54,17730),(61,18378)):
  z=[x for x in p.provenance if x['recipient']==3 and x['ptr']==addr and x['changed']]; assert z[-1]['tick']==t and z[-1]['old']==1 and z[-1]['new']==0 and p.nodes[3].mem[addr]==0
  assert not any(x['uid']==3 and x['address']==addr and x['changed'] and x['tick']>=t for x in p.generic_writes)
 return q

def prepare():
 q=inputs(); O.mkdir(exist_ok=False)
 for name,edits in ARMS.items():
  p=exact(q,C)
  for addr,val in edits:p.nodes[3].mem[addr]=val
  cp=capture_checkpoint(p,run_id='210-'+name); exact(cp,C); d=O/name;d.mkdir();(d/'start.json.gz').write_bytes(gzip.compress(_canonical_bytes(cp),mtime=0))
 print('PREPARED',q['sha256'],flush=True)

def arm(name):
 d=O/name;cp=load(d/'start.json.gz');assert cp['payload']['next_tick']==CUT
 q=segment(d/'seg00',cp,END,lambda c:exact(c,C),row,step,limit=END-CUT);print(name,q['sha256'],flush=True)
if __name__=='__main__':
 if sys.argv[1]=='prepare':prepare()
 else:arm(sys.argv[1])
