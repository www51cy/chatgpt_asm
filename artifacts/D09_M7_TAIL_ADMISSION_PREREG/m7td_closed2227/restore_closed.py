"""Restore archived recovery evidence without running the machine or writing the source."""
import sys,json,hashlib,gzip,shutil
from pathlib import Path
from verify_closed import inventory,dirs
H=lambda b:hashlib.sha256(b).hexdigest()
def main(source,evidence,work):
    idx=json.loads((evidence/'inventory.json').read_bytes())
    assert not work.exists() and not work.is_relative_to(source) and not source.is_relative_to(work)
    assert inventory(source)==idx['source'] and dirs(source)==idx['source_dirs']
    shutil.copytree(source,work)
    for name in idx['removed']:(work/name).unlink()
    for name in idx['removed_dirs']:(work/name).rmdir()
    for name in idx['added_dirs']:(work/name).mkdir()
    for name in idx['changed']:
        raw=gzip.decompress((evidence/'delta'/(name+'.gz')).read_bytes());assert H(raw)==idx['files'][name];(work/name).write_bytes(raw)
    assert inventory(work)==idx['files'] and dirs(work)==idx['dirs'] and inventory(source)==idx['source']
    print('exact closed files',len(idx['files']))
if __name__=='__main__':main(*(Path(x).resolve() for x in sys.argv[1:]))
