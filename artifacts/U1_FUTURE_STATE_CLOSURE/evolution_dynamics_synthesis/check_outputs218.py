import sys,hashlib
from pathlib import Path
x,y=map(Path,sys.argv[1:]);files=sorted(p for p in y.iterdir() if p.suffix in ('.csv','.json') and p.name!='package_metadata218.json')
for p in files:
    q=x/p.name
    assert q.is_file() and q.read_bytes()==p.read_bytes(),p.name
print('byte-identical derived tables and JSON:',len(files))
