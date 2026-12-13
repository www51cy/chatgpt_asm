"""Fixed two additional arms on §201 common checkpoint; no new physics."""
import gzip, hashlib, json, sys, csv
from pathlib import Path
from checkpoint import _decode,_canonical_bytes,capture_checkpoint,restore_checkpoint,verify_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix
from engineering.candidates.u1_coexisting_branch_condition import CoexistingBranchPool as C
from asm_core._bootstrap.isa import decode_code
R=Path(sys.argv[1]); O=Path(sys.argv[2]); F=R/'artifacts/U1_FUTURE_STATE_CLOSURE'; P=F/'native_recursive_rule_chain/run201'; A=F/'coexisting_branch_condition/run200'
def load(p):return json.load(gzip.open(p,'rt'))
def enc(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def row(p):return [[n.uid,n.parent,n.gen,list(n.mem),n.born,n.live,n.pc,n.ptr,n.reg,n.child,n.halt,n.fault] for _,n in sorted(p.nodes.items())]
def exact(cp):
 s=_decode(verify_checkpoint(cp)['pool_state']);p=C(s['initial_state'],capacity=s['capacity'],ttl=s['ttl'],budget=s['budget'],input_law=s['input_law'],reference=s['reference'],input_tape=s['_input_tape']);p.pair_only=dict(cp['payload']['pool_state']['items'])['pair_only'];restore_checkpoint(p,cp)
 assert _canonical_bytes(capture_checkpoint(p,run_id=cp['payload']['run_id']))==_canonical_bytes(cp)
 rows,_=capture_node_tables(p,run_id=cp['payload']['run_id'],tick=max(0,p._next_tick-1),phase='post_tick');assert [list(x) for x in memory_rows_to_matrix(rows)[1]]==[n.mem for _,n in sorted(p.nodes.items())];assert _canonical_bytes(capture_checkpoint(p,run_id=cp['payload']['run_id']))==_canonical_bytes(cp);return p
def write(p,b):p.write_bytes(gzip.compress(b,mtime=0))
cp=load(P/'common.json.gz');assert cp['sha256']=='60334c58a0eb2a3817e3aecde1aa45bbcda32be603448117dc690fb093e7dc29'
assert any(x['uid']==2 and x['tick']==10544 and (x['address'],x['old'],x['new'])==(68,2,0) for x in load(A/'events.json.gz')['generic_writes'])
O.mkdir(exist_ok=False)
for name,edits in [('old_removed',{68:2}),('both_removed',{68:2,57:0})]:
 d=O/name;d.mkdir();p=exact(cp);assert p._next_tick==15359 and p.nodes[2].mem[68]==0 and p.nodes[2].mem[57]==2
 expected=row(p)
 for a,v in edits.items():p.nodes[2].mem[a]=v;next(z for z in expected if z[0]==2)[3][a]=v
 start=capture_checkpoint(p,run_id='202-'+name+'-start');assert {k:v for k,v in cp['payload'].items() if k not in ('nodes','run_id')}=={k:v for k,v in start['payload'].items() if k not in ('nodes','run_id')};p=exact(start);assert row(p)==expected and decode_code(p.nodes[2].mem[68:72])==(8,6)
 write(d/'start.json.gz',_canonical_bytes(start));steps=0;peak=0
 with gzip.open(d/'states.jsonl.gz','wt') as st,gzip.open(d/'attempts.jsonl.gz','wt') as log:
  for t in range(15359,22132):
   assert p._next_tick==t;before=len(p.trace)+len(p.flow_events);log.write(enc(['attempt',t])+'\n');p.step(t);log.write(enc(['done',t])+'\n');st.write(enc([t,row(p)])+'\n');steps+=1;peak=max(peak,len(p.trace)+len(p.flow_events)-before);assert max(peak,len(p.nodes))<=p.capacity
 end=capture_checkpoint(p,run_id='202-'+name+'-end');assert exact(end)._next_tick==22132;write(d/'end.json.gz',_canonical_bytes(end));e={k:v for k,v in vars(p).items() if isinstance(v,list)};write(d/'events.json.gz',_canonical_bytes(e));assert steps==6773
 status=dict(steps=steps,peak=peak,start=start['sha256'],end=end['sha256'],births=[z[:5] for z in e['events'] if z[0]=='BIRTH'],writes=[sum(z['writer']==u and not z['selfwrite'] and z['changed'] and 15359<=z['tick']<22132 for z in e['provenance']) for u in (2,3,4)],selfwrites=[sum(z['writer']==u and z['selfwrite'] and z['changed'] and 15359<=z['tick']<22132 for z in e['provenance']) for u in (2,3,4)],terminal=[[z[0],z[5],sum(v is not None for v in z[3])] for z in row(p)])
 (d/'status.json').write_text(enc(status)+'\n');print(name,enc(status),flush=True)
(O/'SHA256SUMS').write_text(''.join(f'{hashlib.sha256(gzip.decompress(p.read_bytes()) if p.suffix==".gz" else p.read_bytes()).hexdigest()}  {str(p.relative_to(O))[:-3] if p.suffix==".gz" else p.relative_to(O)}\n' for p in sorted(O.glob('*/*'))))
