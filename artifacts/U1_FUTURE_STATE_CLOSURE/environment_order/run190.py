"""One fixed environment ordering contrast; unchanged §189 candidate physics."""
import sys,gzip,json
from pathlib import Path
from collections import Counter
T=Path(__file__).resolve().parent; ROOT=T.parents[2]
sys.path.insert(0,str(T.parent/'transport_original_opening'))
from run189 import exact,row,enc,H,load,gz,write,C,_decode,_canonical_bytes,capture_checkpoint,verify_checkpoint,s as original_s
B=T.parent/'transport_original_opening'/'run189'; O=T/'run190'; bounds=[57344,65536,68488]; SWITCH=64288

def transform(t):
 assert len(t)==68488 and t[:2000]=='丙'*2000 and len(set(t[SWITCH:]))==14
 tail=t[SWITCH:]; u=t[:SWITCH]+''.join(tail[i:i+2][::-1] for i in range(0,len(tail),2))
 assert Counter(u)==Counter(t) and all(Counter(t[i:i+2])==Counter(u[i:i+2]) for i in range(SWITCH,len(t),2))
 return u

def prepare():
 for l in (B/'SHA256SUMS').read_text().splitlines():
  h,n=l.split(None,1); q=B/n; assert H(q.read_bytes() if q.exists() else gzip.decompress((B/(n+'.gz')).read_bytes()))==h,n
 cp=load(B/'seg06/end.json.gz'); p=exact(cp,original_s,C); assert p._next_tick==bounds[0]
 old=p.input_tape; new=transform(old); p._input_tape=new; p.__dict__.pop('input_tape_sha256',None); assert p.input_tape_sha256==H(new.encode())
 st=capture_checkpoint(p,run_id='190-environment-start'); z=_decode(st['payload']['pool_state']); ref=_decode(cp['payload']['pool_state']); assert z.pop('_input_tape')==new and ref.pop('_input_tape')==old; assert z.pop('input_tape_sha256')==H(new.encode()) and ref.pop('input_tape_sha256')==H(old.encode()) and z==ref
 assert st['payload']['nodes']==cp['payload']['nodes'] and st['payload']['rng_state']==cp['payload']['rng_state'] and st['payload']['pool_mro']==cp['payload']['pool_mro']; exact(st,_decode(st['payload']['pool_state']),C)
 O.mkdir(exist_ok=False); gz(O/'start.json.gz',_canonical_bytes(st))
 spec=dict(input_commit='cbed225e990c8df9c203eed8998e3cc7979fa9c9',source=H((ROOT/'engineering/candidates/u1_transport_certificate.py').read_bytes()),runner=H(Path(__file__).read_bytes()),prefix=cp['sha256'],start=st['sha256'],base_tape=H(old.encode()),tape=H(new.encode()),switch=SWITCH,bounds=bounds,budget=bounds[-1]-bounds[0],changed=sum(a!=b for a,b in zip(old,new)),counts=dict(Counter(old[SWITCH:])),boundary='one predeclared adjacent-pair swap of the last 4200-character environment phase; equal pairwise and global material counts; identical prefix from actual section189 checkpoint; unchanged physics and RNG, no targeted input search, no retries or extensions; compare formation, actual use, grant and subsequent consumption, not birth counts alone; no same-environment physics ablation')
 write(T/'protocol190.json',spec); print(enc(spec),flush=True)

def segment(i):
 spec=load(T/'protocol190.json'); assert spec['source']==H((ROOT/'engineering/candidates/u1_transport_certificate.py').read_bytes()) and spec['runner']==H(Path(__file__).read_bytes())
 a,b=bounds[i:i+2]; prev=O/'start.json.gz' if not i else O/f'seg{i-1:02d}/end.json.gz'
 if i:assert load(prev.parent/'status.json')['done']==a
 cp=load(prev);p=exact(cp,_decode(cp['payload']['pool_state']),C);assert p._next_tick==a and p.input_tape_sha256==spec['tape']
 d=O/f'seg{i:02d}';d.mkdir(exist_ok=False);peak=0;first=None;diff=0
 with gzip.open(B/f'seg{i+7:02d}/states.jsonl.gz','rt') as ref,gzip.open(d/'attempts.jsonl.gz','wt') as log,gzip.open(d/'states.jsonl.gz','wt') as f:
  for t in range(a,b):
   old=json.loads(next(ref));assert old[0]==t;n=len(p.trace)+len(p.flow_events);log.write(enc(['attempt',t])+'\n');p.step(t);log.write(enc(['done',t])+'\n');r=row(p);f.write(enc([t,r])+'\n');peak=max(peak,len(p.trace)+len(p.flow_events)-n);assert peak<=p.capacity and len(p.nodes)<=p.capacity
   if r!=old[1]:
    assert t>=SWITCH
    diff+=1
    if first is None:first=t
  assert not ref.read()
 end=capture_checkpoint(p,run_id=f'190-seg{i:02d}');gz(d/'end.json.gz',_canonical_bytes(end));exact(end,_decode(end['payload']['pool_state']),C)
 status=dict(start=a,done=b,peak=peak,first_difference=first,different_node_ticks=diff,certificates=p.transport_certificate_events,births=[x for x in p.events if x[0]=='BIRTH']);write(d/'status.json',status);print(enc(dict(status,births=len(status['births']))),flush=True)
 if b==bounds[-1]:gz(O/'events.json.gz',_canonical_bytes({k:v for k,v in vars(p).items() if isinstance(v,list)}))
if __name__=='__main__':
 if sys.argv[1]=='prepare':prepare()
 else:segment(int(sys.argv[1]))
