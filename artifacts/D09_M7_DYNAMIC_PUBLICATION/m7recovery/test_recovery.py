"""Actual process kills at five real publication cuts; restart via public recover."""
import json, os, resource, shutil, sqlite3, sys, subprocess
from pathlib import Path
import recover as x
p=x.p; root=Path(__file__).resolve().parent.parent; repo=root/'m5'
source=repo/'run/integrated'; packs=root/'m6a/packs'; db=source/'authority/ledger.db'
resource.setrlimit(resource.RLIMIT_NOFILE,(512,resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
assert p.filehash(db)==p.DB
sys.path.insert(0,str(repo/'design'));m,cls=x.configure(repo)
cat=json.loads((packs/'catalog.json').read_bytes())
def prepare(home):
    (home/'writer').mkdir(parents=True);(home/'authority').mkdir();(home/'packs').mkdir()
    for n in ('obs','segments','units','alternate'):(home/'writer'/n).mkdir()
    shutil.copyfile(db,home/'authority/ledger.db');shutil.copyfile(source/'writer/root',home/'writer/root')
    shutil.copyfile(packs/'catalog.json',home/'packs/catalog.json')
    for g in range(7):shutil.copyfile(packs/p.PN(g),home/'packs'/p.PN(g))
    for n in p.names(7):shutil.copyfile(source/'writer'/n,home/'writer'/n)
    with sqlite3.connect(home/'authority/ledger.db') as c:
        c.execute('create table publication_base(g integer primary key,pin text not null)');c.execute('insert into publication_base values(?,?)',(6,cat['groups'][6]['sha256']));c.execute('create table publication(g integer primary key,record blob not null,digest text not null)')
def state(home):
    with sqlite3.connect(home/'authority/ledger.db') as c:
        return dict(commits=c.execute('select count(*) from publication').fetchone()[0],loose=len(x.inventory(home/'writer')),stage=(home/'packs'/x.STAGE).exists(),pack=(home/'packs'/x.TARGET).exists(),active=len(list((home/'writer').glob('m3-active-*'))))
def cut(home,label):
    child=subprocess.run([sys.executable,str(Path(__file__).resolve()),'--cut',str(home),label])
    assert child.returncode==-9,(label,child.returncode)
    return state(home)
def verify(home):
    m.reset();a=cls(home)
    try:
        assert a.act('recover')['status']=='BUDGET_END';assert len(a.seals)==8 and a.worker_head==dict(index=2176,digest=p.UNIT,state=p.STATE)
        assert a.l.one('select count(*) from requests')==(4480,)
        rows=a.l.history();assert len(rows)==2176 and all(b==(repo/'run/plain'/f'{i:012d}.unit').read_bytes() for i,b in enumerate(rows,1));del rows
        with sqlite3.connect(db.resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as orig:
            counts={}
            for t in ('runs','units','archives','obs','requests','issued','conflicts'):
                old=orig.execute('select * from '+t).fetchall();new=a.l.sql('select * from '+t).fetchall();assert set(old)==set(new);counts[t]=len(new)
        h=a.l.one('select digest from publication')[0];assert not any(q['kind']=='advance' for q in m.WORKER_CALLS)
        return dict(commit=h,reference_rows=2176,original_table_rows=counts,leases=len(a.seals),auths=len(m.FULL_AUTHS),head=a.worker_head,token=a.l.state())
    finally:a.close()
def reject(home):
    m.reset();a=cls(home)
    try:
        try:a.act('recover')
        except (ValueError,OSError,KeyError) as e:return type(e).__name__+': '+str(e)
        raise AssertionError('negative accepted')
    finally:a.close()
if sys.argv[1]=='--cut':
    m.reset();a=cls(Path(sys.argv[2]));assert a.act('recover')['status']=='BUDGET_END';assert len(a.seals)==311
    assert not any(q['kind']=='advance' for q in m.WORKER_CALLS)
    a.publish(sys.argv[3]);raise AssertionError('cut not reached')
# Preserve failure arms on error. Clean only after actual verification.
work=Path(sys.argv[1]).resolve();work.mkdir(exist_ok=True);only=sys.argv[2] if len(sys.argv)>2 else None;out={};neg={}
expected={'stage':(0,304,True,False),'rename':(0,304,False,True),'before_commit':(0,304,False,True),'after_commit':(1,304,False,True),'half':(1,152,False,True)}
for label,exp in expected.items():
    if only and label!=only:continue
    home=work/label;prepare(home);before=cut(home,label);assert tuple(before[k] for k in ('commits','loose','stage','pack'))==exp and before['active']==0,before
    print(label,before,file=sys.stderr,flush=True)
    result=verify(home);after=state(home);assert after==dict(commits=1,loose=0,stage=False,pack=True,active=0),after
    out[label]=dict(before=before,after=after,result=result);(work/(label+'.json')).write_text(json.dumps(out[label],indent=2)+'\n');print(label,'recovered',result['commit'],file=sys.stderr,flush=True)
    shutil.rmtree(home)
if out:assert len({r['result']['commit'] for r in out.values()})==1
# Partial stage: preserve original evidence, do not guess/rebuild an incomplete pack.
if only in (None,'bad_stage'):
    home=work/'bad_stage';prepare(home);q=home/'packs'/x.STAGE;q.write_bytes(b'partial');before=state(home);msg=reject(home);assert state(home)==before and q.read_bytes()==b'partial';neg['partial_stage']=dict(error=msg,preserved=before);shutil.rmtree(home)
# After committed publication, a conflicting residual must prevent ANY reclaim.
if only in (None,'bad_duplicate'):
    home=work/'bad_duplicate';prepare(home);before=cut(home,'after_commit');q=home/'writer'/sorted(x.NAMES)[-1];q.write_bytes(b'conflict');msg=reject(home);assert state(home)==before and q.read_bytes()==b'conflict';neg['conflicting_duplicate']=dict(error=msg,preserved=before);shutil.rmtree(home)
assert p.filehash(db)==p.DB
for label,r in neg.items():(work/(label+'.json')).write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(dict(status='REAL_WORKER_PUBLICATION_RECOVERY_PASS',cuts=out,negative=neg,source_db_sha256=p.filehash(db),new_machine_advances=0,scope='fixed M5 history; real authority/worker; no live tail or new physics'),indent=2))
