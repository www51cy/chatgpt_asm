"""Extract original serialized MICRO rows. Stop after coverage export before host metadata."""
import sys,hashlib,json
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
base=Path(__file__).resolve().parent
src=base/'dependency_adapter.py'
assert __debug__ and H(src.read_bytes())=='67c51802cf77c676a05b7d9d4440539436ff0ec08f06beacbe6df9e1c0f074bc'
ns={'__name__':'adapter','__file__':str(src)}
exec(compile(src.read_text().split("    summary={")[0],str(src),'exec'),ns)
ns.update(REPO=base/'m5',DEP=base,I06FILE=base/'mat/material_versions.jsonl')
serialize=ns['J0']
with (base/'selected.jsonl').open('xb') as out:
    def capture(r):
        b=serialize(r)
        if isinstance(r,dict) and r.get('ns')=='MICRO' and any(a.get('ov') or a['e'].startswith('MATERIAL.') for a in r.get('atoms',[])):
            out.write(b+b'\n')
        return b
    ns['J0']=capture
    ns['main'](base/'stream',*sys.argv[1:])
assert H((base/'stream/dependency_coverage.csv').read_bytes())=='edc58a2097ba10d22977e4d454e50e62d2398c2bfdd07e926d2efb24bc7b63de'
