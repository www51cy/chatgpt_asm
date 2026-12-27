#!/usr/bin/env python3
"""Read-only actual-event regression, reduced tracker fixtures and archive sizing.
Never invokes any machine step/advance; tests are not candidate trajectories."""
from pathlib import Path
import sys,json,gzip,copy,collections,hashlib,os,shutil
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
from uh2_lifecycle_observer import verify_event,Lifecycle,canon,sha,require,st,uh
P=ROOT/'artifacts/U1_R_UNIFIED/unified_history_v2'
RAW=P/'jcc1b_native10_run'
locks={
 P/'candidate_prereg.json':'627e1945f7d5de29b082bab41321c261ee56055621f51a7c419ada015266608e',
 P/'validation_8_result.json':'837a4ef760865cd6a9385e01a1e8b3efc3dbbf5cfd6e586fa0457758e0e58381',
 P/'continuous_prereg.json':'8af5928e0224cc18b5f35378a014dba5b4d5b02dea0acf7366a1e8cb313cdfef',
 P/'continuous_validation_8_result.json':'a77fab973f0756eb2f4dac41fb09b7d18a5e9d69260bf55f11c7f939148ac4e9',
 P/'widechar_prereg.json':'8887fc4b9b095d9078340ce065587959acbdc4fdaedb03e2a1f8fcf3d3fb61ad',
 P/'widechar_validation_6_result.json':'c60295eb9dca0259b551db91afb7aca5d3cd33e71159835cd3f0f0092956c831',
 P/'uh2_origin200_root.json.gz':'fecfe43a156bd41a37630eea64c791fb15fcaf2c9a334ff90fb0e7f60a179a5f',
 HERE/'uh2_original_root_first_revival_boundary_result.json':'ff6944360ba02bee5903fbcd15ef7395847e25e164288c6c16f7fdc15bcc30da',
 HERE/'uh2_allocated_child_productivity_boundary_result.json':'ddea62c132111b3cc3974de34ed6bbbeec1a20d4049e3d555bacf214bb2b6967',
}
for f,h in locks.items():require(sha(f.read_bytes())==h,'lock '+str(f))
def read(p):return json.loads(p.read_bytes())
for path,h in read(HERE/'jcc1b_native_acceptance_prereg_v2.json')['locked_files'].items():require(sha((ROOT/path).read_bytes())==h,'frozen '+path)
for r in read(HERE/'jcc1b_native10_raw_readback_result.json')['files']:require(sha((RAW/r['filename']).read_bytes())==r['sha256'],'raw '+r['filename'])
forbidden=[];called=collections.Counter()
def guard(frame,event,arg):
    if event!='call' or '/u1r/' not in frame.f_code.co_filename.replace('\\','/'):return
    n=frame.f_code.co_name
    if n.startswith(('step','advance','evolve','_evolve','prepare')) or n in ('_successor','physical','_physical'):
        forbidden.append(n);raise RuntimeError(n)
    if n in ('derive','input_one','age_one','gate_one'):called[n]+=1
def initial(s):
    X=tuple(map(tuple,s['rows']));H=tuple(map(tuple,s['history_rows']))
    w=uh.UH2World(st.HistoryWorld(st.World(s['profile'],X,s['tick'],tuple(s['tape']),s['cursor'],s['credit']),H))
    require(w.digest()==s['candidate_world_digest'],'prereg seed')
    return w
def reconstruct(sid,w,events,checkpoints=None):
    tracker=Lifecycle(sid,w.base.rows);details=[];pairs=[]
    for i,e in enumerate(events):
        if checkpoints:require(w.checkpoint()==checkpoints[i],'before archive checkpoint')
        prev=w;w,frame,n=verify_event(w,e)
        if checkpoints:require(w.checkpoint()==checkpoints[i+1],'after archive checkpoint')
        tracker.consume(frame)
        details.append(dict(t=e['tick'],before=e['before'],after=e['after'],verified_event_fields=n,frame=frame,
          event_json_bytes=len(canon(e)),event_gzip_bytes=len(gzip.compress(canon(e),mtime=0)),checkpoint_bytes=len(w.checkpoint()),checkpoint_gzip_bytes=len(gzip.compress(w.checkpoint(),mtime=0))))
        pairs.append((prev,e))
    return tracker.result(),details,pairs

# Reduced synthetic protocol-fact fixtures only; no manufactured raw UH2 event,
# no candidate computation. They deliberately exercise positive and negative
# births, slot epoch reuse and strict version-continuity counterexamples.
def blank(t,**kw):
    a=dict(t=t,alloc=[],fill=[],birth=[],release=[],revive=[],halt=[],material_writes=[],postbirth_consumers=[],cost=20000,status='COMMIT')
    a.update(kw);return a
def descriptor(h,a=48):
    j=(h>>1)&255
    return dict(actor=h,address=a,kind='WRITE',word=[0,2,0,0],actual_GET=[[[j,st.M+a+i],v] for i,v in enumerate([0,2,0,0])],effective_support=[],actual_GET_support=[])
def fixture():
    X=((1,2,0,0,0,0,0,0,0)+(0,)*92+(0,),st.free(0),st.free(0))
    mon=Lifecycle('SYNTHETIC_REDUCER_ONLY',X);p=513;h=515;g=517
    mon.consume(blank(0,alloc=[dict(handle=h,parent=p,writers=[descriptor(p)])]))
    mat=[0]*92;mat[48:52]=[0,2,0,0]
    for k in range(92):
        mon.consume(blank(k+1,fill=[dict(handle=h,parent=p,address=k,value=mat[k],writers=[descriptor(p)])]))
    # Reduced test fixture defines birth word, not a physically executable trace.
    mon.consume(blank(93,birth=[dict(handle=h,parent=p,pre_full=True,material=mat,writers=[descriptor(p)])]))
    mon.consume(blank(94,alloc=[dict(handle=g,parent=h,writers=[descriptor(h)])]))
    mon.consume(blank(95,fill=[dict(handle=g,parent=h,address=0,value=0,writers=[descriptor(h)])]))
    mon.consume(blank(96,material_writes=[dict(handle=h,address=49,cause='GATE',value=1)]))
    mon.consume(blank(97,fill=[dict(handle=g,parent=h,address=1,value=0,writers=[descriptor(h)])]))
    mon.consume(blank(98,release=[dict(handle=g,cause='AGE')]))
    new=st.handle(2,2)
    mon.consume(blank(99,alloc=[dict(handle=new,parent=h,writers=[descriptor(h)])]))
    res=mon.result()
    require((res['observed_alloc'],res['firstfills'],res['qualified_births'],res['productive_fill_receipts'],res['strict_birth_word_productive_receipts'])==(3,94,1,2,1),'synthetic positive')
    require(next(x for x in res['lineages'] if x['handle']==new)['fills']=={},'epoch reuse leaks')
    # A seeded pending object can seal but must never earn lifecycle proof.
    Y=(st.patch(X,{(0,st.CHILD):515})[0],(1,1,0,0,0,0,513,0,0)+(0,)*92+(0,),st.free(0))
    prior=Lifecycle('SYNTHETIC_PRELOADED_PENDING',Y)
    prior.consume(blank(0,birth=[dict(handle=h,parent=p,pre_full=True,material=[0]*92,writers=[descriptor(p)])]))
    neg=prior.result();require(neg['births']==1 and neg['qualified_births']==0,'preloaded false pass')
    # Missing coverage and premature same-stage fill rejected or not credited.
    inc=Lifecycle('SYNTHETIC_MISSING_COVERAGE',X);inc.consume(blank(0,alloc=[dict(handle=h,parent=p,writers=[descriptor(p)])]))
    inc.consume(blank(1,birth=[dict(handle=h,parent=p,pre_full=True,material=[0]*92,writers=[descriptor(p)])]))
    require(inc.result()['qualified_births']==0,'missing coverage false pass')
    extra=Lifecycle('SYNTHETIC_DUPLICATE_EPOCH',X);extra.consume(blank(0,alloc=[dict(handle=h,parent=p,writers=[descriptor(p)])]))
    try:extra.consume(blank(1,alloc=[dict(handle=h,parent=p,writers=[descriptor(p)])]));raise AssertionError('duplicate epoch passed')
    except ValueError:pass
    # Lifecycle reducer never claims a firstfill at ALLOC preimage.
    f=Lifecycle('SYNTHETIC_SAME_STAGE',X)
    try:f.consume(blank(0,alloc=[dict(handle=h,parent=p,writers=[descriptor(p)])],fill=[dict(handle=h,parent=p,address=0,value=1,writers=[descriptor(p)])]));raise AssertionError('same-stage firstfill passed')
    except ValueError:pass
    mis=Lifecycle('SYNTHETIC_WRONG_BIRTH_VERSION',Y)
    try:mis.consume(blank(0,birth=[dict(handle=h,parent=p,pre_full=True,material=[1]+[0]*91,writers=[descriptor(p)])]));raise AssertionError('wrong birth version passed')
    except ValueError:pass
    return dict(scope='synthetic lifecycle reducer-only facts, not valid machine events or science evidence',tests=6,positive=res,preloaded_pending=neg,missing_coverage=inc.result())
sys.setprofile(guard)
try:
    scopes=[];pairs=[]
    for pre,ev in [('candidate_prereg.json','validation_8_result.json'),('continuous_prereg.json','continuous_validation_8_result.json'),('widechar_prereg.json','widechar_validation_6_result.json')]:
        p=read(P/pre);a=read(P/ev)
        for sid,s in p['seeds'].items():
            events=a['events'][sid]['candidate'];require(len(events)==s['planned_steps'],'steps')
            r,d,ps=reconstruct(sid,initial(s),events);scopes.append(dict(summary=r,events=d));pairs+=ps
    cps=[gzip.decompress((RAW/f'boundary_{i:02}.json.gz').read_bytes()) for i in range(11)]
    events=[json.loads(gzip.decompress((RAW/f'event_{i:02}.json.gz').read_bytes())) for i in range(1,11)]
    r,d,ps=reconstruct('JCC1b_native10',uh.restore_uh2(cps[0]),events,cps);scopes.append(dict(summary=r,events=d));pairs+=ps
    require(len(pairs)==21,'actual candidate count')
    # Mutate one real ALLOC event. Independent validator must reject each
    # manipulation even when a forged image has its own matching digest.
    w,e=next((w,e) for w,e in pairs if any(r['kind']=='ALLOC' for r in e['committed_participating']))
    negatives=[]
    def bad(name,change,world=w,event=e):
        x=copy.deepcopy(event);change(x)
        try:verify_event(world,x);raise AssertionError('negative passed '+name)
        except (ValueError,KeyError,TypeError) as ex:negatives.append(dict(test=name,rejected=str(ex)))
    bad('before_digest',lambda e:e.update(before='0'*64))
    bad('token',lambda e:e.update(token=66))
    bad('cost',lambda e:e.update(charged_cost=e['charged_cost']+1))
    bad('missing_activated',lambda e:e['activated'].pop())
    bad('drop_alloc',lambda e:e['committed_participating'].pop(0))
    bad('missing_support',lambda e:e['activation'].pop(0))
    bad('raw_write_realization',lambda e:e['raw_write_realization'][0]['writes'][0].update(realized=False))
    bad('remove_history_retention',lambda e:e['latent_retained'].pop())
    bad('gate_forgery',lambda e:e['gate'].append([0,49,0,1]))
    bad('drop_relation_change',lambda e:e['relation_changes'].pop())
    bad('extra_field',lambda e:e.update(observed_birth=True))
    def change_image(e):
        e['image']['world']['base']['credit']+=1;e['after']=sha(canon(e['image']))
    bad('forged_image_rehashed',change_image)
    def change_tape(e):
        e['image']['world']['base']['tape'][-1]=66;e['after']=sha(canon(e['image']))
    bad('forged_tape_rehashed',change_tape)
    try:verify_event(pairs[-1][0],pairs[-2][1]);raise AssertionError('out-of-order archive accepted')
    except ValueError as ex:negatives.append(dict(test='adjacent_event_swapped',rejected=str(ex)))
    reduced=fixture()
    # Exact zero-pat original opening identity and observation-only storage sizing.
    rootb=gzip.decompress((P/'uh2_origin200_root.json.gz').read_bytes());root=uh.restore_uh2(rootb)
    require(root.base.tick==root.base.cursor==0 and root.checkpoint()==rootb and root.history==root.base.rows,'origin')
    empty=Lifecycle('UH2_ORIGIN200_ZERO_PAT',root.base.rows).result();require(empty['events']==empty['observed_alloc']==empty['qualified_births']==0,'root promoted')
    tape_len=len(canon(root.base.tape));N=len(root.base.tape)
    raw_e=[e['event_json_bytes'] for a in scopes for e in a['events']];gz_e=[e['event_gzip_bytes'] for a in scopes for e in a['events']]
    sizing=dict(tape_json_bytes=tape_len,full_tape_tokens=N,root_checkpoint_bytes=len(rootb),root_checkpoint_gzip_bytes=len((P/'uh2_origin200_root.json.gz').read_bytes()),
        minimum_duplicated_tape_event_bytes=N*tape_len,minimum_duplicated_tape_event_and_checkpoint_bytes=2*N*tape_len,
        archived_short_tape_event_bytes_range=[min(raw_e),max(raw_e)],archived_short_tape_event_gzip_range=[min(gz_e),max(gz_e)],
        bound_scope='raw canonical event image contains full tape; one after checkpoint and event per tick duplicate tape; lower bound only, not compressed cost or production host throughput')
finally:sys.setprofile(None)
require(not forbidden,'native call')
tot={k:sum(a['summary'][k] for a in scopes) for k in ('events','observed_alloc','firstfills','births','qualified_births','productive_fill_receipts','strict_birth_word_productive_receipts')}
result=dict(scope='actual 21 archived candidate native events, 9 distinct trajectories, no replay; synthetic reducer-only facts separated; exact original root zero-pat',
 locks={str(k.relative_to(ROOT)):v for k,v in locks.items()},actual=tot,scopes=scopes,verified_event_fields=sum(e['verified_event_fields'] for a in scopes for e in a['events']),
 actual_negatives=negatives,synthetic_reducer=reduced,original_root=dict(sha256=sha(rootb),summary=empty),archive_sizing=sizing,native_calls=len(forbidden),helper_calls=dict(called))
(HERE/'uh2_lifecycle_observer_validation_result.json').write_bytes(canon(result)+b'\n')
print('actual',tot,'fields',result['verified_event_fields'],'negatives',len(negatives),'synthetic',reduced['tests'],'tape bound',sizing['minimum_duplicated_tape_event_and_checkpoint_bytes'])
