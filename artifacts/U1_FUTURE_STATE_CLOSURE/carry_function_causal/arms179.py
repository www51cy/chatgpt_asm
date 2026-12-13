"""Continue exactly one suffix arm from the sealed common checkpoint."""
import sys,json,gzip,csv,hashlib
from pathlib import Path
T=Path(__file__).resolve().parent; P=T.parent/'productive_contribution_carry'; O=T/'run179_recovered'
sys.path.insert(0,str(P));from run178 import exact,row,enc,load
from checkpoint import capture_checkpoint,_canonical_bytes,_decode,verify_checkpoint
from engineering.candidates.u1_productive_contribution_carry import ProductiveContributionCarryPool as Pool
CUT,END=67797,68488
def dump(p,x):p.write_text(enc(x)+'\n')
def gz(p,x):p.write_bytes(gzip.compress(_canonical_bytes(x),mtime=0))
name=sys.argv[1];assert name in ('keep','withdraw');arm=O/name;assert not arm.exists();cp=load(O/'cut.json.gz');assert cp['sha256']=='f7e25e14e22e90fd16691b58878944573432875b9e3d734749e37cb560398dd8'
s=_decode(verify_checkpoint(cp)['pool_state']);p=exact(cp,s,Pool); offsets={k:len(v) for k,v in vars(p).items() if isinstance(v,list)}
assert p.address_token[(13,14)]==(67796,83) and p.delivery_cursor[(13,14)]==22 and not p.carry_events
archived=load(P/'run178/events.json.gz');method=Pool._prune_address;interventions=[]
def wrap(self,tick):
    before=len(self.carry_events);method(self,tick)
    if tick==CUT and len(self.carry_events)>before:
        assert len(self.carry_events)==before+1 and not interventions
        c=self.carry_events[-1];pair=tuple(c['pair']);assert json.loads(enc(c))==archived['carry_events'][0]
        assert self.delivery_cursor[pair]==c['after'];self.delivery_cursor[pair]=c['before'];interventions.append(dict(event=c.copy(),restored=c['before']))
arm.mkdir();peak=0
if name=='withdraw':Pool._prune_address=wrap
try:
    with gzip.open(P/'run178/states.jsonl.gz','rt') as ref,gzip.open(arm/'states.jsonl.gz','wt') as f,gzip.open(arm/'attempts.jsonl.gz','wt') as j:
        for _ in range(CUT):next(ref)
        for t in range(CUT,END):
            before=len(p.trace)+len(p.flow_events);j.write(enc(['attempt',t])+'\n');p.step(t);j.write(enc(['done',t])+'\n');r=[t,row(p)];f.write(enc(r)+'\n');peak=max(peak,len(p.trace)+len(p.flow_events)-before);assert peak<=p.capacity and len(p.nodes)<=p.capacity
            if name=='keep':assert r==json.loads(next(ref)),t
finally:Pool._prune_address=method
end=capture_checkpoint(p,run_id='178-terminal');gz(arm/'end.json.gz',end);assert len(interventions)==(name=='withdraw');dump(arm/'intervention.json',interventions)
events={k:v[offsets[k]:] for k,v in vars(p).items() if isinstance(v,list)};gz(arm/'events.json.gz',events)
if name=='keep':
    original=load(P/'run178/end.json.gz');assert _canonical_bytes(end)==_canonical_bytes(original),'full terminal parity'
    opening=_decode(verify_checkpoint(load(P/'run178/start.json.gz'))['pool_state']);initial_offsets={k:len(v) for k,v in opening.items() if isinstance(v,list)}
    assert all(json.loads(enc(v))==archived[k][offsets[k]-initial_offsets[k]:] for k,v in events.items()),'event parity'
result=dict(peak=peak,births=[x for x in events['events'] if x[0]=='BIRTH'],deliveries=len([v for v in events['delivery_events'] if v['kind']=='advance']),carries=len(events['carry_events']),formations=len(events['delivery_address_events']),terminal=end['sha256'],interventions=len(interventions),steps=END-CUT,keep_full_parity=name=='keep');dump(arm/'status.json',result);print(json.dumps(result),flush=True)
