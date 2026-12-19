"""Index/transport only. Reframe fixture records at last 136 indices; no physical clock claim."""
from ledger import *
from collections import deque
root=json.loads(Path('fixture.json').read_bytes())
rows=deque(gzip.open('verified.jsonl.gz'),maxlen=N%B+1)
first=rows.popleft()
a=dict(index=N-len(rows),digest=H(first),state=json.loads(first)['after'],manifest=H(b'fixture-offset-test'))
s=Segment(root,a,65536)
data=[]
for b in rows:
    x=json.loads(b);x.update(index=s.head['index']+1,prev=s.head['digest'])
    b=J(x)+b'\n';s.add(b);data.append(b)
m,z=s.finish();assert z['index']==N and m['first']==N-135
with tempfile.TemporaryDirectory() as d:
    for _ in range(2):assert publish(Path(d),root,a,65536,m,data)==z
    end,last=ns['read_segment'](Path(d),root,a,65536,m)[:2]
    assert end==z and last==json.loads(rows[-1])['state']
    Path('offset.jsonl.gz').write_bytes(paths(Path(d),m)[0].read_bytes())
print(json.dumps(dict(transport_only=True,anchor=a,manifest=m,end=z),indent=2))
