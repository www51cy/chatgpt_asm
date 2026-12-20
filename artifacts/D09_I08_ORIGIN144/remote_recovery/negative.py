"""Negative fixture imports only; no machine advance."""
import json, shutil, sys, tempfile
from pathlib import Path
import remote as r
src=Path(sys.argv[1]).resolve()
data=(src/'manifest.json').read_bytes();m=json.loads(data);h=r.H(data)
passed=[]
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    def bad(name,mutate=lambda p:None,expected=h,latest=h,remake=False):
        s=root/(name+'-input');d=root/(name+'-restore')
        shutil.copytree(src,s);mutate(s)
        if remake:expected=latest=r.H((s/'manifest.json').read_bytes())
        try:r.restore(s,d,expected,latest)
        except (AssertionError,FileNotFoundError,ValueError):pass
        else:raise AssertionError(name)
        assert not d.exists()
        passed.append(name)
    def manifest(s,change):
        p=s/'manifest.json';x=json.loads(p.read_bytes());change(x);p.write_bytes(r.J(x))
    bad('wrong_manifest_digest',expected='1'*64)
    bad('stale_publication',latest='2'*64)
    bad('missing_object',lambda p:next((p/'objects').iterdir()).unlink())
    bad('corrupt_object',lambda p:next((p/'objects').iterdir()).write_bytes(b'bad'))
    bad('extra_object',lambda p:(p/'objects'/'unexpected').write_bytes(b'bad'))
    bad('path_escape',lambda p:manifest(p,lambda x:x['files'][0].update(path='store/../../escape')),remake=True)
    bad('wrong_anchor',lambda p:manifest(p,lambda x:x.update(anchor='3'*64)),remake=True)
    bad('wrong_raw_digest',lambda p:manifest(p,lambda x:x['files'][0].update(sha='4'*64)),remake=True)
    bad('duplicate_path',lambda p:manifest(p,lambda x:x['files'].append(x['files'][0])),remake=True)
    d=root/'error';r.restore(src,d,h,h);(d/'STOPPED_ERROR').touch()
    try:r.check(d,m['anchor'])
    except AssertionError:passed.append('stopped_error')
    else:raise AssertionError('stopped_error')
print(json.dumps(dict(rejections=passed,passed=len(passed),naturalUnits=0)))
