"""Admission estimates only: actual current-volume fixture and fixed remote readback."""
import json, math, sys
from pathlib import Path
p=Path(__file__).resolve().parent
h=json.loads((p/'host.json').read_text())
t=json.loads((p/'transport.json').read_text())
m=json.loads(Path(sys.argv[1] if len(sys.argv)>1 else p.parent/'remote_recovery/run/4352.json').read_text())
assert h['naturalUnits']==t['naturalUnits']==0 and h['token']['u']==0
assert m['units']==h['fixtureHead']['u']==4352
N=1164297
n=4352
b=69632
ends=list(range(b,N,b))+[N]
assert len(ends)==17 and ends[-1]-ends[-2]==50185
byhash={x['hash']:x['bytes'] for x in t['objects']}
db=next(f for f in m['files'] if f['path']=='store/authority/ledger.db')
db_comp=sum(byhash[x] for x in db['chunks'])
all_bytes=sum(byhash.values())
unique_other=all_bytes-db_comp
other_count=len(byhash)-len(set(db['chunks']))
db_rate=db_comp/n
other_rate=unique_other/n
# A full compressed DB must be re-snapshotted at each window; assume no cross-window DB
# dedup (conservative for this term), and immutable other bytes shared (optimistic).
# A full readback after each publication and full cold pull before each subsequent
# window are modelled separately; no need to infer that a GET == a POST.
upload_bps=sum(x['bytes'] for x in t['uploads'])/(t['uploadWallMs']/1000)
read_bps=all_bytes/(t['readWallMs']/1000)
previous=0
rows=[]
for end in ends:
    delta=end-previous
    db_bytes=math.ceil(db_rate*end)
    other_new=math.ceil(other_rate*delta)
    full_bytes=db_bytes+math.ceil(other_rate*end)
    new_bytes=db_bytes+other_new
    old_bytes=math.ceil((db_rate+other_rate)*previous)
    # Copy and cold-verify previous and end state, same combined cost used twice.
    compute=delta*h['fixtureSeconds']/n
    copy=h['copyColdSeconds']*(end+previous)/n
    upload=new_bytes/upload_bps
    readback=full_bytes/read_bps
    cold=old_bytes/read_bps
    rows.append(dict(start=previous+1,end=end,units=delta,dbSnapshotBytes=db_bytes,
                     incrementalObjectsEstimate=math.ceil(db_bytes/120000)+math.ceil(other_count*delta/n),
                     fullObjectsEstimate=math.ceil(db_bytes/120000)+math.ceil(other_count*end/n),
                     newBytes=new_bytes,fullReadbackBytes=full_bytes,coldPullBytes=old_bytes,
                     computeSeconds=compute,copyColdSeconds=copy,uploadSecondsEstimate=upload,
                     readbackSecondsEstimate=readback,coldPullSecondsEstimate=cold,
                     totalSecondsEstimate=compute+copy+upload+readback+cold))
    previous=end
totals={k:sum(r[k] for r in rows) for k in ('newBytes','fullReadbackBytes','coldPullBytes','incrementalObjectsEstimate','computeSeconds','copyColdSeconds','uploadSecondsEstimate','readbackSecondsEstimate','coldPullSecondsEstimate','totalSecondsEstimate')}
result=dict(admission='NOT_AUTHORIZED',naturalUnits=0,physicalUnits=N,windows=17,
            referenceFixtureUnits=n,actualTerminalObjects=len(byhash),actualTerminalCompressedBytes=all_bytes,
            actualDBCompressedBytes=db_comp,actualOtherCompressedBytes=unique_other,
            actualDBOriginalBytes=db['size'],observedEffectiveReadBytesPerSecond=read_bps,
            observedSameContentUploadBytesPerSecond=upload_bps,
            projectedLocalThreeCopiesBytes=h['doublePlusRebuild'],
            actualFreeDiskBytes=h['diskFree'],actualMemAvailableBytes=h['availableMemory'],
            projectedLocalDiskRatio=h['diskFree']/h['doublePlusRebuild'],
            totals=totals,estimatedHours={k:v/3600 for k,v in totals.items() if 'Seconds' in k},
            estimatedMaximumWindowHours=max(r['totalSecondsEstimate'] for r in rows)/3600,
            estimatedBase64NewBytes=4*math.ceil(totals['newBytes']/3),
            localOnlyMaxWindowSeconds=max(r['computeSeconds']+r['copyColdSeconds'] for r in rows),
            continuousWindowVerified=False,naturalRemoteEntry=False,
            limits=['Linear fixture-density and time extrapolation, not upper bounds.',
                    'POST requests used existing blobs (dedup); not demonstrated fresh-byte throughput.',
                    'Assume full DB each window and incremental shared other objects; actual natural density unknown.',
                    'Readback includes batches of five and local staging writes; POST batch of six.',
                    'Excludes pack/hash, commit/rate-limit/waiting/transfer retries, host losses and extra early publications.',
                    'No authorization from timing or disk space alone.'],windowsDetail=rows)
print(json.dumps(result,indent=2))
