"""Export or independently read back the engineering evidence. No engine calls."""
import gzip,hashlib,json,sqlite3,sys
from pathlib import Path
repo=Path(__file__).resolve().parents[2]
def H(b): return hashlib.sha256(b).hexdigest()
def J(x): return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
assert __debug__
dst=Path(sys.argv[1])
if len(sys.argv)==3:
    base=Path(sys.argv[2])
    def write(n,b): (dst/(n+'.gz')).write_bytes(gzip.compress(b,mtime=0))
    (dst/'result.json').write_bytes((base/'result.json').read_bytes())
    write('ledger.db',(base/'authority/ledger.db').read_bytes())
    for d in ['obs','alternate']:
        write(d+'.jsonl',b''.join(p.read_bytes()+b'\n' for p in sorted((base/'writer'/d).glob('*.unit'))))
def read(n): return gzip.decompress((dst/(n+'.gz')).read_bytes())
result=json.loads((dst/'result.json').read_bytes())
db=sqlite3.connect(':memory:')
db.deserialize(read('ledger.db'))
q=db.execute
assert q('pragma integrity_check').fetchone()==('ok',)
k,u,a,v=q('select * from runs').fetchone()
assert (u,a,v)==(1217,1217,2438)
data=gzip.decompress((repo/'design/d04_word_dense.jsonl.gz').read_bytes())
assert H(data)==result['input']=='a8c82d1cf2611abce8f5bd1bc303a385e7a9d7365c39ec0b161a6edd6c551af6'
rows=data.splitlines(True)
spec=H(b'dense-word/required/original-events+receipt/v1/all')
root=H(rows[0][:-1])
assert json.loads(k)==dict(epoch=result['epoch'],root=root,identity=json.loads(rows[0])['identity'],spec=spec)
parts=read('obs.jsonl').splitlines()
assert len(parts)==u
before=prev=root
for i,b in enumerate(rows[1:],1):
    x=json.loads(b)
    assert x['index']==i and x['before']==before and x['prev']==prev
    prev=H(b)
    before=H(J(x['state']))
    assert before==x['after']
    assert q('select h,b,z from units where i=?',(i,)).fetchone()==(prev,x['before'],before)
    part=parts[i-1]
    assert json.loads(part)==dict(spec=spec,part='all',source='ORIGINAL_UNIT',index=i,
                                  unit=prev,receipt=x['receipt'],events=x['events'])
    assert q('select h,unit from obs where i=?',(i,)).fetchone()==(H(part),prev)
last=0
mh=root
for m in result['manifests']:
    assert m['first']==last+1 and m['previousSegment']==mh
    body=b''.join(rows[last+1:m['last']+1])
    last=m['last']
    mh=H(J(m))
    assert m['sha256']==H(body) and m['bytes']==len(body)
    assert q('select m,h from archives where i=?',(last,)).fetchone()==(J(m),mh)
assert last==a
seen=set()
for op,rid,h,b in q('select * from requests'):
    r=json.loads(b)
    assert h==r['request']
    t=r['token']
    assert t['unit']==q('select h from units where i=?',(t['u'],)).fetchone()[0]
    assert t['archive']==q('select h from archives where i=?',(t['a'],)).fetchone()[0]
    assert t['v'] not in seen
    seen.add(t['v'])
assert seen==set(range(1,v+1))
other=read('alternate.jsonl')[:-1]
assert H(parts[-1])!=H(other)
assert list(q('select * from conflicts'))==[(u,H(parts[-1]),H(other),'alternate',v)]
print('OK',u,'units and observations,',len(seen),'revisions,',last,'archived, conflict locked')
