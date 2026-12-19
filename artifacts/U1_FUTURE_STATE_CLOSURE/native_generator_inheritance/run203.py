"""One fixed archived common-prefix reconstruction, one recipient material counterfactual."""
import gzip,hashlib,json,sys
from pathlib import Path
from checkpoint import _decode,_canonical_bytes,capture_checkpoint,restore_checkpoint,verify_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix
from engineering.candidates.u1_coexisting_branch_condition import CoexistingBranchPool as C
R=Path(sys.argv[1]); O=Path(sys.argv[2]); F=R/'artifacts/U1_FUTURE_STATE_CLOSURE'; P=F/'native_recursive_rule_chain/run201'; A=F/'coexisting_branch_condition/run200'; T=Path(__file__).parent
pcol=json.loads((T/'protocol203.json').read_text()); assert hashlib.sha256(Path(__file__).read_bytes()).hexdigest()==pcol['runner_sha256']; assert hashlib.sha256((T/'evidence203.json').read_bytes()).hexdigest()==pcol['evidence_sha256']
for src in (P,A):
 for line in (src/'SHA256SUMS').read_text().splitlines():
  h,n=line.split(None,1); q=src/n;assert hashlib.sha256(q.read_bytes() if q.exists() else gzip.decompress((src/(n+'.gz')).read_bytes())).hexdigest()==h,n
def load(p):return json.load(gzip.open(p,'rt'))
def enc(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def row(p):return [[n.uid,n.parent,n.gen,list(n.mem),n.born,n.live,n.pc,n.ptr,n.reg,n.child,n.halt,n.fault] for _,n in sorted(p.nodes.items())]
def exact(cp):
 s=_decode(verify_checkpoint(cp)['pool_state']);p=C(s['initial_state'],capacity=s['capacity'],ttl=s['ttl'],budget=s['budget'],input_law=s['input_law'],reference=s['reference'],input_tape=s['_input_tape']);p.pair_only=dict(cp['payload']['pool_state']['items'])['pair_only'];restore_checkpoint(p,cp)
 assert _canonical_bytes(capture_checkpoint(p,run_id=cp['payload']['run_id']))==_canonical_bytes(cp)
 rows,_=capture_node_tables(p,run_id=cp['payload']['run_id'],tick=max(0,p._next_tick-1),phase='post_tick');assert [list(x) for x in memory_rows_to_matrix(rows)[1]]==[n.mem for _,n in sorted(p.nodes.items())];assert _canonical_bytes(capture_checkpoint(p,run_id=cp['payload']['run_id']))==_canonical_bytes(cp);return p
def write(p,b):p.write_bytes(gzip.compress(b,mtime=0))
cp=load(P/'common.json.gz');assert cp['sha256']==pcol['base_checkpoint'];p=exact(cp);lo=pcol['prefix_start'];cut=pcol['cut'];end=pcol['end_exclusive'];assert p._next_tick==lo
O.mkdir(exist_ok=False); E=load(A/'events.json.gz'); peak=0
with gzip.open(A/'states.jsonl.gz','rt') as ref,gzip.open(O/'attempts.jsonl.gz','wt') as log,gzip.open(O/'states.jsonl.gz','wt') as st:
 for t,line in enumerate(ref):
  if t==lo-1:assert json.loads(line)==[t,row(p)]
  if t<lo:continue
  if t==cut:break
  assert p._next_tick==t;before=len(p.trace)+len(p.flow_events);log.write(enc(['attempt',t])+'\n');p.step(t);log.write(enc(['done',t])+'\n');actual=[t,row(p)];assert json.loads(line)==actual,t;st.write(enc(actual)+'\n');peak=max(peak,len(p.trace)+len(p.flow_events)-before);assert max(peak,len(p.nodes))<=p.capacity
 assert p._next_tick==cut
 prefix={k:json.loads(json.dumps(v)) for k,v in vars(p).items() if isinstance(v,list)};assert prefix.keys()==E.keys() and all(v==E[k][:len(v)] for k,v in prefix.items())
 common=capture_checkpoint(p,run_id='203-common');p=exact(common);write(O/'common.json.gz',_canonical_bytes(common));assert p.nodes[9].mem[48:52]==[0,2,1,0] and p.nodes[9].live and p.nodes[10].born and not p.nodes[11].live
 expect=row(p);p.nodes[9].mem[48]=2;next(z for z in expect if z[0]==9)[3][48]=2
 start=capture_checkpoint(p,run_id='203-withdrawal');assert {k:v for k,v in common['payload'].items() if k not in ('nodes','run_id')}=={k:v for k,v in start['payload'].items() if k not in ('nodes','run_id')};p=exact(start);assert row(p)==expect;write(O/'withdrawal.json.gz',_canonical_bytes(start))
 for t in range(cut,end):
  assert p._next_tick==t;before=len(p.trace)+len(p.flow_events);log.write(enc(['attempt',t])+'\n');p.step(t);log.write(enc(['done',t])+'\n');st.write(enc([t,row(p)])+'\n');peak=max(peak,len(p.trace)+len(p.flow_events)-before);assert max(peak,len(p.nodes))<=p.capacity
last=capture_checkpoint(p,run_id='203-end');assert exact(last)._next_tick==end;write(O/'end.json.gz',_canonical_bytes(last));e={k:v for k,v in vars(p).items() if isinstance(v,list)};write(O/'events.json.gz',_canonical_bytes(e));status=dict(prefix_steps=cut-lo,suffix_steps=end-cut,peak=peak,prefix_classes=len(prefix),prefix_records=sum(map(len,prefix.values())),common=common['sha256'],withdrawal=start['sha256'],end=last['sha256']);(O/'status.json').write_text(enc(status)+'\n');print(enc(status),flush=True)
(O/'SHA256SUMS').write_text(''.join(f'{hashlib.sha256(gzip.decompress(q.read_bytes()) if q.suffix==".gz" else q.read_bytes()).hexdigest()}  {q.name[:-3] if q.suffix==".gz" else q.name}\n' for q in sorted(O.iterdir())))
