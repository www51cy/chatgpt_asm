#!/usr/bin/env python3
"""A: bounded input-source / history-product probe, not a native trajectory.
Six fixed arms: two archived-based rows, H=X, first token ABSENT/A/明, then 9 ABSENT.
No additional token search, no source mutation, no native step.
"""
from pathlib import Path
import ast,collections,gzip,hashlib,json,sys
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
RAW=ROOT/'artifacts/U1_R_UNIFIED/unified_history_v2/jcc1b_native10_run'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
D=HERE/'verify_jcc1b_set0_inherited_seed_boundary_revision.py'
R=HERE/'jcc1b_set0_inherited_seed_boundary_revision_audit_result.json'
W=ROOT/'artifacts/U1_R_UNIFIED/unified_history_v2/widechar_validation_6_result.json'
V=HERE/'jcc1b_set0_inherited_seed_candidate_v3_result.json'
for f,h in [(D,'29ad28ffc7508ef9e5fe464f5ef56c27fad4722f43362e0d5d1f4cbb7747d997'),(R,'b982dab6a2e4e3087102337f2def4749ed81a2d23923fcbc0be857ccbb663a76'),(W,'c60295eb9dca0259b551db91afb7aca5d3cd33e71159835cd3f0f0092956c831'),(V,'473b12bc158470fb12b25f73c4b4b6fd398904a088f04c860a618a0d5bd0c601')]:
    assert sha(f.read_bytes())==h,f
p=read(HERE/'jcc1b_native_acceptance_prereg_v2.json')
for path,h in p['locked_files'].items():assert sha((ROOT/path).read_bytes())==h,path
d=read(HERE/'jcc1b_native10_raw_readback_result.json')
for r in d['files']:assert sha((RAW/r['filename']).read_bytes())==r['sha256'],r['filename']
assert read(HERE/'JCC1B_NATIVE_ONE_SHOT_CLAIM.json')['state']=='CONSUMED_NO_RETRY'
sys.path.insert(0,str(ROOT/'bases/U1-R/src'))
from u1r import state as st,physics,relations as rel,unified_history_v2 as uh,unified_basis_v1 as ub
from u1r.state import HistoryWorld
from u1r.combination_v1 import _latent_history
# Use exact prior D phase and independent-composition definitions only; no top-level code executed.
names={'coords','mapkey','eff','prep','vals','table','finish','patch','checkpoint'}
m=ast.parse(D.read_text());nodes=[n for n in m.body if isinstance(n,ast.FunctionDef) and n.name in names];assert {n.name for n in nodes}==names
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(D),'exec'))
forbidden=[];helper_counts=collections.Counter();crosschecks=0;q_rejects=0
def guard(frame,event,arg):
    if event!='call' or '/u1r/' not in frame.f_code.co_filename.replace('\\','/'):return
    n=frame.f_code.co_name
    if n.startswith(('step','advance','evolve','_evolve','prepare')) or n in ('_successor','physical','_physical'):
        forbidden.append(n);raise RuntimeError(n)
    if n in ('derive','input_one','age_one','gate_one','_prepare_composition','_compose_ub1'):helper_counts[n]+=1

def project(q,remove=frozenset()):
    global crosschecks,q_rejects
    G=q['pre'];t=q['t'];dm=q['delta'];eligible=[r for r in q['eligible'] if mapkey(r) not in remove]
    _,nm,nt,it,rejected,part,pv,cf,lk,cc=ub._prepare_composition(G,eligible)
    cost=q['base']+612+276+q['compare']+cc
    assert cost<=st.GRANT,'outside finite affordable envelope'
    Y,_,commit,_,_,_,_,_,status=ub._compose_ub1(G,part,pv,cf,lk,t)
    clear=frozenset(k for r in commit for k in eff(r) if k in dm)
    Hn,ret=_latent_history(q['H'],G,dm,clear)
    assert st.legal(Y,t) and st.legal(Hn,t)
    out=dict(q=q,Y=Y,Hn=Hn,commit=commit,mat=coords(G,Y,9,101),ctrl=coords(G,Y,0,9),cost=cost,status=status,blocked=sorted(set(nm)|set(nt)|set(it)),rejected=len(rejected))
    if status=='COMMIT':
        ind=finish(q,remove);assert (ind['Y'],ind['Hn'],tuple(ind['commit']),ind['requested_cost'])==(Y,Hn,tuple(commit),cost);crosschecks+=1
    else:assert status=='Q_REJECT' and not commit and Y==G;q_rejects+=1
    return out

def run(X,tokens):
    H=X;steps=[];details=[];origin={};w0,cp0=checkpoint(X,H,0,tokens,0,st.GRANT)
    for t,tok in enumerate(tokens):
        q=prep(X,H,t,tok);z=project(q);X,H=z['Y'],z['Hn']
        for phase,before,after in [('INPUT',q['before'],q['after_input']),('AGE',q['after_input'],q['after_age']),('GATE',q['after_age'],q['pre'])]:
            for j,k,u,v in coords(before,after):origin[j,k]=(phase,t,u,v)
        support_records=[dict(relation=mapkey(r),support=[dict(coord=k,history=q['delta'][k][0],value=q['delta'][k][1],last_change=origin.get(k,('INITIAL_EXTERNAL_CONSTRUCTION',))) for k in sorted(eff(r)&q['delta'].keys())]) for r in z['commit']]
        for j,k,u,v in z['mat']+z['ctrl']:origin[j,k]=('RELATION',t,u,v)
        w,cp=checkpoint(X,H,t+1,tokens,t+1,st.GRANT-z['cost'])
        details.append(dict(tick=t,token=tok,status=z['status'],input_changes=coords(q['before'],q['after_input']),age_changes=coords(q['after_input'],q['after_age']),gate_changes=coords(q['after_age'],q['pre']),gate_events=q['gates'],delta_count=len(q['delta']),offered=len(q['offers']),eligible=len(q['eligible']),committed=len(z['commit']),blocked=z['blocked'],rejected=z['rejected'],cost=z['cost'],material_changes=z['mat'],control_changes=z['ctrl'],P0=X[0][2],field9=X[0][9],field31=X[0][31],history_difference_count=len(coords(H,X)),checkpoint_sha256=sha(cp),checkpoint_image=w.image(),support_records=support_records))
        steps.append(z)
    return steps,details,dict(checkpoint_sha256=sha(cp0),checkpoint_image=w0.image())

# Productive consumption: a realized relation material product, retained through all
# next pre-relation phases, actual GET at another actor/address, reader's own realized
# material result, group source cut and single reader cut both lose designated values.
def causal(steps,tokens):
    edges=[];potential=0;value_preserved=0;reader_productive=0;local_source_cuts={};reader_cuts={};group_checks={}
    for t,s in enumerate(steps):
        q=s['q']
        for j,k,old,value in s['mat']:
            key=(j,k)
            sources=[r for r in s['commit'] if (key,value) in r.writes]
            if not sources:continue
            src_keys=frozenset(mapkey(r) for r in sources)
            for nt in range(t+1,len(steps)):
                n=steps[nt];nq=n['q']
                # A continuous product identity cannot be restored by later overwrite.
                if any(z[j][k]!=value for z in (nq['before'],nq['after_input'],nq['after_age'],nq['pre'])):break
                for r in n['commit']:
                    if (r.actor,r.address) in {(p.actor,p.address) for p in sources}:continue
                    mk=mapkey(r);v=nq['gets'][mk].get(key)
                    if v is None:continue
                    potential+=1
                    if v!=value:continue
                    value_preserved+=1
                    products=[(a,b,y) for a,b,x,y in n['mat'] if ((a,b),y) in r.writes]
                    if not products:continue
                    reader_productive+=1
                    sk=(t,src_keys,nt)
                    if sk not in local_source_cuts:
                        cut=project(q,src_keys);nxt=cut
                        for i in range(t+1,nt+1):nxt=project(prep(nxt['Y'],nxt['Hn'],i,tokens[i]))
                        local_source_cuts[sk]=(cut,nxt)
                    cut,nxt=local_source_cuts[sk]
                    rk=(nt,mk)
                    if rk not in reader_cuts:reader_cuts[rk]=project(nq,frozenset([mk]))
                    rc=reader_cuts[rk]
                    for a,b,y in products:
                        # also cut all committed co-writers of the target product;
                        # separate single reader necessity from redundant group value necessity.
                        target=(a,b);g=frozenset(mapkey(cr) for cr in n['commit'] if (target,y) in cr.writes);gk=(nt,g)
                        if gk not in group_checks:group_checks[gk]=project(nq,g)
                        gc=group_checks[gk]
                        edges.append(dict(source_stage=t,source_coord=key,source_value=value,source_maps=[mapkey(p) for p in sources],reader_stage=nt,reader=mk,reader_GET=v,reader_product=[a,b,y],source_cut_source_value=cut['Y'][j][k],source_cut_reader_product=nxt['Y'][a][b],reader_cut_product=rc['Y'][a][b],all_realizing_writers=sorted(g),group_cut_product=gc['Y'][a][b],strict_single=bool(cut['Y'][j][k]!=value and nxt['Y'][a][b]!=y and rc['Y'][a][b]!=y),strict_group=bool(cut['Y'][j][k]!=value and nxt['Y'][a][b]!=y and gc['Y'][a][b]!=y)))
                if n['Y'][j][k]!=value:break
    return dict(other_readers_with_continuous_value_candidates=potential,value_retained=value_preserved,reader_own_material_production_count=reader_productive,edges=edges,strict_edges=sum(e['strict_single'] for e in edges),strict_group_edges=sum(e['strict_group'] for e in edges),source_cut_groups=len(local_source_cuts),reader_cut_groups=len(reader_cuts),target_group_cuts=len(group_checks))


def control_material_chain(steps,tokens):
    # Three targeted post-observation local edges in the fixed Ming arm;
    # distinguish value causality from restoration of an old coordinate.
    def find(i,actor,addr,kind):
        return next(r for r in steps[i]['commit'] if (r.actor,r.address,r.kind)==(actor,addr,kind))
    cut_results=[]
    # stage0 NEXT0 P0=7 -> stage1 WRITE field16=2
    # stage1 WRITE field16=2 -> stage2 ZERO0 P0=0
    # stage2 ZERO0 P0=0 -> stage3 WRITE field9=2
    for t,srcspec,key,product,readspec,target,out in [
        (0,(0,4,'NEXT0'),(0,2),7,(0,36,'WRITE'),(0,16),2),
        (1,(0,36,'WRITE'),(0,16),2,(0,4,'ZERO0'),(0,2),0),
        (2,(0,4,'ZERO0'),(0,2),0,(0,36,'WRITE'),(0,9),2),
    ]:
        src=find(t,*srcspec);reader=find(t+1,*readspec);s,n=steps[t],steps[t+1]
        assert (key,product) in src.writes and (target,out) in reader.writes
        actual_get=n['q']['gets'][mapkey(reader)][key];assert actual_get==product
        assert s['Y'][key[0]][key[1]]==product and s['q']['pre'][key[0]][key[1]]!=product
        assert n['Y'][target[0]][target[1]]==out and n['q']['pre'][target[0]][target[1]]!=out
        sc=project(s['q'],frozenset([mapkey(src)]));follow=project(prep(sc['Y'],sc['Hn'],t+1,tokens[t+1]));rc=project(n['q'],frozenset([mapkey(reader)]))
        cut_results.append(dict(source_stage=t,source=mapkey(src),product=[key,product],reader_stage=t+1,reader=mapkey(reader),actual_GET=actual_get,reader_product=[target,out],source_cut_source_value=sc['Y'][key[0]][key[1]],source_cut_reader_value=follow['Y'][target[0]][target[1]],reader_cut_value=rc['Y'][target[0]][target[1]]))
    # Follow the removal of the generated field16 material back to next material at stage3.
    source=find(1,0,36,'WRITE');cut=project(steps[1]['q'],frozenset([mapkey(source)]));nf=cut
    for i in (2,3):nf=project(prep(nf['Y'],nf['Hn'],i,tokens[i]))
    return dict(local_edges=cut_results,source_stage1_cut_follow_stage3_field9=nf['Y'][0][9],normal_stage3_field9=steps[3]['Y'][0][9],scope='one fixed Ming projection; direct GET and local source/reader cuts; field9 original coordinate not new function by itself')

def old_contributions(steps):
    # original t5..9 target values and exact actor/address source maps extracted from archived events;
    # compare actual effect and designated value necessity in matched time phase.
    found=[]
    for t in range(5,10):
        e=read_event(t+1);target=(0,9);rawmaps=[]
        for r in e['committed_participating']:
            for c,v in r['writes']:
                if tuple(c)==target:rawmaps.append((r['actor'],r['address'],r['kind'],tuple(r['word']),tuple((tuple(k),v) for k,v in r['writes'])))
        z=steps[t];active=[r for r in z['commit'] if mapkey(r) in rawmaps]
        expected=next(x[2] for x in e['relation_changes'] if tuple(x[0])==target)
        actual=z['Y'][0][9];realized=any([0,9,x,expected] in z['mat'] for x in (0,1,2) if x!=expected)
        cut=project(z['q'],frozenset(mapkey(r) for r in active)) if active else z
        found.append(dict(tick=t,expected_value=expected,actual_value=actual,exact_old_maps=[mapkey(r) for r in active],actual_target_change=realized,cut_target_value=cut['Y'][0][9],preserved_necessary=bool(active and realized and actual==expected and cut['Y'][0][9]!=expected)))
    return found

def read_event(i):return json.loads(gzip.decompress((RAW/f'event_{i:02}.json.gz').read_bytes()))
sys.setprofile(guard)
try:
    raw=gzip.decompress((RAW/'boundary_00.json.gz').read_bytes());w=uh.restore_uh2(raw);assert w.checkpoint()==raw
    X=w.base.rows;Xp=patch(X,[(0,16,1)])
    wc=read(W);tokens=sorted({int(e['token']) for a in wc['events'].values() for e in a['candidate'] if e['token']!=st.ABSENT})
    assert tokens==[65,26126]
    allarms=[]
    for label,rows in [('archived_rows_syncH',X),('SET0_patch_syncH',Xp)]:
        for token in [st.ABSENT]+tokens:
            tape=(token,)+(st.ABSENT,)*9;steps,records,start=run(rows,tape)
            # Match absent first-phase against synchronized no-motion branch; distinguish input vs gate sources.
            first=steps[0];assert not coords(first['q']['H'],first['q']['before'])
            source_input=set(tuple(c[:2]) for c in records[0]['input_changes']);source_gate=set(tuple(c[:2]) for c in records[0]['gate_changes'])
            support=[dict(relation=mapkey(r),input_support=sorted(eff(r)&source_input&first['q']['delta'].keys()),gate_support=sorted(eff(r)&source_gate&first['q']['delta'].keys()),all_support=sorted(eff(r)&first['q']['delta'].keys())) for r in first['commit']]
            chains=causal(steps,tape);old=old_contributions(steps)
            allarms.append(dict(arm=label,token=token,tape=tape,start=start,stage_records=records,first_stage_support=support,material_production_count=sum(len(z['mat']) for z in steps),stage1_to9_material_production_count=sum(len(z['mat']) for z in steps[1:]),field31_product_stages=[i for i,z in enumerate(steps) if [0,31,0,2] in z['mat']],strict_continuous_productive_consumption=chains,original_field9_phase_contributions=old,old_phase_preserved=sum(r['preserved_necessary'] for r in old),control_material_chain=control_material_chain(steps,tape) if label=='SET0_patch_syncH' and token==26126 else None))
            print(label,token,'commits',[r['committed'] for r in records],'mat',sum(len(z['mat']) for z in steps),'strict',chains['strict_edges'],'old',allarms[-1]['old_phase_preserved'],flush=True)
finally:sys.setprofile(None)
assert not forbidden
for arm in allarms:
    if arm['token']==st.ABSENT:assert not any(r['committed'] for r in arm['stage_records'])
result=dict(scope='six pre-specified 10-phase pure projections; H synchronized to respective X at start, one archived legal scalar then ABSENT, not native, not natural',base_sha256=sha(raw),source_widechar_validation_sha256=sha(W.read_bytes()),input_tokens=tokens,arms=allarms,helper_counts=dict(helper_counts),independent_COMMIT_crosschecks=crosschecks,Q_REJECT_cases=q_rejects,native_calls=len(forbidden))
(HERE/'jcc1b_synced_widechar_startup_analysis_result.json').write_bytes(canon(result)+b'\n')
