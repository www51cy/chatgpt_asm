"""Matched removal of first regenerated address token; unchanged §90 physics."""
import gzip,hashlib,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent; ROOT=P.parents[2]; OLD=P.parent/'address_composition'; D=OLD/'original'
for x in (ROOT,ROOT/'bases/U1/G14J/source',ROOT/'engineering/interfaces'):sys.path.insert(0,str(x))
from engineering.candidates.u1_address_composition import AddressCompositionPool as Pool
from asm_core._bootstrap.node import Node
from checkpoint import read_checkpoint,restore_checkpoint,capture_checkpoint,write_checkpoint
J=json.loads((P/'protocol91.json').read_text()); S=json.loads((OLD/'protocol90.json').read_text())
def enc(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def ns(p):return [[getattr(n,k) for k in Node.__slots__] for _,n in sorted(p.nodes.items())]
def logs(p):return {k:v for k,v in vars(p).items() if isinstance(v,list)}
def tick(x):return x['tick'] if isinstance(x,dict) else x[1] if isinstance(x[0],str) else x[0]
def main():
 for l in (D/'SHA256SUMS').read_text().splitlines():
  h,f=l.split();assert sha(D/f)==h,f
 for f,h in S['source_sha256'].items():assert sha(ROOT/f)==h,f
 mf=ROOT/'bases/U1/G14J_mirror.sha256';assert sha(mf)==S['frozen_manifest_sha256']
 for l in mf.read_text().splitlines():
  h,f=l.split(maxsplit=1);assert sha(ROOT/'bases/U1/G14J'/f.strip())==h
 spec=S['inputs']['original'];tape=(ROOT/spec['path']).read_text();assert hashlib.sha256(tape.encode()).hexdigest()==spec['sha256']
 def fresh(cp):return restore_checkpoint(Pool(S['shared']['seed'],capacity=3,ttl=40000,budget=68488,input_law='widened',reference=False,input_tape=tape),cp)
 cp=read_checkpoint(D/'cp_4096.json');p=fresh(cp);assert capture_checkpoint(p,run_id=cp['payload']['run_id'])==cp
 expected=dict(json.loads(l) for l in gzip.open(D/'states.jsonl.gz','rt'));old=json.load(gzip.open(D/'events.json.gz'));cut=J['cut'];end=J['end'];key=tuple(J['pair']);out=P/'run91';out.mkdir(exist_ok=False)
 (out/'identity.json').write_text(enc(dict(input_head=J['input_head'],protocol_sha256=sha(P/'protocol91.json'),runner_sha256=sha(Path(__file__)),profile=p.profile_record(),mro=[c.__module__+':'+c.__qualname__ for c in Pool.mro()])))
 issued=done=0; results={}
 with (out/'attempts.jsonl').open('x') as f:
  def step(p,t,arm):
   nonlocal issued,done
   assert issued<J['max_steps'];issued+=1;f.write(enc(['attempt',arm,t,issued])+'\n');f.flush();p.step(t);done+=1;f.write(enc(['done',arm,t,done])+'\n')
  with gzip.open(out/'prefix.jsonl.gz','wt') as z:
   for t in range(4097,cut+1):
    step(p,t,'prefix');row=ns(p);assert row==expected[t];z.write(enc([t,row])+'\n')
  assert p.address_token[key]==tuple(J['token']) and p.active_key(p.nodes[key[0]])==key
  pre=capture_checkpoint(p,run_id='91-common');write_checkpoint(out/'pre.json',pre);offset={k:len(v) for k,v in logs(p).items()};del p
  for arm in J['arms']:
   p=fresh(read_checkpoint(out/'pre.json'));assert capture_checkpoint(p,run_id='91-common')==pre
   d=out/arm;d.mkdir();
   if arm=='remove':assert p.address_token.pop(key)==tuple(J['token'])
   write_checkpoint(d/'start.json',capture_checkpoint(p,run_id='91-'+arm+'-start'));matched=False
   with gzip.open(d/'states.jsonl.gz','wt') as z:
    for t in range(cut+1,end+1):
     assert any(n.live for n in p.nodes.values());step(p,t,arm);row=ns(p);z.write(enc([t,row])+'\n')
     if arm=='retain':
      assert row==expected[t],t
      if t==16384:
       cp=read_checkpoint(D/'cp_16384.json');matched=capture_checkpoint(p,run_id=cp['payload']['run_id'])==cp;assert matched
   ev=json.loads(enc({k:v[offset[k]:] for k,v in logs(p).items()}))
   if arm=='retain':
    for k,v in ev.items():assert v==[x for x in old[k] if cut<tick(x)<=end],k
   with gzip.open(d/'events.json.gz','wt') as z:z.write(enc(ev))
   write_checkpoint(d/'end.json',capture_checkpoint(p,run_id='91-'+arm+'-end'))
   results[arm]=dict(checkpoint_match=matched,terminal=ns(p),tokens=[[list(k),list(v)] for k,v in p.address_token.items()],births=[x for x in ev['events'] if x[0]=='BIRTH'])
   del p
  assert issued==done==J['max_steps'];f.write(enc(['end',issued,done])+'\n')
 (out/'summary.json').write_text(enc(dict(issued=issued,done=done,arms=results)))
 (out/'SHA256SUMS').write_text(''.join(sha(f)+'  '+str(f.relative_to(out))+'\n' for f in sorted(out.rglob('*')) if f.is_file()))
if __name__=='__main__':main()
