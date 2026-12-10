"""Matched birth-state intervention, not four natural runs."""
import gzip,hashlib,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent; ROOT=P.parents[2]; OLD=P.parent/'material_composition'; D=OLD/'original'
for x in (ROOT,ROOT/'bases/U1/G14J/source',ROOT/'engineering/interfaces'):sys.path.insert(0,str(x))
from engineering.candidates.u1_material_composition import MaterialCompositionPool as Pool
from asm_core._bootstrap.node import Node
from checkpoint import read_checkpoint,restore_checkpoint,capture_checkpoint,write_checkpoint
J=json.loads((P/'protocol88.json').read_text()); S=json.loads((OLD/'protocol87.json').read_text())
def enc(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ns(p):return [[getattr(n,k) for k in Node.__slots__] for _,n in sorted(p.nodes.items())]
def main():
 for l in (D/'SHA256SUMS').read_text().splitlines():
  h,f=l.split();assert sha(D/f)==h
 for f,h in S['source_sha256'].items():assert sha(ROOT/f)==h
 mf=ROOT/'bases/U1/G14J_mirror.sha256';assert sha(mf)==S['frozen_manifest_sha256']
 for l in mf.read_text().splitlines():
  h,f=l.split(maxsplit=1);assert sha(ROOT/'bases/U1/G14J'/f.strip())==h
 spec=S['inputs']['original'];tape=(ROOT/spec['path']).read_text();assert hashlib.sha256(tape.encode()).hexdigest()==spec['sha256']
 def fresh(cp):return restore_checkpoint(Pool(S['shared']['seed'],capacity=3,ttl=40000,budget=68488,input_law='widened',reference=False,input_tape=tape),cp)
 r=json.loads((D/'result.json').read_text());raw=gzip.open(D/'states.jsonl.gz').read();assert hashlib.sha256(raw).hexdigest()==r['states_hash'];expected=[json.loads(l) for l in raw.splitlines()];del raw
 raw=gzip.open(D/'events.json.gz').read();assert hashlib.sha256(raw).hexdigest()==r['events_hash'];oldlog=json.loads(raw);del raw
 cp=read_checkpoint(D/'cp_16384.json');pool=fresh(cp);assert capture_checkpoint(pool,run_id=cp['payload']['run_id'])==cp;del cp
 cut=J['birth_cut'];end=J['end_inclusive'];out=P/'run88';out.mkdir(exist_ok=False)
 (out/'identity.json').write_text(enc(dict(profile=pool.profile_record(),mro=[c.__module__+':'+c.__qualname__ for c in Pool.mro()],input_head=J['input_head'],protocol_sha256=sha(P/'protocol88.json'),runner_sha256=sha(Path(__file__)),source_checkpoint_sha256=sha(D/'cp_16384.json'))))
 issued=done=0;results={}
 with (out/'attempts.jsonl').open('x') as ledger:
  def record(x):ledger.write(enc(x)+'\n');ledger.flush()
  def step(p,t,a):
   nonlocal issued,done
   assert issued<J['max_steps'];issued+=1;record(dict(event='attempt',arm=a,tick=t,n=issued));p.step(t);done+=1;record(dict(event='done',arm=a,tick=t,n=issued))
  for t in range(pool._next_tick,cut+1):
   step(pool,t,'prefix');assert [t,ns(pool)]==expected[t],t
  pre=capture_checkpoint(pool,run_id='88-common-birth');write_checkpoint(out/'pre.json',pre)
  for x in J['factors']:assert pool.nodes[x['uid']].live and pool.nodes[x['uid']].mem[x['address']]==x['present']
  offsets={k:len(v) for k,v in vars(pool).items() if isinstance(v,list)};del pool
  for a in J['arms']:
   p=fresh(pre);assert capture_checkpoint(p,run_id='88-common-birth')==pre
   changes=[]
   for bit,x in zip(a,J['factors']):
    if bit=='0':p.nodes[x['uid']].mem[x['address']]=x['reverted'];changes.append(x)
   d=out/a;d.mkdir();(d/'intervention.json').write_text(enc(changes));n=0;first=None
   with gzip.open(d/'states.jsonl.gz','wt',compresslevel=1) as z:
    for t in range(cut+1,end+1):
     if not any(n.live for n in p.nodes.values()):break
     step(p,t,a);n+=1;row=[t,ns(p)];z.write(enc(row)+'\n')
     if row!=expected[t] and first is None:first=t
     if a=='11':assert row==expected[t],t
   ev=json.loads(enc({k:v[offsets[k]:] for k,v in vars(p).items() if isinstance(v,list)}))
   with gzip.open(d/'events.json.gz','wt',compresslevel=1) as z:z.write(enc(ev))
   if a=='11':
    sealed=read_checkpoint(D/'end.json');assert capture_checkpoint(p,run_id=sealed['payload']['run_id'])==sealed;del sealed
    for k in ev:assert ev[k]==oldlog[k][offsets[k]:],k
   write_checkpoint(d/'end.json',capture_checkpoint(p,run_id='88-'+a+'-end'))
   checks=[x for x in ev['copy_checks'] if x['writer']==4 and x['recipient']!=4 and x['actual_read']]
   res=dict(steps=n,first_diff=first,births=[x for x in ev['events'] if x[0]=='BIRTH'],uid4_checks=len(checks),uid4_addresses=len({x['ptr'] for x in checks}),uid4_blocks=sum(x['uid']==4 for x in ev['blocks']),composition=len(ev['composition_events']),terminal=[[x.uid,x.parent,x.live,sum(v is not None for v in x.mem)] for x in p.nodes.values()])
   results[a]=res;(d/'result.json').write_text(enc(res));print(a,enc(res),flush=True);del p
  record(dict(event='end',issued=issued,done=done))
 (out/'summary88.json').write_text(enc(dict(issued=issued,done=done,prefix=cut-16384,factual_full_checkpoint=True,arms=results)))
 (out/'SHA256SUMS').write_text(''.join(sha(f)+'  '+str(f.relative_to(out))+'\n' for f in sorted(out.rglob('*')) if f.is_file()))
if __name__=='__main__':main()
