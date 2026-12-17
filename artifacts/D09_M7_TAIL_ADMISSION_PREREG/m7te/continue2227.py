"""Bounded continuation of the D-audited closed 2227 scene. Default no advance."""
import hashlib,json,os,resource,shutil,sqlite3,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parent; REPO=ROOT/'m5'
sys.path.insert(0,str(ROOT/'m7tc'))
import closure as c
p=c.t.p; need=c.t.need
START=2227; END=2448
INV='bdeab7300cfa7a3794d275f22f23a1bb400f6aed87ee572a692df0b154833a88'
DB='ceeae690172d8006eaa3fa2553769b9686e4606a9b127a966848bc46fb88feee'
PRIOR='0682a458a080de5359913deda494533ba71911621718af4c3c7e212eed191bba'
SOURCE='1f27df4d6f38dabe3404aaf62298de909a027136'; POST='a2eb51a9dcf1e8c2ff8390eeda5a75faaa5f959f'
CLOSURE='c8893a78a6044180bfe99d5807dee1a8743cc501aa6d0f6fdaebf5588ec7f9cd'
RESUME='340c996a63374746d5b73559d69c5382dadf18e0c1afb86dc7ea2d036a6c2628'
def inv(q):return {str(f.relative_to(q)):p.filehash(f) for f in q.rglob('*') if f.is_file()}
def dirs(q):return sorted(str(f.relative_to(q)) for f in q.rglob('*') if f.is_dir())
def ro(q):return sqlite3.connect((q/'integrated/authority/ledger.db').as_uri()+'?mode=ro&immutable=1',uri=True)
def token(t):return (t['u'],t['a'],t['v'])
def boundary(u):return (u,u,2*u+u//17)
def source_check(source,evidence):
    need(p.filehash(evidence/'inventory.json')==INV,'source inventory identity')
    x=json.loads((evidence/'inventory.json').read_bytes());need(len(x['files'])==2312 and inv(source)==x['files'] and dirs(source)==x['dirs'],'source exact inventory')
    need(p.filehash(source/'integrated/authority/ledger.db')==DB,'source DB identity')
    r=json.loads((source/'recovery_result.json').read_bytes());need(r['status']=='CLOSED_2227_ZERO_ADVANCE' and token(r['final'])==boundary(START) and not any(w['kind']=='advance' for w in r['worker_calls']),'closure result')
    need((source/'IN_PROGRESS.json').is_file() and not (source/'RECOVERY_IN_PROGRESS.json').exists(),'inherited stop identity')
    need(p.filehash(ROOT/'m7tc/closure.py')==CLOSURE and p.filehash(ROOT/'m7tc/resume.py')==RESUME and p.filehash(REPO/'run/integrated/authority/ledger.db')==p.DB,'frozen dependencies')
    need(shutil.disk_usage(ROOT).free>=12*1024**3 and resource.getrlimit(resource.RLIMIT_NOFILE)[1]>=512,'resource guard')
    return x,r

def gate(approval):
    need(approval.is_file(),'NO_NEW_AUTHORIZATION');a=json.loads(approval.read_bytes())
    need(a.get('decision')=='A_RESUME_2227_AFTER_D_READY' and a.get('range')==[2228,2448] and a.get('source_commit')==SOURCE and a.get('closure_d_commit')==POST and a.get('start_db_sha256')==DB and a.get('inventory_sha256')==INV and a.get('root')==p.ROOT and a.get('prior')==PRIOR,'NO_NEW_AUTHORIZATION')
    need(all(isinstance(a.get(k),str) and len(a[k])==40 and all(ch in '0123456789abcdef' for ch in a[k]) for k in ('frozen_commit','d_review_commit','a_authorization_commit')),'commit identity')
    need(a.get('sha256')=={'continue2227.py':p.filehash(HERE/'continue2227.py'),'PROTOCOL.md':p.filehash(HERE/'PROTOCOL.md'),'closure.py':CLOSURE,'resume.py':RESUME},'frozen source mismatch')
    return p.filehash(approval)

def configured(allow=False):
    resource.setrlimit(resource.RLIMIT_NOFILE,(512,resource.getrlimit(resource.RLIMIT_NOFILE)[1]));sys.path.insert(0,str(REPO/'design'));m,cls,_,_=c.configure(REPO,allow_advance=allow);m.reset();return m,cls

def preserved(source,work,x):
    need(inv(source)==x['files'] and dirs(source)==x['dirs'],'source changed')
    for n in ('IN_PROGRESS.json','RESUME_ORIGIN.json','approval.json','inherited_FAILURE.json','operations.jsonl','recovery_operations.jsonl','recovery_result.json'):
        need(p.filehash(work/n)==x['files'][n],'inherited '+n)
    for n in x['files']:
        if n.startswith(('plain/','integrated/packs/')):need(p.filehash(work/n)==x['files'][n],'inherited '+n)

def qualify(source,evidence):
    x,r=source_check(source,evidence);m,cls=configured()
    with tempfile.TemporaryDirectory(prefix='m7te-') as tmp:
        w=Path(tmp)/'work';shutil.copytree(source,w);need(inv(w)==x['files'],'copy identity');a=cls(w/'integrated')
        try:
            need(a.act('recover')==dict(token=r['final'],status='READY') and a.worker_head==r['head'],'reopen')
            need(a._obs_complete() and a.l.history()==[(w/'plain'/m.name(i)).read_bytes() for i in range(1,START+1)],'history')
            need(a.l.one('select count(*) from requests')==(4585,) and a.l.one('select digest from publication where g=7')==(PRIOR,),'authority')
            neg={}
            for op,i in [('advance',2228),('confirmUnit',2228),('observe',2228),('packSegment',2244)]:
                try:a.act(op,i)
                except ValueError as e:neg[op]=str(e)
                else:raise ValueError('unauthorized '+op)
            try:a.publish()
            except ValueError as e:neg['publish']=str(e)
            else:raise ValueError('unauthorized publish')
            need(not any(w['kind']=='advance' for w in m.WORKER_CALLS) and a.l.state()==r['final'],'zero advance')
            out=dict(status='READY_2227_ZERO_ADVANCE_WAIT_D',token=a.l.state(),head=a.worker_head,leases=len(a.seals),history_rows=START,requests=4585,negative=neg,new_advances=0,new_authority_transactions=0)
        finally:a.close()
        need(inv(w)==x['files'] and dirs(w)==x['dirs'] and inv(source)==x['files'] and dirs(source)==x['dirs'],'original bytes')
    out['source_and_copy_files']=2312;print(json.dumps(out,sort_keys=True,indent=2))

def log(path,obj):
    with path.open('a') as f:f.write(json.dumps(obj,separators=(',',':'))+'\n');f.flush();os.fsync(f.fileno())

def run(source,evidence,work,approval,tick):
    ah=gate(approval);need(132<=tick<=144,'tick range');x,r=source_check(source,evidence)
    need(not work.is_relative_to(source) and not source.is_relative_to(work),'distinct work')
    marker=work/'TAIL_IN_PROGRESS.json';origin=work/'TAIL_ORIGIN.json'
    identity=dict(inventory_sha256=INV,source_db_sha256=DB,approval_sha256=ah,source_commit=SOURCE)
    if not work.exists():
        need(tick==132,'first tick');shutil.copytree(source,work);need(inv(work)==x['files'],'copy identity');p.durable(origin,p.J(identity))
    need(origin.is_file() and json.loads(origin.read_bytes())==identity,'origin identity')
    need(not marker.exists() and not (work/'TAIL_FAILURE.json').exists(),'PRESERVED_INCOMPLETE_RUN')
    preserved(source,work,x);m,cls=configured(True);a=cls(work/'integrated');plain=work/'plain'
    try:
        start=a.l.state();u=start['u'];need(u==(tick-1)*17 and START<=u<END and token(start)==boundary(u),'clean next boundary')
        if u==START:need(start==r['final'] and p.filehash(work/'integrated/authority/ledger.db')==DB,'first slice origin')
        else:
            prev=json.loads((work/f'tail-tick-{tick-1}.json').read_bytes());need(prev['final']==start and prev['approval_sha256']==ah,'previous slice identity')
        need(a.l.one('select digest from publication where g=7')==(PRIOR,) and len(list(plain.glob('*.unit')))==u,'prefix identity')
        p.durable(marker,p.J(dict(initial=start,approval_sha256=ah,tick=tick)))
        c.check(m,cls);need(a.act('recover')==dict(token=start,status='READY'),'recovery')
        ref=json.loads(subprocess.check_output(['node',str(ROOT/'m7tail/reference144.js'),str(plain),str(u+1),str(u+17)]))
        need(ref['before']==a.worker_head and ref['advances']==17,'reference origin');p.durable(work/f'tail-reference-{tick}.json',p.J(ref))
        def op(o,i=0,status=None):
            c.check(m,cls);z=a.act(o,i);log(work/'tail-operations.jsonl',dict(op=o,i=i,result=z));need(status is None or z['status']==status,'status '+o);return z
        for i in range(u+1,u+18):
            op('advance',i,'PENDING_CONFIRM');need((a.l.s/m.name(i)).read_bytes()==(plain/m.name(i)).read_bytes(),'reference disagreement')
            op('confirmUnit',i,'OBSERVATION_INCOMPLETE');op('observe',i,'READY' if i<END else 'BUDGET_END')
        i=u+17;op('packSegment',i);op('confirmArchive',i);op('reclaim',i)
        final=a.l.state();need(token(final)==boundary(i) and not list(a.l.s.iterdir()) and a.worker_head==ref['head'] and len(a.seals)<=312,'boundary/reference/lease')
        need(a._obs_complete() and a.l.one('select count(*) from conflicts')==(0,),'observation/conflict')
        if i==END:
            old=a.l.one('select record,digest from publication where g=7');c.check(m,cls);h=a.publish();need(a.l.one('select record,digest from publication where g=7')==old,'old publication changed')
            rec=json.loads(a.l.one('select record from publication where g=8')[0]);need(rec['prior']==PRIOR and rec['last']['index']==END and len(a.seals)==9,'new group')
            op('finish',status='BUDGET_END');need(a.l.state()==final,'final token');log(work/'tail-operations.jsonl',dict(op='publish',commit=h))
        need(a.l.history()==[(plain/m.name(j)).read_bytes() for j in range(1,i+1)],'full history mismatch')
        with ro(source) as orig:
            for table in ('units','archives','obs','requests','issued','publication','conflicts'):
                need(set(orig.execute('select * from '+table))<=set(a.l.sql('select * from '+table)),'inherited rows changed '+table)
        preserved(source,work,x)
        p.durable(work/f'tail-tick-{tick}.json',p.J(dict(initial=start,final=final,approval_sha256=ah,head=a.worker_head,reference=ref,leases=len(a.seals),auths=m.FULL_AUTHS,boundaries=m.BOUNDARIES,worker_calls=m.WORKER_CALLS)))
    except BaseException as e:
        p.durable(work/'TAIL_FAILURE.json',p.J(dict(error=repr(e),last=a.l.state())));raise
    finally:a.close()
    marker.unlink();p.syncdir(work)

if __name__=='__main__':
    mode=sys.argv[1];args=sys.argv[2:]
    if mode=='qualify' and len(args)==2:qualify(*(Path(x).resolve() for x in args))
    elif mode=='run' and len(args)==5:run(*(Path(x).resolve() for x in args[:4]),int(args[4]))
    else:raise ValueError('usage: qualify source evidence | run source evidence work approval tick')
