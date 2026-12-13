"""One fixed original opening, no interventions or result-dependent retries."""
import gzip,json,sys,time
from pathlib import Path
from itertools import islice
T=Path(__file__).resolve().parent; ROOT=T.parents[2]; F=T.parent
sys.path.insert(0,str(F/'recursive_product_feedback'))
import run181 as r
from engineering.candidates.u1_content_condition_language import ContentConditionLanguagePool as C
from engineering.candidates.u1_descendant_material_comparison import DescendantComparisonPool as C195
A=F/'descendant_material_comparison/run195'; B=F/'environment_certificate_causal/run191'; O=T/'run198'

def checkraw(path,selected=None):
    n=0
    for line in (path/'SHA256SUMS').read_text().splitlines():
        h,name=line.split(None,1)
        if selected is not None and name not in selected:continue
        p=path/name; data=p.read_bytes() if p.exists() else gzip.decompress((path/(name+'.gz')).read_bytes())
        assert r.H(data)==h,name;n+=1
    return n

def start():
    assert checkraw(A,{'start.json.gz','states.jsonl.gz'})==2
    assert checkraw(B)==10
    cp=r.load(A/'start.json.gz'); s=r._decode(r.verify_checkpoint(cp)['pool_state']); p=r.exact(cp,s,C195)
    ref=r.load(B/'start.json.gz'); tape=r._decode(r.verify_checkpoint(ref)['pool_state'])['_input_tape']
    assert p._next_tick==0 and p.input_tape==tape and len(tape)==68488
    for k in ('comparison_right','comparison_product','comparison_witness','comparison_events'):
        assert not getattr(p,k);delattr(p,k);del s[k]
    p.__class__=C;p.condition_pending={};p.condition_events=[];s.update(condition_pending={},condition_events=[])
    new=r.capture_checkpoint(p,run_id='198-opening');assert r._decode(new['payload']['pool_state'])==s
    for k in ('nodes','rng_state','next_tick','input_tape_sha256'):assert cp['payload'][k]==new['payload'][k]
    return r.exact(new,s,C),new

def refs():
    with gzip.open(A/'states.jsonl.gz','rt') as f:yield from islice(f,57344)
    for i in range(2):
        with gzip.open(B/f'seg{i:02d}/states.jsonl.gz','rt') as f:yield from f

def run():
    spec=r.load(T/'protocol198.json');assert spec['runner_sha256']==r.H(Path(__file__).read_bytes())
    assert spec['source_sha256']==r.H((ROOT/'engineering/candidates/u1_content_condition_language.py').read_bytes())
    assert spec['input_evidence197']==r.H((F/'inherited_condition_formation/verified197.json').read_bytes())
    p,cp=start();assert cp['sha256']==spec['opening'] and p.input_tape_sha256==spec['tape'];O.mkdir()
    r.gz(O/'start.json.gz',r._canonical_bytes(cp));first=None;diff=0;peak=0;done=0;tm=time.monotonic()
    with gzip.open(O/'attempts.jsonl.gz','wt') as log,gzip.open(O/'states.jsonl.gz','wt') as states:
        for tick,line in enumerate(refs()):
            t,old=json.loads(line);assert t==tick==p._next_tick and tick<68488
            count=len(p.trace)+len(p.flow_events);log.write(r.enc(['attempt',tick])+'\n');p.step(tick);done+=1;log.write(r.enc(['done',tick])+'\n')
            now=r.row(p);states.write(r.enc([tick,now])+'\n');peak=max(peak,len(p.trace)+len(p.flow_events)-count)
            assert max(peak,len(now))<=p.capacity and not p.condition_pending
            if now!=old:
                diff+=1
                if first is None:first=tick
            if done%8192==0:
                print(r.enc(dict(done=done,first=first,condition_writes=len(p.condition_events),seconds=round(time.monotonic()-tm,2))),flush=True)
    assert done==p._next_tick==68488
    end=r.capture_checkpoint(p,run_id='198-terminal');r.exact(end,r._decode(end['payload']['pool_state']),C);r.gz(O/'end.json.gz',r._canonical_bytes(end))
    ev={k:v for k,v in vars(p).items() if isinstance(v,list)};r.gz(O/'events.json.gz',r._canonical_bytes(ev))
    status=dict(steps=done,peak=peak,first=first,different_node_ticks=diff,condition_writes=len(p.condition_events),births=[x[:5] for x in p.events if x[0]=='BIRTH'],start=cp['sha256'],end=end['sha256'],tape=p.input_tape_sha256,mro=end['payload']['pool_mro'],seconds=round(time.monotonic()-tm,3))
    r.write(O/'status.json',status)
    (O/'SHA256SUMS').write_text(''.join(f'{r.H(gzip.decompress(x.read_bytes()) if x.suffix==".gz" else x.read_bytes())}  {x.name[:-3] if x.suffix==".gz" else x.name}\n' for x in sorted(O.iterdir())))
    print(r.enc(status),flush=True)
if __name__=='__main__':run()
