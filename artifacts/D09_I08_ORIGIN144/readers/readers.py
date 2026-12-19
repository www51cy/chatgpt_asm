"""Offline read-only reconstruction. No simulator or authority import."""
import base64,csv,gzip,json,hashlib,collections
from pathlib import Path
if not __debug__:raise RuntimeError
D=Path(__file__).resolve().parent.parent
L=D/'long'
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:json.dumps(x,separators=(',',':')).encode()
cfg=json.loads((D/'unified/candidate/D04_ARCHITECTURE_CONTRACT.json').read_bytes())
def fields(a):
 p=0;f={}
 for x in a:f[x['name']]=(p,x['bits']);p+=x['bits']
 return f,p
F,N=fields(cfg['fields']);G,B=fields(cfg['global_fields'])
assert (N,B)==(387,2665)
def bits(n,p,w):return n>>p&((1<<w)-1)
def decode(packet):
 raw=base64.b64decode(packet['image'],validate=True)
 assert len(raw)==2079 and H(raw)==packet['digest']
 n=int.from_bytes(raw[64:543],'little')
 g={k:bits(n,*G[k]) for k in ['phase','tick_cursor','slot_cursor','active_mask']}
 slots=[]
 for j in range(3):
  q={k:bits(n>>(B+N*j),*F[k]) for k in F}
  q['cells']=''.join(str(bits(q['payload'],2*k,2)) for k in range(92))
  q['id']=str(j)+'@'+str(q['slot_epoch'])
  q['h']=raw[543+512*j:543+512*(j+1)]
  slots.append(q)
 return g,slots
def word(q,pc):return q['cells'][48+4*pc:52+4*pc]
def table(name,head,rows):
 with open(name+'.csv','w') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(head.split());w.writerows(rows)
def resolve(q,slots):
 h=q['child'];j=(h>>1)&255
 if not h&1 or j>=3 or not slots[j]['status'] or slots[j]['slot_epoch']!=h>>9:return None
 return slots[j]['id']
def analyze(rows,root,head,manifest,out=False):
 g,pre=decode(root);last=prior=archive=H(J(root))
 versions=[[0]*92 for _ in pre];births={};fetch=[];origins=[];observed=[];fills=collections.Counter()
 block=hashlib.sha256();seg=0;size=0;reserved={};inspected=collections.Counter();changed=collections.Counter();grantrows=[]
 for i,b in enumerate(rows,1):
  x=json.loads(b);s=x['state'];events=x['events']
  assert J(x)+b'\n'==b and x['index']==i and x['prev']==last and x['before']==prior
  assert x['after']==H(J(s)) and s['identity']==root['identity']
  assert [e['ordinal'] for e in events]==list(range(len(events)))
  if i%272==1:start=last;before=prior
  last=H(b);prior=x['after'];size+=len(b);block.update(b)
  if not i%272 or i==head['u']:
   m=dict(first=seg*272+1,last=i,previous=start,firstBefore=before,lastDigest=last,lastState=prior,bytes=size,sha256=block.hexdigest(),previousSegment=archive)
   assert m==manifest[seg];archive=H(J(m));seg+=1;block=hashlib.sha256();size=0
  ng,post=decode(s);p,t,j=g['phase'],g['tick_cursor'],g['slot_cursor']
  assert (p,t,j)==(x['phase'],x['tick'],x['slot'])
  a=pre[j];u=a['id']
  def ev(k):return [e for e in events if e['op']==k]
  slots,=ev('SLOTS')
  for st,label in [(pre,'before'),(post,'after')]:assert slots[label]==[[q['slot_epoch'],q['status']] for q in st]
  expected=(p==5 and a['status']==2 and bool(g['active_mask']>>j&1))
  assert len(ev('FETCH'))==int(expected)
  writes=ev('WRITE');assert len(writes)<=1
  if expected:
   e,=ev('FETCH');pc=a['pc'];w=word(a,pc);op=int(w[:2],3);arg=int(w[2:],3)
   assert e['pc']==pc and e['slot']==j and e['word']==list(map(int,w))
   ext=op in (1,2,3,5) and all(word(a,(pc-d)%11)=='0022' for d in (1,2))
   assert e['extended']==ext
   if not ext:arg=[0,0,arg%2,[0,2,3][arg%3],0,0,arg,arg,arg][op]
   assert e['arg']==arg
   mode=cfg['op_table'][op][arg]
   assert len(writes)==int(mode.startswith('W ') and e['result']=='advance')
   if writes:
    z=writes[0];l=z['j'];k=z['k'];v=pre[l]['id']
    assert z['slot']==j and str(z['old'])==pre[l]['cells'][k] and str(z['value'])==post[l]['cells'][k]
    if pre[l]['status']==1:
     assert resolve(a,pre)==v
     observed.append([i,t,u,v,k,z['old'],z['value'],''])
     fills[u,v]+=int(z['old']==3 and z['value']!=3)
    if not ext and a['h'][17]==0 and post[j]['h'][17]==1:
     key=(u,v);mask=post[j]['h'][29:73]
     assert [k for k,vv in enumerate(mask) if vv]==list(range(pc*4,pc*4+4))
     assert ''.join(str(vv-1) for vv in mask[pc*4:pc*4+4])==w
     reserved[key]=(i,pc,w)
   if u in births:
    old,born,epochVersions=births[u];sl=slice(48+4*pc,52+4*pc)
    same=w==word(born,pc) and versions[j][sl]==epochVersions[sl]
    fetch.append([i,t,u,pc,w,mode,e['result'],int(same),int(ext),resolve(a,pre) or '-',int(bool(writes) and pre[writes[0]['j']]['status']==1)])
  else:assert not writes
  changes=[]
  for l,(q,r) in enumerate(zip(pre,post)):
   if q['id']!=r['id']:versions[l]=[0]*92
   diff=[[k,int(c),int(d)] for k,(c,d) in enumerate(zip(q['cells'],r['cells'])) if c!=d]
   if diff:changes.append((l,diff))
   for k,_,_ in diff:versions[l][k]=-i
   for z in writes:
    if z['j']==l:versions[l][z['k']]=i
  assert changes==[(z['j'],z['cells']) for z in ev('MATERIAL')]
  bornCount=sum(q['status']==1 and r['status']==2 for q,r in zip(pre,post))
  assert len(ev('GRANT'))<=bornCount<=1
  for l,(q,r) in enumerate(zip(pre,post)):
   if (q['status'],r['status'])!=(1,2):continue
   v=r['id'];assert resolve(a,pre)==v and v not in births
   births[v]=(i,r,versions[l].copy())
   for pc in range(11):
    ks=versions[l][48+pc*4:52+pc*4];w=word(r,pc)
    origins.append([i,u,v,pc,w,*ks])
   for z in ev('GRANT'):
    when,k,src,d=map(int,z['relation']);assert d==r['h'][4]==(k-src)%92
    idx=versions[l][k];assert idx>0 and (idx-1)//17==when
    grantrows.append([i,u,v,k,idx,d]);observed.append([i,t,u,v,k,'','',d])
  for q in post:
   v=q['id']
   if q['status']>=2 and v in births:
    inspected[v]+=1
    changed[v]+=int(q['cells'][48:]!=births[v][1]['cells'][48:])
  g,pre=ng,post
 assert (i,last,archive,seg)==(head['u'],head['unit'],head['archive'],len(manifest))
 assert list(csv.reader((L/'production.csv').open()))[1:]==[list(map(str,z)) for z in observed]
 if out:
  table('words','birth parent child pc word cell0 cell1 cell2 cell3',origins)
  table('fetch','unit tick uid pc word mode result version_preserved extended child pending_write',fetch)
 result=[]
 for (u,v),(at,pc,w) in reserved.items():
  born=[o for o in origins if o[2]==v and o[3]==pc]
  if not born:continue
  b,=born;assert b[4]==w
  readers=[f for f in fetch if f[2]==v]
  actual=[f for f in readers if f[3]==pc and f[7]]
  mode=cfg['op_table'][2][int(w[2:],3)%2]
  result.append(dict(parent=u,child=v,writerUnit=at,pc=pc,word=w,sources=b[5:],birth=b[0],totalFetch=len(readers),
   retainedFetch=len(actual),otherPCSameWord=sum(f[3]!=pc and f[4]==w for f in readers),
   differentWordSameMode=[f[0] for f in readers if f[4]!=w and f[5]==mode],
   childFaults=sum(f[6]=='soft_fault' for f in readers),pendingWrites=sum(f[-1] for f in readers),
   observedBoundaries=inspected[v],otherPrograms=changed[v],
   versionReads=sum(f[7] for f in readers),childlessWrites=sum(f[5].startswith('W child') and f[9]=='-' for f in readers),
   sealWordsAtBirth=sum(o[2]==v and o[4][:2]=='11' for o in origins),
   allocWordsAtBirth=sum(o[2]==v and o[4][:2]=='00' for o in origins)))
 return dict(units=i,segments=seg,grants=grantrows,bindings=result,scope='SYNTHETIC_REPLAY_DERIVED',naturalUnits=0)
if __name__=='__main__':
 head=json.loads((L/'result.json').read_bytes())['fixture']
 assert H((L/'result.json').read_bytes())=='444c50e29f639620f5228202aec50bcbb332f4009437a982533c19828d2452e7'
 with gzip.open(L/'verified.jsonl.gz') as rows:
  r=analyze(rows,json.loads((L/'fixture.json').read_bytes()),head,json.loads((L/'segments.json').read_bytes()),True)
 print(json.dumps(r,indent=2))
