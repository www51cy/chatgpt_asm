"""Bounded actual recovery of a nonempty §86 latch; not a new natural run."""
import gzip,hashlib,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[2];OLD=P.parent/'relation_latch'
for x in (ROOT,ROOT/'bases/U1/G14J/source',ROOT/'engineering/interfaces'):sys.path.insert(0,str(x))
from engineering.candidates.u1_relation_latch import RelationLatchPool
from asm_core._bootstrap.node import Node
from checkpoint import read_checkpoint,restore_checkpoint,capture_checkpoint,write_checkpoint
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
S=json.loads((OLD/'protocol86.json').read_text()); d=OLD/'original'
for l in (d/'SHA256SUMS').read_text().splitlines():
 h,f=l.split();assert H(d/f)==h
for f,h in S['source_sha256'].items():
 if (ROOT/f).exists():assert H(ROOT/f)==h
mf=ROOT/'bases/U1/G14J_mirror.sha256';assert H(mf)==S['frozen_manifest_sha256']
for l in mf.read_text().splitlines():
 h,f=l.split(maxsplit=1);assert H(ROOT/'bases/U1/G14J'/f.strip())==h
spec=S['inputs']['original'];tape=(ROOT/spec['path']).read_text();assert hashlib.sha256(tape.encode()).hexdigest()==spec['sha256']
def fresh():return RelationLatchPool(S['shared']['seed'],capacity=3,ttl=40000,budget=68488,input_law='widened',reference=False,input_tape=tape)
def nodes(p):return [[getattr(n,k) for k in Node.__slots__] for _,n in sorted(p.nodes.items())]
cp=read_checkpoint(d/'cp_4096.json');p=restore_checkpoint(fresh(),cp);assert capture_checkpoint(p,run_id=cp['payload']['run_id'])==cp
out=P/'recovery';out.mkdir(exist_ok=False);issued=done=0
with (out/'attempts.jsonl').open('x') as f,gzip.open(d/'states.jsonl.gz','rt') as g:
 def step(p,t,arm):
  global issued,done
  assert issued<7798;issued+=1;f.write(json.dumps(['attempt',arm,t,issued])+'\n');f.flush();p.step(t);done+=1;f.write(json.dumps(['done',arm,t,done])+'\n');f.flush()
 for _ in range(4097):next(g)
 for t in range(4097,11893):
  step(p,t,'recovery');assert [t,nodes(p)]==json.loads(next(g))
 assert p.relation_latch=={(1,3):(11892,52,0,2)}
 c=capture_checkpoint(p,run_id='87-nonempty');write_checkpoint(out/'nonempty.json',c);q=restore_checkpoint(fresh(),read_checkpoint(out/'nonempty.json'));assert capture_checkpoint(q,run_id='87-nonempty')==c
 step(p,11893,'original');step(q,11893,'restored');assert [11893,nodes(p)]==json.loads(next(g));assert capture_checkpoint(p,run_id='87-next')==capture_checkpoint(q,run_id='87-next')
 assert issued==done==7798
 f.write(json.dumps(['end',issued,done])+'\n')
print(json.dumps(dict(issued=issued,done=done,matched_sealed_rows=7797,nonempty_token=[11892,52,0,2],pair=[1,3],roundtrip_exact=True,next_complete_checkpoint_exact=True,nonempty_sha256=H(out/'nonempty.json')),sort_keys=True,separators=(',',':')))
