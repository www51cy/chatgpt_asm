"""Two matched new-candidate suffixes, reuse actual §187 controls; no reruns."""
import sys,gzip,json
from pathlib import Path
T=Path(__file__).resolve().parent; ROOT=T.parents[2]
sys.path.insert(0,str(T.parent/'recursive_product_feedback'))
from run181 import exact,row,enc,H,load,gz,write,RAW
from checkpoint import _decode,_canonical_bytes,capture_checkpoint,verify_checkpoint
from engineering.candidates.u1_product_feedback_consumer import ProductFeedbackConsumerPool
from engineering.candidates.u1_transport_certificate import TransportCertificatePool as C
B=T.parent/'relation_candidate_reexpression'/'run187';O=T/'run188';START=65254;END=68488

def prepare():
 for folder in (RAW,B):
  for l in (folder/'SHA256SUMS').read_text().splitlines():
   h,n=l.split(None,1); q=folder/n;assert H(q.read_bytes() if q.exists() else gzip.decompress((folder/(n+'.gz')).read_bytes()))==h,n
 cp=load(B/'common/end.json.gz');s=_decode(verify_checkpoint(cp)['pool_state']);p=exact(cp,s,ProductFeedbackConsumerPool);assert p._next_tick==START
 a=load(B/'keep/start.json.gz');b=load(B/'withdraw/start.json.gz');x=_decode(a['payload']['pool_state']);y=_decode(b['payload']['pool_state']);assert x==s;del x['relation_builders'][(12,13)][69];assert x==y and a['payload']['nodes']==b['payload']['nodes'] and a['payload']['rng_state']==b['payload']['rng_state']
 O.mkdir(exist_ok=False)
 starts={}
 for arm in ('keep','withdraw'):
  old=load(B/arm/'start.json.gz');p=exact(old,s,ProductFeedbackConsumerPool);p.__class__=C;p.transport_certificates={};p.transport_certificate_events=[]
  st=capture_checkpoint(p,run_id='188-'+arm);exact(st,s,C);d=O/arm;d.mkdir();gz(d/'start.json.gz',_canonical_bytes(st));starts[arm]=st['sha256']
 spec=dict(input_commit='d3b568e2f52507907407e06f9be993b67f92d5ad',start=START,end=END,budget=2*(END-START),starts=starts,source=H((ROOT/'engineering/candidates/u1_transport_certificate.py').read_bytes()),runner=H(Path(__file__).read_bytes()),boundary='new candidate suffix only; historical winner and withdrawal as in §187, reuse original controls. No fabricated same-address validation; all active-key consumers can change. Acceptance retain original control abilities and test real alternative feedback, not just admission or counts; no reruns or window extension')
 write(T/'protocol188.json',spec);print(enc(spec),flush=True)

def run(arm):
 spec=load(T/'protocol188.json');assert spec['runner']==H(Path(__file__).read_bytes()) and spec['source']==H((ROOT/'engineering/candidates/u1_transport_certificate.py').read_bytes())
 d=O/arm;assert sorted(x.name for x in d.iterdir())==['start.json.gz'];st=load(d/'start.json.gz');assert st['sha256']==spec['starts'][arm];s=_decode(verify_checkpoint(st)['pool_state']);p=exact(st,s,C);assert p._next_tick==START
 first=None;diff=0;peak=0
 with gzip.open(B/arm/'states.jsonl.gz','rt') as ref,gzip.open(d/'attempts.jsonl.gz','wt') as log,gzip.open(d/'states.jsonl.gz','wt') as f:
  for t in range(START,END):
   old=json.loads(next(ref));assert old[0]==t;n=len(p.trace)+len(p.flow_events);log.write(enc(['attempt',t])+'\n');p.step(t);log.write(enc(['done',t])+'\n');r=row(p);f.write(enc([t,r])+'\n');peak=max(peak,len(p.trace)+len(p.flow_events)-n);assert peak<=p.capacity and len(p.nodes)<=p.capacity
   if r!=old[1]:
    diff+=1
    if first is None:first=t
  assert not ref.read()
 end=capture_checkpoint(p,run_id='188-end-'+arm);gz(d/'end.json.gz',_canonical_bytes(end));exact(end,s,C);ev={k:v for k,v in vars(p).items() if isinstance(v,list)};gz(d/'events.json.gz',_canonical_bytes(ev))
 status=dict(arm=arm,start=START,end=END,steps=END-START,peak=peak,first_difference=first,different_node_ticks=diff,certificates=p.transport_certificate_events,births=[x for x in p.events if x[0]=='BIRTH']);write(d/'status.json',status);print(enc(status),flush=True)
if __name__=='__main__':
 if sys.argv[1]=='prepare':prepare()
 else:run(sys.argv[1])
