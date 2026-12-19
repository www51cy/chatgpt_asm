"""One fixed suffix candidate, actual §184 prefix checkpoint before first joint use."""
import sys, time, gzip, json
from pathlib import Path
T=Path(__file__).resolve().parent; ROOT=T.parents[2]
sys.path.insert(0,str(T.parent/'organization_joint_transport'))
from run184 import exact,row,enc,H,load,gz,write,s,_canonical_bytes,capture_checkpoint,verify_checkpoint,_decode
from engineering.candidates.u1_organization_joint_transport import OrganizationJointTransportPool
from engineering.candidates.u1_content_compatible_transport import ContentCompatibleTransportPool as C
P=T.parent/'product_feedback_consumer'/'run180'; B=T.parent/'organization_joint_transport'/'run184'; O=T/'run185'
bounds=[57344,65536,68488]
def prepare():
    # Verify both direct control and inherited original-opening prefix.
    for folder in (P,B):
        for l in (folder/'SHA256SUMS').read_text().splitlines():
            h,n=l.split(None,1); q=folder/n; assert H(q.read_bytes() if q.exists() else gzip.decompress((folder/(n+'.gz')).read_bytes()))==h,n
    cp=load(B/'seg06/end.json.gz');p=exact(cp,s,OrganizationJointTransportPool);assert p._next_tick==bounds[0]
    assert not any(x['kind']=='consume' for x in p.joint_transport_events) and not p.production_contracts
    ref=load(P/'events.json.gz');assert all(enc(v)==enc(ref[k][:len(v)]) for k,v in vars(p).items() if isinstance(v,list) and k!='joint_transport_events')
    p.__class__=C;p.compatibility_events=[];start=capture_checkpoint(p,run_id='185-start');exact(start,s,C)
    O.mkdir(exist_ok=False);gz(O/'start.json.gz',_canonical_bytes(start))
    spec=dict(input_commit='e04ac3ad0ad14b9a9cace7f7b968ac0c312515f5',source=H((ROOT/'engineering/candidates/u1_content_compatible_transport.py').read_bytes()),runner=H(Path(__file__).read_bytes()),prefix=cp['sha256'],start=start['sha256'],bounds=bounds,budget=bounds[-1]-bounds[0],boundary='fixed suffix from section184 original-opening before joint use; not independent original-opening run; no retuning or further retry; compare actual birth/roles/feedback and actual inherited selection changes, not storage; no independent matched dynamic ablation')
    write(T/'protocol185.json',spec); print(enc(spec),flush=True)
def segment(i):
    spec=load(T/'protocol185.json');assert spec['source']==H((ROOT/'engineering/candidates/u1_content_compatible_transport.py').read_bytes()) and spec['runner']==H(Path(__file__).read_bytes())
    a,b=bounds[i:i+2]; prev=O/'start.json.gz' if i==0 else O/f'seg{i-1:02d}/end.json.gz'
    p=exact(load(prev),s,C); assert p._next_tick==a
    d=O/f'seg{i:02d}';d.mkdir(exist_ok=False); peak=0;first=None
    with gzip.open(P/'states.jsonl.gz','rt') as ref,gzip.open(d/'attempts.jsonl.gz','wt') as log,gzip.open(d/'states.jsonl.gz','wt') as st:
        for _ in range(a):next(ref)
        for t in range(a,b):
            old=json.loads(next(ref)); assert old[0]==t
            n=len(p.trace)+len(p.flow_events);log.write(enc(['attempt',t])+'\n');p.step(t);log.write(enc(['done',t])+'\n');r=row(p);st.write(enc([t,r])+'\n');peak=max(peak,len(p.trace)+len(p.flow_events)-n);assert peak<=p.capacity and len(p.nodes)<=p.capacity
            if r!=old[1] and first is None:first=t
    end=capture_checkpoint(p,run_id=f'185-seg{i:02d}');gz(d/'end.json.gz',_canonical_bytes(end));exact(end,s,C)
    status=dict(start=a,done=b,peak=peak,first_node_difference=first,births=[r for r in p.events if r[0]=='BIRTH']);write(d/'status.json',status);print(enc(status),flush=True)
    if b==bounds[-1]:gz(O/'events.json.gz',_canonical_bytes({k:v for k,v in vars(p).items() if isinstance(v,list)}))
if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare()
    else:segment(int(sys.argv[1]))
