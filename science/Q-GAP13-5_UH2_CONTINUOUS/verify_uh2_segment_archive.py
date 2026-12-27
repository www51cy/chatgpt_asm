#!/usr/bin/env python3
"""Actual 10 archived-event segmented readback, process-exit controls,
and separate full-tape storage-only resource measurements. Zero native steps."""
from pathlib import Path
import os,sys,json,gzip,tempfile,shutil,subprocess,time,resource,hashlib,collections,copy
from uh2_segment_archive import *
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
P=ROOT/'artifacts/U1_R_UNIFIED/unified_history_v2'
SOURCE=P/'jcc1b_native10_run'
ROOT_SHA='e941beb38a11d2e982d01ee6ea7f766b7c52b25b011717a77772fbbd7309c75e'
def read_source():
    receipt=decode((HERE/'jcc1b_native10_raw_readback_result.json').read_bytes())
    for r in receipt['files']:require(sha((SOURCE/r['filename']).read_bytes())==r['sha256'],'source lock '+r['filename'])
    for line in (SOURCE/'SHA256SUMS').read_text().splitlines():
        h,n=line.split('  ');q=SOURCE/n;data=q.read_bytes() if q.exists() else raw(q.with_suffix(q.suffix+'.gz').read_bytes());require(sha(data)==h,'source manifest '+n)
    rz=(SOURCE/'boundary_00.json.gz').read_bytes()
    units=[{k:(SOURCE/(f'{k}_{i:02d}.json'+('.gz' if k in ('event','boundary') else ''))).read_bytes() for k in KINDS} for i in range(1,11)]
    return rz,units
def guard(frame,event,arg):
    if event=='call' and '/u1r/' in frame.f_code.co_filename.replace('\\','/'):
        n=frame.f_code.co_name
        if n.startswith(('step','advance','evolve','_evolve','prepare')) or n in ('_successor','physical','_physical'):
            raise RuntimeError('native entry denied '+n)
def child(base,cut):
    """Exactly one archived first unit; kill process at persistence boundary, not physical runtime."""
    rz,units=read_source();h=sha(raw(rz));w,head=begin(base,rz,h,4);d=segpath(base,1);mkdir(d)
    u=units[0]
    if cut=='empty':os._exit(73)
    persist(d/name('attempt',1),u['attempt'],partial_exit=cut=='partial_attempt')
    if cut=='attempt':os._exit(73)
    persist(d/name('event',1),u['event'],partial_exit=cut=='partial_event')
    if cut=='event':os._exit(73)
    persist(d/name('boundary',1),u['boundary'],partial_exit=cut=='partial_boundary')
    if cut=='boundary':os._exit(73)
    tracker=Lifecycle('CRASH_TEST',w.base.rows);a,m=check_unit(w,1,u,tracker)
    persist(d/name('verified',1),u['verified'],partial_exit=cut=='partial_verified')
    if cut=='verified':os._exit(73)
    im=close_image(1,1,1,head,h,sha(w.checkpoint()),sha(a.checkpoint()),{name(k,1):info(u[k],k) for k in KINDS})
    persist(d/'CLOSE.json',canon(im),partial_exit=cut=='partial_close')
    os._exit(73)
def snapshot(base):
    return {str(p.relative_to(base)):sha(p.read_bytes()) for p in base.rglob('*') if p.is_file()}
def main(core_only=False):
    rz,units=read_source();root=sha(raw(rz));neg=[];crashes=[]
    with tempfile.TemporaryDirectory(prefix='uh2-seg-test-',dir=ROOT.parent) as tmp:
        top=Path(tmp);a=top/'actual'
        result=ingest(a,rz,root,units,4)
        before=snapshot(a);full=audit(a,root,10,result['head']);require(snapshot(a)==before,'readback changed archive')
        require(full['verified']==full['closed']==10 and full['fields']==470,'actual fields')
        require(full['end_checkpoint_sha256']==sha(raw(units[-1]['boundary'])),'final original')
        # Rebuild in independent directory from originals, not prior archive.
        b=top/'second';again=ingest(b,rz,root,units,4)
        require(result==again and snapshot(a)==snapshot(b),'deterministic archive')
        # All 40 original files plus root gzip are byte-identical, no recoding.
        for i,u in enumerate(units,1):
            d=segpath(a,(i-1)//4+1)
            for k in KINDS:require(read(d/name(k,i))==u[k],'original bytes')
        require(read(a/'boundary_00000.json.gz')==rz,'original root gzip')
        actual_manifests=dict(identity=decode(read(a/'identity.json')),close=[decode(read(segpath(a,n)/'CLOSE.json')) for n in range(1,4)])
        expected=full['summary']
        observer=decode((HERE/'uh2_lifecycle_observer_validation_result.json').read_bytes())['scopes'][-1]['summary']
        require({k:v for k,v in expected.items() if k!='scope'}=={k:v for k,v in observer.items() if k!='scope'},'observer summary')
        def bad(label,edit,expected_head=result['head'],count=10):
            d=top/('negative_'+label);shutil.copytree(a,d);edit(d)
            try:audit(d,root,count,expected_head);raise AssertionError('accepted '+label)
            except (ValueError,OSError,EOFError,TypeError,KeyError) as ex:neg.append(dict(test=label,error=str(ex).replace(str(top),'TEMP_ARCHIVE')))
        d1=lambda d:segpath(d,1)
        bad('missing_middle',lambda d:(d1(d)/name('event',2)).unlink())
        bad('truncated_gzip',lambda d:(d1(d)/name('event',2)).write_bytes(units[1]['event'][:30]))
        bad('swapped_event',lambda d:(d1(d)/name('event',2)).write_bytes(units[0]['event']))
        bad('wrong_attempt',lambda d:(d1(d)/name('attempt',2)).write_bytes(units[0]['attempt']))
        bad('wrong_verified',lambda d:(d1(d)/name('verified',2)).write_bytes(units[0]['verified']))
        bad('rollback_segment',lambda d:shutil.rmtree(segpath(d,3)))
        bad('missing_close',lambda d:(segpath(d,2)/'CLOSE.json').unlink())
        bad('changed_close',lambda d:(d1(d)/'CLOSE.json').write_bytes(b'{}'))
        bad('unknown_file',lambda d:(d1(d)/'unexpected').write_bytes(b'!'))
        bad('symlink_event',lambda d:((d1(d)/name('event',2)).unlink(),(d1(d)/name('event',2)).symlink_to(SOURCE/'event_02.json.gz')))
        bad('wrong_external_head',lambda d:None,'0'*64)
        bad('wrong_external_count',lambda d:None,result['head'],9)
        def rehashed(d):
            p=d1(d)/name('event',1);e=decode(raw(read(p)));e['token']+=1
            eb=canon(e);z=gzip.compress(eb,mtime=0);p.write_bytes(z)
            vp=d1(d)/name('verified',1);v=decode(read(vp));v['event_sha256']=sha(eb);vp.write_bytes(canon(v)+b'\n')
            # Attacker may rehash every file and local close chain, but semantic mismatch must fail.
            prev=sha(read(d/'identity.json'))
            for n in range(1,4):
                sd=segpath(d,n);cp=sd/'CLOSE.json';m=decode(read(cp));m['previous']=prev
                if n==1:m['files'][p.name]=info(z,'event');m['files'][vp.name]=info(read(vp),'verified')
                cb=canon(m);cp.write_bytes(cb);prev=sha(cb)
        bad('rehashed_forged_event',rehashed)
        try:audit(a,'0'*64,10,result['head']);raise AssertionError('wrong root')
        except ValueError as ex:neg.append(dict(test='wrong_root',error=str(ex)))
        # Real subprocess exits, including five fsynced-but-unpublished files.
        cuts=['empty','partial_attempt','attempt','partial_event','event','partial_boundary','boundary','partial_verified','verified','partial_close','closed']
        for cut in cuts:
            d=top/('crash_'+cut)
            proc=subprocess.run([sys.executable,__file__,'--crash',str(d),cut],capture_output=True,text=True)
            require(proc.returncode==73,'child exit '+cut+' '+proc.stderr)
            s=snapshot(d);r=audit(d,root);require(snapshot(d)==s,'recovery mutated files')
            verified=1 if cut in ('verified','partial_close','closed') else 0
            closed=1 if cut=='closed' else 0
            require(r['verified']==verified and r['closed']==closed,'crash classification '+cut)
            require((r['tail'] is None)==(cut=='closed'),'tail class')
            # External whole-run anchor can never turn any interrupted attempt into complete authorization.
            try:audit(d,root,10,result['head']);raise AssertionError('crash full pass')
            except ValueError:pass
            crashes.append(dict(cut=cut,exit=proc.returncode,verified=verified,closed=closed,tail=r['tail'],read_only=True))
        # Create-only duplicate publication and archive root reuse must fail.
        victim=segpath(a,1)/name('attempt',1);old=read(victim)
        try:persist(victim,b'invalid');raise AssertionError('duplicate publication accepted')
        except FileExistsError:require(read(victim)==old,'duplicate replaced original')
        except ValueError:require(read(victim)==old,'duplicate replaced original')
        neg.append(dict(test='duplicate_publish',error='create-only refused, original unchanged'))
        try:ingest(a,rz,root,units,4);raise AssertionError('archive root reuse accepted')
        except FileExistsError:pass
        neg.append(dict(test='duplicate_archive_root',error='create-only refused'))
        if core_only:
            return dict(scope='archival engineering only, no native machine execution',source_root_sha256=root,actual=dict(**result,closed=full['closed'],exact_original_files=41,segments=3,manifests=actual_manifests,source_end=sha(raw(units[-1]['boundary'])),lifecycle=full['summary']),negative=neg,process_exit=crashes,native_calls=0)
        # Full original tape in explicitly NON-EVENT storage fixtures. Reuse complete
        # actual event JSON structure, but mark and replace tape only for I/O pressure.
        longgz=(P/'uh2_origin200_root.json.gz').read_bytes();longcp=raw(longgz)
        require(sha(longcp)==ROOT_SHA,'origin root anchor')
        tape=decode(longcp)['image']['world']['base']['tape'];require(len(tape)==68488,'tape len')
        # Encoding and gzip each time, no hard-link/dedup shortcut; durable four-file writes.
        bench=top/'storage_only';mkdir(bench);N=1024;SS=128;lengths=[];blocks=[];times=[]
        start=time.monotonic();st0=os.statvfs(bench)
        for i in range(1,N+1):
            if (i-1)%SS==0:sd=segpath(bench,(i-1)//SS+1);mkdir(sd);es={}
            sample=decode(raw(units[(i-1)%10]['event']))
            sample['image']['world']['base']['tape']=tape
            # deliberately invalid as physics evidence, never passed to audit or observer
            e=canon(dict(kind='STORAGE_ONLY_NOT_UH2_EVENT',ordinal=i,payload=sample))
            c=canon(dict(kind='STORAGE_ONLY_NOT_CHECKPOINT',ordinal=i,payload=decode(longcp)))
            u=dict(attempt=canon(dict(kind='STORAGE_ONLY',ordinal=i)),event=gzip.compress(e,compresslevel=6,mtime=0),boundary=gzip.compress(c,compresslevel=6,mtime=0),verified=canon(dict(kind='STORAGE_ONLY',ordinal=i)))
            for k in KINDS:
                p=sd/name(k,i);persist(p,u[k]);es[p.name]=info(u[k],k);require(read(p)==u[k],'storage readback')
            lengths.append([len(u[k]) for k in KINDS]);blocks.append(sum((sd/name(k,i)).stat().st_blocks*512 for k in KINDS))
            if i%SS==0:persist(sd/'STORAGE_ONLY_CLOSE.json',canon(dict(kind='STORAGE_ONLY',files=es)))
        elapsed=time.monotonic()-start
        allocated=sum(p.stat().st_blocks*512 for p in bench.rglob('*'))+bench.stat().st_blocks*512
        total=sum(p.stat().st_size for p in bench.rglob('*') if p.is_file())
        st1=os.statvfs(bench);avail=st1.f_bavail*st1.f_frsize
        # Explicit proposed finite admission envelope, not proof of future event sizes.
        fsz=st1.f_frsize;caps=[4096,65536,16384,4096];rounded=sum(((x+fsz-1)//fsz)*fsz for x in caps)
        slots=(68488+SS-1)//SS
        manifest_cap=128*1024
        # 4 filesystem blocks per step for metadata allowance + per-segment dir/manifest allowance.
        estimate=68488*(rounded+4*fsz)+slots*(manifest_cap+16*fsz)+2*1024**3
        storage=dict(scope='1024 synthetic I/O units; not machine events; no calls; compression level 6',units=N,segments=N//SS,
           original_tape_tokens=len(tape),root_sha256=ROOT_SHA,per_unit_gzip_event_range=[min(x[1] for x in lengths),max(x[1] for x in lengths)],
           per_unit_gzip_boundary_range=[min(x[2] for x in lengths),max(x[2] for x in lengths)],
           per_unit_filesystem_blocks_range=[min(blocks),max(blocks)],data_bytes=total,filesystem_allocated_bytes=allocated,
           extrapolated_allocated_bytes_if_same_rate=(allocated*68488+N-1)//N,proposed_caps_bytes=dict(zip(KINDS,caps)),
           proposed_bound_with_metadata_and_2GiB_reserve=estimate,filesystem_block_bytes=fsz,
           proposed_budget_tokens=68488,elapsed_seconds=round(elapsed,3),available_before=st0.f_bavail*st0.f_frsize,
           available_after=avail,peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
           cap_fits_observed_volume=estimate<avail,
           caveat='caps and metadata allowance are proposed stop conditions, not proved native worst case; synthetic throughput not native wall time, no remote capacity or actual 68488 transitions certified')
    return dict(scope='archival engineering only, no native machine execution',source_root_sha256=root,actual=dict(**result,closed=full['closed'],exact_original_files=41,segments=3,manifests=actual_manifests,source_end=sha(raw(units[-1]['boundary'])),lifecycle=full['summary']),negative=neg,process_exit=crashes,storage=storage,native_calls=0)
if __name__=='__main__':
    sys.setprofile(guard)
    try:
        if len(sys.argv)>1 and sys.argv[1]=='--crash':child(Path(sys.argv[2]),sys.argv[3])
        result=main(core_only='--core-only' in sys.argv)
    finally:sys.setprofile(None)
    if '--core-only' in sys.argv:print(canon(result).decode())
    else:
        (HERE/'uh2_segment_archive_result.json').write_bytes(canon(result)+b'\n')
        print('actual',result['actual']['count'],'fields',result['actual']['fields'],'negatives',len(result['negative']),'crashes',len(result['process_exit']),'storage',result['storage'])
