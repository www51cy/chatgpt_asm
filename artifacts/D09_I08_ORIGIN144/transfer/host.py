"""Zero natural units. Benchmark the frozen fixture on the target filesystem."""
import sys,os,json,tempfile,resource,hashlib,time,shutil,subprocess,platform
from pathlib import Path
assert __debug__ and not os.getenv('D09_NATURAL_AUTHORIZATION')
here=Path(__file__).resolve().parent
root=here.parents[2]
pkg=root/'artifacts/D09_I08_ORIGIN144_NATURAL_RUNNER_FREEZE'
sys.path.insert(0,str(pkg))
import natural_runner as n
n.check_freeze_manifest()
ns,_=n.load_derived_ledger()
H=lambda b:hashlib.sha256(b).hexdigest()
def disk(p):return sum(q.stat().st_blocks*512 for q in p.rglob('*'))
def mem():return sum(resource.getrusage(x).ru_maxrss*1024 for x in (resource.RUSAGE_SELF,resource.RUSAGE_CHILDREN))
def available():return int(next(x.split()[1] for x in open('/proc/meminfo') if x.startswith('MemAvailable:')))*1024
report=dict(head='3dc871e55c870fcffdbfbd5f90431fff4a12e9fb',node=subprocess.check_output(['node','-v'],text=True).strip(),python=platform.python_version(),naturalUnits=0,availableMemory=available(),diskFree=shutil.disk_usage(root).free,freeInodes=os.statvfs(root).f_favail)
with tempfile.TemporaryDirectory(dir=root) as tmp:
 d=Path(tmp);p=d/'origin';p.mkdir()
 for flag in [True,False]:
  r=ns['Run'](p,'origin',flag)
  assert r.index==0 and r.root==json.loads((n.LONG/'origin.json').read_bytes())
  assert r.root['identity']==n.IDENTITY and r.root['digest']==n.ROOT_DIGEST
  report.update(identity=r.root['identity'],origin=r.root['digest'],token=r.l.state())
  r.close()
 p=d/'fixture';p.mkdir()
 r=ns['Run'](p,'fixture',True)
 t=time.monotonic();peak=0;largest=0;points=[]
 for i in range(1,4353):
  row=r.advance()
  largest=max(largest,len(row))
  if i%272==271:peak=max(peak,disk(p))
  if i%1088==0:points.append([i,disk(p),round(time.monotonic()-t,3)])
 seconds=time.monotonic()-t
 assert r.prior['digest']=='e6b88b1ba1791dd1759eeb29f4100eb8570d5237dab4a74354672ea564ec9ea1'
 report.update(samples=points,fixtureHead=r.l.state(),largestSampleRow=largest)
 r.close();size=disk(p)
 t=time.monotonic();shutil.copytree(p,d/'second')
 r=ns['Run'](d/'second','fixture',False);assert r.index==4352;r.close()
 seconds2=time.monotonic()-t
 report.update(peakSampleBytes=peak,finalSampleBytes=size,twoCopiesBytes=disk(d),copyColdSeconds=round(seconds2,3),fixtureSeconds=round(seconds,3),peakRSSproxy=mem())
 ratio=n.PHYSICAL_UNITS/4352
 report.update(projectedHours=round(seconds*ratio/3600,3),doublePlusRebuild=int(3*size*ratio+3*peak),rebuildSecondsLinear=round(seconds2*ratio,2))
print(json.dumps(report,indent=2))
