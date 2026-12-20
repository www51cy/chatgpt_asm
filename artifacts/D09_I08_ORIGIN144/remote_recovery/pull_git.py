"""Recover an exact publication from a freshly fetched Git ref, not an old local snapshot.
Requires an authenticated normal git checkout. Only the finite synthetic fixture.
"""
import subprocess, sys, json
from pathlib import Path
import remote as r
def git(*args):
    return subprocess.check_output(['git',*args])
branch='engineering/e1-e2-u1-matrix-contract'
prefix='artifacts/D09_I08_ORIGIN144/remote_recovery/'
def pull(out,unit):
    out=Path(out);assert not out.exists()
    git('fetch','origin','refs/heads/'+branch)
    commit=git('rev-parse','FETCH_HEAD').decode().strip()
    def get(path):return git('show',commit+':'+prefix+path)
    latest=json.loads(get('LATEST.json'));assert latest['unit']==unit
    data=get('run/'+str(unit)+'.json');m=json.loads(data)
    assert r.H(data)==latest['manifestSHA'] and m['anchor']==latest['anchor']
    out.mkdir();(out/'objects').mkdir()
    (out/'manifest.json').write_bytes(data)
    for h in {h for f in m['files'] for h in f['chunks']}:
        assert len(h)==64 and set(h)<=set('0123456789abcdef')
        b=get('objects/'+h);assert r.H(b)==h;(out/'objects'/h).write_bytes(b)
    # Ref must still agree at the time the caller accepts the recovered checkpoint.
    git('fetch','origin','refs/heads/'+branch)
    assert git('rev-parse','FETCH_HEAD').decode().strip()==commit
    return dict(commit=commit,latest=latest)
if __name__=='__main__':
    print(json.dumps(pull(sys.argv[1],int(sys.argv[2]))))
