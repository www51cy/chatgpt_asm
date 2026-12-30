"""Independent bounded audit of actual origin200 events selected by A ledger.
Input: verified frozen repo source directory and sampled production files under data/.
No machine native transition, no new generating history.
"""
import collections, gzip, hashlib, json, pathlib, sys, tempfile, shutil, importlib.util
R=pathlib.Path(sys.argv[1]).resolve()
F=pathlib.Path(sys.argv[2]).resolve()
S='science/Q-GAP13-5_UH2_CONTINUOUS/'
A=R/S
res=A/'a_uh2_origin200_v20_40001_cell_causality_result.json'
program=A/'analyze_uh2_origin200_v20_40001_cell_causality.py'
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(res.read_bytes())=='ad248fbdd62e2c3c82a60e2a2540503da75a4d1c1a01d44a0b9e6e5b29a620ba'
assert sha(program.read_bytes())=='d6669c085f632ee7d4d06b3ce99203fc17a6a52ab0b1434d1929454a955c0607'
a=json.loads(res.read_bytes())
sys.path.insert(0,str(F/S))
from uh2_lifecycle_observer import verify_event, uh, st
from u1r import relations as rel
assert a['steps_examined']==sum(a['status_counts'].values())==a['event_counts']['quiet']+a['event_counts']['active']==40001
c=a['child']; cells=c['cells']; first={i['cell']:i for i in a['firstfill_relations']}
assert len(cells)==92 and [x['index'] for x in cells]==list(range(92))
filled={x['index'] for x in cells if x['filled']}
holes=set(range(92))-filled
assert len(filled)==60 and holes==set(c['holes']) and len(holes)==32 and filled==set(first)
assert all(len(x['changes'])==x['effective_change_count'] for x in cells)
assert sum(x['effective_change_count'] for x in cells)==c['effective_child_changes']==163
assert sum(x['accepted_child_writes'] for x in cells)==c['accepted_child_writes']==721
assert sum(x['offered_child_writes'] for x in cells)==c['offered_child_write_relations']==729
for x in cells:
    v=3
    for t,old,new in x['changes']:
        assert old==v and new!=old
        v=new
    assert x['final_value']==v
    if x['filled']: assert x['changes'][0]==[first[x['index']]['step'],3,first[x['index']]['value']]
assert c['holes_visited_p0']==sorted(holes&set(c['p0_visited']))
assert c['holes_never_p0']==sorted(holes-set(c['p0_visited']))
o=a['relation_offers']
assert o['offered_total']==sum(o['offered_by_kind'].values())==8406
assert o['accepted_total']==sum(o['accepted_by_kind'].values())==3781
assert sum(o['rejected_by_kind'].values())==o['rejected_noncomposable']==2957
assert o['activation_true']==o['accepted_total']+o['rejected_noncomposable']
assert o['offered_total']==o['activation_true']+o['activation_false']
assert sum(o['encoded_by_decoded_kind'].values())==o['encoded_slots_at_live_ticks']==533*23
ff_by_t=collections.defaultdict(list)
for f in first.values():ff_by_t[f['step']].append(f)
h_by_t={x['step']:x for x in c['hole_pre_p0_events']}
arr_by_t=collections.defaultdict(list)
for h,x in c['hole_arrivals'].items():arr_by_t[x['step']].append((int(h),x))
s_by_t=collections.defaultdict(list)
for x in first.values():
    if x['r0_last_supply']['step']>0:s_by_t[x['r0_last_supply']['step']].append(x['r0_last_supply'])
ticks=sorted(set(ff_by_t)|set(h_by_t)|set(arr_by_t)|set(s_by_t))
manifests={}
raw_files={}
def load(t,k):
    n=max(1,(t-1)//128+1); p=R/'data'/f'segment_{n:05}'
    if n not in manifests:
        b=(p/'manifest.json').read_bytes();m=json.loads(b)
        assert m['root']=='e941beb38a11d2e982d01ee6ea7f766b7c52b25b011717a77772fbbd7309c75e' and m['run_id']=='uh2-origin200-20261228-03' and m['segment']==n
        assert m['start']==(n-1)*128+1 and m['end']==min(n*128,68488)
        manifests[n]=m
    f=next(x for x in manifests[n]['files'] if x['path'].endswith(f'{k}_{t:05}.json.gz'))
    b=b''
    for h in f['chunks']:
        z=(p/'objects'/h).read_bytes();assert sha(z)==h
        b+=z
    assert sha(b)==f['sha'] and len(b)==f['size']
    raw_files[(t,k)]=len(b)
    return gzip.decompress(b)
native=[]
def guard(fr,event,arg):
    if event=='call' and '/u1r/' in fr.f_code.co_filename and fr.f_code.co_name in ('step','step_uh2','advance','advance_uh2','_evolve_uh2','_evolve','prepare','_successor'):
        native.append(fr.f_code.co_name);raise RuntimeError('native transition forbidden')
def writes(r,j,k,v=None):return any(f==[j,k] and (v is None or x==v) for f,x in r['writes'])
def kind_at(r):return r['kind']
counter=collections.Counter();examples={};same_supply=[];multi_fill=[];control_conflict_on_holes=[];all_fields=0;co_write_excess=0;sample_write_noops=0;sample_writes=0;sample_change_count=0
sys.setprofile(guard)
try:
    for t in ticks:
        e=json.loads(load(t,'event'));cp=load(t-1,'boundary');w=uh.restore_uh2(cp)
        assert w.checkpoint()==cp and w.base.tick==w.base.cursor==t-1
        after,frame,n=verify_event(w,e);all_fields+=n
        pre=e['pre_rel'];post=e['image']['world']['base']['rows'];assert e['tick']==t-1
        assert after.base.tick==after.base.cursor==t
        # independently compare actual transition pre-state and raw realizing relations.
        for f in ff_by_t[t]:
            cell=f['cell'];val=f['value'];assert pre[0][st.P0]==f['p0_before']==cell and pre[0][st.R0]==f['r0_before']==val
            assert pre[1][st.S]==1 and pre[1][st.M+cell]==st.HOLE and post[1][st.M+cell]==val
            rr=[r for r in e['accepted'] if r['actor']==0 and r['kind']=='WRITE' and writes(r,1,st.M+cell,val)]
            assert rr
            chosen=next(r for r in rr if r['address']==f['relation_address'] and r['word']==f['relation_word'])
            assert f['relation_reads']==[[k[0],k[1],v] for k,v in chosen['reads']]
            ff=next(x for x in frame['fill'] if x['address']==cell and x['value']==val)
            assert any(x['address']==chosen['address'] for x in ff['writers'])
            assert f['gate']==e['gate']
            if len(rr)>1:
                multi_fill.append(dict(step=t,cell=cell,value=val,writes=[r['address'] for r in rr]))
            counter['firstfills']+=1
        if t in h_by_t:
            h=h_by_t[t];assert pre[0][st.P0]==h['p0']
            oo=[r for r in e['offered'] if r['kind']=='WRITE'];aa=[r for r in e['accepted'] if r['kind']=='WRITE']
            par=lambda r:(3*r['word'][2]+r['word'][3])%2
            assert (len(e['offered']),len(e['accepted']))==(h['offered'],h['accepted'])
            assert sum(par(r)==0 for r in oo)==h['even_child_write_offers']==0
            assert sum(par(r)==1 for r in oo)==h['odd_self_write_offers']
            assert sum(par(r)==1 for r in aa)==h['odd_self_accepted']
            assert e['gate']==h['gate']
            rejected={(r['actor'],r['address']) for r in e['rejected_noncomposable_conflict']}
            ptr=[r for r in e['offered'] if (r['actor'],r['address']) in rejected and r['kind'] in ('NEXT0','SET0','ZERO0')]
            sup=[r for r in e['offered'] if (r['actor'],r['address']) in rejected and r['kind'] in ('READ','LOAD')]
            if ptr or sup:
                control_conflict_on_holes.append(dict(step=t,p0=pre[0][st.P0],pointer_rejected=[dict(address=r['address'],kind=r['kind'],writes=r['writes']) for r in ptr],supply_rejected=[dict(address=r['address'],kind=r['kind'],writes=r['writes']) for r in sup],conflict=e['conflict']))
            counter['hole_events']+=1;counter['hole_odd_writes']+=len(oo);counter['hole_offers']+=len(e['offered'])
        for h,ar in arr_by_t[t]:
            assert pre[0][st.P0]==ar['from_p0'] and post[0][st.P0]==h
            actual=[dict(kind=r['kind'],address=r['address'],word=r['word']) for r in e['accepted'] if writes(r,0,st.P0,h)]
            assert actual==ar['writers']
            counter['arrivals']+=1
        for s in s_by_t[t]:
            rr=[r for r in e['accepted'] if r['kind'] in ('LOAD','READ') and writes(r,0,st.R0,s['value'])]
            assert any(r['kind']==s['kind'] and r['address']==s['address'] for r in rr)
            if len(rr)>1:
                same_supply.append(dict(step=t,value=s['value'],chosen=[s['kind'],s['address']],co_writers=[[r['kind'],r['address']] for r in rr]))
            counter['supply_references']+=1
        accepted_child=[r for r in e['accepted'] if r['kind']=='WRITE' and any(f[0]==1 and st.M<=f[1]<st.BORN for f,v in r['writes'])]
        changing=[(r,f,v) for r in accepted_child for f,v in r['writes'] if f[0]==1 and st.M<=f[1]<st.BORN and pre[1][f[1]]!=v]
        unique_changes={(f[0],f[1],v) for r,f,v in changing}
        co_write_excess+=len(changing)-len(unique_changes)
        sample_writes+=len(accepted_child);sample_change_count+=len(unique_changes);sample_write_noops+=len(accepted_child)-len(changing)
        # SEAL counts: actual pre-rel legal live samples, inspect derive guard.
        if pre[0][st.S]==2:
            rows=tuple(map(tuple,pre));occ=tuple(i for i,r in enumerate(w.base.rows) if r[st.S]);active=tuple(i for i,r in enumerate(w.base.rows) if r[st.S] in (2,3))
            for k in range(0,92,4):
                word=rows[0][st.M+k:st.M+k+4]
                if 3*word[0]+word[1]==4:
                    audit={};r=rel.derive(rows,0,k,t-1,occ,active,audit=audit)
                    assert r is None and audit['reason']=='seal-guard'
                    counter['seal_guard_words']+=1
        for g in e['gate']:
            if g[1]>=48 and g[2]!=g[3] and w.base.rows[g[0]][st.S]!=3:
                examples.setdefault('program_gate_changed_while_not_halt',[]).append(dict(step=t,pre_state=w.base.rows[g[0]][st.S],gate=g))
finally:sys.setprofile(None)
assert not native and counter['firstfills']==60 and counter['hole_events']==23 and counter['arrivals']==6
# A scanner missing-file negative: one actual quiet event removed inside an isolated copy.
# Import A scanner with frozen module already imported, no native calls.
spec=importlib.util.spec_from_file_location('a_causality',program);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
n=313; p=F/'data'/f'segment_{n:05}';m=json.loads((p/'manifest.json').read_bytes())
with tempfile.TemporaryDirectory() as td:
    d=pathlib.Path(td)
    for t in [39999,40000,40001]:
        f=next(x for x in m['files'] if x['path'].endswith(f'event_{t:05}.json.gz'))
        z=(p/'objects'/f['chunks'][0]).read_bytes();assert sha(z)==f['sha']
        (d/f'event_{t:05}.json.gz').write_bytes(z)
    orig=mod.work_segment((str(d),39999,40001))
    (d/'event_40000.json.gz').unlink()
    missed=mod.work_segment((str(d),39999,40001))
    neg=dict(original_status_count=sum(orig['status'].values()),deleted_step=40000,remaining_status_count=sum(missed['status'].values()),silent_skip=True,original_active=orig['active'],remaining_active=missed['active'])
print(json.dumps(dict(status='LIMITED_PASS_SELECTED_EVENT_SEMANTICS_WITH_ACCOUNTING_FINDINGS',reviewed_main='881bc228c047b1c51d2d73f5cafb51eeb70d5915',production_tip='430d3dad4ca6251c861843ed886789826e62d8ec',manifests=len(manifests),files=len(raw_files),bytes=sum(raw_files.values()),semantic_events=len(ticks),fields=all_fields,native_calls=native,counters=counter,counts_reconciled=True,multi_writer_firstfills=multi_fill,co_writer_supply_examples=same_supply,distinct_co_writer_supplies=len({x['step'] for x in same_supply}),co_write_excess_in_selected_events=co_write_excess,sample_child_writes=sample_writes,sample_child_unique_changes=sample_change_count,sample_child_true_same_value_relations=sample_write_noops,control_conflict_on_holes=control_conflict_on_holes,other_examples=examples,missing_event_negative=neg),sort_keys=True,indent=2))
