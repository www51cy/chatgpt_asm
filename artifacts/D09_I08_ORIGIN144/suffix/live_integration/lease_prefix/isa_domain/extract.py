from pathlib import Path
import json,hashlib,base64,runpy,contextlib,io,sys
def H(b):return hashlib.sha256(b).hexdigest()
folder=Path(sys.argv[1]).resolve()
import os
here=Path.cwd()
os.chdir(folder)
try:
    buf=io.StringIO()
    with contextlib.redirect_stdout(buf):d=runpy.run_path('audit_resident.py')
    assert json.loads(buf.getvalue())==json.loads(Path('verified.json').read_bytes())
finally:os.chdir(here)
def row(i):return json.loads(d['gold'][i])
def state(i):
    b=row(i)['state']['state']
    assert len(base64.b64decode(b))==479
    return b
out=[]
for t in range(144):
    i=17*t+14
    out.append(dict(t=t,pre=state(i-1),post=state(i),event=row(i)['events'],gate=row(i-3)['events']))
Path('states.json').write_text(json.dumps(dict(pairs=out,end=state(2448),head=H(d['gold'][2448])),separators=(',',':')))
# Verify every reported gate attempt at its historical input and output.
def content(i):
    z=int.from_bytes(base64.b64decode(state(i)),'little')
    return [(z>>(2665+34+2*k))&3 for k in range(92)]
for t in range(144):
    i=t*17+11
    a,b=content(i-1),content(i)
    event=row(i)['events'][0]
    assert event['op']=='GATE'
    v=event['attempt']
    if v:
        assert a[v['cell']]==v['old'] and b[v['cell']]==v['value']
        a[v['cell']]=v['value']
    assert a==b==content(i+2)
