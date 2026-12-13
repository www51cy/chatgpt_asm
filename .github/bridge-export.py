"""Export only selected Git blobs at a pinned commit, without target execution."""
import hashlib,json,os,re,subprocess
from pathlib import Path,PurePosixPath


def require(condition, message):
    if not condition:
        raise ValueError(message)


def git(*args, data=None, no_lazy=False):
    env=dict(os.environ)
    if no_lazy:
        env['GIT_NO_LAZY_FETCH']='1'
    return subprocess.check_output(['git',*args],input=data,env=env)


def safe(s):
    if not isinstance(s,str) or not s or '\\' in s or '\0' in s:
        return False
    p=PurePosixPath(s)
    return str(p)==s and not p.is_absolute() and all(
        x.lower() not in ('..','.git','.bridge-manifest.json') for x in p.parts)


def export(q,out=Path('bridge-out')):
    sha=q['commit']
    require(isinstance(sha,str) and re.fullmatch(r'[a-f0-9]{40}',sha),'invalid commit')
    paths,prefixes=q.get('paths',[]),q.get('prefixes',[])
    require(type(paths) is list and type(prefixes) is list and paths+prefixes
            and all(safe(x) for x in paths+prefixes),'invalid scope')
    cap=q.get('maxBytes',80000000)
    require(type(cap) is int and 0<cap<=80000000,'invalid byte limit')
    require(not out.exists(),'output already exists')
    shallow=git('rev-parse','--is-shallow-repository').strip()==b'true'
    git('fetch',*(['--unshallow'] if shallow else []),'--no-tags','--filter=blob:none','origin',sha)
    require(git('rev-parse','--is-shallow-repository').strip()==b'false','shallow history prevents batch blob fetch')
    require(git('rev-parse',sha+'^{commit}').decode().strip()==sha,'commit mismatch')
    entries=[]
    for line in git('ls-tree','-r','-z',sha,no_lazy=True).split(b'\0'):
        if not line: continue
        meta,name=line.split(b'\t',1)
        mode,kind,oid=meta.decode('ascii').split()
        name=name.decode('utf-8')
        if name not in paths and not any(name==p or name.startswith(p+'/') for p in prefixes):
            continue
        require(safe(name) and kind=='blob' and mode in ('100644','100755'),'unsafe object '+name)
        entries.append((name,oid))
    require(entries and all(any(n==p for n,_ in entries) for p in paths)
            and all(any(n==p or n.startswith(p+'/') for n,_ in entries) for p in prefixes),'missing scope')
    oids=sorted(set(oid for _,oid in entries))
    query=('\n'.join(oids)+'\n').encode('ascii')
    fmt='--batch-check=%(objectname) %(objecttype) %(objectsize)'
    rows=git('cat-file',fmt,data=query,no_lazy=True).decode('ascii').splitlines()
    require(len(rows)==len(oids),'object query mismatch')
    missing=[]
    for oid,row in zip(oids,rows):
        if row==oid+' missing': missing.append(oid)
        else: require(row.startswith(oid+' blob '),'non-blob object')
    print('selected',len(entries),'files',len(oids),'unique blobs, missing',len(missing),flush=True)
    for i in range(0,len(missing),256):
        batch=missing[i:i+256]
        git('fetch','--no-tags','--no-write-fetch-head','--recurse-submodules=no',
            '--filter=blob:none','--stdin','origin',data=('\n'.join(batch)+'\n').encode('ascii'))
    sizes={}
    rows=git('cat-file',fmt,data=query,no_lazy=True).decode('ascii').splitlines()
    require(len(rows)==len(oids),'object query mismatch after fetch')
    for oid,row in zip(oids,rows):
        fields=row.split()
        require(len(fields)==3 and fields[:2]==[oid,'blob'] and fields[2].isdigit(),'missing or invalid blob '+oid)
        sizes[oid]=int(fields[2])
    total=sum(sizes[oid] for _,oid in entries)
    require(total<=cap,'scope exceeds byte limit')
    out.mkdir()
    (out/'HEAD').write_text(sha+'\n',encoding='ascii')
    for name,oid in entries:
        data=git('cat-file','blob',oid,no_lazy=True)
        require(len(data)==sizes[oid] and hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==oid,'blob mismatch '+name)
        p=out/'payload'/name
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(data)
    print('exported',len(entries),'files',total,'bytes',flush=True)
    return {'files':len(entries),'bytes':total,'missing_fetched':len(missing)}


if __name__=='__main__':
    export(json.loads(Path('.github/bridge-request.json').read_text(encoding='utf-8')))
