"""Reconstruct the preregistered input; zero machine ticks."""
import hashlib,json
from collections import Counter
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[2]
old=json.loads((here.parent/'u1_evo/natural75.json').read_text())
new=json.loads((here/'protocol79.json').read_text())
raw=(root/old['input']['path']).read_bytes()
assert hashlib.sha256(raw).hexdigest()==old['input']['sha256']
s=raw.decode('utf-8'); t=s[:3340]+s[3340:][::-1]
assert len(t)==new['input']['chars'] and Counter(s)==Counter(t)
b=t.encode('utf-8');assert hashlib.sha256(b).hexdigest()==new['input']['sha256']
out=root/new['input']['path']
if out.exists():assert out.read_bytes()==b
else:out.write_bytes(b)
print(new['input']['sha256'])
