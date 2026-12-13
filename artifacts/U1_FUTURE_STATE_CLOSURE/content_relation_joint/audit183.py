"""Zero-step verification of preserved four-arm run; no independent D claim."""
from run183 import *
from checkpoint import _decode,_canonical_bytes
from collections import Counter
c=load(O/'common/end.json.gz');s=_decode(verify_checkpoint(c)['pool_state']);p=exact(c,s,ProductFeedbackConsumerPool);offsets={k:len(v) for k,v in vars(p).items() if isinstance(v,list)}
old=load(P/'events.json.gz');assert all(enc(getattr(p,k))==enc(old[k][:n]) for k,n in offsets.items());assert sum(offsets.values())==85016

def verify_rows(d,a,b,match=False):
    with gzip.open(d/'attempts.jsonl.gz','rt') as f,gzip.open(d/'states.jsonl.gz','rt') as g:
        for t in range(a,b):
            assert json.loads(next(f))==['attempt',t] and json.loads(next(f))==['done',t]
            r=json.loads(next(g));assert r[0]==t
            if match:assert r==ref[t]
        assert not f.read() and not g.read()
    return r[1]
ref={}
with gzip.open(P/'states.jsonl.gz','rt') as f:
    for l in f:
        t,r=json.loads(l)
        if S['source_prefix']<=t<S['end_exclusive']:ref[t]=[t,r]
assert verify_rows(O/'common',S['source_prefix'],S['cut'],True)==row(p)
prefix=load(O/'common/start.json.gz');exact(prefix,s,ProductFeedbackConsumerPool)
results={};mat=[];csvrows=[]
for a in S['arms']:
    d=O/a;st=load(d/'start.json.gz');en=load(d/'end.json.gz');q=exact(st,s,ProductFeedbackConsumerPool);z=exact(en,s,ProductFeedbackConsumerPool)
    expected=row(p)
    if a[1]=='0':next(r for r in expected if r[0]==12)[3][85]=2
    assert row(q)==expected and st['payload']['rng_state']==c['payload']['rng_state']
    cs=_decode(c['payload']['pool_state']);ss=_decode(st['payload']['pool_state'])
    if a[0]=='0':del cs['delivery_stride'][12]
    assert ss==cs
    assert verify_rows(d,S['cut'],S['end_exclusive'],a=='11')==row(z)
    e=load(d/'events.json.gz');assert all(enc(getattr(z,k)[n:])==enc(e[k]) for k,n in offsets.items())
    if a=='11':assert _canonical_bytes(en)==_canonical_bytes(load(P/'end.json.gz')) and all(enc(v)==enc(old[k][offsets[k]:]) for k,v in e.items())
    advances=[x for x in e['delivery_events'] if x['kind']=='advance'];births=[x[:5] for x in e['events'] if x[0]=='BIRTH'];writes=[x for x in e['trace'] if x['uid']==12 and x['op']==2 and x['arg']==0 and x['child']==13]
    by=Counter(x['pair'][0] for x in advances);u=next(n for n in z.nodes.values() if n.uid==13)
    first13=next((x for x in advances if x['pair']==[13,14]),None)
    results[a]=dict(births=births,coverage13=sum(x is not None for x in u.mem),writes12=len(writes),distinct_write_addresses12=len({x['ptr'] for x in writes}),advances12=by[12],advances13=by[13],grants=[x for x in e['delivery_events'] if x['kind']=='grant'],first13=first13,first12=next((x for x in advances if x['pair']==[12,13]),None),uid12_first_read9=next((x for x in e['trace'] if x['uid']==12 and x['pc']==9),None),allocs=[x for x in e['events'] if x[0]=='ALLOC'])
    if a=='11':
        assert len({x['address'] for x in advances if x['pair']==[12,13]})==92
        assert all(x['stride']==31 for x in advances if x['pair']==[13,14])
    for x in advances:csvrows.append(dict(arm=a,tick=x['tick'],parent=x['pair'][0],child=x['pair'][1],address=x['address'],stride=x['stride'],source_tick=x['source']['tick'],source_pc=x['source']['pc'],value=x['source']['value']))
    mat.append(dict(arm=a,nodes=row(z)))
    print(a,results[a],flush=True)
write(T/'evidence183.json',dict(protocol=S,prefix_entries=sum(offsets.values()),attempt_done_rows=2*S['budget'],checkpoint_restore='PASS',matrix_noninterference='PASS',keep_full_terminal_and_all_ledgers='PASS',arms=results,coverage_interaction=results['11']['coverage13']-results['10']['coverage13']-results['01']['coverage13']+results['00']['coverage13']))
write(T/'matrix183.json',mat)
with (T/'delivery183.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(csvrows[0]));w.writeheader();w.writerows(csvrows)
with (O/'SHA256SUMS').open('w') as f:
    for q in sorted(O.rglob('*')):
        if q.is_file() and q.name!='SHA256SUMS':
            name=str(q.relative_to(O));b=q.read_bytes();f.write(H(gzip.decompress(b) if name.endswith('.gz') else b)+'  '+name.removesuffix('.gz')+'\n')
