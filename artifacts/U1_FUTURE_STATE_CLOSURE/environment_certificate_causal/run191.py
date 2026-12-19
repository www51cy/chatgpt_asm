"""One fixed matched control for §190: revert to existing §180 physics before any certificate."""
import sys,gzip,json
from pathlib import Path
T=Path(__file__).resolve().parent; ROOT=T.parents[2]
sys.path.insert(0,str(T.parent/'recursive_product_feedback'))
from run181 import exact,row,enc,H,load,gz,write
from checkpoint import _decode,_canonical_bytes,capture_checkpoint,verify_checkpoint
from engineering.candidates.u1_product_feedback_consumer import ProductFeedbackConsumerPool as C
from engineering.candidates.u1_transport_certificate import TransportCertificatePool
B=T.parent/'environment_order'/'run190'; O=T/'run191'; bounds=[57344,65536,68488]
source=ROOT/'engineering/candidates/u1_product_feedback_consumer.py'
def prepare():
 for l in (B/'SHA256SUMS').read_text().splitlines():
  h,n=l.split(None,1); q=B/n; assert H(q.read_bytes() if q.exists() else gzip.decompress((B/(n+'.gz')).read_bytes()))==h,n
 cp=load(B/'start.json.gz');s=_decode(verify_checkpoint(cp)['pool_state']);p=exact(cp,s,TransportCertificatePool);assert p._next_tick==bounds[0]
 assert p.transport_certificates=={} and p.transport_certificate_events==[]
 p.__class__=C;del p.transport_certificates;del p.transport_certificate_events
 st=capture_checkpoint(p,run_id='191-control-start');assert st['payload']['nodes']==cp['payload']['nodes'] and st['payload']['rng_state']==cp['payload']['rng_state']
 del s['transport_certificates'];del s['transport_certificate_events'];assert _decode(st['payload']['pool_state'])==s;exact(st,s,C)
 O.mkdir(exist_ok=False);gz(O/'start.json.gz',_canonical_bytes(st))
 spec=dict(input_commit='76e082baa01386a6ba2d930e11223ba216f38fbf',source=H(source.read_bytes()),runner=H(Path(__file__).read_bytes()),reference=cp['sha256'],start=st['sha256'],tape=st['payload']['input_tape_sha256'],mro=st['payload']['pool_mro'],bounds=bounds,budget=bounds[-1]-bounds[0],boundary='Same §190 fixed environment, exact common start except class and empty certificate fields. Existing §180 physics only; no new rule, no retry/extension. Reuse actual §190 as treatment. Compare birth, grant, delivery, role, feedback and all original state. Total candidate effect, not single-mediator or old-mechanism withdrawal.')
 write(T/'protocol191.json',spec);print(enc(spec),flush=True)
def segment(i):
 spec=load(T/'protocol191.json');assert spec['source']==H(source.read_bytes()) and spec['runner']==H(Path(__file__).read_bytes())
 a,b=bounds[i:i+2]; prev=O/'start.json.gz' if not i else O/f'seg{i-1:02d}/end.json.gz'
 if i:assert load(prev.parent/'status.json')['done']==a
 cp=load(prev);p=exact(cp,_decode(cp['payload']['pool_state']),C);assert p._next_tick==a and p.input_tape_sha256==spec['tape']
 d=O/f'seg{i:02d}';d.mkdir(exist_ok=False);peak=0;first=None;diff=0
 with gzip.open(B/f'seg{i:02d}/states.jsonl.gz','rt') as ref,gzip.open(d/'attempts.jsonl.gz','wt') as log,gzip.open(d/'states.jsonl.gz','wt') as f:
  for t in range(a,b):
   old=json.loads(next(ref));assert old[0]==t;n=len(p.trace)+len(p.flow_events);log.write(enc(['attempt',t])+'\n');p.step(t);log.write(enc(['done',t])+'\n');r=row(p);f.write(enc([t,r])+'\n');peak=max(peak,len(p.trace)+len(p.flow_events)-n);assert peak<=p.capacity and len(p.nodes)<=p.capacity
   if r!=old[1]:
    diff+=1
    if first is None:first=t
  assert not ref.read()
 end=capture_checkpoint(p,run_id=f'191-seg{i:02d}');gz(d/'end.json.gz',_canonical_bytes(end));exact(end,_decode(end['payload']['pool_state']),C)
 status=dict(start=a,done=b,peak=peak,first_difference=first,different_node_ticks=diff,births=[x for x in p.events if x[0]=='BIRTH']);write(d/'status.json',status);print(enc(dict(status,births=len(status['births']))),flush=True)
 if b==bounds[-1]:gz(O/'events.json.gz',_canonical_bytes({k:v for k,v in vars(p).items() if isinstance(v,list)}))
if __name__=='__main__':
 if sys.argv[1]=='prepare':prepare()
 else:segment(int(sys.argv[1]))
