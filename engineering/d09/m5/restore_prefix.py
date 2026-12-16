"""Reconstruct M4 source from the unchanged prefix of the full M5 archive plus original DB."""
import hashlib,json,shutil,sys
from pathlib import Path
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
root=Path(sys.argv[1]).resolve();dst=Path(sys.argv[2]).resolve();assert not dst.exists();dst.mkdir()
files=json.loads((root/'prefix_inventory.json').read_bytes());db='integrated/authority/ledger.db'
for k,h in files.items():
    src=root/'prefix_ledger.db' if k==db else root/'run'/k
    p=dst/k;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,p);assert H(p)==h
for d in json.loads((root/'prefix_directories.json').read_bytes()):(dst/d).mkdir(parents=True,exist_ok=True)
print('PREFIX VERIFIED',len(files))
