"""Mirror the exact existing STOPPED132 DELTA into its Git run directory; no machine execution or Git writes."""
import argparse,gzip,hashlib,json,subprocess,zipfile
from pathlib import Path,PurePosixPath
H=lambda b:hashlib.sha256(b).hexdigest()
BASE='a2c4bfee45dc1bd3b6c4b22db1676474eb4cb943'
BRANCH='engineering/e1-e2-u1-matrix-contract'
DEST=Path('artifacts/D09_M7_TAIL_ADMISSION_PREREG/live132_stopped')
DELTA='5d1f0c5444c4c142b653912faa60a7602e9ccbb11e7879bc4d148ba62adc13cd'

def need(ok,msg):
    if not ok:raise SystemExit(msg)
def records(raw):
    out={}
    for line in raw.decode().splitlines():
        h,n=line.split('  ',1);p=PurePosixPath(n)
        need(len(h)==64 and all(c in '0123456789abcdef' for c in h) and not p.is_absolute() and '..' not in p.parts and '\\' not in n and n==p.as_posix() and n not in out,'bad manifest '+n);out[n]=h
    return out

def main():
    p=argparse.ArgumentParser();p.add_argument('--repo',required=True,type=Path);p.add_argument('--delta',required=True,type=Path);p.add_argument('--apply',action='store_true');a=p.parse_args();repo=a.repo.resolve()
    def git(*args):return subprocess.check_output(['git','-C',str(repo),*args],text=True).strip()
    need(git('rev-parse','--show-toplevel')==str(repo),'repository root required');need(git('branch','--show-current')==BRANCH,'wrong branch');need(subprocess.run(['git','-C',str(repo),'merge-base','--is-ancestor',BASE,'HEAD']).returncode==0,'missing stopped commit')
    need(H(a.delta.read_bytes())==DELTA,'exact DELTA required')
    with zipfile.ZipFile(a.delta) as z:
        need(len(z.namelist())==60 and len(set(z.namelist()))==60 and z.testzip() is None,'ZIP structure/CRC');manifest=records(z.read('SHA256SUMS'));need(len(manifest)==59 and set(manifest)|{'SHA256SUMS'}==set(z.namelist()),'complete package members')
        data={n:z.read(n) for n in manifest};need(all(H(data[n])==h for n,h in manifest.items()),'package hashes');data['SHA256SUMS']=z.read('SHA256SUMS')
    raw=records(data['RAW_SHA256SUMS']);need(len(raw)==48 and set(n for n in data if n.startswith('delta/'))=={'delta/'+n+'.gz' for n in raw},'raw inventory');need(all(H(gzip.decompress(data['delta/'+n+'.gz']))==h for n,h in raw.items()),'original hashes')
    dest=repo/DEST;need(dest.is_dir() and (dest/'RAW_SHA256SUMS').read_bytes()==data['RAW_SHA256SUMS'],'remote manifest identity')
    todo={};present=0;present_raw=0
    for n,b in data.items():
        target=dest/n;need(target.resolve().is_relative_to(dest.resolve()) and target.resolve().is_relative_to(repo),'unsafe destination '+n)
        need(not any(q.is_symlink() for q in [target,*target.parents] if q!=repo.parent),'symlink destination '+n)
        if target.exists():
            need(target.is_file() and target.read_bytes()==b,'existing conflict '+n);present+=1;present_raw+=int(n.startswith('delta/'))
        else:todo[target]=b
    if a.apply:
        for path,b in todo.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(b)
        need(all((dest/n).read_bytes()==b for n,b in data.items()),'post-copy package mismatch')
        need(all(H(gzip.decompress((dest/'delta'/(n+'.gz')).read_bytes()))==h for n,h in raw.items()),'post-copy raw mismatch')
    print(json.dumps(dict(mode='apply' if a.apply else 'dry-run',head=git('rev-parse','HEAD'),package_members=60,raw_total=48,raw_present_before=present_raw,raw_missing_before=48-present_raw,new_files=len(todo),paths=[str(x.relative_to(repo)) for x in todo]),sort_keys=True,indent=2))
if __name__=='__main__':main()
