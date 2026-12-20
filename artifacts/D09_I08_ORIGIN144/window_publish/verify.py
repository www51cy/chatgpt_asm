"""Negative controls of the general window transport, no advance."""
import sys,json,shutil,tempfile,fcntl
from pathlib import Path
import publish as p
def verify(src,paused):
    src=Path(src);paused=Path(paused)
    ptr=json.loads((src/'LATEST.json').read_bytes());m=json.loads((src/'manifest.json').read_bytes())
    expected=ptr['manifestSHA'];prev=ptr['previous'];rejected=[]
    def reject(name,fn):
        try:fn()
        except (AssertionError,FileNotFoundError,KeyError,ValueError,RuntimeError,OSError):rejected.append(name)
        else:raise AssertionError('accepted '+name)
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp);out=tmp/'out'
        def restore(s=src,e=expected,l=expected,pv=prev,mode='fixture',auth=None):
            return p.restore(s,out,e,l,s/'prior.json',pv,mode,auth)
        reject('stale_latest',lambda:restore(l=prev))
        reject('wrong_previous',lambda:restore(pv='a'*64))
        reject('natural_missing_authority',lambda:restore(mode='origin',auth=tmp/'missing'))
        bad=tmp/'bad';shutil.copytree(src,bad)
        f=next(f for f in m['files'] if f['path'].startswith('store/writer/units/'))
        h=f['chunks'][0];obj=bad/'objects'/h;b=obj.read_bytes()
        obj.write_bytes(bytes([b[0]^1])+b[1:])
        reject('corrupt_active_tail',lambda:restore(s=bad))
        obj.unlink()
        reject('missing_active_tail',lambda:restore(s=bad))
        assert not out.exists()
        badpaused=tmp/'paused';shutil.copytree(paused,badpaused)
        (badpaused/f['path']).unlink()
        reject('missing_tail_at_pack',lambda:p.pack(badpaused,out,ptr['anchor'],'fixture',src/'prior.json',prev))
        assert not out.exists()
        (badpaused/'STOPPED_ERROR').touch()
        reject('error_stop',lambda:p.check(badpaused,ptr['anchor'],'fixture',p.w.ZERO))
        with (paused/'lock').open('rb') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            reject('busy_writer',lambda:p.pack(paused,out,ptr['anchor'],'fixture',src/'prior.json',prev))
        reject('wrong_local_anchor',lambda:p.pack(paused,out,'1'*64,'fixture',src/'prior.json',prev))
        assert not out.exists()
    return rejected
if __name__=='__main__':print(json.dumps(dict(rejections=verify(*sys.argv[1:]),naturalUnits=0),indent=2))
