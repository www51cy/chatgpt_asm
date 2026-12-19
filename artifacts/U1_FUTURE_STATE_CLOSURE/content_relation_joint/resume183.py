"""Resume fixed protocol183 without reexecuting common prefix or completed arms."""
from run183 import *
from checkpoint import _decode,_canonical_bytes
import time
arm=sys.argv[1];assert arm in S['arms'];d=O/arm
c=load(O/'common/end.json.gz');s=_decode(verify_checkpoint(c)['pool_state']);p=exact(c,s,ProductFeedbackConsumerPool)
assert p._next_tick==S['cut'];offsets={k:len(v) for k,v in vars(p).items() if isinstance(v,list)}
expected=row(p)
if arm[0]=='0':del p.delivery_stride[12]
if arm[1]=='0':p.nodes[12].mem[85]=2;next(r for r in expected if r[0]==12)[3][85]=2
assert row(p)==expected
st=capture_checkpoint(p,run_id='183-'+arm)
if d.exists():
    assert sorted(x.name for x in d.iterdir())==['start.json.gz'];assert _canonical_bytes(st)==_canonical_bytes(load(d/'start.json.gz'))
else:d.mkdir();gz(d/'start.json.gz',_canonical_bytes(st))
assert st['payload']['rng_state']==c['payload']['rng_state']
# Compare all other encoded fields without a second full decoded checkpoint copy.
items=dict(c['payload']['pool_state']['items']);startitems=dict(st['payload']['pool_state']['items']);assert items.keys()==startitems.keys()
for k,v in items.items():
    if k=='delivery_stride' and arm[0]=='0':
        assert _decode(startitems[k])=={u:z for u,z in _decode(v).items() if u!=12}
    else:assert v==startitems[k],k
ref={}
with gzip.open(P/'states.jsonl.gz','rt') as f:
    for l in f:
        t,r=json.loads(l)
        if S['cut']<=t<S['end_exclusive']:ref[t]=r
print('start',arm,st['sha256'],flush=True)
first,peak=attempts_and_rows(p,S['cut'],S['end_exclusive'],d,ref,arm=='11')
end=capture_checkpoint(p,run_id='180-terminal' if arm=='11' else '183-end-'+arm);gz(d/'end.json.gz',_canonical_bytes(end));ev={k:getattr(p,k)[n:] for k,n in offsets.items()};gz(d/'events.json.gz',_canonical_bytes(ev))
if arm=='11':
    assert _canonical_bytes(end)==_canonical_bytes(load(P/'end.json.gz'));old=load(P/'events.json.gz');assert all(enc(v)==enc(old[k][offsets[k]:]) for k,v in ev.items())
status=dict(arm=arm,steps=S['end_exclusive']-S['cut'],first=first,peak=peak,births=[x[:5] for x in ev['events'] if x[0]=='BIRTH'],grants=[x for x in ev['delivery_events'] if x['kind']=='grant'],advances={str(uid):sum(x['kind']=='advance' and x['pair'][0]==uid for x in ev['delivery_events']) for uid in (12,13)},nodes=[dict(uid=n.uid,live=n.live,coverage=sum(x is not None for x in n.mem)) for _,n in sorted(p.nodes.items())]);write(d/'status.json',status);print(enc(status),flush=True)
