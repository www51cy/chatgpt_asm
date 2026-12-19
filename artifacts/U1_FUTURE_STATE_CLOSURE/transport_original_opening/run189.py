"""One fixed original-opening trajectory of unchanged §188 candidate."""
import sys,gzip,json,hashlib
from pathlib import Path
T=Path(__file__).resolve().parent; ROOT=T.parents[2]
sys.path.insert(0,str(T.parent/'recursive_product_feedback'))
from run181 import exact,row,enc,H,load,gz,write,RAW
from checkpoint import _decode,_canonical_bytes,capture_checkpoint,verify_checkpoint
from engineering.candidates.u1_product_feedback_consumer import ProductFeedbackConsumerPool
from engineering.candidates.u1_transport_certificate import TransportCertificatePool as C
O=T/'run189'; bounds=[0,8192,16384,24576,32768,40960,49152,57344,65536,68488]
base=load(RAW/'start.json.gz');s=_decode(verify_checkpoint(base)['pool_state'])
def prepare():
 for l in (RAW/'SHA256SUMS').read_text().splitlines():
  h,n=l.split(None,1); q=RAW/n;assert H(q.read_bytes() if q.exists() else gzip.decompress((RAW/(n+'.gz')).read_bytes()))==h,n
 assert base['payload']['next_tick']==0 and len(s['_input_tape'])==bounds[-1]
 p=exact(base,s,ProductFeedbackConsumerPool);p.__class__=C;p.transport_certificates={};p.transport_certificate_events=[]
 st=capture_checkpoint(p,run_id='189-opening');exact(st,s,C)
 z=_decode(st['payload']['pool_state']);assert z.pop('transport_certificates')=={} and z.pop('transport_certificate_events')==[] and z==s
 assert st['payload']['nodes']==base['payload']['nodes'] and st['payload']['rng_state']==base['payload']['rng_state']
 O.mkdir(exist_ok=False);gz(O/'start.json.gz',_canonical_bytes(st))
 spec=dict(input_commit='98550d66ff7e1695f9284226f0161231abc4512a',source=H((ROOT/'engineering/candidates/u1_transport_certificate.py').read_bytes()),runner=H(Path(__file__).read_bytes()),base=base['sha256'],start=st['sha256'],tape=st['payload']['input_tape_sha256'],mro=st['payload']['pool_mro'],bounds=bounds,budget=bounds[-1],boundary='fixed original opening, no intervention, no new physics beyond unchanged section188, compare original birth identities, resource and role contracts, old feedback and actual formation/use/reformation; same trajectory without new effective contribution is engineering-only; no retry or extension')
 write(T/'protocol189.json',spec); print(enc(spec),flush=True)
def segment(i):
 spec=load(T/'protocol189.json');assert spec['source']==H((ROOT/'engineering/candidates/u1_transport_certificate.py').read_bytes()) and spec['runner']==H(Path(__file__).read_bytes())
 a,b=bounds[i:i+2]; prev=O/'start.json.gz' if not i else O/f'seg{i-1:02d}/end.json.gz'
 if i:assert load(prev.parent/'status.json')['done']==a
 p=exact(load(prev),s,C);assert p._next_tick==a
 d=O/f'seg{i:02d}';d.mkdir(exist_ok=False);peak=0;first=None;diff=0
 with gzip.open(RAW/'states.jsonl.gz','rt') as ref,gzip.open(d/'attempts.jsonl.gz','wt') as log,gzip.open(d/'states.jsonl.gz','wt') as f:
  for _ in range(a):next(ref)
  for t in range(a,b):
   old=json.loads(next(ref));assert old[0]==t;n=len(p.trace)+len(p.flow_events);log.write(enc(['attempt',t])+'\n');p.step(t);log.write(enc(['done',t])+'\n');r=row(p);f.write(enc([t,r])+'\n');peak=max(peak,len(p.trace)+len(p.flow_events)-n);assert peak<=p.capacity and len(p.nodes)<=p.capacity
   if r!=old[1]:
    diff+=1
    if first is None:first=t
 end=capture_checkpoint(p,run_id=f'189-seg{i:02d}');gz(d/'end.json.gz',_canonical_bytes(end));exact(end,s,C)
 status=dict(start=a,done=b,peak=peak,first_difference=first,different_node_ticks=diff,certificates=p.transport_certificate_events,births=[x for x in p.events if x[0]=='BIRTH']);write(d/'status.json',status);print(enc(dict(status,births=len(status['births']))),flush=True)
 if b==bounds[-1]:gz(O/'events.json.gz',_canonical_bytes({k:v for k,v in vars(p).items() if isinstance(v,list)}))
if __name__=='__main__':
 if sys.argv[1]=='prepare':prepare()
 else:segment(int(sys.argv[1]))
