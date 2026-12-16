"""Pre-registered runner, not exercised with a live authorization. One complete tick per invocation."""
import json, os, resource, shutil, sqlite3, subprocess, sys
from pathlib import Path
import tail as t
p=t.p; root=Path(__file__).resolve().parent.parent; repo=root/'m5'; here=Path(__file__).resolve().parent

def need(ok,msg):
    if not ok:raise ValueError(msg)

def log(q,o):
    with q.open('a') as f:f.write(json.dumps(o,separators=(',',':'))+'\n');f.flush();os.fsync(f.fileno())

def main(work,approval):
    # This is an operator trust boundary, not a cryptographic D signature.
    need(approval.is_file(),'NO_LIVE_AUTHORIZATION')
    a0=json.loads(approval.read_bytes());need(a0.get('decision')=='A_AUTHORIZED_AFTER_D_READY' and a0.get('range')==[2177,2448] and a0.get('root')==p.ROOT and a0.get('prior')=='0682a458a080de5359913deda494533ba71911621718af4c3c7e212eed191bba','NO_LIVE_AUTHORIZATION')
    need(all(len(a0.get(k,''))==40 and all(c in '0123456789abcdef' for c in a0[k]) for k in ('frozen_commit','d_review_commit','a_authorization_commit')),'missing commit identity')
    names=('tail.py','stream_worker.js','run_extension.py','reference144.js','qualify.py','preflight.py','PROTOCOL.md')
    need(a0.get('sha256')=={n:p.filehash(here/n) for n in names},'frozen implementation mismatch')
    home=work/'integrated';plain=work/'plain';need(home.is_dir() and plain.is_dir(),'prepare and verify input first')
    need(p.filehash(repo/'run/integrated/authority/ledger.db')==p.DB,'source ledger identity')
    old_catalog=(root/'m6a/packs/catalog.json').read_bytes();need(p.H(old_catalog)==t.x.PIN,'catalog identity')
    old_groups=json.loads(old_catalog)['groups'];need(all(p.filehash(home/'packs'/p.PN(g))==old_groups[g]['sha256'] for g in range(8)),'old pack identity')
    approval_hash=p.filehash(approval)
    marker=work/'IN_PROGRESS.json';need(not marker.exists() and not (work/'FAILURE.json').exists(),'PRESERVED_INCOMPLETE_RUN')
    resource.setrlimit(resource.RLIMIT_NOFILE,(512,resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
    sys.path.insert(0,str(repo/'design'));m,cls=t.configure(repo,allow_advance=True);m.reset();a=cls(home)
    try:
        start=a.l.state();u=start['u'];need(2176<=u<2448 and u%17==0 and start['a']==u and start['v']==2*u+u//17,'not a clean tick boundary')
        need(a.l.one('select digest from publication where g=7')==(a0['prior'],),'old commitment')
        need(len(list(plain.glob('*.unit')))==u,'reference prefix count')
        if u==2176:
            need(all((plain/m.name(i)).read_bytes()==(repo/'run/plain'/m.name(i)).read_bytes() for i in range(1,2177)),'reference prefix identity')
        else:
            prev=json.loads((work/f'tick-{u//17}.json').read_bytes());need(prev['final']==start and prev['approval_sha256']==approval_hash,'previous slice identity')
        need(a.act('recover')==dict(token=start,status='READY'),'recovery')
        p.durable(marker,p.J(dict(initial=start,approval_sha256=approval_hash)))
        # Once marker exists, any error leaves it in place. No automatic retry.
        ref=json.loads(subprocess.check_output(['node',str(here/'reference144.js'),str(plain),str(u+1),str(u+17)]))
        need(ref['before']==a.worker_head and ref['advances']==17,'reference origin')
        p.durable(work/f'reference-{(u+17)//17}.json',p.J(ref))
        def op(o,i=0,status=None):
            z=a.act(o,i);log(work/'operations.jsonl',dict(op=o,i=i,result=z));need(status is None or z['status']==status,'status '+o);return z
        for i in range(u+1,u+18):
            op('advance',i,'PENDING_CONFIRM');need((a.l.s/m.name(i)).read_bytes()==(plain/m.name(i)).read_bytes(),'reference disagreement')
            op('confirmUnit',i,'OBSERVATION_INCOMPLETE');op('observe',i,'READY' if i<2448 else 'BUDGET_END')
        i=u+17;op('packSegment',i);op('confirmArchive',i);op('reclaim',i)
        final=a.l.state();need(final['u']==final['a']==i and final['v']==2*i+i//17 and not list(a.l.s.iterdir()),'boundary')
        need(a.worker_head==ref['head'],'reference head')
        need(len(a.seals)<=312,'lease bound before publication')
        if i==2448:
            old=a.l.one('select record,digest from publication where g=7');h=a.publish();need(a.l.one('select record,digest from publication where g=7')==old,'old publication changed')
            rec=json.loads(a.l.one('select record from publication where g=8')[0]);need(rec['prior']==a0['prior'] and rec['last']['index']==2448 and len(a.seals)==9,'new group')
            op('finish',status='BUDGET_END');need(a.l.history()==[(plain/m.name(j)).read_bytes() for j in range(1,2449)],'full history mismatch')
            with sqlite3.connect((repo/'run/integrated/authority/ledger.db').resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as orig:
                for table in ('units','archives','obs','requests','issued'):
                    need(set(orig.execute('select * from '+table))<=set(a.l.sql('select * from '+table)),'old receipt/history changed '+table)
            need(all(p.filehash(home/'packs'/p.PN(g))==old_groups[g]['sha256'] for g in range(8)),'old pack changed')
            need(p.filehash(repo/'run/integrated/authority/ledger.db')==p.DB,'original authority changed')
            log(work/'operations.jsonl',dict(op='publish',commit=h))
        p.durable(work/f'tick-{i//17}.json',p.J(dict(initial=start,final=final,approval_sha256=approval_hash,head=a.worker_head,reference=ref,leases=len(a.seals),auths=m.FULL_AUTHS,boundaries=m.BOUNDARIES,worker_calls=m.WORKER_CALLS)))
    finally:a.close()
    marker.unlink();p.syncdir(work)

if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
