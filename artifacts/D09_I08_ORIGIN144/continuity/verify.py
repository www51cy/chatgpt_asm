"""Only fixture processes, one transfer to a new directory per pause."""
import os,sys,gzip,json,tempfile,shutil,subprocess,hashlib,signal,time,sqlite3
from pathlib import Path
import window as w
if not __debug__ or 'D09_NATURAL_AUTHORIZATION' in os.environ:raise RuntimeError
L=w.n.LONG
assert w.sha(L/'verified.jsonl.gz')=='a234a40d0879518607e5660102b08c433e78763daf08294b9ead570186639406'
heads=[];timing=[];reject=[];chain=hashlib.sha256()
def command(d,prev,end,sig=0):return [sys.executable,'-B',str(w.HERE/'window.py'),'fixture',str(d),prev,str(end),str(sig)]
def check(d,u,expected):
 token=expected['state']['token']
 assert u==token['u']
 with sqlite3.connect('file:'+str(d/'store/authority/ledger.db')+'?mode=ro',uri=True) as db:
  assert db.execute('select u,a,rev from runs').fetchone()==(u,token['a'],token['v'])
  assert db.execute('select count(*) from obs').fetchone()==(u,)
  writer=d/'store/writer';n=0;digest=hashlib.sha256()
  def data():
   for p in sorted((writer/'segments').glob('*.jsonl.gz')):
    with gzip.open(p,'rb') as f:yield from f
   for p in sorted((writer/'units').glob('*.unit')):yield p.read_bytes()
  with gzip.open(L/'verified.jsonl.gz') as f:
   for b in data():
    n+=1;assert f.readline()==b
    digest.update(b)
  assert n==u and w.H(b)==token['unit'] and json.loads(b)['state']['digest']==expected['state']['image']
  return digest.hexdigest()
def bad(path,anchor,label,change):
 target=path.parent/label
 shutil.copytree(path,target);change(target)
 res=subprocess.run(command(target,anchor,4352),capture_output=True,timeout=10)
 assert res.returncode and not res.stdout
 assert b'AssertionError' in res.stderr
 assert len(list((path/'seals').iterdir()))==len(list((target/'seals').iterdir()))
 reject.append(label)
def crash(d,anchor):
 code="""import os,signal,sys,window as w
from pathlib import Path
ns,_=w.n.load_derived_ledger()
d=Path(sys.argv[1])
w.latest(d,sys.argv[2],'fixture','0'*64)
r=ns['Run'](d/'store','fixture',False)
r.advance('observation')
os.kill(os.getpid(),signal.SIGKILL)
"""
 r=subprocess.run([sys.executable,'-B','-c',code,str(d),anchor],cwd=w.HERE)
 assert r.returncode==-signal.SIGKILL
 with sqlite3.connect('file:'+str(d/'store/authority/ledger.db')+'?mode=ro',uri=True) as db:
  assert db.execute('select u from runs').fetchone()==(49,)
  assert db.execute('select count(*) from obs').fetchone()==(48,)
with tempfile.TemporaryDirectory(dir=w.ROOT) as td:
 home=Path(td);d=home/'zero';prev='NEW'
 for end,sig in [(272,48),(272,0),(1904,0),(3808,3585),(4352,0)]:
  start=time.monotonic()
  res=subprocess.run(command(d,prev,end,sig),capture_output=True,text=True)
  assert res.returncode==0,res.stderr
  item=json.loads(res.stdout);q=item['seal'];anchor=item['anchor']
  elapsed=time.monotonic()-start
  u=sig or end
  assert q['requested']==bool(sig) and anchor==w.H(w.J(q))
  assert q['first']==(1 if not heads else heads[-1]['seal']['state']['token']['u']+1)
  assert q['status']==('FIXTURE_END' if u==4352 else 'PAUSED')
  item['prefix']=check(d,u,q);heads.append(item)
  timing.append([u,round(elapsed,4)])
  if u==48:
   bad(d,'a'*64,'wrong_anchor',lambda d:None)
   bad(d,anchor,'missing_obs',lambda d:next((d/'store/writer/obs').glob('*.unit')).unlink())
   bad(d,anchor,'extra_tail',lambda d:(d/'store/writer/units/000000000049.unit').write_bytes(b'broken'))
   bad(d,anchor,'error_stop',lambda d:(d/'STOPPED_ERROR').touch())
   bad(d,anchor,'power_cut_after_unit',lambda d:crash(d,anchor))
  if u==272:
   bad(d,prev,'stale',lambda d:None)
   bad(d,anchor,'archive_damage',lambda d:next((d/'store/writer/segments').glob('*.gz')).write_bytes(b'x'))
  if u==4352:
   bad(d,anchor,'terminal_reopen',lambda d:None);break
  dest=home/str(u);shutil.copytree(d,dest)
  assert w.latest(dest,anchor,'fixture',w.ZERO)==q
  d=dest;prev=anchor
 assert q['state']['token']==json.loads((L/'result.json').read_bytes())['fixture']
 assert heads[-1]['prefix']=='21a66f22eed943ea73c1d949f5df91c783040674117f6973f22c882d1cc479a3'
 Path('seals.json').write_text(json.dumps(heads,indent=2)+'\n')
 print(json.dumps(dict(verifiedUnits=4352,anchorChain=w.sha(Path('seals.json')),rawSHA=heads[-1]['prefix'],rejections=reject,windowSeconds=timing,code=w.identity(),naturalUnits=0),indent=2))
