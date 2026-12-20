"""Recompute the received host evidence with no natural operations."""
from pathlib import Path
import json,hashlib
if not __debug__:raise RuntimeError
base=Path(__file__).resolve().parent.parent
d=base/'host_handoff/measurement'
load=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=load(d/'receipt.json');h=load(d/'host.json')
assert sha(d/'receipt.json')=='69a34c2c21252be48f8c9f3db439e57dd28948bdc3da96ee04de502b119f5ae4'
assert r['checkout']=='6c796497772318ff39a9e08460198ac2e71447c5'
assert h['head']==r['hostScriptBaseline'] and r['volume']=='checkout'
assert r['hashes']=={n:sha(d/n) for n in ['host.json','start.json','freeze.json']}
for key,k,n in [('start','PREREG/startup_verified.json',72),('freeze','RUNNER_FREEZE/verified.json',91)]:
 p=d/(key+'.json');a=load(p)
 assert p.read_bytes()==(base.parent/('D09_I08_ORIGIN144_NATURAL_'+k)).read_bytes()
 assert a['naturalUnits']==0 and a['all_cross_checks_pass'] and len(a['checks'])==n and all(v['pass'] for v in a['checks'].values())
l=load(base/'long/result.json');o=load(base/'long/origin.json')
assert h['identity']==o['identity'] and h['origin']==o['digest'] and h['token']==l['origin']
assert h['fixtureHead']==l['fixture'] and h['naturalUnits']==0 and r['execution']=='NOT_AUTHORIZED'
assert r['operatorWindowHoursFromStart']==0 and not r['windowExceedsEstimate']
scale=1164297/4352
blocks=[];prev=0
for i,(u,b,t) in enumerate(h['samples'],1):
 assert u==i*1088 and t>prev
 blocks.append(round((t-prev)/1088,6));prev=t
assert u==4352 and b==h['finalSampleBytes'] and t==h['fixtureSeconds']
assert round(scale*t/3600,3)==h['projectedHours']
# Input seconds rounded to milliseconds, extrapolation from unrounded times.
assert abs(scale*h['copyColdSeconds']-h['rebuildSecondsLinear'])<=scale*.0005+.005
hours=scale*(t+h['copyColdSeconds'])/3600
assert round(hours,4)==r['linearHoursWithRebuild']
assert h['diskFree']>h['doublePlusRebuild']==int(3*b*scale+3*h['peakSampleBytes'])
assert h['availableMemory']>h['peakRSSproxy']
ratios=[round(t/load(base/'transfer'/n)['fixtureSeconds'],2) for n in ('host.json','host_repeat.json')]
print(json.dumps(dict(commit='4f66042f30ec4e7640993b1e02a38d166dea9c27',receiptSha=sha(d/'receipt.json'),checks=[72,91],
 origin=h['origin'],blocksSecondsPerUnit=blocks,secondsPerUnit=t/4352,relativeToLocal=ratios,
 linearHoursWithCopy=round(hours,4),linearDays=round(hours/24,3),declaredHours=0,
 decision='TIME_UNVERIFIED',execution='NOT_AUTHORIZED',naturalUnits=0),indent=2))
