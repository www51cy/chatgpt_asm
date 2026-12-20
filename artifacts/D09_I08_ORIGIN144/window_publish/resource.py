"""Linear fixture-based resource scenarios, never natural upper bounds."""
import json,shutil
from pathlib import Path
here=Path(__file__).resolve().parent
t=json.loads((here/'end_repack.json').read_text())['result'];before=json.loads((here/'observed_before_rehost.json').read_text())
N=1164297;W=69632;ends=list(range(W,N,W))+[N]
r=t['rawBytes']/t['units'];z=t['encodedBytes']/t['units']
seconds=before['mid']['runSeconds']+before['end']['runSeconds']
print(json.dumps(dict(fixtureCap=4352,naturalWindow=W,ratio=W/4352,windowEnds=ends,finalRawLinear=int(r*N),finalEncodedLinear=int(z*N),twoRawPlusEncodedLinear=int((2*r+z)*N),totalFullColdLinear=int(z*sum(ends)),localHoursLinear=seconds*N/4080/3600,workspaceFreeNow=shutil.disk_usage(here).free,previousTmpfsFreeObserved=5088858112,continuousWindowVerified=False,naturalUnits=0,caveat='Non-upper-bound fixture slope, no natural scale validation; excludes growth, extra overhead, transport and rechecks.'),indent=2))
