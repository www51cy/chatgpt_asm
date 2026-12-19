"""Matched two-factor test of a regenerated delivery relation and formed content."""
import sys,json,gzip,csv,hashlib
from pathlib import Path
T=Path(__file__).resolve().parent
sys.path.insert(0,str(T.parent/'recursive_product_feedback'))
from run181 import exact,row,enc,H,load,gz,write
from checkpoint import _decode,_canonical_bytes,capture_checkpoint,verify_checkpoint
from engineering.candidates.u1_productive_contribution_carry import ProductiveContributionCarryPool
from engineering.candidates.u1_product_feedback_consumer import ProductFeedbackConsumerPool
from asm_core._bootstrap.isa import decode_instruction
P=T.parent/'product_feedback_consumer'/'run180'; O=T/'run183'; S=load(T/'protocol183.json')
assert S['budget']==S['cut']-S['source_prefix']+len(S['arms'])*(S['end_exclusive']-S['cut'])

def attempts_and_rows(p,a,b,d,ref,match):
    first=None;peak=0
    with gzip.open(d/'attempts.jsonl.gz','wt') as log,gzip.open(d/'states.jsonl.gz','wt') as f:
        for t in range(a,b):
            n=len(p.trace)+len(p.flow_events);log.write(enc(['attempt',t])+'\n');p.step(t);log.write(enc(['done',t])+'\n');r=row(p);f.write(enc([t,r])+'\n')
            peak=max(peak,len(p.trace)+len(p.flow_events)-n);assert peak<=p.capacity and len(p.nodes)<=p.capacity
            if r!=ref[t] and first is None:first=t
            if match:assert r==ref[t],t
    return first,peak

def main():
    assert H(gzip.decompress((T/'prefix_57344.json.gz').read_bytes()))=='2f49652d4bc7ce5f1cac512f005a851061dc55917714f44cb80b77a8fcb0a977'
    for l in (P/'SHA256SUMS').read_text().splitlines():
        h,n=l.split(None,1); q=P/n;assert H(q.read_bytes() if q.exists() else gzip.decompress((P/(n+'.gz')).read_bytes()))==h,n
    old=load(P/'events.json.gz');cp=load(T/'prefix_57344.json.gz');s=_decode(verify_checkpoint(cp)['pool_state']);assert cp['payload']['next_tick']==S['source_prefix'];p=exact(cp,s,ProductiveContributionCarryPool)
    for k,v in vars(p).items():
        if isinstance(v,list):assert enc(v)==enc(old[k][:len(v)]),k
    p.__class__=ProductFeedbackConsumerPool;p.feedback_pending={};p.feedback_products={};p.feedback_events=[]
    ref={}
    with gzip.open(P/'states.jsonl.gz','rt') as f:
        for l in f:
            t,r=json.loads(l)
            if S['source_prefix']-1<=t<S['end_exclusive']:ref[t]=r
    assert row(p)==ref[S['source_prefix']-1];O.mkdir(exist_ok=False);d=O/'common';d.mkdir()
    start=capture_checkpoint(p,run_id='183-prefix');exact(start,s,ProductFeedbackConsumerPool);gz(d/'start.json.gz',_canonical_bytes(start))
    _,peak=attempts_and_rows(p,S['source_prefix'],S['cut'],d,ref,True)
    c=capture_checkpoint(p,run_id='183-common');exact(c,s,ProductFeedbackConsumerPool);gz(d/'end.json.gz',_canonical_bytes(c));offsets={k:len(v) for k,v in vars(p).items() if isinstance(v,list)}
    for k,n in offsets.items():assert enc(getattr(p,k))==enc(old[k][:n]),k
    assert p.delivery_stride[12]==85 and p.nodes[12].mem[85]==1 and p.nodes[12].child==-1
    grant=next(x for x in p.delivery_events if x['kind']=='grant' and x['uid']==12);assert grant['tick']==54912 and grant['stride']==85
    gate=next(x for x in p.generic_writes if x['uid']==12 and x['tick']==63482 and x['address']==85);assert (gate['old'],gate['new'])==(2,1)
    a=p.nodes[12].mem.copy();b=a.copy();b[85]=2
    word=[decode_instruction(b,9),decode_instruction(a,9)];assert word[0][0]!=word[1][0] and word[1][0]==1
    info=dict(common_sha=c['sha256'],prefix_entries=sum(offsets.values()),prefix_lists=len(offsets),peak=peak,grant=grant,gate=gate,decoded=word)
    write(d/'status.json',info);print(enc(info),flush=True)
    for arm in S['arms']:
        d=O/arm;d.mkdir();p=exact(c,s,ProductFeedbackConsumerPool)
        if arm[0]=='0':del p.delivery_stride[12]
        if arm[1]=='0':p.nodes[12].mem[85]=2
        st=capture_checkpoint(p,run_id='183-'+arm);exact(st,s,ProductFeedbackConsumerPool);gz(d/'start.json.gz',_canonical_bytes(st));assert st['payload']['rng_state']==c['payload']['rng_state']
        cs=_decode(c['payload']['pool_state']);ss=_decode(st['payload']['pool_state']);
        if arm[0]=='0':del cs['delivery_stride'][12]
        assert ss==cs
        expected=row(exact(c,s,ProductFeedbackConsumerPool))
        if arm[1]=='0':next(r for r in expected if r[0]==12)[3][85]=2
        assert row(p)==expected
        first,peak=attempts_and_rows(p,S['cut'],S['end_exclusive'],d,ref,arm=='11')
        end=capture_checkpoint(p,run_id='180-terminal' if arm=='11' else '183-end-'+arm);exact(end,s,ProductFeedbackConsumerPool);gz(d/'end.json.gz',_canonical_bytes(end))
        ev={k:getattr(p,k)[n:] for k,n in offsets.items()};gz(d/'events.json.gz',_canonical_bytes(ev))
        if arm=='11':
            assert _canonical_bytes(end)==_canonical_bytes(load(P/'end.json.gz'))
            assert all(enc(v)==enc(old[k][offsets[k]:]) for k,v in ev.items())
        status=dict(arm=arm,steps=S['end_exclusive']-S['cut'],first=first,peak=peak,births=[x[:5] for x in ev['events'] if x[0]=='BIRTH'],grants=[x for x in ev['delivery_events'] if x['kind']=='grant'],advances={str(uid):sum(x['kind']=='advance' and x['pair'][0]==uid for x in ev['delivery_events']) for uid in (12,13)},nodes=[dict(uid=n.uid,live=n.live,coverage=sum(x is not None for x in n.mem)) for _,n in sorted(p.nodes.items())])
        write(d/'status.json',status);print(enc(status),flush=True)
    names=[]
    for f in sorted(O.rglob('*')):
        if f.is_file():
            rel=str(f.relative_to(O));data=f.read_bytes()
            if rel.endswith('.gz'):rel=rel[:-3];data=gzip.decompress(data)
            names.append(f'{H(data)}  {rel}\n')
    (O/'SHA256SUMS').write_text(''.join(names))
if __name__=='__main__':main()
