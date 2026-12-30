"""D audit of v2 archive metadata and joint-production ledger, zero native transitions.
R: v2 repo-relative program/result and all production manifest/CLOSE objects (1..313).
P: previous D sample data (218 events); F: previous verified frozen source/segment313/root.
All exact production inputs at 430d3dad..., A at 222a9cbf... .
"""
import collections, gzip, hashlib, importlib.util, json, pathlib, sys, tempfile
R,P,F=map(lambda s:pathlib.Path(s).resolve(),sys.argv[1:4])
S='science/Q-GAP13-5_UH2_CONTINUOUS/'
res=R/S/'a_uh2_origin200_v20_40001_cell_causality_v2_result.json'
prog=R/S/'analyze_uh2_origin200_v20_40001_cell_causality_v2.py'
sha=lambda b:hashlib.sha256(b).hexdigest()
canon=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
assert sha(res.read_bytes())=='ceea29cecdeb0d6882d3762ffcdd9cc938dddf7d090460978ad13fe43915ff67'
assert sha(prog.read_bytes())=='efed1f3d27b966a5da76c462aef4df8a622447effd8694144cd1bbdfa9be12f6'
a=json.loads(res.read_bytes()); c=a['completeness']
ROOT='e941beb38a11d2e982d01ee6ea7f766b7c52b25b011717a77772fbbd7309c75e'
HEAD313='88340703cfdc635b09f78e8ef423255d12d26f787bdce74e4eff863d411fee49'
def obj(base,d,f):
    b=b''
    for h in f['chunks']:
        z=(base/'data'/d/'objects'/h).read_bytes();assert sha(z)==h;b+=z
    if not f['path'].endswith('.gz'):b=gzip.decompress(b)
    assert sha(b)==f['sha'] and len(b)==f['size'];return b
m1=json.loads((F/'data/segment_00001/manifest.json').read_bytes())
ident=obj(F,'segment_00001',next(x for x in m1['files'] if x['path']=='identity.json'))
root=obj(F,'segment_00001',next(x for x in m1['files'] if x['path']=='boundary_00000.json.gz'))
idoc=json.loads(ident); assert idoc['root_sha256']==ROOT==sha(gzip.decompress(root));assert idoc['root_gzip_sha256']==sha(root)==c['identity_root_gzip_sha256']
assert idoc['segment_size']==128 and c['identity_root_raw_sha256']==ROOT
rj=json.loads(gzip.decompress(root)); assert rj['sha256']==sha(canon(rj['image']))==c['root_digest']
prev=sha(ident); cp_prev=ROOT; entries=0; manifest_files=0; payload_bytes=0; raw_close_bytes=0; declarations=collections.Counter(); seal=[]
for n in range(1,314):
    d=f'segment_{n:05}'; m=json.loads((R/'data'/d/'manifest.json').read_bytes())
    assert m['root']==ROOT and m['run_id']=='uh2-origin200-20261228-03' and m['segment']==n
    assert m['start']==(n-1)*128+1 and m['end']==n*128 and m['previous']==prev
    assert m['dirs']==[d]
    fs={x['path']:x for x in m['files']}; assert len(fs)==len(m['files'])
    close_raw=obj(R,d,fs[d+'/CLOSE.json']);raw_close_bytes+=len(close_raw);cl=json.loads(close_raw)
    assert canon(cl)==close_raw and sha(close_raw)==m['anchor']==fs[d+'/CLOSE.json']['sha']
    assert cl['schema']=='UH2_RAW_SEGMENTS_V1' and cl['segment']==n and cl['start']==m['start'] and cl['end']==m['end']
    assert cl['previous']==prev and cl['root_sha256']==ROOT and cl['before_checkpoint_sha256']==cp_prev
    expected={f'{k}_{i:05d}.json'+('.gz' if k in ('event','boundary') else '') for i in range(m['start'],m['end']+1) for k in ('attempt','event','boundary','verified')}
    assert set(cl['files'])==expected
    expect_manifest={d+'/'+name for name in expected}|{d+'/CLOSE.json'}
    if n==1:expect_manifest|={'identity.json','boundary_00000.json.gz'}
    assert set(fs)==expect_manifest
    for nm,v in cl['files'].items():
        f=fs[d+'/'+nm]
        assert set(v)=={'bytes','sha256','raw_sha256'} and v['bytes']==f['size'] and v['sha256']==f['sha']
        assert all(isinstance(v[k],str) and len(v[k])==64 for k in ('sha256','raw_sha256'))
        if nm.endswith('.json'):assert v['sha256']==v['raw_sha256']
        entries+=1; declarations[nm.split('_')[0]]+=1;payload_bytes+=v['bytes']
    assert cl['files'][f'boundary_{n*128:05d}.json.gz']['raw_sha256']==cl['after_checkpoint_sha256']
    cp_prev=cl['after_checkpoint_sha256']; prev=sha(close_raw);manifest_files+=len(fs)
    seal.append(dict(segment=n,head=prev,end=m['end'],checkpoint=cp_prev))
assert prev==HEAD313==c['close_chain_head313'] and c['close_segments_verified']==313 and entries==160256
assert c['event_files_verified']==a['steps_examined']==40001
# Group comparisons from previously downloaded, independently authenticated sample objects.
sys.path.insert(0,str(F/S))
from uh2_lifecycle_observer import uh,st,eff,diff
from u1r import relations as rel
native=[]
def guard(fr,event,arg):
    if event=='call' and '/u1r/' in fr.f_code.co_filename and fr.f_code.co_name in ('step','step_uh2','advance','advance_uh2','_evolve_uh2','_evolve','prepare','_successor'):
        native.append(fr.f_code.co_name);raise RuntimeError('native forbidden')
def raw_event(base,t):
    n=(t-1)//128+1;d=f'segment_{n:05}'; m=json.loads((base/'data'/d/'manifest.json').read_bytes())
    return obj(base,d,next(x for x in m['files'] if x['path'].endswith(f'event_{t:05}.json.gz')))
events={}
def event(t):
    if t not in events:
        e=json.loads(gzip.decompress(raw_event(P,t)));assert e['tick']==t-1
        events[t]=e
    return events[t]
def actual(r,e):
    X=tuple(map(tuple,e['pre_rel']))
    occ=tuple(j for j,row in enumerate(X) if row[st.S])
    active=tuple(j for j,row in enumerate(X) if row[st.S] in (2,3))
    audit={};derived=rel.derive(X,r['actor'],r['address'],e['tick'],occ,active,audit=audit)
    assert derived is not None and derived.kind==r['kind'] and list(derived.word)==r['word']
    assert [[list(k),v] for k,v in derived.reads]==r['reads'] and [[list(k),v] for k,v in derived.writes]==r['writes']
    dm={tuple(k) for k,*v in diff(e['history_before'],X)}
    return dict(actual_GET=[[list(k),v] for k,v in audit['consumed']],old_only=[[list(k),v] for k,v in audit['old_only']],effective_support=[list(k) for k in sorted(eff(derived)&dm)],actual_GET_support=[list(k) for k,v in audit['consumed'] if k in dm])
def material_writers(e,cell,val):
    return [r for r in e['accepted'] if r['actor']==0 and r['kind']=='WRITE' and [[1,st.M+cell],val] in r['writes']]
def group_projection(rs):return [dict(kind=r['kind'],address=r['address'],word=r['word'],reads=[[k[0],k[1],v] for k,v in r['reads']]) for r in rs]
def prior_supply(e):
    return [r for r in e['accepted'] if r['actor']==0 and r['kind'] in ('READ','LOAD') and any(k==[0,st.R0] for k,v in r['writes'])]
def supplies_projection(rs):
    return [dict(kind=r['kind'],address=r['address'],word=r['word'],value=next(v for k,v in r['writes'] if k==[0,st.R0])) for r in rs]
first=a['firstfill_relations']; cc=a['child']; counts=collections.Counter(); supply_witness=[]; firstfill_witness=[]; change_witness=[]
sys.setprofile(guard)
try:
    for item in cc['change_writer_census']:
        e=event(item['step']);rs=material_writers(e,item['cell'],item['new'])
        assert group_projection(rs)==item['writers']
        assert e['pre_rel'][1][st.M+item['cell']]==item['old'] and e['image']['world']['base']['rows'][1][st.M+item['cell']]==item['new']
        assert e['pre_rel'][0][st.P0]==item['cell'] and e['pre_rel'][0][st.R0]==item['new']
        counts['changes']+=1;counts['change_writers']+=len(rs)
        gg=[]
        for r in rs:
            actualr=actual(r,e);assert [list((0,st.P0)),item['cell']] in actualr['actual_GET'] and [list((0,st.R0)),item['new']] in actualr['actual_GET']
            gg.append(dict(address=r['address'],word=r['word'],**actualr));counts['child_writer_old_only_fields']+=len(actualr['old_only'])
        change_witness.append(dict(step=item['step'],cell=item['cell'],new=item['new'],writers=gg))
    referred={f['r0_supply_step'] for f in first};groups={g['step']:g for g in cc['supply_step_groups']}
    for t in sorted(referred):
        e=event(t);rs=prior_supply(e)
        assert supplies_projection(rs)==groups[t]['co_suppliers']
        old=e['pre_rel'][0][st.R0];new=e['image']['world']['base']['rows'][0][st.R0]
        assert new==groups[t]['value']
        gg=[]
        for r in rs:
            actualr=actual(r,e);gg.append(dict(kind=r['kind'],address=r['address'],word=r['word'],**actualr));counts['supplier_old_only_fields']+=len(actualr['old_only'])
        count_kind='effective_supply_group' if old!=new else 'same_value_supply_group'
        counts[count_kind]+=1
        counts['selected_supplier_relations']+=len(rs)
        supply_witness.append(dict(step=t,before=old,after=new,group=gg,distinct_actual_get_footprints=len({canon(g['actual_GET']) for g in gg})))
    for f in first:
        e=event(f['step']);rs=material_writers(e,f['cell'],f['value']);assert group_projection(rs)==f['co_writers']
        g=groups[f['r0_supply_step']];assert g['co_suppliers']==f['r0_supply_co_writers'] and g['value']==f['r0_supply_value']==f['value']
        sw=next(x for x in supply_witness if x['step']==f['r0_supply_step'])
        counts['firstfills']+=1
        if sw['before']==sw['after']:counts['firstfills_latest_supply_same_value']+=1
        if len(rs)>1:counts['multi_writer_firstfills']+=1
        if len(g['co_suppliers'])>1:counts['multi_supplier_firstfills']+=1
        firstfill_witness.append(dict(cell=f['cell'],step=f['step'],supply_step=f['r0_supply_step'],supply_old=sw['before'],supply_new=sw['after'],writers=len(rs),suppliers=len(g['co_suppliers'])))
    for item in cc['hole_pre_p0_events']:
        e=event(item['step']);assert e['pre_rel'][0][st.P0]==item['p0']
        rej={(x['actor'],x['address']) for x in e['rejected_noncomposable_conflict']}
        def rp(kinds):
            return [dict(actor=r['actor'],address=r['address'],kind=r['kind'],word=r['word'],writes=[[k[0],k[1],v] for k,v in r['writes']]) for r in e['offered'] if (r['actor'],r['address']) in rej and r['kind'] in kinds]
        assert rp(('NEXT0','SET0','ZERO0'))==item['rejected_pointer'];assert rp(('READ','LOAD'))==item['rejected_supply'];assert e['conflict']==item['conflict_fields']
        counts['hole_events']+=1
finally:sys.setprofile(None)
assert not native and counts['change_writers']==273 and counts['changes']==163 and counts['firstfills']==60 and counts['multi_writer_firstfills']==26 and counts['multi_supplier_firstfills']==58
# Exact v2 worker positive and targeted tamper negatives on genuine previous evidence.
spec=importlib.util.spec_from_file_location('v2_scanner',prog);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
base=F; d='segment_00313'; man=json.loads((F/'data'/d/'manifest.json').read_bytes())
orig_close=obj(F,d,next(x for x in man['files'] if x['path'].endswith('/CLOSE.json')))
original={t:raw_event(F,t) for t in (39999,40000,40001)}
def test(label,mutation=None,expected=None):
    with tempfile.TemporaryDirectory() as td:
        path=pathlib.Path(td);(path/'CLOSE.json').write_bytes(orig_close)
        for t,b in original.items():(path/f'event_{t:05}.json.gz').write_bytes(b)
        if mutation: mutation(path)
        try:
            rr=mod.work_segment((str(path),39999,40001));actual={'result':'ACCEPT','events':rr['events_seen'],'status':dict(rr['status'])}
        except Exception as exc:actual={'result':'REJECT','error':str(exc).replace(str(path),"<fixture>")}
        assert actual['result']==expected, (label,actual)
        return dict(test=label,**actual)
def file(p,t=40000):return p/f'event_{t:05}.json.gz'
def byte_flip(p):
    b=bytearray(file(p).read_bytes()); b[-12]^=1;file(p).write_bytes(b)
def mutate(p,field,value,bind_raw=True):
    ep=file(p); e=json.loads(gzip.decompress(ep.read_bytes()))
    if field=='image_cursor': e['image']['world']['base']['cursor']=value
    else:e[field]=value
    raw=canon(e);gz=gzip.compress(raw,mtime=0);ep.write_bytes(gz)
    cp=p/'CLOSE.json';cl=json.loads(cp.read_bytes());ent=cl['files'][ep.name];ent.update(bytes=len(gz),sha256=sha(gz))
    if bind_raw:ent['raw_sha256']=sha(raw)
    cp.write_bytes(canon(cl))
tests=[test('actual_unmodified',expected='ACCEPT'),test('missing_event',lambda p:file(p).unlink(),'REJECT'),test('compressed_byte_flip',byte_flip,'REJECT'),
       test('raw_hash_mismatch',lambda p:mutate(p,'status','CREDIT_REJECT',False),'REJECT'),
       test('rebound_wrong_tick',lambda p:mutate(p,'tick',123),'REJECT'),
       test('rebound_broken_event_chain',lambda p:mutate(p,'before','0'*64),'REJECT'),
       test('rebound_wrong_image_cursor_without_digest_recheck',lambda p:mutate(p,'image_cursor',0),'ACCEPT')]
# Strictly distinguish the last synthetic test (untrusted re-anchored fixture) from real archive.
print(json.dumps(dict(status='LIMITED_ACCEPTANCE_V2_REMOTE_METADATA_AND_GROUPS',reviewed='222a9cbf67555f07ce242375bd76aef27664e892',production='430d3dad4ca6251c861843ed886789826e62d8ec',close_segments=len(seal),seal_chain=seal,sealed_steps=40064,manifest_files=manifest_files,payload_entries=entries,declared_payload_bytes=payload_bytes,actual_raw_close_bytes=raw_close_bytes,close_head313=prev,root=ROOT,declarations=declarations,group_counters=counts,group_event_count=len(events),supplier_witness=supply_witness,firstfill_supply_witness=firstfill_witness,child_change_actual_get=change_witness,negative_controls=tests,native_calls=native),sort_keys=True,indent=2))
