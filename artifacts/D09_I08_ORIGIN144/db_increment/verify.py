"""Repeat cold restore, exact inventory, original bytes and negative controls."""
import json,sys,tempfile,shutil,gzip,time,fcntl
from pathlib import Path
import publication as p
import delta
def verify(cold,out,reference,paused_capture):
    cold=Path(cold);out=Path(out);reference=Path(reference)
    pointer=json.loads((cold/'LATEST.json').read_bytes())
    base=cold/'base';tip=cold/'tip';expected=pointer['manifestSHA'];previous=pointer['previous']
    t=time.monotonic();proof=p.restore(base,tip,out,expected,expected,previous)
    secs=time.monotonic()-t
    files=sorted(x.relative_to(reference) for x in reference.rglob('*') if x.is_file())
    assert files==sorted(x.relative_to(out) for x in out.rglob('*') if x.is_file())
    for f in files:assert (reference/f).read_bytes()==(out/f).read_bytes()
    assert p.r.w.inventory(reference)==p.r.w.inventory(out)
    m=json.loads((tip/'manifest.json').read_bytes());f=p.dbentry(m);meta=f['delta']
    a=json.loads((base/'manifest.json').read_bytes());ba=p.filebytes(p.dbentry(a),base/'objects')
    gz=b''.join((tip/'objects'/h).read_bytes() for h in meta['chunks'])
    rejects=[]
    def reject(name,fn):
        try:fn()
        except (AssertionError,FileNotFoundError,ValueError,KeyError,RuntimeError,OSError):rejects.append(name)
        else:raise AssertionError('accepted '+name)
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp);bad=tmp/'out'
        reject('wrong-previous',lambda:p.restore(base,tip,bad,expected,expected,'0'*64))
        reject('stale-latest',lambda:p.restore(base,tip,bad,expected,previous,previous))
        reject('wrong-base-bytes',lambda:delta.decode(ba[:-1]+bytes([ba[-1]^1]),gz,meta))
        reject('bad-target-sha',lambda:delta.decode(ba,gz,dict(meta,targetSHA='0'*64)))
        corrupt=tmp/'tip';shutil.copytree(tip,corrupt)
        obj=corrupt/'objects'/meta['chunks'][0];original=obj.read_bytes()
        obj.write_bytes(bytes([original[0]^1])+original[1:])
        reject('corrupt-object',lambda:p.restore(base,corrupt,bad,expected,expected,previous))
        obj.unlink()
        reject('missing-object',lambda:p.restore(base,corrupt,bad,expected,expected,previous))
        assert not bad.exists()
        orig=p.r.w.ROOT/'i08-local-authority-v2';existed=orig.exists()
        reject('origin-missing-authorization',lambda:p.paused(orig,'1'*64,'origin',tmp/'absent'))
        assert orig.exists()==existed
        reject('wrong-paused-anchor',lambda:p.paused(Path(paused_capture),'1'*64,'fixture'))
        with (Path(paused_capture)/'lock').open('rb') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            reject('busy-paused-writer',lambda:p.paused(Path(paused_capture),a['anchor'],'fixture'))
    return dict(files=len(files),inventory=p.r.w.inventory(out),units=proof['units'],rawSHA=proof['rawSHA'],
                token=proof['seal']['state']['token'],seconds=secs,rejections=rejects,naturalUnits=0)
if __name__=='__main__':print(json.dumps(verify(*sys.argv[1:]),sort_keys=True,indent=2))
