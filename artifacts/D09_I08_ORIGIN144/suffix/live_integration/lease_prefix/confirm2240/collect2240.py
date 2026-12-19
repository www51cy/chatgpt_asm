from pathlib import Path
import base64,gzip,hashlib,json,platform,sqlite3,subprocess
r=Path('trial2240')
def h(b):return hashlib.sha256(b).hexdigest()
def b64(b):return base64.b64encode(b).decode()
raw={str(p.relative_to(r)):p.read_text() for p in [*r.glob('*.json'),*r.glob('*/*')] if p.is_file() and not p.name.startswith('ledger')}
base=Path('source/authority/ledger.db').read_bytes()
pages={}
for p in [*r.glob('*/integrated/authority/ledger.db'),*r.glob('*/ledger.db')]:
    x=p.read_bytes()
    if h(x)!=h(base):
        pages[h(x)]=[len(x),{i:b64(x[i:i+4096]) for i in range(0,len(x),4096) if x[i:i+4096]!=base[i:i+4096]}]
journal=(r/'before/ledger.db-journal').read_bytes()
meta=dict(python=platform.python_version(),sqlite=sqlite3.sqlite_version,node=subprocess.check_output(['node','-v'],text=True).strip(),
          hashes={p:h(Path(p).read_bytes()) for p in ['run2240.py','prefix.py','live_obs_batch.py','measure.py','restore.py','deps/m5/engineering/d09/authority.py','deps/m5/engineering/d09/multi/controller.py']})
x=json.dumps(dict(raw=raw,pages=pages,journal=b64(journal),meta=meta),sort_keys=True).encode()
Path('evidence.json.gz').write_bytes(gzip.compress(x,mtime=0))
Path('SHA256SUMS').write_text(h(x)+'  evidence.json\n')
