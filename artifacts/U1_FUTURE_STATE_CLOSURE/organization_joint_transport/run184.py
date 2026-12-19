"""Single fixed original-opening trial, sequential checkpoint segments only."""
import sys,time,gzip,json,hashlib
from pathlib import Path
T=Path(__file__).resolve().parent; ROOT=T.parents[2]
sys.path.insert(0,str(T.parent/'recursive_product_feedback'))
from run181 import exact,row,enc,H,load,gz,write
from checkpoint import _decode,_canonical_bytes,capture_checkpoint,verify_checkpoint
from engineering.candidates.u1_product_feedback_consumer import ProductFeedbackConsumerPool
from engineering.candidates.u1_organization_joint_transport import OrganizationJointTransportPool
P=T.parent/'product_feedback_consumer'/'run180'; O=T/'run184'; C=OrganizationJointTransportPool
bounds=[0,8192,16384,24576,32768,40960,49152,57344,65536,68488]
base=load(P/'start.json.gz');s=_decode(verify_checkpoint(base)['pool_state'])
def prepare():
    for line in (P/'SHA256SUMS').read_text().splitlines():
        h,n=line.split(None,1); q=P/n;assert H(q.read_bytes() if q.exists() else gzip.decompress((P/(n+'.gz')).read_bytes()))==h,n
    p=exact(base,s,ProductFeedbackConsumerPool);p.__class__=C;p.predecessor_relation={};p.joint_transport_pending={};p.joint_transport_events=[]
    cp=capture_checkpoint(p,run_id='184-opening');exact(cp,s,C)
    O.mkdir(exist_ok=False);gz(O/'start.json.gz',_canonical_bytes(cp))
    protocol=dict(input_commit='c09b42fc1cd0ba5599d6d434dc7e36d206cb20b5',budget=68488,bounds=bounds,start=cp['sha256'],source=H((ROOT/'engineering/candidates/u1_organization_joint_transport.py').read_bytes()),runner=H(Path(__file__).read_bytes()),mro=cp['payload']['pool_mro'],boundary='one original-opening candidate; no reruns, no retuning; preserve baseline birth identities and role contract; joint actual selection and advance must occur, not storage; no independent matched ablation')
    write(T/'protocol184.json',protocol);print(enc(protocol),flush=True)
def segment(i):
    protocol=load(T/'protocol184.json');assert protocol['runner']==H(Path(__file__).read_bytes()) and protocol['source']==H((ROOT/'engineering/candidates/u1_organization_joint_transport.py').read_bytes())
    a,b=bounds[i:i+2]; prev=O/'start.json.gz' if i==0 else O/f'seg{i-1:02d}/end.json.gz'
    if i: assert load(prev.parent/'status.json')['done']==a
    cp=load(prev);p=exact(cp,s,C);assert p._next_tick==a
    d=O/f'seg{i:02d}';d.mkdir(exist_ok=False);off=len(p.joint_transport_events);peak=0;first=None;start=time.monotonic()
    with gzip.open(P/'states.jsonl.gz','rt') as ref,gzip.open(d/'attempts.jsonl.gz','wt') as log,gzip.open(d/'states.jsonl.gz','wt') as st:
        for _ in range(a):next(ref)
        for t in range(a,b):
            old=json.loads(next(ref));assert old[0]==t
            n=len(p.trace)+len(p.flow_events);log.write(enc(['attempt',t])+'\n');p.step(t);log.write(enc(['done',t])+'\n');r=row(p);st.write(enc([t,r])+'\n');peak=max(peak,len(p.trace)+len(p.flow_events)-n);assert peak<=p.capacity and len(p.nodes)<=p.capacity
            if r!=old[1] and first is None:first=t
    end=capture_checkpoint(p,run_id=f'184-seg{i:02d}');gz(d/'end.json.gz',_canonical_bytes(end));exact(end,s,C)
    status=dict(start=a,done=b,peak=peak,first_node_difference=first,new_events=len(p.joint_transport_events)-off,births=[r for r in p.events if r[0]=='BIRTH'],elapsed=round(time.monotonic()-start,3));write(d/'status.json',status);print(enc(status),flush=True)
    if b==bounds[-1]:gz(O/'events.json.gz',_canonical_bytes({k:v for k,v in vars(p).items() if isinstance(v,list)}))
if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare()
    else:segment(int(sys.argv[1]))
