"""D05 bounded recovery candidate. No advance, confirmUnit or publication allowed."""
import hashlib,json,os,resource,shutil,sqlite3,sys
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
START=(2227,2210,4583); END=(2227,2227,4585)
INV='5bdb12d29ba0c933a4742d265864889c78b42b82833df7641484ecbae4f6b82d'
DB='2e4f78822822e37e8bf4d5972d4fb70d4e141cc4a1f332bfccc3db528267ecab'
MANIFEST='8a778448eab125174476a52ff2428fd2490c99ee7c841316d6e190a8e54c9d77'
SOURCE_COMMIT='e30734ac268e46e1aad6ffdc88b3da1f6016de4b'
OPS=(('recover',0,START,'OBSERVATION_INCOMPLETE'),('observe',2227,(2227,2210,4584),'READY'),('packSegment',2227,(2227,2210,4584),'READY'),('confirmArchive',2227,END,'READY'),('reclaim',2227,END,'READY'))
def need(b,s):
    if not b:raise ValueError(s)
def inv(p):return {str(f.relative_to(p)):H(f.read_bytes()) for f in p.rglob('*') if f.is_file()}
def token(t):return tuple(t[k] for k in ('u','a','v'))
def gate(path):
    need(path.is_file(),'NO_NEW_RECOVERY_AUTHORIZATION');a=json.loads(path.read_bytes());here=Path(__file__).resolve().parent
    need(a.get('decision')=='A_CLOSE_2227_AFTER_D_READY' and a.get('source_commit')==SOURCE_COMMIT and a.get('source_db_sha256')==DB and a.get('inventory_sha256')==INV and a.get('unit')==2227 and a.get('new_advances')==0,'NO_NEW_RECOVERY_AUTHORIZATION')
    need(all(isinstance(a.get(k),str) and len(a[k])==40 and all(x in '0123456789abcdef' for x in a[k]) for k in ('frozen_commit','d_review_commit','a_authorization_commit')),'commit identity')
    need(a.get('sha256')=={n:H((here/n).read_bytes()) for n in ('close_tail.py','qualify.py','PROTOCOL.md')},'source identity')
    return H(path.read_bytes())
def sequence(a,m,c,cls,log):
    for op,i,want,status in OPS:
        c.check(m,cls);r=a.act(op,i);log(dict(op=op,i=i,result=r))
        need(token(r['token'])==want and r['status']==status,'unexpected '+op)
    need(not any(x['kind']=='advance' for x in m.WORKER_CALLS),'advance forbidden')
    need(a.l.state()['archive']==MANIFEST and a._obs_complete() and not list(a.l.s.iterdir()),'final archive/obs')
def main(root,source,evidence,work,approval):
    ah=gate(approval);need(not work.exists() and not work.is_relative_to(source) and not source.is_relative_to(work),'fresh distinct work')
    need(H((evidence/'inventory.json').read_bytes())==INV,'inventory identity');idx=json.loads((evidence/'inventory.json').read_bytes());need(inv(source)==idx['files'],'source inventory')
    need(sorted(str(q.relative_to(source)) for q in source.rglob('*') if q.is_dir())==idx['dirs'],'directory inventory')
    need(H((source/'integrated/authority/ledger.db').read_bytes())==DB,'source DB')
    need(shutil.disk_usage(root).free>=12*1024**3,'disk');resource.setrlimit(resource.RLIMIT_NOFILE,(512,resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
    sys.path.insert(0,str(root/'m7tc'));import closure as c
    sys.path.insert(0,str(root/'m5/design'));m,base,_,_=c.configure(root/'m5',allow_advance=True);m.reset()
    class Restricted(base):
        def act(self,op,i=0,cut=None):
            need(cut is None and (op,i) in [(x,y) for x,y,_,_ in OPS],'NO_ADVANCE_OR_OTHER_OPERATION');return super().act(op,i,cut)
        def inspect(self,go=False):
            need(not go,'NO_ADVANCE');return super().inspect(False)
        def publish(self,*a,**kw):raise ValueError('NO_PUBLICATION')
    shutil.copytree(source,work);need(inv(work)==idx['files'],'copy identity')
    p=c.t.p; p.durable(work/'RECOVERY_IN_PROGRESS.json',p.J(dict(approval_sha256=ah,initial=START)))
    # Only the exact empty directory is quarantined, inside the held authority lock.
    a=Restricted(work/'integrated')
    try:
        need(token(a.l.state())==START,'initial');old=list(a.w.glob('m3-active-*'));need(len(old)==1 and old[0].is_dir() and not old[0].is_symlink() and not list(old[0].iterdir()),'active residue')
        old[0].rename(a.w/('preserved-'+old[0].name));p.syncdir(a.w)
        def log(o):
            with (work/'recovery_operations.jsonl').open('a') as f:f.write(json.dumps(o,separators=(',',':'))+'\n');f.flush();os.fsync(f.fileno())
        sequence(a,m,c,Restricted,log)
        with sqlite3.connect((source/'integrated/authority/ledger.db').resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as orig:
            for t in ('units','issued','publication','conflicts'):
                need(set(orig.execute('select * from '+t))==set(a.l.sql('select * from '+t)),'unchanged '+t)
            for t,delta in [('obs',1),('archives',1),('requests',2)]:
                before=set(orig.execute('select * from '+t));after=set(a.l.sql('select * from '+t));need(before<=after and len(after-before)==delta,'append only '+t)
        need(a.l.history()==[(work/'plain'/m.name(i)).read_bytes() for i in range(1,2228)],'full history')
        need(all(H(q.read_bytes())==idx['files'][str(q.relative_to(work))] for q in (work/'integrated/packs').glob('*.pack')),'old packs')
        need(inv(source)==idx['files'] and (work/'IN_PROGRESS.json').read_bytes()==(source/'IN_PROGRESS.json').read_bytes(),'source/marker')
        p.durable(work/'recovery_result.json',p.J(dict(status='CLOSED_2227_ZERO_ADVANCE',final=a.l.state(),head=a.worker_head,worker_calls=m.WORKER_CALLS)))
    finally:a.close()
    (work/'RECOVERY_IN_PROGRESS.json').unlink();p.syncdir(work)
if __name__=='__main__':main(*(Path(x).resolve() for x in sys.argv[1:]))
