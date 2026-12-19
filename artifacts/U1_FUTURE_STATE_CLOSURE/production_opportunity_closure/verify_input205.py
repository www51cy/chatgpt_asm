"""Verify archived §204 prefix and exact real checkpoints without stepping."""
import ast, gzip, hashlib, json, sys
from pathlib import Path
R=Path(sys.argv[1]); T=R/'artifacts/U1_FUTURE_STATE_CLOSURE/native_generator_product_reception'; D=T/'run204'
def H(b):return hashlib.sha256(b).hexdigest()
for base in (D,D/'interrupted'):
    for line in (base/'SHA256SUMS').read_text().splitlines():
        h,n=line.split(None,1); q=base/n; b=q.read_bytes() if q.exists() else gzip.decompress((base/(n+'.gz')).read_bytes()); assert H(b)==h,n
for n,expected in [('states.jsonl.gz',28672),('attempts.jsonl.gz',57344)]:
    with gzip.open(D/'confirmed'/n,'rb') as a,gzip.open(D/'interrupted'/(n+'.partial'),'rb') as b:
        count=0
        for l in a: assert l==next(b); count+=1
    assert count==expected
# Reuse original exact restore and matrix non-interference routine; do not invoke its CLI.
p=T/'study204.py'; pr=json.loads((T/'protocol204.json').read_text()); assert H(p.read_bytes())==pr['source_sha256']
a=ast.parse(p.read_text()); a.body=[x for x in a.body if isinstance(x,(ast.Import,ast.ImportFrom)) or isinstance(x,ast.FunctionDef) and x.name=='exact']; d={};exec(compile(a,str(p),'exec'),d)
cp={n:json.load(gzip.open(D/f'{n}.json.gz','rt')) for n in ('common','batch')}
for n,c in cp.items():
    m=d['exact'](c); assert m._next_tick==32625; print(n,c['sha256'],'exact restoration and matrix non-interference PASS')
    if n=='common': natural=m
    else: batch=m
assert {k:v for k,v in cp['common']['payload'].items() if k not in ('nodes','run_id')}=={k:v for k,v in cp['batch']['payload'].items() if k not in ('nodes','run_id')}
assert set(natural.nodes)==set(batch.nodes)
for uid in natural.nodes:
    a,b=natural.nodes[uid],batch.nodes[uid]
    assert [getattr(a,k) for k in ('uid','parent','gen','born','live','pc','ptr','reg','child','halt','fault')]==[getattr(b,k) for k in ('uid','parent','gen','born','live','pc','ptr','reg','child','halt','fault')]
    assert [i for i,(x,y) in enumerate(zip(a.mem,b.mem)) if x!=y]==(pr['addresses'] if uid==11 else [])
    if uid==11:assert all(a.mem[i]==2 and b.mem[i]==1 for i in pr['addresses'])
print('5 logical original hashes, 2 truncated byte hashes, exact corroborated prefixes and 29-cell edit PASS; zero machine steps')
