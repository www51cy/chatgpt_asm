"""Test evidence and stop gates only. Does not call main or create authority."""
from execute_once import review,unused,digest,ENTRY,HERE,Path,json
from tempfile import TemporaryDirectory
import sys
def verify(folder):
    verdict=review(folder)['verdict']
    if digest(HERE/'regression_v2.py')!=ENTRY:raise ValueError('entry')
    refused=[]
    def reject(label,fn):
        try:fn()
        except (ValueError,FileNotFoundError):refused.append(label)
        else:raise AssertionError(label)
    with TemporaryDirectory() as tmp:
        t=Path(tmp)
        for name in ['audit_verify.py','audit_verified.json']:
            (t/name).write_bytes((folder/name).read_bytes())
        for name in ['audit_verify.py','audit_verified.json']:
            f=t/name;original=f.read_bytes()
            f.unlink();reject('missing '+name,lambda:review(t))
            f.write_bytes(original+b' ');reject('altered '+name,lambda:review(t))
            f.write_bytes(original)
        a=t/'once';w=t/'work'
        unused(a,w);a.touch();reject('existing claim',lambda:unused(a,w))
        a.unlink();w.mkdir();reject('existing work',lambda:unused(a,w))
        w.rmdir();w.symlink_to(t/'missing');reject('dangling work link',lambda:unused(a,w))
    print(json.dumps(dict(verdict=verdict,refused=refused,entry=ENTRY,advance=0,approval_created=False),sort_keys=True,indent=2))
if __name__=='__main__':verify(Path(sys.argv[1]))
