"""I08 V2 candidate. No natural execution without a fresh V2 A decision."""
import os,sys,hashlib,json,fcntl,signal,time,base64
from pathlib import Path
if not __debug__ or 'D09_NATURAL_AUTHORIZATION' in os.environ:raise SystemExit('invalid environment')
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PKG=ROOT/'artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE'
H=lambda b:hashlib.sha256(b).hexdigest()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(PKG/'natural_runner.py')=='a78315563d93bdd6fd46137eb61915753fa833b0fad68da57eb9cc336b630b90'
sys.path.insert(0,str(PKG))
import natural_runner as n
assert Path(n.__file__).resolve()==PKG/'natural_runner.py'
J=lambda x:json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
ZERO='0'*64
def identity():
 return dict(protocol=sha(HERE/'PROTOCOL.md'),driver=sha(Path(__file__)),runner=sha(Path(n.__file__)))
def inventory(d):
 h=hashlib.sha256()
 for p in sorted(d.rglob('*')):
  assert not p.is_symlink()
  if p.is_dir():continue
  assert p.is_file()
  h.update(J([str(p.relative_to(d)),p.stat().st_size,sha(p)])+b'\n')
 return h.hexdigest()
def save(p,data):
 with p.open('xb') as f:
  f.write(data);f.flush();os.fsync(f.fileno())
 fd=os.open(p.parent,os.O_DIRECTORY|os.O_RDONLY)
 try:os.fsync(fd)
 finally:os.close(fd)
def checkpoint(r):
 s=r.l.state();u=r.index
 assert not s['locked'] and r.missing is None and u==s['u']
 assert s['a']==(u if u==r.limit else (u//272)*272)
 assert s['v']==2*u+(s['a']+271)//272
 assert not any(r.l.s.glob(str(u+1).zfill(12)+'.unit'))
 assert not list(r.l.w.rglob('.tmp-*')) and not list(r.l.w.rglob('.pending-*'))
 assert r.l.one('select count(*) from obs')[0]==u and r.l.one('select count(*) from units')[0]==u+1
 raw=base64.b64decode(r.prior['image'],validate=True)
 assert len(raw)==2079 and H(raw)==r.prior['digest']
 return dict(token=s,image=H(raw),globals=n.decode_globals(r.prior['image']),root=r.root['digest'],identity=r.root['identity'])
def latest(d,anchor,mode,auth):
 assert len(anchor)==64 and anchor!=ZERO
 prev=ZERO;last=0;tip=None
 for path in sorted((d/'seals').iterdir()):
  data=path.read_bytes();tip=json.loads(data)
  assert data==J(tip) and tip['prev']==prev and tip['mode']==mode and tip['auth']==auth
  assert tip['code']==identity() and tip['status']=='PAUSED' and tip['first']==last+1
  last=tip['state']['token']['u'];assert last>=tip['first'] and path.name==f'{last:012}.json'
  prev=H(data)
 assert prev==anchor and tip and not (d/'STOPPED_ERROR').exists()
 assert inventory(d/'store')==tip['files']
 return tip
def run(path,anchor,mode='fixture',authfile=None,end=None,signal_at=None):
 assert mode in ('fixture','origin')
 natural=mode=='origin';auth=ZERO
 n.check_freeze_manifest();ns,_=n.load_derived_ledger()
 d=Path(path).resolve();fresh=anchor=='NEW'
 if natural:
  assert d==ROOT/'i08-local-authority-v2' and end is None and signal_at is None
  a=n.validate_authorization(authfile)
  v=a['document']['continuityV2']
  assert v['identity']==identity() and v['location']=='local' and v['windowTicks']==4096
  assert v['review']=='PASS' and len(v['reviewSha256'])==64
  assert sha(ROOT/'science/D09_I08_CONTINUITY/AUDIT.md')==v['reviewSha256']
  auth=a['sha256']
 else:
  assert d!=ROOT/'i08-local-authority-v2' and not authfile
 if fresh:
  d.mkdir();(d/'store').mkdir();(d/'seals').mkdir()
 lock=(d/'lock').open('a')
 fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 tip=None if fresh else latest(d,anchor,mode,auth)
 stop=[]
 def request(sig,frame):stop.append(sig)
 for sig in (signal.SIGTERM,signal.SIGINT):signal.signal(sig,request)
 r=None
 try:
  if natural:os.environ['D09_NATURAL_AUTHORIZATION']='AUTHORIZED'
  store=d/'store';r=ns['Run'](store,mode,fresh)
  state=checkpoint(r)
  if fresh:
   assert r.index==0
   assert r.root==json.loads((n.LONG/('origin.json' if natural else 'fixture.json')).read_bytes())
  else:assert state==tip['state']
  first=r.index+1
  if natural:end=min((r.index//69632+1)*69632,n.PHYSICAL_UNITS)
  assert first<=end<=r.limit
  counts=tip['ports'] if tip else {}
  status='PAUSED'
  with (store/'port_markers.jsonl').open('ab' if tip else 'xb') as markers:
   for i in range(first,end+1):
    b=r.advance();x=json.loads(b)
    if natural:g,_=n.validate_unit_output(i,x)
    else:
     assert x['index']==i and x['state']['identity']==r.root['identity']
     g=n.decode_globals(x['state']['image'])
    hits,ops=n.tally_port_markers(x['events'])
    if hits:
     markers.write(J(dict(index=i,tick=g['tick_cursor'],phase=g['phase'],slot_cursor=g['slot_cursor'],triggers=hits))+b'\n')
     for k,v in ops.items():counts[k]=counts.get(k,0)+v
    if natural:
     verdict=n.classify_terminal(i,g)
     if verdict!='CONTINUE':
      if verdict=='COMPLETED_EOF':assert i==n.EOF_INDEX and g['tick_cursor']==68488
      status=verdict;break
    elif i==r.limit:status='FIXTURE_END';break
    if signal_at==i:os.kill(os.getpid(),signal.SIGTERM)
    if stop:break
   markers.flush();os.fsync(markers.fileno())
  state=checkpoint(r);assert state['token']['u']==i
  r.close();r=None
  seal=dict(status=status,prev=ZERO if fresh else anchor,first=first,state=state,mode=mode,auth=auth,
            code=identity(),ports=counts,files=inventory(store),requested=bool(stop))
  save(d/'seals'/f'{i:012}.json',J(seal))
  return seal
 except BaseException:
  if r is not None:n._abort_run(r)
  save(d/'STOPPED_ERROR',b'no resume\n')
  raise
 finally:
  os.environ.pop('D09_NATURAL_AUTHORIZATION',None);lock.close()
if __name__=='__main__':
 if len(sys.argv)==4 and sys.argv[1]=='origin':
  x=run(ROOT/'i08-local-authority-v2',sys.argv[3],'origin',sys.argv[2])
 elif len(sys.argv)==6 and sys.argv[1]=='fixture':
  x=run(sys.argv[2],sys.argv[3],end=int(sys.argv[4]),signal_at=int(sys.argv[5]))
 else:raise SystemExit('origin AUTH NEW|ANCHOR or fixture PATH NEW|ANCHOR END SIGNAL_UNIT')
 print(json.dumps(dict(anchor=H(J(x)),seal=x)))
