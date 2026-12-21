"""Finite engineering trials, actual SHA48 ROM, and independent local journal CAS."""
import sys,pathlib,collections,gzip,hashlib,random,json,tempfile,subprocess,os
from dataclasses import replace
if not __debug__:raise RuntimeError('acceptance requires enabled assertions')
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from verify_unified import archive,st,u1r,fillid
from u1r import continuity as co, physics as ph, transition as tr, resources
from u1r.observe import observe_history
from u1r.journal import Authority,Journal,_unitname,_segname,_JOURNAL_ID
def reject(fn):
    try:fn()
    except (ValueError,FileNotFoundError):return
    raise AssertionError('missing refusal')
def fixture(rs):
    a=rs[0];return u1r.World.from_base(st.World(a['profile'],tuple(map(tuple,a['history'])),a['tick'],tuple(r['token'] for r in rs)))
def authority(folder,root,create=False):
    return Authority(folder/'authority.db',root,root.digest(),co.physics_id(),'fixture-local-authority',folder/'writer',create=create)
def crash_worker(folder,action,stage):
    a=authority(folder,u1r.World.restore((folder/'root.json').read_bytes()))
    j=Journal(folder/'writer',a)
    def fault(p):
        if p==stage:os._exit(79)
    if action=='advance':j.advance(fault=fault)
    elif action=='pack':j.pack(j.u[0],fault=fault)
    elif action=='reclaim':j.reclaim(1,j.u[0],fault=fault)
    raise AssertionError('fault not reached')
def main():
    stats=collections.Counter()
    groups,_,_=archive('G1');experiments=[];raw=[] if len(sys.argv)==3 and sys.argv[1]=='--raw' else None
    # Literal D04 ROM compared with independent host cryptography, not used as
    # the runtime gate oracle. Keep tests deterministic.
    rng=random.Random(17381)
    probes=[(v,)*48 for v in range(3)]
    for j in range(48):
        for v in (1,2):
            x=[0]*48;x[j]=v;probes.append(tuple(x))
    probes.extend(tuple(rng.randrange(3) for _ in range(48)) for _ in range(512))
    # E5 tick106 original design gate precursor, source Blob 7903324d1fdf69dc96f2dcc9de7a5b18d7aa5c61.
    historical=(2,2,2,0,0,1,0,0,2,0,1,0,2,1,2,0,2,1,0,0,2,0,1,0,2,0,1,1,2,2,2,0,1,2,0,1,1,0,2,2,2,0,2,0,2,2,1,1)
    probes.append(historical)
    d,r=ph.sha48(historical);assert d.hex()=='70690aae72653f6e1d945f9715d7d14cb6e0fa61f1e8882e95573070318ca3fd' and r==(0,76,1)
    for x in probes:
        d,r=ph.sha48(x);oracle=hashlib.sha256(bytes(x)).digest()
        assert d==oracle and r==tuple(int.from_bytes(oracle[i*8:i*8+8],'big')%m for i,m in enumerate((27,92,3)))
        stats['sha48_rom_parity']+=1
    for key,rs in groups.items():
        w=fixture(rs);root=w;old=set();new=set()
        assert root.digest()==rs[0]['before']
        for r in rs:
            dependencies=[];after,*trace=tr.evolve_history(w,dependencies=dependencies)
            e=observe_history(w,after,trace)
            assert st.enc(e)==st.enc({k:r[k] for k in e})
            assert after==u1r.advance_state(w)
            offered={(x.actor,x.address):x for x in trace[0].offered}
            for d in dependencies:
                stats['attempts']+=1
                stats['attempt_'+d['reason']]+=1
                if d['reason'] in ('offered','empty-write'):
                    assert tuple(sorted((*d['consumed'],*d['old_only'])))==offered[d['actor'],d['address']].reads
                    assert d['writes']==offered[d['actor'],d['address']].writes
                stats['consumed_read_fields']+=len(d['consumed'])
                stats['old_only_read_fields']+=len(d['old_only'])
                stats['context_guard_reads']+=len(d['guards'])
            active=trace[0].active
            usage=resources.arithmetic_usage(active,r['token'],trace[0].releases)
            gate_arithmetic=usage['gate_arithmetic']
            assert gate_arithmetic<=6144*len(active)
            stats['actual_gate_arithmetic_operations']+=gate_arithmetic
            stats['actual_input_rom_operations']+=usage['input_arithmetic']
            old.update((e['tick'],*x) for x in fillid(e));w=after
            if raw is not None:raw.append({'key':key,'arm':'current','event':e,'dependencies':dependencies,
                        'gate_arithmetic':gate_arithmetic})
            stats['archived_exact']+=1
        cur=root
        for _ in rs:
            deps=[];n,*trace=tr.evolve_history(cur,dependencies=deps,consumed_trial=True)
            e=observe_history(cur,n,trace)
            assert n==tr.evolve_history(cur,True,consumed_trial=True)[0]
            new.update((e['tick'],*x) for x in fillid(e))
            if raw is not None:raw.append({'key':key,'arm':'consumed_trial','event':e})
            cur=n
        experiments.append({'key':key,'old':len(old),'new':len(new),'lost':len(old-new),'gained':len(new-old),
                            'old_live':sum(r[st.S]==2 for r in w.base.rows),'new_live':sum(r[st.S]==2 for r in cur.base.rows)})
        # Real streaming generation plus transactional independent local authority.
        with tempfile.TemporaryDirectory() as td:
            folder=pathlib.Path(td)
            a=authority(folder,root,True);j=Journal(folder/'writer',a,create=True)
            for i,(after,rec,event,head) in enumerate(co.iter_generate(root,root.digest(),co.physics_id(),8),1):
                rr,u=j.advance();assert rr==rec and u==(i,head,rec['after']) and j.w==after
                assert a.confirm_unit(i,u,j.w,j.units/_unitname(i))==u[1:]
                stats['unit_cas_exact']+=1
            reject(lambda:j.reclaim(1,4));stats['premature_reclaim_rejected']+=1
            for last in (4,8):
                first,last,mh=j.pack(last)
                assert a.confirm_archive(j.archive,first,last,a.head()[1])==mh
                j.reclaim(first,last);j.reclaim(first,last)
                stats['archive_cas_reclaim']+=1
            assert not list(j.units.glob('*.json'))
            a.close();a=authority(folder,root);j=Journal(folder/'writer',a)
            assert j.w==w and j.u[0]==8;stats['archive_only_recovery']+=1
            a.close()
    # Actual abrupt process exit at each writer/authority publication boundary.
    root=fixture(next(iter(groups.values())))
    for action,stage in [('advance','after_publish'),('advance','after_confirm'),
                         ('pack','after_archive_publish'),('pack','after_archive_confirm'),('reclaim','after_reclaim_delete')]:
        with tempfile.TemporaryDirectory() as td:
            folder=pathlib.Path(td);(folder/'root.json').write_bytes(root.checkpoint())
            a=authority(folder,root,True);j=Journal(folder/'writer',a,create=True)
            if action in ('pack','reclaim'):j.advance();j.advance()
            if action=='reclaim':j.pack(2)
            a.close()
            proc=subprocess.run([sys.executable,'-I',str(P/'verify_remaining.py'),'--crash',str(folder),action,stage])
            assert proc.returncode==79
            a=authority(folder,root);j=Journal(folder/'writer',a)
            if action=='advance':
                assert j.u[0]==(0 if stage=='after_publish' else 1)
                if j.u[0]==0:j.advance()
                assert j.w==u1r.step(root)[0]
            else:
                assert a.head()[1][0]==(0 if stage=='after_archive_publish' else 2)
                if a.head()[1][0]==0:j.pack(2)
                j.reclaim(1,2)
                j=Journal(folder/'writer',a);assert j.u[0]==2
            stats['abrupt_exit_recovered']+=1;a.close()
    # Separate failure cases: rollback of writer bytes, bad unit/archive CAS,
    # missing independent authority, corruption after confirmed archive.
    with tempfile.TemporaryDirectory() as td:
        folder=pathlib.Path(td);a=authority(folder,root,True);j=Journal(folder/'writer',a,create=True)
        rec,u=j.advance();path=j.units/_unitname(1)
        reject(lambda:a.confirm_unit(2,u,j.w,path));stats['wrong_unit_location_rejected']+=1
        reject(lambda:a.confirm_archive(j.archive,2,2,a.head()[1]));stats['archive_cas_rejected']+=1
        path2=j.units/_unitname(2)
        _,valid,_=co._record(j.w,a.ctx,u[1])
        co.publish(path2,{**valid,'event':'0'*64})
        reject(lambda:a.confirm_unit(2,u,j.w,path2));stats['forged_receipt_rejected']+=1
        path2.unlink();co.publish(path2,valid)
        reject(lambda:a.confirm_unit(2,(0,a.key,co._state(root,a.ctx)),j.w,path2));stats['stale_unit_cas_rejected']+=1
        wrong=u1r.World(replace(j.w.base,profile='unified' if j.w.base.profile=='compat' else 'compat'),j.w.history)
        reject(lambda:a.confirm_unit(2,u,wrong,path2));stats['wrong_profile_before_rejected']+=1
        path2.unlink() # only this disposable unconfirmed negative-test fixture

        bytes1=path.read_bytes();path.unlink()
        reject(lambda:Journal(folder/'writer',a));stats['writer_rollback_rejected']+=1
        path.write_bytes(bytes1)
        first,last,mh=j.pack(1);j.reclaim(first,last)
        seg=j.archive/(_segname(1,1)+'.gz');seg.write_bytes(seg.read_bytes()+b'x')
        reject(lambda:Journal(folder/'writer',a));stats['corrupt_archive_rejected']+=1
        a.close();(folder/'authority.db').unlink()
        reject(lambda:authority(folder,root));stats['lost_authority_rejected']+=1
    totals={k:sum(r[k] for r in experiments) for k in ('old','new','lost','gained','old_live','new_live')}
    unified=[r for r in experiments if r['key'][1]=='unified']
    candidate='REJECT' if totals['lost'] or sum(r['new_live'] for r in unified)<=sum(r['old_live'] for r in unified) else 'LIMITED_SCREEN_PASS'
    result={'input_commit':'5569b4990837a160dbcb2346a352c7d9f0c59832','component_ids':{**co.component_ids(),'journal_source':_JOURNAL_ID},'checks':dict(stats),
            'trial':{'status':candidate,'totals':totals,'windows':experiments,'unified_old_live':sum(r['old_live'] for r in unified),
                     'unified_new_live':sum(r['new_live'] for r in unified)},
            'boundary':'Archived engineering replay only. Local separate SQLite transaction authority, no deployed independent service or power-loss guarantee. SHA48 arithmetic actual; controller and full physical credit refinement still open.'}
    if len(sys.argv)==3 and sys.argv[1]=='--raw':
        pathlib.Path(sys.argv[2]).write_bytes(gzip.compress(b''.join(st.enc(r)+b'\n' for r in raw),mtime=0))
    elif len(sys.argv)!=1:raise ValueError('usage: verify_remaining.py [--raw PATH]')
    print(json.dumps(result,indent=2,sort_keys=True))
if __name__=='__main__':
    if len(sys.argv)==5 and sys.argv[1]=='--crash':crash_worker(pathlib.Path(sys.argv[2]),sys.argv[3],sys.argv[4])
    else:main()
