"""Zero-advance qualification of the unissued M4-113 boundary on a disposable copy.
Does not authorize continuation, promote reference data or modify the input run.
"""
import collections, gzip, hashlib, json, os, shutil, sqlite3, sys, tempfile
from pathlib import Path
from run_origin64 import configure, preflight, RUN, EPOCH, ROOT, KIND, H, J

def inventory(d):
    return {str(p.relative_to(d)):H(p.read_bytes()) for p in sorted(d.rglob('*')) if p.is_file()}

def check(base):
    m1,m,cls,p=configure()
    original=inventory(base)
    with tempfile.TemporaryDirectory(prefix='m4-resume-qual-',dir=base.parent) as tmp:
        t=Path(tmp);copy=t/'run';shutil.copytree(base,copy)
        w=copy/'integrated/writer';dbp=copy/'integrated/authority/ledger.db'
        assert inventory(copy)==original
        with sqlite3.connect(dbp.as_uri()+'?mode=ro',uri=True) as db:
            assert db.execute('pragma integrity_check').fetchone()==('ok',)
            assert db.execute('select u,a,rev from runs').fetchone()==(112,102,230)
            assert db.execute('select count(*) from requests').fetchone()==(230,)
            assert db.execute('select count(*) from conflicts').fetchone()==(0,)
            for table in ('issued','units','obs','archives'):
                assert not db.execute(f'select * from {table} where i>112').fetchall()
        active=list(w.glob('m3-active-*'));assert len(active)==1
        stage=w/'inflight';assert stage.is_dir() and not list(stage.iterdir())
        gz=active[0]/f'{RUN}-113.gz';assert list(active[0].iterdir())==[gz]
        raw=gzip.decompress(gz.read_bytes());meta=json.loads(raw)
        ref=(copy/'plain'/m.name(113)).read_bytes();prev=json.loads((w/'units'/m.name(112)).read_bytes())
        row=json.loads(ref);assert row['index']==113 and row['prev']==H((w/'units'/m.name(112)).read_bytes()) and row['before']==prev['after']
        assert not (w/'units'/m.name(113)).exists() and not (w/'obs'/m.name(113)).exists()
        verified=p.check(gz.parent,dict(meta,file=gz.name,sha256=H(raw),steps=len(meta['steps'])),ref,prev['state'],ROOT,KIND)
        env=preflight(copy,True)
        a=cls(copy/'integrated',RUN,EPOCH)
        try:
            before=a.l.state();assert (before['u'],before['a'],before['v'])==(112,102,230)
            try:a.act('recover')
            except ValueError as e:
                refusal=str(e);assert refusal.startswith('PRESERVED_ACTIVE_RESIDUE')
            else:raise AssertionError('residue unexpectedly accepted')
        finally:a.close()
        # Explicit diagnostic isolation on the disposable copy; retain both directories.
        q=t/'quarantine';q.mkdir();os.rename(active[0],q/active[0].name);os.rename(stage,q/stage.name)
        for d in (q,w,t):
            fd=os.open(d,os.O_RDONLY|os.O_DIRECTORY)
            try:os.fsync(fd)
            finally:os.close(fd)
        assert (q/active[0].name/gz.name).read_bytes()==(base/'integrated/writer'/active[0].name/gz.name).read_bytes()
        assert not list((q/stage.name).iterdir())
        m.reset();a=cls(copy/'integrated',RUN,EPOCH)
        try:
            result=a.act('recover');assert result['status']=='READY' and result['token']==before
            head=a.worker_head;assert head==dict(index=112,digest=before['unit'],state=prev['after'])
            assert not m.STATS['normal'].get('normal_advances',0)
            assert not [c for c in m.WORKER_CALLS if c['kind']=='advance']
            stats={k:dict(v) for k,v in m.STATS.items()}
            auth=list(m.FULL_AUTHS)
        finally:a.close()
        after=inventory(copy)
        residual=str(gz.relative_to(copy));assert after=={k:v for k,v in original.items() if k!=residual}
        assert inventory(base)==original
        return dict(status='ZERO_ADVANCE_RECOVERY_READY_COPY_ONLY',source_files=len(original),source_unchanged=True,copy_unchanged_except_quarantine=True,original_guard_refusal=refusal,original_token=before,recovered=result,worker_head=head,private_observation=dict(index=113,gzip_sha256=original[residual],raw_sha256=H(raw),reference_unit_sha256=H(ref),words=verified['words'],ports=verified['ports'],links=len(verified['links'])),preflight=env,full_auths=auth,stats=stats,new_advances=0,formal_D=False)
if __name__=='__main__':
    print(json.dumps(check(Path(sys.argv[1]).resolve()),ensure_ascii=False,indent=2))
