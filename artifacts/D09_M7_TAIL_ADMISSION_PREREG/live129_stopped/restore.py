"""Reconstruct stopped work originals only; do not execute live runner."""
import sys,json,gzip,hashlib
from pathlib import Path
here=Path(__file__).resolve().parent; deps=Path(sys.argv[1]).resolve(); dst=Path(sys.argv[2]).resolve(); assert not dst.exists(); dst.mkdir(); v=json.loads((here/'work_inventory.json').read_bytes()); H=lambda b:hashlib.sha256(b).hexdigest()
for n in v['directories']:(dst/n).mkdir(parents=True,exist_ok=True)
for n,h in v['files'].items():
 b=(deps/v['inherited'][n]).read_bytes() if n in v['inherited'] else gzip.decompress((here/v['delta'][n]).read_bytes()); assert H(b)==h,n; p=dst/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
assert {str(p.relative_to(dst)):H(p.read_bytes()) for p in dst.rglob('*') if p.is_file()}==v['files']; print('exact stopped files',len(v['files']))
