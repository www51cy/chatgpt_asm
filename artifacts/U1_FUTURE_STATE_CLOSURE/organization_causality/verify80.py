"""Offline independent comparison of sealed factorial outputs; no Pool.step."""
import gzip,json,hashlib,itertools
from pathlib import Path
p=Path(__file__).resolve().parent/'run80'
H=lambda b:hashlib.sha256(b).hexdigest()
for l in (p/'SHA256SUMS').read_text().splitlines():
 h,f=l.split(maxsplit=1);assert H((p/f).read_bytes())==h,f
s=json.loads((p/'summary80.json').read_text()); count=0
with (p/'attempts.jsonl').open() as f:
 for arm,lo,hi in [('prefix',4097,5568)]+[(a,5569,29507) for a in ('11','00','01','10')]:
  for t in range(lo,hi+1):
   count+=1
   assert json.loads(next(f))==dict(event='attempt',arm=arm,tick=t,n=count)
   assert json.loads(next(f))==dict(event='done',arm=arm,tick=t,n=count)
 assert json.loads(next(f))==dict(event='end',issued=count,done=count);assert not f.read()
assert count==97228==s['issued']==s['done']
assert H((p/'pre.json').read_bytes())==s['preimage_sha256']
pairs={}
for a,b in [('00','01'),('10','11'),('00','11')]:
 dif=[]
 with gzip.open(p/a/'states.jsonl.gz','rt') as x,gzip.open(p/b/'states.jsonl.gz','rt') as y:
  for i,(l,r) in enumerate(itertools.zip_longest(x,y),5569):
   assert l and r and json.loads(l)[0]==json.loads(r)[0]==i
   if l!=r:dif.append(i)
 assert i==29507
 pairs[a+'_'+b]=dict(different_rows=len(dif),first=dif[0] if dif else None,last=dif[-1] if dif else None)
old=p.parent.parent/'organization_expression/candidate'
with gzip.open(old/'states.jsonl.gz','rt') as f,gzip.open(p/'11/states.jsonl.gz','rt') as g:
 for _ in range(5569):next(f)
 for l,r in zip(f,g):assert json.loads(l)==json.loads(r)
assert s['arms']['11']['factual_checkpoint_match']
arms={}
for a in ('00','01','10','11'):
 e=json.load(gzip.open(p/a/'events.json.gz')); b=[x for x in e['events'] if x[0]=='BIRTH' and x[3]==3];assert len(b)==1
 c=[x for x in e['copy_checks'] if x['recipient']==3 and x['tick']<=b[0][1]]
 al=[x for x in e['events'] if x[0]=='ALLOC' and x[3]==3];assert len(al)==1
 arms[a]=dict(alloc=al[0],birth=b[0],checks=len(c),actual_reads=sum(x['actual_read'] for x in c),addresses=len({x['ptr'] for x in c if x['actual_read']}),blocks=len(e['blocks']),uid3_writer_checks=sum(x['writer']==3 for x in e['copy_checks']))
 assert arms[a]['actual_reads']==s['arms'][a]['uid3_actual_reads']
assert arms['00']['birth']==arms['01']['birth'] and arms['10']['birth']==arms['11']['birth']
out=dict(issued=count,done=count,preimage_sha256=s['preimage_sha256'],factual_checkpoint_match=True,pairs=pairs,arms=arms,raw_hashes_verified=True)
print(json.dumps(out,sort_keys=True,separators=(',',':')))
