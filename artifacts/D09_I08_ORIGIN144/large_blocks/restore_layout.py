"""Restore only the fixed synthetic V3 fixture; verify linked old manifest before recovery."""
import sys,json,tempfile,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'remote_recovery'))
import remote as r
def restore(src,out,expected,previous):
    src=Path(src);m=json.loads((src/'manifest.json').read_bytes())
    old=Path(previous).read_bytes()
    assert r.H(old)==m['previous']
    oldm=json.loads(old);assert oldm['units']==272 and oldm['schema']==m['schema']
    assert oldm['anchor']==m['proof']['seal']['prev']
    return r.restore(src,out,expected,expected,terminal=True)
if __name__=='__main__':
    print(json.dumps(restore(*sys.argv[1:]),sort_keys=True))
