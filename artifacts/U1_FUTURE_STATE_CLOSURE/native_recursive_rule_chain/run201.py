"""One fixed native selfwrite material withdrawal, with §200 archived control.
No physical change, parameter search or new candidate. Prefix reconstruction and
one suffix. The intervention restores the old cell after the actual write; it
is not an erasure of the historical write ledger.
"""
import gzip,json,sys
from pathlib import Path
T=Path(__file__).resolve().parent
ROOT=Path(sys.argv[1]).resolve(); F=ROOT/'artifacts/U1_FUTURE_STATE_CLOSURE'; P=F/'coexisting_branch_condition/run200'; O=T/'run201'
sys.path.insert(0,str(F/'recursive_product_feedback'))
import run181 as r
from engineering.candidates.u1_coexisting_branch_condition import CoexistingBranchPool as Base
from asm_core._bootstrap.isa import decode_code

def snap(p,name):
 c=r.capture_checkpoint(p,run_id='201-'+name);r.gz(O/(name+'.json.gz'),r._canonical_bytes(c));return c

def run():
 spec=r.load(T/'protocol201.json');assert r.H(Path(__file__).read_bytes())==spec['runner_sha256'] and r.H((T/'evidence201.json').read_bytes())==spec['census_sha256']
 for line in (P/'SHA256SUMS').read_text().splitlines():
  h,n=line.split(None,1);p=P/n;assert r.H(p.read_bytes() if p.exists() else gzip.decompress((P/(n+'.gz')).read_bytes()))==h,n
 ev=r.load(P/'events.json.gz');census=r.load(T/'evidence201.json');w=min(census['third'],key=lambda x:x['origin_tick']);origin=w['origin_tick'];s=next(x for x in ev['selfwrites_all'] if x['tick']==origin and x['writer']==w['origin_uid'] and x['changed'] and x['band']=='program');u,a=s['writer'],s['ptr'];old,new=s['old'],s['new'];cut=origin+1;end=spec['end_exclusive'];assert [u,a,old,new,cut]==spec['intervention']
 assert end==22132 and cut==15359
 cp=r.load(P/'start.json.gz');p=r.exact(cp,r._decode(r.verify_checkpoint(cp)['pool_state']),Base);assert cp['sha256']==spec['opening'] and p._next_tick==0
 O.mkdir(exist_ok=False);first=None;diff=0;peak=0;prefix_lists=None;control_snap=None;changed_snap=None
 with gzip.open(P/'states.jsonl.gz','rt') as ref,gzip.open(O/'attempts.jsonl.gz','wt') as log,gzip.open(O/'states.jsonl.gz','wt') as states:
  for tick in range(end):
   t,control=json.loads(next(ref));assert tick==t==p._next_tick
   if tick==cut:
    # Verify the full archived historical list prefix; node row before the cut
    # has been compared on every prior tick.
    prefix_lists={k:len(v) for k,v in vars(p).items() if isinstance(v,list)}
    assert prefix_lists.keys()==ev.keys() and all(json.loads(r.enc(getattr(p,k)))==ev[k][:n] for k,n in prefix_lists.items())
    assert p.nodes[u].mem[a]==new and s in p.selfwrites_all
    base=a-a%4;assert decode_code(p.nodes[u].mem[base:base+4])==(2,4)
    control_snap=snap(p,'common');p=r.exact(control_snap,r._decode(control_snap['payload']['pool_state']),Base)
    p.nodes[u].mem[a]=old;assert decode_code(p.nodes[u].mem[base:base+4])==(0,4)
    changed_snap=snap(p,'withdrawal');p=r.exact(changed_snap,r._decode(changed_snap['payload']['pool_state']),Base)
    z=r._decode(changed_snap['payload']['nodes']);b=r._decode(control_snap['payload']['nodes'])
    # Exact nodes checked again by verifier; all other checkpoint payload fields except run ID must match.
    assert {k:v for k,v in changed_snap['payload'].items() if k not in ('nodes','run_id')}=={k:v for k,v in control_snap['payload'].items() if k not in ('nodes','run_id')}
    print('CUT',cut,'prefix records',sum(prefix_lists.values()),'common',control_snap['sha256'],flush=True)
   before=len(p.trace)+len(p.flow_events);log.write(r.enc(['attempt',tick])+'\n');p.step(tick);log.write(r.enc(['done',tick])+'\n');row=r.row(p);states.write(r.enc([tick,row])+'\n');peak=max(peak,len(p.trace)+len(p.flow_events)-before);assert max(peak,len(row))<=p.capacity
   if row!=control:
    assert tick>=cut;diff+=1
    if first is None:first=tick
   if (tick+1)%4096==0:print('DONE',tick+1,flush=True)
 assert p._next_tick==end and control_snap and changed_snap
 terminal=snap(p,'end');r.gz(O/'events.json.gz',r._canonical_bytes({k:v for k,v in vars(p).items() if isinstance(v,list)}));status=dict(steps=end,prefix_steps=cut,suffix_steps=end-cut,first_node_difference=first,different_node_ticks=diff,peak=peak,common=control_snap['sha256'],withdrawal=changed_snap['sha256'],end=terminal['sha256'],prefix_lists=prefix_lists,births=[x[:5] for x in p.events if x[0]=='BIRTH']);r.write(O/'status.json',status)
 (O/'SHA256SUMS').write_text(''.join(f'{r.H(gzip.decompress(x.read_bytes()) if x.suffix==".gz" else x.read_bytes())}  {x.name[:-3] if x.suffix==".gz" else x.name}\n' for x in sorted(O.iterdir())))
 print(r.enc(status),flush=True)
if __name__=='__main__':run()
