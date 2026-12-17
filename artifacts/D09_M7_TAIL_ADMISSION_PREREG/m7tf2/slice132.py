"""M7-T-F2 stable-host six short calls for interrupted 132nd tick; no default live run."""
import fcntl, hashlib, json, os, resource, shutil, socket, sqlite3, sys, time
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
HERE=Path(__file__).resolve().parent
INV='0e9538808be0239ab5db150d944aa39162cb343cea3b1e973da3fda4288dbf4d'
DB='eac170968250cd1f63e721b80dc5235000493d26e00441e94e673ebfe216dd53'
SOURCE='a2c4bfee45dc1bd3b6c4b22db1676474eb4cb943'
FAILED='03ba1cb700823a6fe83dfa09ba3cf2a2e97fc119'
HOST='d282-run'
ENV_BLOB='32d4e14a7613ba2d030e756c88d06411d5752ecf'
HOST_ENV=HERE.parent/'external_host_preflight_20261217/environment.json'
PRIOR='0682a458a080de5359913deda494533ba71911621718af4c3c7e212eed191bba'
ROOT='a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636'
CLOSURE='c8893a78a6044180bfe99d5807dee1a8743cc501aa6d0f6fdaebf5588ec7f9cd'
RESUME='340c996a63374746d5b73559d69c5382dadf18e0c1afb86dc7ea2d036a6c2628'
REF='6ed7b9bd2c6079bac85e0bedbf816951b1a81171b6d064a15879e1d7139bedde'
RESIDUE='m3-active-nzmsa1ji'
MARK='TF_IN_PROGRESS.json'; FAIL='TF_FAILURE.json'; ORIGIN='TF_ORIGIN.json'; LOG='TF_OPERATIONS.jsonl'
FIRST=(2240,2227,4610)
def need(b,s):
    if not b:raise ValueError(s)
def sha(p):return H(p.read_bytes())
def tok(t):return tuple(t[k] for k in ('u','a','v'))
def sync(p):
    fd=os.open(p,os.O_RDONLY);os.fsync(fd);os.close(fd)
def put(p,x):
    with p.open('xb') as f:f.write(J(x));f.flush();os.fsync(f.fileno())
    sync(p.parent)
def cut(k):return f'TF_CUT-{k}.json'
def inventory(p,exclude=()):return {str(f.relative_to(p)):sha(f) for f in p.rglob('*') if f.is_file() and str(f.relative_to(p)) not in exclude}
def dirs(p):return sorted(str(f.relative_to(p)) for f in p.rglob('*') if f.is_dir())
def ro(p):return sqlite3.connect((p/'integrated/authority/ledger.db').as_uri()+'?mode=ro&immutable=1',uri=True)
def plan(k):
    need(type(k) is int and 0<=k<=5,'slice range')
    if k==0:return FIRST,(2240,2227,4611),(('observe',2240,'READY'),)
    if k==5:return (2244,2227,4619),(2244,2244,4620),(('packSegment',2244,'READY'),('confirmArchive',2244,'READY'),('reclaim',2244,'READY'))
    i=2240+k;v=4611+2*(k-1)
    return (i-1,2227,v),(i,2227,v+2),(('advance',i,'PENDING_CONFIRM'),('confirmUnit',i,'OBSERVATION_INCOMPLETE'),('observe',i,'READY'))
def gate(approval):
    need(approval.is_file(),'NO_NEW_AUTHORIZATION');a=json.loads(approval.read_bytes())
    want=dict(decision='A_SLICE132_TF2_AFTER_D_READY',source_commit=SOURCE,start_db_sha256=DB,inventory_sha256=INV,root=ROOT,prior=PRIOR,range=[2241,2244],slices=[0,1,2,3,4,5],reference_sha256=REF,failure_commit=FAILED,authorized_host=HOST,host_environment_git_blob=ENV_BLOB)
    need(all(a.get(k)==v for k,v in want.items()),'NO_NEW_AUTHORIZATION')
    need(all(isinstance(a.get(k),str) and len(a[k])==40 and all(c in '0123456789abcdef' for c in a[k]) for k in ('stopped_d_commit','frozen_commit','d_review_commit','a_authorization_commit')),'commit identity')
    need(a.get('sha256')=={'slice132.py':sha(HERE/'slice132.py'),'PROTOCOL.md':sha(HERE/'PROTOCOL.md'),'closure.py':CLOSURE,'resume.py':RESUME},'frozen source identity')
    return sha(approval)
def host_check():
    e=json.loads(HOST_ENV.read_bytes())
    got=dict(hostname=socket.gethostname(),machine_id=Path('/etc/machine-id').read_text().strip(),boot_id=Path('/proc/sys/kernel/random/boot_id').read_text().strip())
    need(got=={k:e.get(k) for k in got},'host identity')
def source_check(root,source,evidence):
    need(sha(evidence/'inventory.json')==INV,'source inventory identity');x=json.loads((evidence/'inventory.json').read_bytes())
    need(len(x['files'])==2359 and inventory(source)==x['files'] and dirs(source)==x['dirs'],'source exact inventory')
    need(x['files']['integrated/authority/ledger.db']==DB and sha(source/'tail-reference-132.json')==REF,'source DB/reference')
    need(sha(root/'m7tc/closure.py')==CLOSURE and sha(root/'m7tc/resume.py')==RESUME,'frozen dependencies')
    need(shutil.disk_usage(root).free>=12*1024**3 and resource.getrlimit(resource.RLIMIT_NOFILE)[1]>=512,'resource guard')
    return x

def original_files(source,work,x,k):
    need(inventory(source)==x['files'] and dirs(source)==x['dirs'],'source changed')
    found=inventory(work);reclaimed={f'integrated/writer/units/{i:012d}.unit' for i in range(2228,2241)} if k==5 else set()
    for n,h in x['files'].items():
        if n=='integrated/authority/ledger.db':continue
        if n in reclaimed:need(n not in found,'reclaim incomplete '+n)
        else:need(found.get(n)==h,'old file changed '+n)
    return found

def run(root,source,evidence,work,approval,k):
    start=time.monotonic();ah=gate(approval);initial,final,ops=plan(k)
    need(not work.is_relative_to(source) and not source.is_relative_to(work) and not work.is_relative_to(evidence) and not evidence.is_relative_to(work),'distinct work')
    need(work.parent.is_dir(),'work parent missing')
    host_check()
    x=source_check(root,source,evidence)
    resource.setrlimit(resource.RLIMIT_NOFILE,(512,resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
    sys.path.insert(0,str(root/'m7tc'));import closure as c
    sys.path.insert(0,str(root/'m5/design'));p=c.t.p;need(sha(root/'m5/run/integrated/authority/ledger.db')==p.DB,'M5 identity')
    m,base,_,_=c.configure(root/'m5',allow_advance=True);m.reset()
    class Restricted(base):
        def act(self,op,i=0,cut=None):
            need(cut is None and ((op,i)==('recover',0) or (op,i) in [(o,j) for o,j,_ in ops]),'operation outside slice');return super().act(op,i,cut)
        def publish(self,*a,**kw):raise ValueError('NO_PUBLICATION')
    identity=dict(approval_sha256=ah,source_commit=SOURCE,inventory_sha256=INV)
    lockpath=work.with_name(work.name+'.tf.lock')
    fd=os.open(lockpath,os.O_WRONLY|os.O_CREAT|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'wb') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if k==0:
            need(not work.exists(),'slice0 requires fresh work');shutil.copytree(source,work);need(inventory(work)==x['files'] and dirs(work)==x['dirs'],'copy identity');put(work/ORIGIN,identity)
        else:
            need(work.is_dir() and json.loads((work/ORIGIN).read_bytes())==identity,'origin identity')
            need(not (work/MARK).exists() and not (work/FAIL).exists(),'STOPPED')
            prev=work/cut(k-1);pr=json.loads(prev.read_bytes());need(pr['slice']==k-1 and pr['approval_sha256']==ah and tuple(pr['final'])==initial,'previous cut')
            need(H(J(inventory(work,(cut(k-1),))))==pr['inventory_sha256'] and dirs(work)==pr['dirs'],'previous cut original bytes')
        need(not (work/MARK).exists() and not (work/FAIL).exists() and not (work/cut(k)).exists(),'STOPPED or duplicate')
        put(work/MARK,dict(slice=k,initial=initial,approval_sha256=ah))
        a=None
        try:
            a=Restricted(work/'integrated');need(tok(a.l.state())==initial and a.l.one('select digest from publication where g=7')==(PRIOR,),'initial authority')
            if k==0:
                old=list(a.w.glob('m3-active-*'));need(len(old)==1 and old[0].name==RESIDUE and old[0].is_dir() and not old[0].is_symlink() and not list(old[0].iterdir()),'residue identity');old[0].rename(a.w/('preserved-'+RESIDUE));sync(a.w)
            c.check(m,Restricted);r=a.act('recover');need(tok(r['token'])==initial and r['status']==('OBSERVATION_INCOMPLETE' if k==0 else 'READY'),'reopen')
            need(a.worker_head['index']==initial[0] and a.worker_head['digest']==sha(work/'plain'/m.name(initial[0])),'reopen head')
            for op,i,status in ops:
                c.check(m,Restricted);z=a.act(op,i);need(z['status']==status,'unexpected '+op)
                if op=='advance':need((a.l.s/m.name(i)).read_bytes()==(work/'plain'/m.name(i)).read_bytes(),'reference disagreement')
                with (work/LOG).open('ab') as f:f.write(J(dict(slice=k,op=op,i=i,result=z)));f.flush();os.fsync(f.fileno())
            u,arch,v=final;need(tok(a.l.state())==final and a._obs_complete() and not a.stage.exists() and a.l.one('select count(*) from conflicts')==(0,),'clean cut')
            need({q.name for q in a.l.s.iterdir()}=={m.name(i) for i in range(arch+1,u+1)},'retained source coverage')
            need(a.worker_head==dict(index=u,digest=sha(work/'plain'/m.name(u)),state=json.loads((work/'plain'/m.name(u)).read_bytes())['after']),'head')
            need(a.l.history()==[(work/'plain'/m.name(i)).read_bytes() for i in range(1,u+1)],'full history')
            with ro(source) as old:
                for t,delta in [('units',u-2240),('issued',u-2240),('obs',u-2239),('archives',int(k==5)),('requests',v-4610),('publication',0),('conflicts',0)]:
                    before=set(old.execute('select * from '+t));after=set(a.l.sql('select * from '+t));need(before<=after and len(after-before)==delta,'authority delta '+t)
            advances=sum(w['kind']=='advance' for w in m.WORKER_CALLS);need(advances==int(1<=k<=4),'advance count')
            head=a.worker_head; a.close();a=None
            found=original_files(source,work,x,k);found.pop(MARK)
            elapsed=time.monotonic()-start
            put(work/cut(k),dict(slice=k,initial=initial,final=final,head=head,approval_sha256=ah,inventory_sha256=H(J(found)),dirs=dirs(work),new_advances=advances,elapsed_s=round(elapsed,6)))
            (work/MARK).unlink();sync(work)
            print((work/cut(k)).read_text(),end='')
        except BaseException as e:
            if not (work/FAIL).exists():put(work/FAIL,dict(slice=k,error=repr(e)))
            raise
        finally:
            if a is not None:a.close()

if __name__=='__main__':
    args=sys.argv[1:]
    if args==['plan']:
        print(json.dumps([dict(slice=k,initial=plan(k)[0],final=plan(k)[1],operations=plan(k)[2]) for k in range(6)],indent=2))
    elif len(args)==7 and args[0]=='run':run(*(Path(x).resolve() for x in args[1:6]),int(args[6]))
    else:raise ValueError('plan | run root source evidence work approval slice')
