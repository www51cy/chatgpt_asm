"""Window estimates only. No wall-clock guarantee, authorization or runtime feedback."""
import json,sys,math,os
from pathlib import Path
if not __debug__:raise RuntimeError
load=lambda n:json.loads(Path(n).read_bytes())
h=load('local_host.json');v=load('verified.json')
assert h['naturalUnits']==v['naturalUnits']==0
assert h['fixtureHead']['unit']==load('seals.json')[-1]['seal']['state']['token']['unit']
total=68488*17+1;step=4096*17
ends=list(range(step,total,step))+[total]
assert len(ends)==17 and ends[-1]-ends[-2]==2952*17+1
# One full-prefix cold open per resume; model verification of the backup once at each close.
# Use the measured copy+cold seconds as an estimate for each. No overlap assumed.
def extrapolate(t):
 windows=[];prev=0
 for end in ends:
  unit_time=t*(end-prev)/4352
  reread=h['copyColdSeconds']*(prev+end)/4352
  windows.append((unit_time+reread)/60);prev=end
 return dict(coreHours=t*total/4352/3600,totalHours=sum(windows)/60,
             peakMinutes=max(windows),firstMinutes=windows[0],lastMinutes=windows[-1])
print(json.dumps(dict(windowEnds=ends,historyUnitsPerFullWindow=step,normalTail=50184,tailEOF=1,
 coldAndBackupHours=h['copyColdSeconds']*(sum(ends)+sum(ends[:-1]))/4352/3600,
 direct=extrapolate(h['fixtureSeconds']),segmentedSample=extrapolate(sum(s for u,s in v['windowSeconds'])),
 estimatedBytes=h['doublePlusRebuild'],availableBytes=h['diskFree'],observedRAM=h['peakRSSproxy'],
 availableRAM=h['availableMemory'],continuousWindowVerified=False,execution='NOT_AUTHORIZED'),indent=2))
