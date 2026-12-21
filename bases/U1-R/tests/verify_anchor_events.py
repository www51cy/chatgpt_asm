"""Existing archived engineering windows; authority state and event durability."""
import sys,pathlib,tempfile,collections,gzip,json,os,subprocess,time
from unittest.mock import patch
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from verify_remaining import archive,fixture,authority,reject,co,Journal,_unitname,_segname,st
from u1r.journal import _anchor,_JOURNAL_ID
if not __debug__:raise RuntimeError('assertions required')
def main():
    groups,_,_=archive('G1');checks=collections.Counter();raw=[];max_event=max_anchor=0
    fast_time=full_time=0.
    for key,rs in groups.items():
        root=fixture(rs)
        with tempfile.TemporaryDirectory() as td:
            f=pathlib.Path(td);a=authority(f,root,True);j=Journal(f/'writer',a,create=True)
            for i,(after,rec,evt,head) in enumerate(co.iter_generate(root,root.digest(),co.physics_id(),8),1):
                rr,u=j.advance();assert rr==rec and j.w==after
                assert st.enc(a.event(i,rec))==st.enc(evt)
                max_event=max(max_event,len(st.enc(evt)));max_anchor=max(max_anchor,len(_anchor(after,a.ctx)))
                checks['event_exact']+=1
                raw.append({'key':key,'unit':i,'receipt':rec,'event':evt})
                if i==4:
                    seg=j.pack(i);j.reclaim(*seg[:2])
            # Mixed archive/source and all archived; both independent recompute.
            for stage in ('mixed','archived'):
                a.close();a=authority(f,root)
                with patch.object(co,'_record',wraps=co._record) as call:
                    t=time.perf_counter();j=Journal(f/'writer',a);fast_time+=time.perf_counter()-t
                    assert call.call_count==0;checks['fast_recovered']+=1
                with patch.object(co,'_record',wraps=co._record) as call:
                    t=time.perf_counter();w,u=j.recover(verify_physics=True);full_time+=time.perf_counter()-t
                    assert call.call_count==8 and w==j.w==after and u==j.u
                    checks['full_recomputed']+=call.call_count
                if stage=='mixed':
                    seg=j.pack(8);j.reclaim(*seg[:2])
            assert not list(j.units.glob('*.json')) and not list(j.events.glob('*.json'))
            for first,last,mh in a.segments():
                _,_,pairs=a.segment_records(j.archive,first,last,mh,include_events=True)
                for i,(rec,evt) in enumerate(pairs,first):
                    assert st.enc([rec,evt])==st.enc([raw[-8+i-1]['receipt'],raw[-8+i-1]['event']]);checks['archived_event_exact']+=1
            a.close()
    root=fixture(next(iter(groups.values())))
    for action,stage in [('advance','after_event_publish'),('reclaim','after_reclaim_event_delete')]:
        with tempfile.TemporaryDirectory() as td:
            f=pathlib.Path(td);(f/'root.json').write_bytes(root.checkpoint())
            a=authority(f,root,True);j=Journal(f/'writer',a,create=True)
            if action=='reclaim':j.advance();j.pack(1)
            a.close()
            assert subprocess.run([sys.executable,'-I',str(P/'verify_remaining.py'),'--crash',str(f),action,stage]).returncode==79
            a=authority(f,root);j=Journal(f/'writer',a)
            if action=='advance':assert j.u[0]==0;j.advance()
            else:j.reclaim(1,1)
            assert j.w==j.recover(verify_physics=True)[0];checks['extra_abrupt_recovery']+=1;a.close()
    with tempfile.TemporaryDirectory() as td:
        f=pathlib.Path(td);a=authority(f,root,True);j=Journal(f/'writer',a,create=True)
        old=_anchor(root,a.ctx);j.advance();j.advance()
        new=_anchor(j.w,a.ctx)
        for i,image in [(1,new),(2,old),(2,new+b' '),(2,b'{}')]:
            a.db.execute('UPDATE anchor SET i=?,image=?',(i,image));reject(j.recover);checks['bad_anchor_rejected']+=1
        a.db.execute('DELETE FROM anchor');reject(j.recover);checks['bad_anchor_rejected']+=1
        a.db.execute('INSERT INTO anchor VALUES(0,2,?)',(new,))
        ep=j.events/_unitname(1);ev=ep.read_bytes()
        ep.unlink();reject(j.recover);checks['missing_event_rejected']+=1
        ep.write_bytes(ev+b' ');reject(j.recover);checks['corrupt_event_rejected']+=1
        ep.write_bytes(ev)
        seg=j.pack(2);j.reclaim(*seg[:2])
        ap=j.archive/(_segname(1,2)+'.gz');original=ap.read_bytes()
        pairs=[json.loads(x) for x in gzip.decompress(original).splitlines()]
        pairs[0][1]['tick']+=1
        ap.write_bytes(gzip.compress(b''.join(st.enc(x)+b'\n' for x in pairs),mtime=0));reject(j.recover);checks['corrupt_archive_event_rejected']+=1
        ap.write_bytes(original);assert j.recover()[0]==j.w;a.close()
    result={'input':'e7be91b9f3b8c4e59f47bc504e2711159de1957b','journal_source':_JOURNAL_ID,'checks':dict(checks),
            'fast_physics_calls':0,'max_event_bytes':max_event,'max_anchor_bytes':max_anchor,
            'fast_recover_seconds':fast_time,'full_recover_seconds':full_time,
            'boundary':'local independent authority, immutable root, bounded segment; linear authenticated scan, not natural run or deployed service'}
    if len(sys.argv)==2:pathlib.Path(sys.argv[1]).write_bytes(gzip.compress(b''.join(st.enc(x)+b'\n' for x in raw),mtime=0))
    print(json.dumps(result,sort_keys=True,indent=2))
if __name__=='__main__':main()
