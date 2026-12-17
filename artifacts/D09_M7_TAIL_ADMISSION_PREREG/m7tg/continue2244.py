"""Bounded continuation of actual closed tick132. Default no advance."""
import fcntl,gzip,hashlib,json,os,resource,shutil,socket,sqlite3,subprocess,sys,tempfile,time
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parent; REPO=ROOT/'m5'
sys.path.insert(0,str(ROOT/'m7tc'))
import closure as c
p=c.t.p; need=c.t.need
START=2244; END=2448
INV='9c6bc8b719b01aba21cf75e83d4fdc04cdcbbf0200fdeb10019831f86c5daeb2'
DB='81aa9e4ecf69121fc76828f884d5ee9b41fbc0ab5f8d9ec504526c75c70356e0'
PRIOR='0682a458a080de5359913deda494533ba71911621718af4c3c7e212eed191bba'
SOURCE='eb8ef9dd2b7301df1a797062457c0a07b113ad1a'; CUT='b086ff19a00683a165cf6e160cc8022d82dd7998ff290502f8571db15f7ea286'; TERMINAL='cc3b31bfb317a13a936ae15a2784339c5abebb71667ea2a689f8fd0efe008b52'
CLOSURE='c8893a78a6044180bfe99d5807dee1a8743cc501aa6d0f6fdaebf5588ec7f9cd'
RESUME='340c996a63374746d5b73559d69c5382dadf18e0c1afb86dc7ea2d036a6c2628'
def inv(q):return {str(f.relative_to(q)):p.filehash(f) for f in q.rglob('*') if f.is_file()}
def dirs(q):return sorted(str(f.relative_to(q)) for f in q.rglob('*') if f.is_dir())
def ro(q):return sqlite3.connect((q/'integrated/authority/ledger.db').as_uri()+'?mode=ro&immutable=1',uri=True)
def token(t):return (t['u'],t['a'],t['v'])
def boundary(u):return (u,u,2*u+u//17)
def source_check(source,evidence):
    raw=gzip.decompress((evidence/'state/work132_inventory.json.gz').read_bytes());need(p.H(raw)==INV,'source inventory identity')
    x=json.loads(raw);need(len(x['files'])==2360 and inv(source)==x['files'] and dirs(source)==x['dirs'],'source exact inventory')
    need(p.filehash(source/'integrated/authority/ledger.db')==DB,'source DB identity')
    need(p.filehash(source/'TF_CUT-5.json')==CUT and p.filehash(evidence/'state/terminal_check.json')==TERMINAL,'source cut identity')
    cut=json.loads((source/'TF_CUT-5.json').read_bytes());terminal=json.loads((evidence/'state/terminal_check.json').read_bytes());r=dict(final=terminal['terminal_token_full'],head=cut['head'])
    need(tuple(cut['final'])==boundary(START)==token(r['final']) and cut['new_advances']==0 and r['head']['index']==START and r['head']['digest']==r['final']['unit'],'closure result')
    need((source/'IN_PROGRESS.json').is_file() and (source/'TAIL_IN_PROGRESS.json').is_file() and not any((source/n).exists() for n in ('TF_IN_PROGRESS.json','TF_FAILURE.json','TG_IN_PROGRESS.json','TG_FAILURE.json','TG_ORIGIN.json')),'inherited stop identity')
    need(p.filehash(ROOT/'m7tc/closure.py')==CLOSURE and p.filehash(ROOT/'m7tc/resume.py')==RESUME and p.filehash(REPO/'run/integrated/authority/ledger.db')==p.DB,'frozen dependencies')
    need(shutil.disk_usage(ROOT).free>=12*1024**3 and resource.getrlimit(resource.RLIMIT_NOFILE)[1]>=512,'resource guard')
    return x,r

def gate(approval):
    need(approval.is_file(),'NO_NEW_AUTHORIZATION');a=json.loads(approval.read_bytes())
    need(a.get('decision')=='A_CONTINUE_2244_AFTER_D_READY' and a.get('range')==[2245,2448] and a.get('source_commit')==SOURCE and a.get('authorized_host')=='d282-run' and a.get('start_db_sha256')==DB and a.get('inventory_sha256')==INV and a.get('root')==p.ROOT and a.get('prior')==PRIOR,'NO_NEW_AUTHORIZATION')
    need(all(isinstance(a.get(k),str) and len(a[k])==40 and all(ch in '0123456789abcdef' for ch in a[k]) for k in ('frozen_commit','closure_d_commit','d_review_commit','a_authorization_commit')),'commit identity')
    need(a.get('sha256')=={'continue2244.py':p.filehash(HERE/'continue2244.py'),'PROTOCOL.md':p.filehash(HERE/'PROTOCOL.md'),'closure.py':CLOSURE,'resume.py':RESUME},'frozen source mismatch')
    return p.filehash(approval)

def configured(allow=False):
    resource.setrlimit(resource.RLIMIT_NOFILE,(512,resource.getrlimit(resource.RLIMIT_NOFILE)[1]));sys.path.insert(0,str(REPO/'design'));m,cls,_,_=c.configure(REPO,allow_advance=allow);m.reset();return m,cls

def preserved(source,work,x,a=None,published=False):
    need(inv(source)==x['files'] and dirs(source)==x['dirs'],'source changed')
    for n,h in x['files'].items():
        if n=='integrated/authority/ledger.db':continue
        f=work/n
        if f.is_file():need(p.filehash(f)==h,'inherited '+n)
        else:
            prefix='integrated/writer/'
            need(published and a is not None and n.startswith(prefix) and n[len(prefix):] in p.names(8),'unexpected missing '+n)
            need(a.reader.packed(f) and p.H(a.reader.read(f))==h,'packed original '+n)

def qualify(source,evidence):
    x,r=source_check(source,evidence);m,cls=configured()
    with tempfile.TemporaryDirectory(prefix='m7tg-') as tmp:
        w=Path(tmp)/'work';shutil.copytree(source,w);need(inv(w)==x['files'],'copy identity');a=cls(w/'integrated')
        try:
            need(a.act('recover')==dict(token=r['final'],status='READY') and a.worker_head==r['head'],'reopen')
            need(a._obs_complete() and a.l.history()==[(w/'plain'/m.name(i)).read_bytes() for i in range(1,START+1)],'history')
            need(a.l.one('select count(*) from requests')==(4620,) and a.l.one('select digest from publication where g=7')==(PRIOR,),'authority')
            neg={}
            for op,i in [('advance',2245),('confirmUnit',2245),('observe',2245),('packSegment',2261)]:
                try:a.act(op,i)
                except ValueError as e:neg[op]=str(e)
                else:raise ValueError('unauthorized '+op)
            try:a.publish()
            except ValueError as e:neg['publish']=str(e)
            else:raise ValueError('unauthorized publish')
            need(not any(w['kind']=='advance' for w in m.WORKER_CALLS) and a.l.state()==r['final'],'zero advance')
            out=dict(status='READY_2244_ZERO_ADVANCE_WAIT_D',token=a.l.state(),head=a.worker_head,leases=len(a.seals),history_rows=START,requests=4620,negative=neg,new_advances=0,new_authority_transactions=0)
        finally:a.close()
        need(inv(w)==x['files'] and dirs(w)==x['dirs'] and inv(source)==x['files'] and dirs(source)==x['dirs'],'original bytes')
    out['source_and_copy_files']=2360;print(json.dumps(out,sort_keys=True,indent=2))

def log(path,obj):
    with path.open('a') as f:f.write(json.dumps(obj,separators=(',',':'))+'\n');f.flush();os.fsync(f.fileno())

def run(source,evidence,work,approval,tick):
    ah=gate(approval);need(133<=tick<=144,'tick range');need(socket.gethostname()=='d282-run','qualified host identity')
    need(work.parent.is_dir() and not work.parent.is_symlink(),'work parent')
    need(all(not work.is_relative_to(q) and not q.is_relative_to(work) for q in (source,evidence)),'distinct work')
    lockpath=work.with_name(work.name+'.tg.lock')
    with os.fdopen(os.open(lockpath,os.O_WRONLY|os.O_CREAT|os.O_NOFOLLOW,0o600),'wb') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);run_locked(source,evidence,work,ah,tick)

def run_locked(source,evidence,work,ah,tick):
    x,r=source_check(source,evidence);started=time.monotonic()
    need(not work.is_relative_to(source) and not source.is_relative_to(work),'distinct work')
    marker=work/'TG_IN_PROGRESS.json';origin=work/'TG_ORIGIN.json'
    identity=dict(inventory_sha256=INV,source_db_sha256=DB,approval_sha256=ah,source_commit=SOURCE)
    if not work.exists():
        need(tick==133,'first tick');shutil.copytree(source,work);need(inv(work)==x['files'],'copy identity');p.durable(origin,p.J(identity))
    need(origin.is_file() and json.loads(origin.read_bytes())==identity,'origin identity')
    need(not marker.exists() and not (work/'TG_FAILURE.json').exists(),'PRESERVED_INCOMPLETE_RUN')
    need(not (work/f'tg-tick-{tick}.json').exists(),'duplicate tick')
    if tick==133:need({n:h for n,h in inv(work).items() if n!='TG_ORIGIN.json'}==x['files'] and dirs(work)==x['dirs'],'first copy identity')
    else:
        name=f'tg-tick-{tick-1}.json';prev=json.loads((work/name).read_bytes());found=inv(work);found.pop(name)
        need(prev['approval_sha256']==ah and token(prev['final'])==boundary((tick-1)*17) and prev['inventory_sha256']==p.H((json.dumps(found,sort_keys=True,separators=(',',':'))+'\n').encode()) and prev['dirs']==dirs(work),'previous cut identity')
    preserved(source,work,x);m,cls=configured(True);plain=work/'plain'
    p.durable(marker,p.J(dict(initial_boundary=boundary((tick-1)*17),approval_sha256=ah,tick=tick)))
    a=cls(work/'integrated')
    try:
        start=a.l.state();u=start['u'];need(u==(tick-1)*17 and START<=u<END and token(start)==boundary(u),'clean next boundary')
        if u==START:need(start==r['final'] and p.filehash(work/'integrated/authority/ledger.db')==DB,'first slice origin')
        else:
            prev=json.loads((work/f'tg-tick-{tick-1}.json').read_bytes());need(prev['final']==start and prev['approval_sha256']==ah,'previous slice identity')
        need(a.l.one('select digest from publication where g=7')==(PRIOR,) and len(list(plain.glob('*.unit')))==u,'prefix identity')
        c.check(m,cls);need(a.act('recover')==dict(token=start,status='READY'),'recovery')
        ref=json.loads(subprocess.check_output(['node',str(ROOT/'m7tail/reference144.js'),str(plain),str(u+1),str(u+17)]))
        need(ref['before']==a.worker_head and ref['advances']==17,'reference origin');p.durable(work/f'tg-reference-{tick}.json',p.J(ref))
        def op(o,i=0,status=None):
            c.check(m,cls);z=a.act(o,i);log(work/'tg-operations.jsonl',dict(op=o,i=i,result=z));need(status is None or z['status']==status,'status '+o);return z
        for i in range(u+1,u+18):
            op('advance',i,'PENDING_CONFIRM');need((a.l.s/m.name(i)).read_bytes()==(plain/m.name(i)).read_bytes(),'reference disagreement')
            op('confirmUnit',i,'OBSERVATION_INCOMPLETE');op('observe',i,'READY' if i<END else 'BUDGET_END')
        i=u+17;op('packSegment',i);op('confirmArchive',i);op('reclaim',i)
        final=a.l.state();need(token(final)==boundary(i) and not list(a.l.s.iterdir()) and a.worker_head==ref['head'] and len(a.seals)<=312,'boundary/reference/lease')
        need(a._obs_complete() and a.l.one('select count(*) from conflicts')==(0,),'observation/conflict')
        if i==END:
            old=a.l.one('select record,digest from publication where g=7');c.check(m,cls);h=a.publish();need(a.l.one('select record,digest from publication where g=7')==old,'old publication changed')
            rec=json.loads(a.l.one('select record from publication where g=8')[0]);need(rec['prior']==PRIOR and rec['last']['index']==END and len(a.seals)==9,'new group')
            op('finish',status='BUDGET_END');need(a.l.state()==final,'final token');log(work/'tg-operations.jsonl',dict(op='publish',commit=h))
        need(a.l.history()==[(plain/m.name(j)).read_bytes() for j in range(1,i+1)],'full history mismatch')
        with ro(source) as orig:
            for table in ('units','archives','obs','requests','issued','publication','conflicts'):
                need(set(orig.execute('select * from '+table))<=set(a.l.sql('select * from '+table)),'inherited rows changed '+table)
        need(a.l.one('select count(*) from requests')==(boundary(i)[2],),'transaction count')
        need(sum(w['kind']=='advance' for w in m.WORKER_CALLS)==17,'actual advance count')
        preserved(source,work,x,a,i==END)
        result=dict(initial=start,final=final,approval_sha256=ah,head=a.worker_head,reference=ref,leases=len(a.seals),auths=m.FULL_AUTHS,boundaries=m.BOUNDARIES,worker_calls=m.WORKER_CALLS)
    except BaseException as e:
        p.durable(work/'TG_FAILURE.json',p.J(dict(error=repr(e),last=a.l.state())));raise
    finally:a.close()
    found=inv(work);found.pop(marker.name);result.update(inventory_sha256=p.H((json.dumps(found,sort_keys=True,separators=(',',':'))+'\n').encode()),dirs=dirs(work),elapsed_s=time.monotonic()-started)
    p.durable(work/f'tg-tick-{tick}.json',p.J(result));marker.unlink();p.syncdir(work)

if __name__=='__main__':
    mode=sys.argv[1];args=sys.argv[2:]
    if mode=='plan' and not args:
        print(json.dumps([dict(tick=t,initial=boundary((t-1)*17),final=boundary(t*17),actual=17,reference=17,transactions=35,publish=t==144) for t in range(133,145)],sort_keys=True,indent=2))
    elif mode=='qualify'  and len(args)==2:qualify(*(Path(x).resolve() for x in args))
    elif mode=='run' and len(args)==5:run(*(Path(x).resolve() for x in args[:4]),int(args[4]))
    else:raise ValueError('usage: qualify source evidence | run source evidence work approval tick')
