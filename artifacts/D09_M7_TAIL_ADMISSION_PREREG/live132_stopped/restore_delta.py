"""Restore exact stopped132 from the previously audited closed2227, no machine execution."""
import sys,json,hashlib,gzip,shutil
from pathlib import Path
from check_stopped import inv,dirs
H=lambda b:hashlib.sha256(b).hexdigest()
def main(source,evidence,work):
    x=json.loads((evidence/'inventory.json').read_bytes())
    assert not work.exists() and not work.is_relative_to(source) and not source.is_relative_to(work)
    assert inv(source)==x['source'] and dirs(source)==x['source_dirs']
    shutil.copytree(source,work)
    for n in x['added_dirs']:(work/n).mkdir()
    for n in x['changed']:
        b=gzip.decompress((evidence/'delta'/(n+'.gz')).read_bytes());assert H(b)==x['files'][n];p=work/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
    assert inv(work)==x['files'] and dirs(work)==x['dirs'] and inv(source)==x['source']
    print('exact stopped files',len(x['files']))
if __name__=='__main__':main(*(Path(x).resolve() for x in sys.argv[1:]))
