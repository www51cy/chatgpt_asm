"""Path accounting for the M1 log, no new engine calls. Counts inferred, not system call tracing."""
from pathlib import Path
import json
base=Path(__file__).resolve().parent
r=json.loads((base/'measured.json').read_bytes())
m=json.loads((base/'result.json').read_bytes())
u=d=checks=rows=tails=0
for op,i,status,*rest in r['log']:
    if status=='REJECT':
        assert rest[0] in ('sequence','index','stopped PENDING_CONFIRM','stopped OBSERVATION_INCOMPLETE')
        continue  # All four stop before opening a Node worker.
    new_u,a,v=rest
    # inspect(True) opens d before generating one unit. Confirm and observe
    # call inspect before the transaction and after. Control queries do it once.
    count=1 if op in ('configure','recover','finish') else 2
    checks+=count
    rows+=count*d
    tails+=int(d>u)
    if op=='advance':
        assert i==d+1 and u==d
        d+=1
        rows+=1
        tails+=1
    elif op=='confirmUnit': assert i==d and new_u==d
    else: assert u==new_u
    u=new_u
assert u==d==68
print(json.dumps(dict(scope='inferred_from_fixed_path',operations=len(r['log']),
  workerOpens=checks,priorRowsPassedToOpen=rows,openUnconfirmedSuffixUnits=tails,
  freshUnits=d,observedAdvanceFraction=m['observedCoreMs']/1000/m['controllerSeconds'],
  rawObservationToUnitRatio=m['obsBytes']/m['unitBytes']),indent=2))
