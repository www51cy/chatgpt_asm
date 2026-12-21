"""Confirmed engineering bugs, archive memory, and boundary tests (no natural run)."""
import sys,pathlib,tempfile,collections,gzip,json,tracemalloc,io
from unittest.mock import patch
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from verify_remaining import archive,fixture,authority,reject,co,Journal,_unitname,_segname,st,u1r
from u1r import journal as jo
if not __debug__:raise RuntimeError('assertions required')
def interrupt_at(target):
    def fault(stage):
        if stage==target:raise RuntimeError('test interruption')
    return fault
def interrupted(fn):
    try:fn()
    except RuntimeError as e:
        assert str(e)=='test interruption';return
    raise AssertionError('missing interruption')
def old_read(a,j,first,last):
    """Previous 76e8ff73 raw/splitlines implementation, same actual segment."""
    stem=_segname(first,last)
    m=json.loads((j.archive/(stem+'.json')).read_bytes())
    with (j.archive/(stem+'.gz')).open('rb') as f:body=f.read(jo.MAX_BYTES+65536+1)
    assert co.sha256(body).hexdigest()==m['body_sha']
    with gzip.GzipFile(fileobj=io.BytesIO(body),mode='rb') as f:raw=f.read(jo.MAX_BYTES+1)
    assert len(raw)==m['raw_bytes'] and co.sha256(raw).hexdigest()==m['raw_sha']
    lines=raw.splitlines(keepends=True)
    records=[]
    for i,line in enumerate(lines,first):
        pair=json.loads(line);assert st.enc(pair)+b'\n'==line
        r,e=pair;a.authenticate(i,r);jo._event(st.enc(e),r);records.append(r)
    return records
def peak(fn):
    tracemalloc.start()
    try:
        result=fn();_,p=tracemalloc.get_traced_memory();return result,p
    finally:tracemalloc.stop()
def main():
    checks=collections.Counter()
    root=fixture(next(iter(archive('G1')[0].values())))
    with tempfile.TemporaryDirectory() as td:
        f=pathlib.Path(td);a=authority(f,root,True);j=Journal(f/'writer',a,create=True)
        interrupted(lambda:j.advance(fault=interrupt_at('after_confirm')))
        assert j.u[0]==0 and a.head()[0][0]==1
        w,u=j.recover();assert (j.w,j.u)==(w,u) and j.advance()[1][0]==2
        checks['same_writer_recover_resume']+=1
        # Invalid cached before-state must not leave new disk objects.
        real=j.w;j.w=root
        reject(j.advance)
        assert not (j.units/_unitname(3)).exists() and not (j.events/_unitname(3)).exists()
        j.w=real;checks['invalid_writer_before_publish_rejected']+=1
        seg=j.pack(2);assert j.pack(2)==seg;checks['archive_retry_exact']+=1
        reject(lambda:j.pack(1));checks['archive_overlap_rejected']+=1
        p=j.events/_unitname(2);valid=p.read_bytes();p.write_bytes(valid+b' ')
        reject(lambda:j.reclaim(1,2))
        assert all((folder/_unitname(i)).exists() for folder in (j.units,j.events) for i in (1,2))
        p.write_bytes(valid)
        p=j.units/_unitname(2);valid=p.read_bytes();p.write_bytes(valid+b' ')
        reject(lambda:j.reclaim(1,2))
        assert all((folder/_unitname(i)).exists() for folder in (j.units,j.events) for i in (1,2))
        p.write_bytes(valid);checks['reclaim_preflight_no_delete']+=2
        for field in ('digest','state'):
            old=a.db.execute(f'SELECT {field} FROM units WHERE i=0').fetchone()[0]
            a.db.execute(f'UPDATE units SET {field}=? WHERE i=0',('0'*64,))
            reject(j.recover);a.db.execute(f'UPDATE units SET {field}=? WHERE i=0',(old,));checks['root_corruption_rejected']+=1
        for col,val in [('digest','x'),('state','x'),('i',999999999999)]:
            old=a.db.execute(f'SELECT {col} FROM units WHERE i=2').fetchone()[0]
            a.db.execute(f'UPDATE units SET {col}=? WHERE i=2',(val,))
            reject(j.recover)
            a.db.execute(f'UPDATE units SET {col}=? WHERE i=?',(old,val if col=='i' else 2));checks['invalid_head_rejected']+=1
        # A noncanonical Unicode digit name is not a unit.
        for folder in (j.units,j.events):
            p=folder/'٠٠٠٠٠٠٠٠٠٠٠١.json';p.write_bytes(b'')
            reject(j.recover);p.unlink();checks['noncanonical_filename_rejected']+=1
        with patch.object(jo,'_JOURNAL_ID','0'*64):
            reject(lambda:j.reclaim(1,2))
            assert (j.units/_unitname(1)).exists()
        checks['reclaim_changed_source_rejected']+=1
        j.reclaim(1,2);assert j.recover(verify_physics=True)==(j.w,j.u);a.close()
    # Existing zero-active synthetic engineering boundary, 512 committed units.
    root=u1r.World.from_base(st.World('unified',(st.free(0),)*3,0,(st.ABSENT,)*512))
    with tempfile.TemporaryDirectory() as td:
        f=pathlib.Path(td);a=authority(f,root,True);j=Journal(f/'writer',a,create=True)
        for _ in range(512):j.advance()
        first,last,mh=j.pack(512)
        before,p0=peak(lambda:old_read(a,j,first,last))
        (m,_,after),p1=peak(lambda:a.segment_records(j.archive,first,last,mh))
        assert st.enc(before)==st.enc(after)
        assert p1<p0
        if len(sys.argv)==2:
            pathlib.Path(sys.argv[1]).write_bytes((j.archive/(_segname(first,last)+'.gz')).read_bytes())
        elif len(sys.argv)!=1:raise ValueError('usage: verify_journal_review.py [raw.gzip]')
        j.reclaim(first,last)
        assert j.recover(verify_physics=True)==(j.w,j.u)
        checks['long_segment_exact']=len(after)
        a.close()
    result={'input_commit':'76e8ff735fc0db230fa9e2dd9538a5dae9119f7d','component_ids':{**co.component_ids(),'journal_source':jo._JOURNAL_ID},
            'checks':dict(checks),'segment':{'units':512,'raw_bytes':m['raw_bytes'],'raw_sha256':m['raw_sha'],'body_sha256':m['body_sha'],'previous_read_peak_bytes':p0,'streamed_read_peak_bytes':p1},
            'boundary':'synthetic empty state and archived engineering fixture; tracemalloc host allocation, not physical resources'}
    print(json.dumps(result,sort_keys=True,indent=2))
if __name__=='__main__':main()
