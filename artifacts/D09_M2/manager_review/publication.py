"""A: three actual coordinator SIGKILL cuts during publication of M1 unit 1."""
import gzip,json,os,signal,sqlite3,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'engineering/d09/m2'))
from benchmark import REF,H,name
import resident
from resident import Resident

def child(root,cut):
    a=Resident(root,'m1-cycle','M1synthetic',True)
    a.act('configure')
    sql=a.l.sql;put=resident.put
    def die():os.kill(os.getpid(),signal.SIGKILL)
    def sql_cut(query,*args):
        result=sql(query,*args)
        if query.startswith('insert into issued') and cut=='issued':die()
        return result
    def put_cut(p,b):
        put(p,b)
        if (cut=='observation' and p==a.l.o/name(1)) or (cut=='spool' and p==a.l.s/name(1)):die()
    a.l.sql=sql_cut;resident.put=put_cut
    a.act('advance',1)
    raise AssertionError('cut did not fire')

def reject(fn):
    try:fn()
    except ValueError as exc:
        assert 'PRESERVED_STAGE' in str(exc),str(exc)
        return str(exc)
    raise AssertionError('unsafe acceptance')

def main():
    u=gzip.decompress((REF/'000000000001-000000000017.jsonl.gz').read_bytes()).splitlines(True)[0]
    o=gzip.decompress((REF/'obs-01-11.jsonl.gz').read_bytes()).splitlines()[0]
    results=[]
    with tempfile.TemporaryDirectory(prefix='m2-publication-') as tmp:
        for cut,expected in [('issued',(True,False,False)),('observation',(True,True,False)),('spool',(True,True,True))]:
            p=Path(tmp)/cut
            c=subprocess.run([sys.executable,'-B',__file__,'child',str(p),cut],check=False,timeout=30)
            assert c.returncode==-signal.SIGKILL,c.returncode
            a=Resident(p,'m1-cycle','M1synthetic')
            try:
                st=a.l.state();assert [st[k] for k in ('u','a','v')]==[0,0,0]
                issued=a.l.one('select unit,side from issued where i=1')
                obs=a.l.o/name(1);tail=a.l.s/name(1)
                assert (bool(issued),obs.exists(),tail.exists())==expected
                assert issued==(H(u),H(o));assert a.stage.exists()
                assert (a.stage/name(1)).read_bytes()==u
                side=list(a.stage.glob('*.gz'));assert len(side)==1 and gzip.decompress(side[0].read_bytes())==o
                if obs.exists():assert obs.read_bytes()==o
                if tail.exists():assert tail.read_bytes()==u
                recovery=a.act('recover')['status'];assert recovery=='PRESERVED_STAGE'
                advance=reject(lambda:a.act('advance',1))
                confirm=reject(lambda:a.act('confirmUnit',1))
                results.append(dict(cut_after=cut,signal='SIGKILL',authority=[0,0,0],issued=bool(issued),observation_published=obs.exists(),unit_published=tail.exists(),staged_originals_equal=True,recovery=recovery,advance=advance,confirm=confirm,unit_sha256=H(u),observation_sha256=H(o)))
            finally:a.close()
    print(json.dumps(dict(input='e9c0e56fb24746319a9e617f6c699c9d22258244',role='A_MANAGER_SUPPLEMENT_NOT_D',scope='M1_UNIT_1_ONLY',new_natural_units=0,computed_units=3,cuts=results),indent=2))
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='child':child(Path(sys.argv[2]),sys.argv[3])
    else:main()
