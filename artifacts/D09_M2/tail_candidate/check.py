"""Three real cuts; isolated M2-T check. Negative cases use copies, no advance."""
import gzip,json,os,signal,shutil,sqlite3,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'engineering/d09/m2'))
from benchmark import REF,H,J,name,worker_calls
from tail_candidate import TailResident
P=ROOT/'artifacts/D09_M2/manager_review/publication.py'

def reject(f):
    try: f()
    except (ValueError,OSError,EOFError,AssertionError) as e: return str(e)
    raise AssertionError('unexpected acceptance')

def snapshot(p):
    return {str(x.relative_to(p)):H(x.read_bytes()) for x in p.rglob('*') if x.is_file()}

def ref(op,tag):
    db=sqlite3.connect(':memory:');db.deserialize(gzip.decompress((REF/'ledger.db.gz').read_bytes()))
    r=json.loads(db.execute('select result from requests where op=? and id=?',(tag,op+'-1')).fetchone()[0]);db.close();return r

def run():
    result={'scope':'M1_UNIT1_ONLY','input':'b15565a44f49fc95b8d3b0a82f6a92043c94387d','role':'A_NOT_D','cuts':{},'negative':{}}
    with tempfile.TemporaryDirectory() as temp:
        d=Path(temp)
        for cut in ('issued','observation','spool'):
            p=d/cut
            child=subprocess.run([sys.executable,'-B',str(P),'child',str(p),cut],timeout=30)
            assert child.returncode==-signal.SIGKILL
            a=TailResident(p,'m1-cycle','M1synthetic')
            try:
                assert a.l.state()['u']==0
                assert a.inspect()=='PRESERVED_STAGE'
                reject(lambda:a.act('advance',1)); reject(lambda:a.act('confirmUnit',1))
                if cut!='spool':
                    before=snapshot(a.stage); msg=reject(lambda:a.act('recover'))
                    assert snapshot(a.stage)==before and a.l.state()['v']==0
                    result['cuts'][cut]={'signal':'SIGKILL','rejected':msg,'stage_preserved':True}
            finally:a.close()
        source=d/'spool'
        def neg(label,mutate):
            p=d/label;shutil.copytree(source,p)
            a=TailResident(p,'m1-cycle','M1synthetic')
            try:
                mutate(a); before=snapshot(a.stage); state=a.l.state(); n=len(worker_calls)
                msg=reject(lambda:a.act('recover'))
                assert snapshot(a.stage)==before and a.l.state()==state and len(worker_calls)==n
                result['negative'][label]={'rejected':msg,'stage_preserved':True,'authority_unchanged':True}
            finally:a.close()
        def append(p):p.write_bytes(p.read_bytes()+b' ')
        neg('missing_observation',lambda a:(a.l.o/name(1)).unlink())
        neg('missing_unit',lambda a:(a.l.s/name(1)).unlink())
        neg('tampered_unit',lambda a:append(a.l.s/name(1)))
        neg('tampered_observation',lambda a:append(a.l.o/name(1)))
        neg('tampered_stage_unit',lambda a:append(a.stage/name(1)))
        neg('extra_stage',lambda a:(a.stage/'unknown').write_bytes(b'unknown'))
        neg('issued_mismatch',lambda a:a.l.sql('update issued set side=? where i=1',('0'*64,)))
        neg('retained_collision',lambda a:(a.w/'recovered-stage-000000000001').mkdir())
        neg('extra_spool',lambda a:(a.l.s/name(3)).write_bytes(b'gap'))
        a=TailResident(source,'m1-cycle','M1synthetic')
        try:
            before=snapshot(a.stage); n=len(worker_calls); state=a.l.state()
            assert a.act('recover')['status']=='PENDING_CONFIRM'
            retained=a.w/'recovered-stage-000000000001'
            assert snapshot(retained)==before and not a.stage.exists() and a.l.state()==state
            replay=sum(x['tails'] for x in worker_calls[n:]);assert replay==1
            assert a.act('recover')['status']=='PENDING_CONFIRM'
            assert sum(x['tails'] for x in worker_calls[n:])==1
            u=a.act('confirmUnit',1); assert u['receipt']==ref('confirmUnit','unit')
            o=a.act('observe',1);assert o['receipt']==ref('observe','obs')
            assert a.act('confirmUnit',1)['receipt']==u['receipt']
            assert a.act('observe',1)['receipt']==o['receipt']
            assert a.l.state()['v']==2 and snapshot(retained)==before
            result['cuts']['spool']={'signal':'SIGKILL','recovery':'PENDING_CONFIRM','replays':replay,'retained_files':before,'unit_receipt_sha256':H(J(u['receipt'])),'observation_receipt_sha256':H(J(o['receipt'])),'final':a.l.state()}
        finally:a.close()
        a=TailResident(source,'m1-cycle','M1synthetic')
        try:
            assert a.act('recover')['status']=='READY' and a.l.state()['v']==2
            assert a.act('confirmUnit',1)['receipt']==ref('confirmUnit','unit')
            assert a.act('observe',1)['receipt']==ref('observe','obs')
            result['reopen']='READY; original receipts unchanged'
        finally:a.close()
    result['explicit_advances']=3; result['new_natural_units']=0
    print(json.dumps(result,indent=2))
if __name__=='__main__':run()
