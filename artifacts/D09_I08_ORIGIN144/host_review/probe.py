"""Profile the actual fixture writer without patching it. Never invokes the origin."""
import os,sys,json,time,gzip,hashlib,tempfile,collections,platform,subprocess,shutil
from pathlib import Path
if not __debug__ or 'D09_NATURAL_AUTHORIZATION' in os.environ: raise SystemExit('preflight only, no execution token allowed')
base=Path(__file__).resolve().parent.parent
root=base.parents[1]
sys.path.insert(0,str(root/'artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE'))
import natural_runner as n
N=int(sys.argv[1]) if len(sys.argv)==2 else 68
assert N in (68,272)
n.check_freeze_manifest()
ns,_=n.load_derived_ledger()
H=lambda b:hashlib.sha256(b).hexdigest()
src=base/'long/verified.jsonl.gz'
assert H(src.read_bytes())=='a234a40d0879518607e5660102b08c433e78763daf08294b9ead570186639406'
clock=time.perf_counter_ns
def mount():
 try:return subprocess.check_output(['findmnt','-T',str(root),'-n','-o','FSTYPE'],text=True,stderr=subprocess.DEVNULL).strip()
 except (OSError,subprocess.CalledProcessError):return 'unknown'
info=dict(kind='fixture_only',naturalUnits=0,execution='NOT_AUTHORIZED',units=N,filesystem=mount(),
 python=platform.python_version(),node=subprocess.check_output(['node','-v'],text=True).strip(),free=shutil.disk_usage(root).free)
def profile(frame,event,arg):
 global bridge
 code=frame.f_code
 if event=='call' and code in targets:
  label=targets[code]
  if label=='confirm':label=frame.f_locals['op']+'_confirm'
  if label=='ensure':label='unit_put' if frame.f_locals['p'].parent==r.l.s else 'obs_put'
  assert not timers
  timers[id(frame)]=(label,clock())
 elif event=='return' and id(frame) in timers:
  label,t0=timers.pop(id(frame));spans[label]+=clock()-t0
 elif frame.f_code is advance and event=='c_call' and getattr(arg,'__name__','')=='write':
  bridge=clock()
 elif frame.f_code is advance and event=='c_return' and getattr(arg,'__name__','')=='readline':
  spans['bridge']+=clock()-bridge
with tempfile.TemporaryDirectory(dir=root) as tmp,gzip.open(src,'rb') as f:
 d=Path(tmp);r=ns['Run'](d,'fixture',True)
 assert r.l.one('pragma synchronous')[0]==3 and r.l.one('pragma journal_mode')[0]=='delete'
 advance=r.advance.__code__
 targets={ns['ensure'].__code__:'ensure',r.l.confirm.__code__:'confirm',ns['publish'].__code__:'publish',r.l.reclaim.__code__:'reclaim'}
 timers={};records=[];agg=collections.Counter()
 for i in range(1,N+1):
  spans=collections.Counter()
  t=clock();sys.setprofile(profile)
  try:row=r.advance()
  finally:sys.setprofile(None)
  elapsed=clock()-t
  assert not timers and row==f.readline()
  for name in ['bridge','unit_put','unit_confirm','obs_put','obs_confirm']:assert spans[name]>0
  spans['other']=elapsed-sum(spans.values());assert spans['other']>=0
  records.append(dict(unit=i,elapsedNs=elapsed,**spans));agg.update(spans)
 final=r.l.state();r.close()
 t=clock();r=ns['Run'](d,'fixture',False)
 assert r.index==N and r.l.state()==final and r.prior==json.loads(row)['state']
 r.close()
 info.update(coldSeconds=(clock()-t)/1e9,head=final,checkpoint=r.prior['digest'],perUnit=records,
  measuredSeconds=sum(agg.values())/1e9,seconds={k:v/1e9 for k,v in agg.items()})
print(json.dumps(info,indent=2))
