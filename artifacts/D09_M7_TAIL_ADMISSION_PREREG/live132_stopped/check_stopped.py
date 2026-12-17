"""Read-only verification of the actual M7-T-E interrupted tick132, no advances."""
import hashlib,json,sqlite3,sys,gzip,tempfile
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
def inv(p):return {str(x.relative_to(p)):H(x.read_bytes()) for x in p.rglob('*') if x.is_file()}
def dirs(p):return sorted(str(x.relative_to(p)) for x in p.rglob('*') if x.is_dir())
def ro(p):return sqlite3.connect((p/'integrated/authority/ledger.db').resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
def main(root,source,scene,evidence):
    old=json.loads((evidence/'inventory.json').read_bytes()); a=inv(source);b=inv(scene)
    assert H((evidence/'inventory.json').read_bytes())=='bdeab7300cfa7a3794d275f22f23a1bb400f6aed87ee572a692df0b154833a88'
    assert a==old['files'] and dirs(source)==old['dirs'] and len(a)==2312 and len(b)==2359
    assert set(a)<=set(b) and all(b[k]==v for k,v in a.items() if k!='integrated/authority/ledger.db')
    assert b['integrated/authority/ledger.db']=='eac170968250cd1f63e721b80dc5235000493d26e00441e94e673ebfe216dd53'
    assert set(dirs(scene))-set(dirs(source))=={'integrated/writer/m3-active-nzmsa1ji'} and not list((scene/'integrated/writer/m3-active-nzmsa1ji').iterdir())
    assert (scene/'TAIL_IN_PROGRESS.json').is_file() and not (scene/'tail-tick-132.json').exists()
    assert not (scene/'TAIL_FAILURE.json').exists()
    assert b['TAIL_IN_PROGRESS.json']=='0abe4cda80e9eff2bac0f524d167d01eee59aa126711613fdcf4ceca58034fd0'
    ref=json.loads((scene/'tail-reference-132.json').read_bytes()); assert ref['advances']==17 and ref['before']['index']==2227 and ref['head']['index']==2244
    ops=[json.loads(x) for x in (scene/'tail-operations.jsonl').read_bytes().splitlines()];assert len(ops)==37 and [(o['op'],o['i']) for o in ops]==[(o,i) for i in range(2228,2240) for o in ('advance','confirmUnit','observe')]+[('advance',2240)]
    sys.path.insert(0,str(root/'m7tc'));import closure as c
    sys.path.insert(0,str(root/'m5/design'));from d04_stream_archive import J
    m,cls,_,_=c.configure(root/'m5',allow_advance=False);c.check(m,cls);w=scene/'integrated/writer';name=m.name
    reports=[]
    with ro(source) as x,ro(scene) as y:
        assert x.execute('pragma quick_check').fetchone()==y.execute('pragma quick_check').fetchone()==('ok',)
        assert x.execute('select u,a,rev from runs').fetchone()==(2227,2227,4585) and y.execute('select u,a,rev from runs').fetchone()==(2240,2227,4610)
        counts={};preserved={};added={}
        for t,n in [('units',13),('obs',12),('archives',0),('issued',13),('requests',25),('publication',0),('conflicts',0)]:
            u=set(x.execute('select * from '+t));v=set(y.execute('select * from '+t));assert u<=v and len(v-u)==n;counts[t]=len(v);preserved[t]=len(u);added[t]=n
        assert y.execute('select i from obs order by i').fetchall()==[(i,) for i in range(1,2240)]
        assert y.execute('select i from units order by i').fetchall()==[(i,) for i in range(2241)]
        assert y.execute('select i from issued order by i').fetchall()==[(i,) for i in range(1,2241)]
        assert y.execute("select 1 from requests where op='unit' and id='confirmUnit-2240'").fetchone()
        assert not y.execute("select 1 from requests where op='obs' and id='observe-2240'").fetchone()
        anchor=json.loads((scene/'plain'/name(2227)).read_bytes());prev=anchor['state'];prev_digest=anchor['after'];root_hash=H((w/'root').read_bytes());pr=H((scene/'plain'/name(2227)).read_bytes())
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            for i in range(2228,2245):
                unit=(scene/'plain'/name(i)).read_bytes();u=json.loads(unit);assert u['prev']==pr and u['before']==prev_digest;pr=H(unit)
                if i<=2240:
                    assert (w/'units'/name(i)).read_bytes()==unit
                    raw=(w/'obs'/name(i)).read_bytes();z=json.loads(raw);assert J(z)==raw and y.execute('select unit,side from issued where i=?',(i,)).fetchone()==(H(unit),H(raw))
                    assert y.execute('select h,b,z from units where i=?',(i,)).fetchone()==(H(unit),u['before'],u['after'])
                    if i<2240: assert y.execute('select h,unit from obs where i=?',(i,)).fetchone()==(H(raw),H(unit))
                    token=dict(z,file=f"{u['run']}-{i}.gz",sha256=H(raw),steps=len(z['steps']));(d/token['file']).write_bytes(gzip.compress(raw,mtime=0))
                    r=m.m1.ports.check(d,token,unit,prev,root_hash,'ORIGIN_LIVE');reports.append(dict(i=i,words=r['words'],ports=r['ports'],links=len(r['links'])))
                else:assert not (w/'units'/name(i)).exists() and not (w/'obs'/name(i)).exists()
                prev=u['state'];prev_digest=u['after']
        assert pr==ref['head']['digest'] and prev_digest==ref['head']['state']
    assert inv(source)==a and inv(scene)==b and not m.WORKER_CALLS
    result=dict(status='STOPPED_HOST_TIMEOUT',partial_tick=132,complete_new_ticks=0,source_files=len(a),final_files=len(b),changed_files=len([k for k in b if a.get(k)!=b[k]]),source_db=a['integrated/authority/ledger.db'],final_db=b['integrated/authority/ledger.db'],watermarks=[2240,2227,4610],confirmed_new_units=13,confirmed_new_observations=12,unconfirmed_observation=2240,observation_originals=13,reference_units=17,reference_only=[2241,2242,2243,2244],operation_rows=len(ops),last_logged_operation={'op':ops[-1]['op'],'i':ops[-1]['i']},old_rows=preserved,counts=counts,added_rows=added,old_packs_preserved=len([k for k in a if k.startswith('integrated/packs/') and k.endswith('.pack')]),source_unchanged=True,marker_preserved=True,reference_head=ref['head'],confirmed_head={'index':2240,'digest':H((scene/'plain'/name(2240)).read_bytes()),'state':json.loads((scene/'plain'/name(2240)).read_bytes())['after']},observations=reports,observation_words=sum(r['words'] for r in reports),observation_ports=sum(r['ports'] for r in reports),observation_links=sum(r['links'] for r in reports),remaining_live_units=208,remaining_full_ticks_after_132=12,new_advances_during_verification=0)
    print(json.dumps(result,sort_keys=True,indent=2))
if __name__=='__main__':main(*(Path(x).resolve() for x in sys.argv[1:]))
