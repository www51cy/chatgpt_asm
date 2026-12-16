"""Proposed remaining 15-tick runner; never reuses the stopped authorization."""
import json, os, resource, shutil, sqlite3, subprocess, sys
from pathlib import Path
import closure as c
p=c.t.p; here=Path(__file__).resolve().parent; root=here.parent; repo=root/'m5'
START=2193; END=2448
INV='b64c9e2ff751324be8aa7049da2254a0c93ef4d9d1c3fb4c5179e7d4c2b752d2'
OLD_APPROVAL='f24ca59e15ed4c3ad5ad51eb623fe8eda01b1c4dda48648cfcac9c7a934e244d'
OLD_STOP='e081e3400738ddd0469ee9978e720a6d3f32390386bea84982b15d365cb8820a'
OLD_TICK='9bd93e00881656310ff84136649e456515d4557450554c33913372c826a292fe'
START_DB='87344d3a275b512db401f198e1f0f1b532aaca48bb84b7a92c9cf993c36fa0be'
PRIOR='0682a458a080de5359913deda494533ba71911621718af4c3c7e212eed191bba'
need=c.t.need

def inventory(q):return {str(f.relative_to(q)):p.filehash(f) for f in q.rglob('*') if f.is_file()}
def gate(approval):
    need(approval.is_file(),'NO_NEW_AUTHORIZATION')
    a=json.loads(approval.read_bytes())
    need(a.get('decision')=='A_RESUME_2193_AFTER_D_READY' and a.get('range')==[2194,2448] and a.get('root')==p.ROOT and a.get('prior')==PRIOR and a.get('start_db_sha256')==START_DB and a.get('stopped_approval_sha256')==OLD_APPROVAL,'NO_NEW_AUTHORIZATION')
    need(all(len(a.get(k,''))==40 and all(x in '0123456789abcdef' for x in a[k]) for k in ('frozen_commit','d_review_commit','a_authorization_commit')),'missing commit identity')
    names=('closure.py','resume.py','test_closure.py','PROTOCOL.md')
    need(a.get('sha256')=={n:p.filehash(here/n) for n in names},'frozen source mismatch')
    return p.filehash(approval)

def log(q,o):
    with q.open('a') as f:f.write(json.dumps(o,separators=(',',':'))+'\n');f.flush();os.fsync(f.fileno())

def main(source,evidence,work,approval):
    ah=gate(approval)
    need(not work.is_relative_to(source) and not source.is_relative_to(work),'distinct work directory')
    need(p.filehash(evidence/'work_inventory.json')==INV,'stopped inventory identity')
    inv=json.loads((evidence/'work_inventory.json').read_bytes())['files']
    need(inventory(source)==inv,'stopped original identity')
    need(p.filehash(source/'FAILURE.json')==OLD_STOP and p.filehash(source/'approval.json')==OLD_APPROVAL and p.filehash(source/'tick-129.json')==OLD_TICK and p.filehash(source/'integrated/authority/ledger.db')==START_DB,'stopped boundary identity')
    need(p.filehash(repo/'run/integrated/authority/ledger.db')==p.DB,'M5 original identity')
    need(shutil.disk_usage(root).free>=12*1024**3,'disk budget')
    marker=work/'IN_PROGRESS.json'; origin=work/'RESUME_ORIGIN.json'
    if not work.exists():
        shutil.copytree(source,work);need(inventory(work)==inv,'copy identity')
        # Preserve the previous stop in both directories, only rename the new copy.
        (work/'FAILURE.json').rename(work/'inherited_FAILURE.json');p.syncdir(work)
        p.durable(origin,p.J(dict(inventory_sha256=INV,approval_sha256=ah,source_db_sha256=START_DB,old_stop=OLD_STOP)))
    need(origin.is_file() and json.loads(origin.read_bytes())==dict(inventory_sha256=INV,approval_sha256=ah,source_db_sha256=START_DB,old_stop=OLD_STOP),'resume origin')
    need(not marker.exists() and not (work/'FAILURE.json').exists(),'PRESERVED_INCOMPLETE_RUN')
    need(p.filehash(work/'inherited_FAILURE.json')==OLD_STOP and p.filehash(work/'approval.json')==OLD_APPROVAL and p.filehash(work/'tick-129.json')==OLD_TICK,'inherited stop identity')
    home=work/'integrated';plain=work/'plain';old_catalog=(root/'m6a/packs/catalog.json').read_bytes();need(p.H(old_catalog)==c.t.x.PIN,'catalog identity');old_groups=json.loads(old_catalog)['groups']
    need(all(p.filehash(home/'packs'/p.PN(g))==old_groups[g]['sha256'] for g in range(8)),'old pack identity')
    resource.setrlimit(resource.RLIMIT_NOFILE,(512,resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
    sys.path.insert(0,str(repo/'design'));m,cls,before,after=c.configure(repo,allow_advance=True);m.reset();a=cls(home)
    try:
        start=a.l.state();u=start['u'];need(START<=u<END and u%17==0 and start['a']==u and start['v']==2*u+u//17,'clean boundary')
        prev=json.loads((work/f'tick-{u//17}.json').read_bytes());need(prev['final']==start and prev['approval_sha256']==(OLD_APPROVAL if u==START else ah),'previous slice identity')
        if u==START:need(p.filehash(home/'authority/ledger.db')==START_DB,'first slice origin')
        need(a.l.one('select digest from publication where g=7')==(PRIOR,) and len(list(plain.glob('*.unit')))==u,'prefix identity')
        # Durable marker precedes recovery, reference generation and all advances.
        p.durable(marker,p.J(dict(initial=start,approval_sha256=ah)))
        c.check(m,cls);need(a.act('recover')==dict(token=start,status='READY'),'recovery')
        ref=json.loads(subprocess.check_output(['node',str(root/'m7tail/reference144.js'),str(plain),str(u+1),str(u+17)]))
        need(ref['before']==a.worker_head and ref['advances']==17,'reference origin');p.durable(work/f'reference-{(u+17)//17}.json',p.J(ref))
        def op(o,i=0,status=None):
            c.check(m,cls);z=a.act(o,i);log(work/'operations.jsonl',dict(op=o,i=i,result=z));need(status is None or z['status']==status,'status '+o);return z
        for i in range(u+1,u+18):
            op('advance',i,'PENDING_CONFIRM');need((a.l.s/m.name(i)).read_bytes()==(plain/m.name(i)).read_bytes(),'reference disagreement')
            op('confirmUnit',i,'OBSERVATION_INCOMPLETE');op('observe',i,'READY' if i<END else 'BUDGET_END')
        i=u+17;op('packSegment',i);op('confirmArchive',i);op('reclaim',i)
        final=a.l.state();need(final['u']==final['a']==i and final['v']==2*i+i//17 and not list(a.l.s.iterdir()),'boundary');need(a.worker_head==ref['head'] and len(a.seals)<=312,'reference head or lease bound')
        if i==END:
            old=a.l.one('select record,digest from publication where g=7');c.check(m,cls);h=a.publish();need(a.l.one('select record,digest from publication where g=7')==old,'old publication changed')
            rec=json.loads(a.l.one('select record from publication where g=8')[0]);need(rec['prior']==PRIOR and rec['last']['index']==END and len(a.seals)==9,'new group')
            op('finish',status='BUDGET_END');need(a.l.history()==[(plain/m.name(j)).read_bytes() for j in range(1,END+1)],'full history mismatch')
            with sqlite3.connect((source/'integrated/authority/ledger.db').resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as orig:
                for table in ('units','archives','obs','requests','issued'):
                    need(set(orig.execute('select * from '+table))<=set(a.l.sql('select * from '+table)),'inherited 2193 rows changed '+table)
            need(all(p.filehash(home/'packs'/p.PN(g))==old_groups[g]['sha256'] for g in range(8)) and inventory(source)==inv,'inherited originals changed')
            log(work/'operations.jsonl',dict(op='publish',commit=h))
        p.durable(work/f'tick-{i//17}.json',p.J(dict(initial=start,final=final,approval_sha256=ah,head=a.worker_head,reference=ref,leases=len(a.seals),auths=m.FULL_AUTHS,boundaries=m.BOUNDARIES,worker_calls=m.WORKER_CALLS,effective_config=after)))
    except BaseException as e:
        p.durable(work/'FAILURE.json',p.J(dict(error=repr(e),last=a.l.state())));raise
    finally:a.close()
    marker.unlink();p.syncdir(work)

if __name__=='__main__':main(*(Path(x).resolve() for x in sys.argv[1:]))
