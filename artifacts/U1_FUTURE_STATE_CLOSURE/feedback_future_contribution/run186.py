"""One fixed matched-history experiment; withdraw only an existing product record."""
import sys, gzip, json, csv
from pathlib import Path
T=Path(__file__).resolve().parent
sys.path.insert(0,str(T.parent/'recursive_product_feedback'))
from run181 import exact,row,enc,H,load,gz,write,RAW
from checkpoint import _decode,_canonical_bytes,capture_checkpoint,verify_checkpoint
from engineering.candidates.u1_product_feedback_consumer import ProductFeedbackConsumerPool as C
O=T/'run186'; P=T/'protocol186.json'; END=68488; START=67797
CUTS=(67824,67978,67985)

def prepare():
    for l in (RAW/'SHA256SUMS').read_text().splitlines():
        h,n=l.split(None,1); q=RAW/n; assert H(q.read_bytes() if q.exists() else gzip.decompress((RAW/(n+'.gz')).read_bytes()))==h,n
    cp=load(T/'input_67797.json.gz'); s=_decode(verify_checkpoint(cp)['pool_state']); p=exact(cp,s,C); assert p._next_tick==START
    old=load(RAW/'events.json.gz'); assert all(enc(v)==enc(old[k][:len(v)]) for k,v in vars(p).items() if isinstance(v,list))
    captures=[x for x in old['feedback_events'] if x['kind']=='capture' and x['tick'] in CUTS]; assert len(captures)==3 and [x['value'] for x in captures]==[0,2,1]
    assert [x['source']['feedback_product']['product']['tick'] for x in old['delivery_address_events'] if 'feedback_product' in x['source']]==[67978,67985]
    spec=dict(input_commit='c04b77e3b2502f719af3ccc13a8a0e2965f41e3f',physics='unchanged ProductFeedbackConsumerPool',start=START,end=END,cuts=list(CUTS),budget=END-START+sum(END-c-1 for c in CUTS),prefix_sha=cp['sha256'],input_sha256=H((T/'input_67797.json.gz').read_bytes()),runner=H(Path(__file__).read_bytes()),intervention='once delete only resident feedback_products entry of witnessed capture; keep child material, all other state, RNG and physics; no ongoing inhibition',primary='subsequent token timing/address, actual NEXT/carry, downstream feedback, terminal material, births; separate source metadata from functional output',boundary='manager-selected two actual composite-fed token sources and zero operand control; finite conditional necessity, not formation experiment or new candidate')
    assert not P.exists();write(P,spec);print(enc(spec),flush=True)

def run(arm):
    spec=load(P);assert H(Path(__file__).read_bytes())==spec['runner']; O.mkdir(exist_ok=True)
    initial=load(T/'input_67797.json.gz');s=_decode(verify_checkpoint(initial)['pool_state']); old=load(RAW/'events.json.gz'); ref={}
    with gzip.open(RAW/'states.jsonl.gz','rt') as f:
        for l in f:
            t,r=json.loads(l)
            if START<=t<END:ref[t]=r
    cut=None if arm=='keep' else int(arm); a=START if cut is None else cut+1
    cp=initial if cut is None else load(O/'keep'/f'cut{cut}.json.gz');p=exact(cp,s,C);assert p._next_tick==a
    if cut is not None:
        assert load(O/'keep/status.json')['parity']=='PASS'
        pair,product=next(iter(p.feedback_products.items()));assert len(p.feedback_products)==1 and product['tick']==cut and p.nodes[pair[1]].mem[product['address']]==product['value']; del p.feedback_products[pair]
    d=O/arm;d.mkdir(exist_ok=False);st=capture_checkpoint(p,run_id='186-'+arm);gz(d/'start.json.gz',_canonical_bytes(st));exact(st,s,C)
    if cut is not None:
        x=_decode(cp['payload']['pool_state']);y=_decode(st['payload']['pool_state']);assert x.pop('feedback_products')=={pair:product} and y.pop('feedback_products')=={} and x==y and cp['payload']['nodes']==st['payload']['nodes'] and cp['payload']['rng_state']==st['payload']['rng_state']
    peak=0;diff=0;first=None
    with gzip.open(d/'attempts.jsonl.gz','wt') as log,gzip.open(d/'states.jsonl.gz','wt') as f:
        for t in range(a,END):
            n=len(p.trace)+len(p.flow_events);log.write(enc(['attempt',t])+'\n');p.step(t);log.write(enc(['done',t])+'\n');r=row(p);f.write(enc([t,r])+'\n');peak=max(peak,len(p.trace)+len(p.flow_events)-n);assert peak<=p.capacity and len(p.nodes)<=p.capacity
            if r!=ref[t]:
                diff+=1
                if first is None:first=t
            if cut is None:
                assert r==ref[t]
                if t in CUTS:
                    assert len(p.feedback_products)==1 and next(iter(p.feedback_products.values()))['tick']==t
                    q=capture_checkpoint(p,run_id=f'186-cut{t}');gz(d/f'cut{t}.json.gz',_canonical_bytes(q))
    end=capture_checkpoint(p,run_id='180-terminal' if cut is None else '186-end-'+arm);gz(d/'end.json.gz',_canonical_bytes(end));exact(end,s,C);ev={k:v for k,v in vars(p).items() if isinstance(v,list)};gz(d/'events.json.gz',_canonical_bytes(ev))
    if cut is None:assert _canonical_bytes(end)==_canonical_bytes(load(RAW/'end.json.gz')) and enc(ev)==enc(old)
    status=dict(arm=arm,start=a,end=END,steps=END-a,peak=peak,different_node_ticks=diff,first_difference=first,parity='PASS' if cut is None else None);write(d/'status.json',status);print(enc(status),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare()
    else:run(sys.argv[1])
