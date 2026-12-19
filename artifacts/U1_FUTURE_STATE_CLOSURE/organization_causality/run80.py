"""One matched factorial cut from sealed §79 candidate, not natural arms."""
import gzip,hashlib,json,sys,os
from pathlib import Path
from unittest.mock import patch
from contextlib import ExitStack
P=Path(__file__).resolve().parent
ROOT=P.parents[2]
OLD=P.parent/'organization_expression'
for x in (ROOT,ROOT/'bases/U1/G14J/source',ROOT/'engineering/interfaces'):sys.path.insert(0,str(x))
from asm_core.bootstrap import BootstrapPool
from asm_core._bootstrap.node import Node
from engineering.candidates.u1_resource_composition import ResourceCompositionPool as Pool
from checkpoint import capture_checkpoint,restore_checkpoint,read_checkpoint,write_checkpoint
J=json.loads((P/'protocol80.json').read_text()); S=json.loads((OLD/'protocol79.json').read_text())
def enc(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def H(x):return hashlib.sha256(x).hexdigest()
def sha(p):return H(p.read_bytes())
def ns(p):return [[getattr(n,k) for k in Node.__slots__] for _,n in sorted(p.nodes.items())]
def logs(p):return {k:v for k,v in vars(p).items() if isinstance(v,list)}
def normalized(x):return json.loads(enc(x))
def main():
 assert sys.flags.optimize==0
 for path,digest in S['source_sha256'].items():assert sha(ROOT/path)==digest,path
 mf=ROOT/'bases/U1/G14J_mirror.sha256';assert sha(mf)==S['frozen_manifest_sha256']
 for l in mf.read_text().splitlines():
  h,f=l.split(maxsplit=1);assert sha(ROOT/'bases/U1/G14J'/f.strip())==h
 for l in (OLD/'candidate/SHA256SUMS').read_text().splitlines():
  h,f=l.split();assert sha(OLD/'candidate'/f)==h
 tape=(ROOT/S['input']['path']).read_text();assert H(tape.encode())==S['input']['sha256']
 old=OLD/'candidate'; r=json.loads((old/'result.json').read_text()); states=gzip.open(old/'states.jsonl.gz').read();events=gzip.open(old/'events.json.gz').read();assert H(states)==r['states_hash'] and H(events)==r['events_hash']
 expected=[json.loads(l) for l in states.splitlines()]; oldlog=json.loads(events)
 def fresh(cp):return restore_checkpoint(Pool(S['shared']['seed'],capacity=3,ttl=40000,budget=68488,input_law='widened',reference=False,input_tape=tape),cp)
 cp=read_checkpoint(old/'cp_4096.json'); pool=fresh(cp);assert capture_checkpoint(pool,run_id=cp['payload']['run_id'])==cp
 cut=J['cut'];end=J['end_inclusive'];out=P/'run80';out.mkdir(exist_ok=False)
 issued=done=0; results={}; identity={'input_head':J['input_head'],'source_manifest_sha256':sha(mf),'checkpoint_sha256':sha(old/'cp_4096.json'),'protocol_sha256':sha(P/'protocol80.json'),'runner_sha256':sha(Path(__file__)),'mro':[c.__module__+':'+c.__qualname__ for c in Pool.mro()],'profile':pool.profile_record()}
 (out/'identity.json').write_text(enc(identity))
 with (out/'attempts.jsonl').open('x') as f:
  def record(x):f.write(enc(x)+'\n');f.flush()
  def step(p,t,arm):
   nonlocal issued,done
   assert issued<J['total_attempts_max'];issued+=1;record(dict(event='attempt',arm=arm,tick=t,n=issued));p.step(t);done+=1;record(dict(event='done',arm=arm,tick=t,n=issued))
  with gzip.open(out/'prefix.jsonl.gz','wt',compresslevel=1) as z:
   for t in range(pool._next_tick,cut):
    step(pool,t,'prefix');row=[t,ns(pool)];assert row==expected[t];z.write(enc(row)+'\n')
  pre=capture_checkpoint(pool,run_id='causal80-common-preimage');write_checkpoint(out/'pre.json',pre)
  base={k:len(v) for k,v in logs(pool).items()}
  for arm in ('11','00','01','10'):
   p=fresh(pre);assert capture_checkpoint(p,run_id='causal80-common-preimage')==pre
   d=out/arm;d.mkdir();start=issued;first=None;cp_match=None;maxfill=0;birthfill=None
   with gzip.open(d/'states.jsonl.gz','wt',compresslevel=1) as z:
    for t in range(cut,end+1):
     if not any(n.live for n in p.nodes.values()):break
     with ExitStack() as stack:
      if t==cut and arm[0]=='0':stack.enter_context(patch.object(Pool,'instruction_order',BootstrapPool.instruction_order))
      if t==cut and arm[1]=='0':stack.enter_context(patch.object(Pool,'_instr_loop',BootstrapPool._instr_loop))
      step(p,t,arm)
     row=[t,ns(p)];z.write(enc(row)+'\n');assert len(p.nodes)<=3
     if arm=='11':assert row==expected[t],t
     if t==cut:
      first=normalized({k:v[base[k]:] for k,v in logs(p).items()});write_checkpoint(d/'postcut.json',capture_checkpoint(p,run_id='causal80-'+arm+'-postcut'))
     if 3 in p.nodes:
      n=p.nodes[3];maxfill=max(maxfill,sum(x is not None for x in n.mem))
     if arm=='11' and t==16384:
      orig=read_checkpoint(old/'cp_16384.json');cp_match=capture_checkpoint(p,run_id=orig['payload']['run_id'])==orig;assert cp_match
   ev=normalized({k:v[base[k]:] for k,v in logs(p).items()});write_checkpoint(d/'end.json',capture_checkpoint(p,run_id='causal80-'+arm+'-end'))
   with gzip.open(d/'events.json.gz','wt',compresslevel=1) as z:z.write(enc(ev))
   births=[e for e in ev['events'] if e[0]=='BIRTH']; alloc=[e for e in first['events'] if e[0]=='ALLOC']; checks=[e for e in ev['copy_checks'] if e['recipient']==3]; uid3birth=next((e for e in births if e[3]==3),None)
   # Count actual validated transfers up to UID3 birth (or end), not downstream function.
   checks=[e for e in checks if uid3birth is None or e['tick']<=uid3birth[1]]
   results[arm]=dict(steps=issued-start,cut_events=first['events'],cut_trace=first['trace'],cut_order=first['order_events'],cut_resource=first['resource_events'],births=[e[:5] for e in births],uid3_maxfill=maxfill,uid3_checks=len(checks),uid3_actual_reads=sum(e['actual_read'] for e in checks),uid3_distinct_validated_addresses=len({e['ptr'] for e in checks if e['actual_read']}),uid3_birth=uid3birth,blocks=len(ev['blocks']),terminal=[[n.uid,n.parent,n.live,sum(x is not None for x in n.mem)] for n in p.nodes.values()],factual_checkpoint_match=cp_match)
   if arm=='11':
    assert ev['events']==[e for e in oldlog['events'] if cut<=e[1]<=end]
    for k in ('trace','flow_events','copy_checks','blocks','order_events','resource_events','provenance','generic_writes','soft_events','revivals','selfwrites_all','full_snapshots'):
     assert ev[k]==[e for e in oldlog[k] if cut<=e['tick']<=end],k
   (d/'result.json').write_text(enc(results[arm]));print(arm,enc(results[arm]),flush=True)
  record(dict(event='end',issued=issued,done=done))
 summary=dict(issued=issued,done=done,prefix=cut-4097,arms=results,preimage_sha256=sha(out/'pre.json'),identity=identity)
 (out/'summary80.json').write_text(enc(summary))
 (out/'SHA256SUMS').write_text(''.join(sha(f)+'  '+str(f.relative_to(out))+'\n' for f in sorted(out.rglob('*')) if f.is_file()))
if __name__=='__main__':main()
