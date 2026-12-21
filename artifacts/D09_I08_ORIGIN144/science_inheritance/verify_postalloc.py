"""Finite witness of execution revival without productive continuation.
Inputs are accepted W11 science JSON, exact manifest and original segment objects.
No machine import or transition execution."""
import argparse,base64,collections,csv,gzip,hashlib,json
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda v:json.dumps(v,ensure_ascii=False,separators=(',',':')).encode()
p=argparse.ArgumentParser()
p.add_argument('--manifest',type=Path,required=True);p.add_argument('--science',type=Path,required=True);p.add_argument('--segments',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
a=p.parse_args()
raw=a.manifest.read_bytes();m=json.loads(raw);s=json.loads(a.science.read_bytes())
assert H(raw)==s['manifest']=='75a658eb35a314df9175b7e6c476654751ea4924b9f876efc8412f21358132d9'
assert s['rawSHA']==m['proof']['rawSHA']
lineage={tuple(x['handle']):x for x in s['lineage']}
ch=lineage[0,2];assert ch['alloc']==695060 and ch['release']==718123 and not ch['fill'] and ch['seal'] is None
fetch=[f for f in s['postbirthFetches'] if f['unit']>ch['alloc']]
assert len(fetch)==15 and all(f['unit']<ch['release'] and f['handle']==[1,1] and f['pc']==6 and f['word']==[1,2,1,2] and f['result']=='halt' for f in fetch)
R={};sources=[]
required=set()
for u in [ch['alloc']]+[f['unit'] for f in fetch]:
 for i in range(u-5,u+1):
  b=((i-1)//272)*272+1;required.add(f'store/writer/segments/{b:012d}-{b+271:012d}.jsonl.gz')
files={f['path']:f for f in m['files']}
def state(r):
 st=r['state'];b=base64.b64decode(st['image'],validate=True)
 assert len(b)==2079 and H(b)==st['digest'] and H(J(st))==r['after']
 assert st['identity']==m['proof']['seal']['state']['identity'] and b[:64].hex()=='c21372a96d111d01d169c5c4db7f62de46b9aa43527e1508687fcf2e996815f7'+st['identity']['tape']
 bus=int.from_bytes(b[64:543],'little')
 def field(j,k,w):return (bus>>(2665+387*j+k))&((1<<w)-1)
 return [dict(epoch=field(j,0,32),status=field(j,32,2),cells=[field(j,34+2*k,2) for k in range(92)],pc=field(j,218,4),parent=field(j,240,41),child=field(j,281,41)) for j in range(3)]
for path in sorted(required):
 f=files[path];q=a.segments/Path(path).name
 raw=q.read_bytes();assert H(raw)==f['sha'] and f['chunks']==[f['sha']] and len(raw)==f['size']
 lines=gzip.decompress(raw).splitlines(keepends=True);assert len(lines)==272
 start=int(q.name[:12]);prev=None
 for i,l in enumerate(lines,start):
  r=json.loads(l);assert r['index']==i
  st=state(r)
  if prev:
   assert r['prev']==prev[0] and r['before']==prev[1]
  R[i]=(r,st,H(l));prev=(H(l),r['after'])
 sources.append(f)
alloc=R[ch['alloc']];pre=R[ch['alloc']-1][1];post=alloc[1]
assert pre[0]['status']==0 and post[0]['epoch']==2 and post[0]['status']==1 and post[0]['parent']==515 and post[1]['child']==1025 and all(x==3 for x in post[0]['cells'])
assert any(e['op']=='FETCH' and e['pc']==5 and e['result']=='advance' and e['word']==[0,0,1,0] for e in alloc[0]['events'])
rows=[]
for j,f in enumerate(fetch):
 u=f['unit'];r,after,_=R[u];before=R[u-1][1]
 assert before[1]['pc']==after[1]['pc']==6 and before[1]['cells'][72:76]==after[1]['cells'][72:76]==[1,2,1,2]
 assert before[1]['status']==2 and after[1]['status']==3
 assert before[0]==after[0] and before[0]['status']==1 and before[0]['epoch']==2 and all(x==3 for x in before[0]['cells']) and before[1]['child']==1025 and before[0]['parent']==515
 e=next(e for e in r['events'] if e['op']=='FETCH');assert e['pc']==6 and e['word']==f['word'] and e['result']=='halt'
 assert not any(e['op'] in ('WRITE','MATERIAL') for e in r['events'])
 g,ga,_=R[u-3];gb=R[u-4][1];assert g['phase']==4 and g['slot']==1 and g['tick']==r['tick']
 assert ga[1]['pc']==gb[1]['pc']==6 and ga[1]['cells'][72:76]==gb[1]['cells'][72:76]==[1,2,1,2]
 changes=[(k,x,y) for k,(x,y) in enumerate(zip(gb[1]['cells'],ga[1]['cells'])) if x!=y]
 if j==0:
  assert gb[1]['status']==ga[1]['status']==2 and not changes
  detail=dict(revival=False)
 else:
  assert gb[1]['status']==3 and ga[1]['status']==2 and len(changes)==1
  k,x,y=changes[0];assert 48<=k<92 and not 72<=k<76
  assert any(e['op']=='MATERIAL' and e['j']==1 and e['cells']==[[k,x,y]] for e in g['events'])
  assert any(e['op']=='STATUS' and e['j']==1 and e['from']==3 and e['to']==2 for e in g['events'])
  detail=dict(revival=True,gateUnit=u-3,changedCell=k,old=x,new=y,changedWord=(k-48)//4)
 rows.append(dict(unit=u,tick=r['tick'],fetchWord='1212',pc=6,fetchResult='halt',childFill=0,**detail))
assert sum(r['revival'] for r in rows)==14
out=dict(manifest=s['manifest'],rawSHA=s['rawSHA'],sourceHead='493d6e8015536c65fffbd2505391e71cd0be3d91',sourceSegments=sources,verifiedSegmentRows=len(R),allocationUnit=ch['alloc'],allocatedTick=40885,releaseUnit=ch['release'],releasedTick=42242,availableTicks=1357,postAllocationFetches=15,offCurrentWordRevival=14,productiveFetches=0,childFilledCells=0,rows=rows,conclusion='In this actual allocated-child interval, the producer executed only HALT. Fourteen separate actual GATE program changes outside the fetched PC6 word revived status 3->2, but the next ISA again consumed unchanged HALT and changed status 2->3. Execution restoration and production restoration are distinct; resource access and revival together are not sufficient for productive continuation on this trace.',boundary='Finite observational witness; no causal necessity, lifetime extension prediction, alternate physics, or matched counterfactual. No new machine step.')
a.out.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ('rows','sourceSegments')},ensure_ascii=False))
