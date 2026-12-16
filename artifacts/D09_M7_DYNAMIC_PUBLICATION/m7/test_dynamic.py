import json, os, shutil, sqlite3, struct, tempfile
from pathlib import Path
import dynamic_publish as d
p=d.p
repo=Path(__file__).resolve().parent.parent/'m5'; packs=repo.parent/'m6a/packs'
cat=json.loads((packs/'catalog.json').read_bytes()); prior=cat['groups'][6]['sha256']
source=repo/'run/integrated'; source_before=p.filehash(source/'authority/ledger.db')

def count(home):
    with sqlite3.connect(home/'ledger.db') as db:
        return db.execute('select count(*) from publication').fetchone()[0],sum(q.is_file() for q in (home/'loose').rglob('*'))

def reject(fn):
    try:fn()
    except (ValueError,OSError,KeyError,sqlite3.Error) as e:return str(e)
    raise RuntimeError('negative accepted')

def alternate(path):
    _,_,_,data=d.inspect_pack(path,7);rows=[];off=0
    for n,b in data.items():
        if n.endswith('.gz'):b=b[:4]+bytes([b[4]^1])+b[5:];data[n]=b
        rows.append([n,off,len(b),p.H(b)]);off+=len(b)
    head=p.J(dict(group=7,rows=rows));return p.MAGIC+struct.pack('>Q',len(head))+head+b''.join(data.values())

out={};cuts={};neg={}
with tempfile.TemporaryDirectory() as temp:
    t=Path(temp)
    for cut,expected in [('stage',(0,304)),('rename',(0,304)),('before_commit',(0,304)),('after_commit',(1,304)),('half',(1,152))]:
        home=t/cut;d.init(repo,home,prior);pid=os.fork()
        if pid==0:
            try:d.execute(repo,home,cut)
            except BaseException:
                import traceback;traceback.print_exc();os._exit(2)
            os._exit(3)
        _,status=os.waitpid(pid,0);d.need(os.WIFSIGNALED(status) and os.WTERMSIG(status)==9,'actual SIGKILL '+cut)
        before=count(home);d.need(before==expected,'cut state '+cut);r=d.execute(repo,home);d.need(count(home)==(1,0),'recover '+cut)
        cuts[cut]={'before':before,'after':count(home),'commit_sha256':r['commit_sha256']};out=r
        shutil.rmtree(home)
    home=t/'normal';d.init(repo,home,prior);r=d.execute(repo,home);d.need(r['removed']==304 and count(home)==(1,0),'normal')
    d.need(all(x['commit_sha256']==r['commit_sha256'] for x in cuts.values()),'commit recovery identity')
    target=home/'packs'/p.PN(7);original=target.read_bytes();alt=alternate(target);d.need(p.H(alt)!=p.H(original),'alternate distinct')
    target.write_bytes(alt);neg['logical_equivalent_replacement']=reject(lambda:d.execute(repo,home,verify_only=True));target.write_bytes(original)
    target.unlink();neg['missing_committed_group']=reject(lambda:d.execute(repo,home));target.write_bytes(original)
    with sqlite3.connect(home/'ledger.db') as db:db.execute('update publication set digest=?',('0'*64,))
    neg['tampered_commit']=reject(lambda:d.execute(repo,home));
    with sqlite3.connect(home/'ledger.db') as db:db.execute('update publication set digest=?',(r['commit_sha256'],))
    q=home/'loose'/next(iter(p.names(7)));q.write_bytes(b'bad');neg['conflicting_residual']=reject(lambda:d.execute(repo,home));d.need(q.read_bytes()==b'bad','conflict preserved');q.unlink()
    d.need(d.execute(repo,home,verify_only=True)['commit_sha256']==r['commit_sha256'],'reopen')
    pre=t/'pre';d.init(repo,pre,prior);(pre/'packs'/p.PN(7)).write_bytes(alt);neg['precommit_alternate_not_source']=reject(lambda:d.execute(repo,pre));d.need(count(pre)==(0,304),'precommit preserves')
    # The old prefix is an external trust input; rolling back the entire trusted DB is not detected by a self-contained chain.
    with sqlite3.connect(home/'ledger.db') as db:
        logical=[db.execute('select count(*) from '+table).fetchone()[0] for table in ('units','obs','archives','requests','issued')]
    d.need(source_before==p.filehash(source/'authority/ledger.db'),'original authority unchanged')
    print(json.dumps(dict(status='FIXTURE_DYNAMIC_COMMIT_PASS',record=r['record'],commit_sha256=r['commit_sha256'],cuts=cuts,negative=neg,logical_counts=logical,normal_removed=r['removed'],alternate_pack_sha256=p.H(alt),source_db_sha256=source_before,new_machine_advances=0,original_authority_writes=0,scope='historical group 7 fixture only; copied ledger publication table; trusted exclusive local filesystem; no runtime integration or arbitrary rollback protection'),indent=2))
