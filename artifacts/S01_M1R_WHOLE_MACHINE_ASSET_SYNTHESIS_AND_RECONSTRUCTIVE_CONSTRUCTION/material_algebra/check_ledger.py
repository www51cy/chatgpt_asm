"""Local ledger verification, independent of material_kernel implementation.
No new engineering or native transitions; recompute from archived preimages.
"""
import gzip,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
r=json.loads((HERE/'material_algebra_result.json').read_text())
for name,h in r['source_sha256'].items():
    assert hashlib.sha256((HERE/name).read_bytes()).hexdigest()==h
for name,h in r['input_sha256'].items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h
p=HERE/'material_algebra_ledger.json.gz'
assert hashlib.sha256(p.read_bytes()).hexdigest()==r['ledger_sha256']
with gzip.open(p,'rt') as f:ledger=json.load(f)
def decode(z):return None if 3 in z else sum(v*3**i for i,v in enumerate(z))
def check(row,c):
    w,n,limit=(c[q] for q in ('width','fields','credit'))
    x,y=row['before'],row['after']
    assert len(x)==len(y)==w*n and set(x+y)<={0,1,2,3}
    fields=[decode(x[i:i+w]) for i in range(0,len(x),w)]
    writes={};offers=[];reject=[];cost=n*w
    for start in range(0,n,5):
        word=fields[start:start+5]
        if None in word:reject.append([start,'hole']);continue
        o,a,b,m,d=word
        if o not in (0,1,2) or any(k<0 or k>=n for k in (a,b,m,d)):
            reject.append([start,'decode']);continue
        args=[a,m] if o==0 else [a,b,m]
        cost+=len(args)*w
        if any(fields[z] is None for z in args) or fields[m]==0:
            reject.append([start,'operand_or_modulus']);continue
        cost+=4*w+2
        if o==0:computed=fields[a]
        elif o==1:computed=fields[a]+fields[b]
        else:computed=fields[a]-fields[b]
        v=computed%fields[m]
        offers.append(dict(window=start,word=word,reads=[[k,fields[k]] for k in args],write=[d,v],old=fields[d]))
        writes.setdefault(d,set()).add(v)
    cost+=len(writes)*w
    conflicts={str(d):sorted(v) for d,v in writes.items() if len(v)>1}
    status='CONFLICT' if conflicts else 'CREDIT' if cost>limit else 'COMMIT'
    # Reference gives conflict precedence even if over credit.
    assert row['event']==dict(status=status,cost=cost,proposed=offers,accepted=offers if status=='COMMIT' else [],conflicts=conflicts,rejections=reject)
    expect=x.copy()
    if status=='COMMIT':
        for d,vs in writes.items():
            v=next(iter(vs))
            expect[d*w:(d+1)*w]=[v//3**j%3 for j in range(w)]
    assert y==expect
for row in ledger['arithmetic']:check(row,r['arithmetic_config'])
assert [{k:v for k,v in a.items() if k!='steps'} for a in ledger['composition']]==r['results']
for arm in ledger['composition']:
    for i,s in enumerate(arm['steps']):
        if i:assert s['before']==arm['steps'][i-1]['after']
        check(s,r['config'])
assert len(ledger['arithmetic'])==97 and sum(len(a['steps']) for a in ledger['composition'])==48
for i in range(0,len(ledger['composition']),4):
    a,b,c,d=ledger['composition'][i:i+4]
    assert [z['pair'] for z in (a,b,c,d)]==[a['pair']]*4
    assert [z['arm'] for z in (a,b,c,d)]==['actual','replace_product','remove_old_rule','remove_new_rule']
    w=r['config']['width']
    for z,k in ((b,26),(c,0),(d,5)):
        changes=[i for i,(u,v) in enumerate(zip(a['steps'][0]['before'],z['steps'][0]['before'],strict=True)) if u!=v]
        assert changes and all(k*w<=i<(k+1)*w for i in changes)
    assert [a['output'],b['output'],c['output'],d['output']]==[1,2,None,None]
print('PASS: 145 event/pre/post reconstructions; 4 paired values and 8 knockout arms; 0 new machine calls')
