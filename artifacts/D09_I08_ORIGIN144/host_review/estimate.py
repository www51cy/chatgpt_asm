"""Short screen for deciding whether a longer preflight is worth running."""
import sys,math,hashlib,json
from pathlib import Path
out,ref,hours=Path(sys.argv[1]),sys.argv[2],float(sys.argv[3])
b=(out/'sample.json').read_bytes();r=json.loads(b)
if not __debug__ or not math.isfinite(hours) or hours<0:raise ValueError
assert r['units']==68 and r['naturalUnits']==0 and r['execution']=='NOT_AUTHORIZED'
assert r['head']['u']==68 and r['head']['a']==0
est=r['measuredSeconds']*1164297/68/3600
times=r['seconds']
parts={'bridge':times['bridge'],'write':times['unit_put']+times['obs_put'],
       'confirm':times['unit_confirm']+times['obs_confirm'],'other':times['other']}
assert abs(sum(parts.values())-r['measuredSeconds'])<1e-6
doc=dict(checkout=ref,operatorWindowHoursFromStart=hours,filesystem=r['filesystem'],
 sampleSHA256=hashlib.sha256(b).hexdigest(),stageShares={k:round(v/r['measuredSeconds'],5) for k,v in parts.items()},
 screeningHoursOnly=round(est,4),includesArchiveAndRebuild=False,execution='NOT_AUTHORIZED',
 decision='FULL_PREFLIGHT_POSSIBLE' if hours>est else 'SHORT_ONLY')
with (out/('eligible.json' if hours>est else 'short.json')).open('x') as f:json.dump(doc,f,indent=2);f.write('\n')
print(json.dumps(doc,indent=2))
