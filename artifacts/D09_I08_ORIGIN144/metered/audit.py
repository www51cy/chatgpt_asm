"""Reconcile canonical D05 packets to the old physical images without running Node."""
import gzip, json, hashlib,base64,csv
from pathlib import Path
from itertools import chain
if not __debug__: raise RuntimeError('assertions required')
def H(b):return hashlib.sha256(b).hexdigest()
def J(x):return json.dumps(x,separators=(',',':')).encode()
def read(x):return Path(x).read_bytes()
def load(x):return json.loads(read(x+'.json'))
r=load('d05');root=load('d05-root');assert H(J(root))==r['root']
u=load('archived');s=load('segments');assert len(s)==16
assert u['hash']==H(H(read('../resident_history/machine.js')).encode()+read('engine.js')+read('rom.js'))==root['identity']['engine']
assert root['identity']['journal']==H(read('worker.js'))
last=before=arch=r['root'];prev=root;ops=[];peak=0;n=0;grants=[]
orig=chain(*(gzip.open('../resident_history/'+k+'.jsonl.gz') for k in ['common','actual']))
for i,(b,old) in enumerate(zip(gzip.open('d05.jsonl.gz'),orig,strict=True),1):
 x=json.loads(b);q=json.loads(old);state=x['state'];cp=base64.b64decode(state['image'],validate=True)
 assert J(x)+b'\n'==b and len(cp)==2079 and state['identity']==root['identity']
 assert state['digest']==H(cp)==q['after'] and state['image']==q['state']
 assert (x['index'],x['prev'],x['before'],x['after'])==(i,last,before,H(J(state)))
 assert (x['tick'],x['phase'],x['slot'])==((i-1)//17,q['p'],q['slot'])
 v=x['receipt'];assert all(v[k]==val for k,val in q['receipt'].items())
 assert v['used']<=v['fee'] and v['historyPeak']<=32 and v['historyActions']<=32*v['used']
 for p,e in enumerate(x['events']):
  assert e['ordinal']==p
  if e['op']=='GRANT':grants.append([i,*map(int,e['relation'])])
 if i%272==1:
  start=last;first=before;block=hashlib.sha256();size=0
 block.update(b);size+=len(b);peak=max(peak,len(b))
 before=H(J(state));last=H(b)
 if i%272==0:
  m=dict(first=i-271,last=i,previous=start,firstBefore=first,lastDigest=last,lastState=before,bytes=size,sha256=block.hexdigest(),previousSegment=arch)
  assert m==s[i//272-1];arch=H(J(m))
assert i==4352 and grants==[[48,1,91,0,91],[3585,207,55,2,53]]
assert r['final']==dict(u=i,a=i,v=2*i+16,unit=last,archive=arch,locked=False)
assert r['image']==state['digest'] and len(r['bad'])==2
meter=list(csv.DictReader(gzip.open('meter.csv.gz','rt')))
assert len(meter)==53660 and all(int(z['actions'])<=32*int(z['used']) and int(z['used'])<=4096 for z in meter)
print(json.dumps(dict(rows=i,maximum_unit_bytes=peak,root=r['root'],image=r['image'],segments=len(s),grants=grants),indent=2))
