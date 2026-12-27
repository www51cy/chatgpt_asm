#!/usr/bin/env python3
"""Independent AUD-1041--1044 revision audit; frozen SET0 model, semantic and manifest correction checks.
All projections use archived indices 0..9. No native transition."""
import collections,gzip,hashlib,itertools,json,pathlib,sys
HERE=pathlib.Path(__file__).resolve().parent;ROOT=HERE.parents[1]
RAW=ROOT/'artifacts/U1_R_UNIFIED/unified_history_v2/jcc1b_native10_run'
A=HERE/'jcc1b_seed_neutral_set0_candidate_result.json'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def eq(x,y,label):assert canon(x)==canon(y),label
def coords(x,y,lo=0,hi=102):return [[j,k,u,v] for j,(a,b) in enumerate(zip(x,y)) for k,(u,v) in enumerate(zip(a,b)) if lo<=k<hi and u!=v]
for f,h in [(A,'1f231835cedc7b82a2cc3b76efc90c7055e9f45b871ebbb51a5f729fb559f9da'),(HERE/'jcc1b_seed_neutral_set0_candidate.py','561f4fbc79fce4ca14161d6d8d1be636bad55e20de13801245616dbd005690f0'),(HERE/'jcc1b_minimal_next0_candidate_independent_result.json','efff2085b48ccfbf8d057adde31f2de37aca9498e7f887364c0097c8ca01ca4d')]:
 assert sha(f.read_bytes())==h,f
prior=HERE/'jcc1b_seed_neutral_set0_independent_result.json';assert sha(prior.read_bytes())=='fa8a04efc61b8e67a694760fc562520cd5d3ddfdc71f086574e1f93deecc62bc'
a=read(A);p=read(HERE/'jcc1b_native_acceptance_prereg_v2.json');d=read(HERE/'jcc1b_native10_raw_readback_result.json')
for path,h in p['locked_files'].items():assert sha((ROOT/path).read_bytes())==h,path
for r in d['files']:assert sha((RAW/r['filename']).read_bytes())==r['sha256'],r['filename']
manifest=(RAW/'SHA256SUMS').read_text().splitlines()
for line in manifest:
 h,n=line.split('  ',1);x=RAW/n;v=x.read_bytes() if x.exists() else gzip.decompress((RAW/(n+'.gz')).read_bytes());assert sha(v)==h,n
assert len(d['files'])==45 and len(manifest)==44 and len(p['locked_files'])==18
assert read(RAW/'result.json')['state']=='PASS_JCC1B_NATIVE_10'
assert read(HERE/'JCC1B_NATIVE_ONE_SHOT_CLAIM.json')['state']=='CONSUMED_NO_RETRY'
sys.path.insert(0,str(ROOT/'bases/U1-R/src'))
from u1r import state as st,physics,relations as rel,unified_history_v2 as uh
from u1r.state import HistoryWorld
forbidden=[];helper_counts=collections.Counter()
def guard(frame,event,arg):
 if event!='call' or '/u1r/' not in frame.f_code.co_filename.replace('\\','/'):return
 n=frame.f_code.co_name
 if n.startswith(('step','advance','evolve','_evolve','prepare','_prepare')) or n in ('_successor','physical','_physical'):
  forbidden.append(n);raise RuntimeError(n)
 if n in ('derive','input_one','age_one','gate_one'):helper_counts[n]+=1
def mapkey(r):return (r.actor,r.address,r.kind,r.word,r.writes)
def jsonkey(r):return (r["actor"],r["address"],r["kind"],tuple(r["word"]),tuple((tuple(k),v) for k,v in r["writes"]))
def rdict(r):return {"actor":r.actor,"address":r.address,"kind":r.kind,"word":r.word,"reads":r.reads,"writes":r.writes}
def eff(r):
 keys={k for k,v in r.reads}|{(r.actor,0)}
 for (j,k),v in r.writes:
  if 9<=k<101:
   f=9+4*((k-9)//4);keys|={(j,z) for z in range(f,f+4)}
 return keys


def prep(X,H,t,tok):
 active=tuple(j for j,r in enumerate(X) if r[1] in (2,3));occ=tuple(j for j,r in enumerate(X) if r[1])
 inp=X
 for j in active:inp=physics.input_one(inp,j,tok,active)
 age=inp;releases=[]
 for j in occ:
  age,kill=physics.age_one(age,j,t,occ);releases+=list(kill)
 G=age;gates=[]
 for j in active:
  G,g=physics.gate_one(G,j,active)
  if g is not None:gates.append(g)
 offers=[];gets={}
 for j in active:
  for addr in range(0,92,4):
   audit={};r=rel.derive(G,j,addr,t,occ,active,audit=audit)
   if r is not None:
    for (a,b),v in r.reads:assert G[a][b]==v
    offers.append(r);gets[mapkey(r)]=dict(audit["consumed"])
 dm={(j,k):(H[j][k],G[j][k]) for j in range(3) for k in range(102) if H[j][k]!=G[j][k]}
 eligible=[r for r in offers if r.writes and eff(r)&dm.keys()]
 base=2048+32*3+len(active)*6144+len(occ)*512+(2048*len(active) if tok!=st.ABSENT else 0)+3*23*256
 compare=sum(1+len(eff(r)) for r in offers)
 return dict(before=X,H=H,t=t,token=tok,after_input=inp,after_age=age,pre=G,releases=releases,gates=gates,offers=offers,gets=gets,delta=dm,eligible=eligible,base=base,compare=compare)

def vals(rs):
 d=collections.defaultdict(set)
 for r in rs:
  for k,v in r.writes:d[k].add(v)
 return d
def table(G,k,vs):
 j,f=k;base=9+4*((f-9)//4);w=G[j][base:base+4]
 idx={(0,1):0,(0,2):1,(1,2):2,(0,1,2):3}[tuple(sorted(vs))]
 return w[idx]
# Independent frozen composition and latent H' formula; does not call ub compose or latent helper.
def finish(q,remove=frozenset()):
 G,H,t,dm=q["pre"],q["H"],q["t"],q["delta"]
 eligible=[r for r in q["eligible"] if mapkey(r) not in remove]
 v=vals(eligible);blocked={}
 for k,vs in v.items():
  if len(vs)<=1:continue
  if not 9<=k[1]<101:blocked[k]="nonmaterial"
  elif not vs<={0,1,2}:blocked[k]="nonternary"
  elif table(G,k,vs) not in (0,1,2):blocked[k]="invalid_table"
 rejected=[r for r in eligible if any(k in blocked for k,_ in r.writes)]
 commit=[r for r in eligible if r not in rejected]
 u=vals(commit);resolved={};cc=0;lookups=[]
 for k,vs in sorted(u.items()):
  if len(vs)==1:resolved[k]=next(iter(vs))
  else:
   resolved[k]=table(G,k,vs);cc+=4+2*len(vs)
   lookups.append([list(k),sorted(vs),resolved[k]])
 req=q["base"]+612+276+q["compare"]+cc
 assert req<=st.GRANT,"only claimed finite affordable domain"
 Y=[list(r) for r in G]
 for (j,k),v in resolved.items():Y[j][k]=v
 Y=tuple(map(tuple,Y));assert st.legal(Y,t)
 cleared=set().union(*(eff(r)&dm.keys() for r in commit))
 HH=[list(r) for r in G];retained=[]
 for j,(h,x) in enumerate(zip(H,G)):
  if x[1]==0 or h[1]==0 or h[0]!=x[0] or h[1]!=x[1]:continue
  for k in range(9,101):
   if (j,k) in dm and (j,k) not in cleared:HH[j][k]=h[k];retained.append((j,k))
 HH=tuple(map(tuple,HH))
 return dict(q=q,Y=Y,Hn=HH,requested_cost=req,eligible=eligible,commit=commit,blocked=blocked,rejected=rejected,lookups=lookups,cleared=sorted(cleared),retained=retained,
             mat=coords(G,Y,9,101),ctrl=coords(G,Y,0,9),all_changes=coords(G,Y),status="COMMIT")



def patch(X,items):
 d=[list(r) for r in X]
 for j,k,v in items:d[j][k]=v
 return tuple(map(tuple,d))
def checkpoint(X,H,t,tape,cursor,credit):
 w=uh.UH2World(HistoryWorld(st.World('unified',X,t,tape,cursor,credit),H))
 b=w.checkpoint();assert uh.restore_uh2(b).checkpoint()==b
 return w,b
def select(q,which):
 return {mapkey(r) for r in q['eligible'] if (r.actor,r.address,r.kind) in which}
O1=(1,48,'WRITE');O2=(2,48,'WRITE');S=(0,4,'SET0');W=(0,0,'WRITE')
def material(steps):return sorted({(j,k) for z in steps for j,k,u,v in z['mat']})
def summarize(z):
 q=z['q'];return dict(stage=q['t'],status=z['status'],cost=z['requested_cost'],committed_maps=[mapkey(r) for r in z['commit']],material_changes_vs_G=z['mat'],control_changes_vs_G=z['ctrl'],P0_after=[r[2] for r in z['Y']],R0_after=[r[4] for r in z['Y']])
def run(X,H,which,tape,mode,single={}):
 records=[];steps=[];states=[]
 for i in range(10):
  q=prep(X,H,i,tape[i]);z=finish(q,select(q,which|single.get(i,set())));X,H=z['Y'],z['Hn']
  if mode!='field16_value2':assert not q['gates'] and not q['releases']
  w,b=checkpoint(X,H,i+1,tape,i+1,st.GRANT-z['requested_cost'])
  records.append(dict(**summarize(z),checkpoint_world_digest=w.digest(),checkpoint_sha256=sha(b),eligible_maps=[mapkey(r) for r in z['eligible']],offer_maps=[mapkey(r) for r in q['offers']],support=[[mapkey(r),sorted(eff(r)&q['delta'].keys())] for r in q['eligible']],pre_delta=[[k,*v] for k,v in sorted(q['delta'].items())],field31=X[0][31],word_actor0_addr4=X[0][13:17],H_rows_equal=X==H,gate=q['gates'],releases=q['releases'],blocked_count=len(z['blocked'])))
  steps.append(z);states.append((X,H))
 return dict(name=mode,records=records,steps=steps,states=states,materials=material(steps))
sys.setprofile(guard)
try:
 bg=[(RAW/f'boundary_{i:02}.json.gz').read_bytes() for i in range(11)];eg=[(RAW/f'event_{i:02}.json.gz').read_bytes() for i in range(1,11)]
 b=list(map(gzip.decompress,bg));e=list(map(gzip.decompress,eg));ev=list(map(json.loads,e));ws=[uh.restore_uh2(x) for x in b]
 assert all(w.checkpoint()==x for w,x in zip(ws,b))
 X=ws[0].base.rows;H=ws[0].history;tape=ws[0].base.tape;assert len(tape)==10 and all(t==st.ABSENT for t in tape)
 Xc=patch(X,[(0,16,1)]);Hc=patch(H,[(0,16,1)]);wc,cp=checkpoint(Xc,Hc,0,tape,0,ws[0].base.credit)
 eq(wc.image(),a['construction']['complete_checkpoint_image'],'image')
 eq(wc.digest(),a['construction']['new_checkpoint_world_digest'],'digest');eq(sha(cp),a['construction']['new_checkpoint_sha256'],'bytes')
 eq(ws[0].digest(),a['construction']['base_world_digest'],'base digest');eq(sha(b[0]),a['construction']['base_checkpoint_sha256'],'base SHA')
 assert coords(X,Xc)==[[0,16,0,1]] and coords(H,Hc)==[[0,16,0,1]]
 initial_delta=coords(Hc,Xc);assert initial_delta==coords(H,X)==[[1,2,1,0],[2,2,2,3]]
 eq(a['construction']['initial_patch_delta_at_cell_X_minus_H'],0,'patch delta only')
 # All A six arms + exact unpatched archive baseline.
 arms={}
 for n,init,his,rm,single in [('candidate',Xc,Hc,set(),{}),('baseline',X,H,set(),{}),('cut1',Xc,Hc,{O1},{}),('cut2',Xc,Hc,{O2},{}),('cutBoth',Xc,Hc,{O1,O2},{}),('cutSET0',Xc,Hc,{S},{}),('cutWRITE',Xc,Hc,{W},{})]:
  arms[n]=run(init,his,rm,tape,n,single)
 base=arms['baseline'];cand=arms['candidate'];matches=0;raw_matches=0
 for i,z in enumerate(cand['steps']):
  for k,v in summarize(z).items():eq(v,a['stage_summary'][i][k],f'{i} {k}');matches+=1
 for i,z in enumerate(base['steps']):
  eq(base['records'][i]['checkpoint_sha256'],sha(b[i+1]),'complete raw baseline')
  exp=dict(pre_rel=z['q']['pre'],history_before=z['q']['H'],history_after=z['Hn'],offered=[rdict(r) for r in z['q']['offers']],activated=[rdict(r) for r in z['q']['eligible']],committed_participating=[rdict(r) for r in z['commit']],delta=[[k,*v] for k,v in sorted(z['q']['delta'].items())],relation_changes=[[[j,k],u,v] for j,k,u,v in z['all_changes']],requested_cost=z['requested_cost'])
  for k,v in exp.items():eq(v,ev[i][k],f'raw {i} {k}');raw_matches+=1
 for n,k in [('cut1','cut_old1_actor1_addr48'),('cut2','cut_old2_actor2_addr48'),('cutBoth','cut_old_both'),('cutSET0','cut_new_SET0_actor0_addr4'),('cutWRITE','cut_new_actor0_addr0_WRITE')]:
  arm=arms[n];exp=dict(material_fields=arm['materials'],material_changing_stages=[(i,z['mat']) for i,z in enumerate(arm['steps']) if z['mat']],control_changing_stages=[(i,z['ctrl']) for i,z in enumerate(arm['steps']) if z['ctrl']],final_P0_row0=arm['states'][-1][0][0][2],final_row0_material_sample=arm['states'][-1][0][0][9:35],all_legal=all(z['status']=='COMMIT' and z['requested_cost']<=st.GRANT and not z['blocked'] for z in arm['steps']))
  for field,v in exp.items():eq(v,a['controls'][k][field],f'{n} {field}');matches+=1
 native_fields=set(base['materials']);eq(sorted(native_fields),a['archived_native_material_fields_union'],'native materials')
 # A counts prefix boundary10 read-only even though it is EOF; include
 # this explicitly without calling a machine transition.
 prefix=set()
 for w in ws:
  Xb=w.base.rows;tb=w.base.tick;active=tuple(j for j,r in enumerate(Xb) if r[1] in (2,3));occ=tuple(j for j,r in enumerate(Xb) if r[1])
  for j in active:
   for addr in range(0,92,4):
    r=rel.derive(Xb,j,addr,tb,occ,active)
    if r is not None:prefix.add(mapkey(r)[:4])
 isnew=[]
 for z in cand['steps']:
  for rr in z['commit']:
   k=mapkey(rr)[:4]
   if k not in prefix and k not in isnew:isnew.append(k)
 eq(isnew,a['new_expressions_outside_archived_prefix'],'new expressions')
 new_material=[c for z in cand['steps'] for c in z['mat'] if tuple(c[:2]) not in native_fields]
 eq(new_material,a['new_material_fields_outside_archived_native_material_repertoire'],'new material')
 assert new_material==[[0,31,0,2]]
 # Three source seed controls, without cutting relations. These edit only
 # H coordinates of the inherited original support before any calculation.
 for name,cs in [('sync_inherited_seed1',[(1,2,Xc[1][2])]),('sync_inherited_seed2',[(2,2,Xc[2][2])]),('sync_both_inherited_seeds',[(1,2,Xc[1][2]),(2,2,Xc[2][2])])]:
  arms[name]=run(Xc,patch(Hc,cs),set(),tape,name)
 assert arms['sync_both_inherited_seeds']['materials']==[]
 assert all(not z['commit'] and z['Y']==Xc and z['Hn']==Xc for z in arms['sync_both_inherited_seeds']['steps'])
 for n,w in [('sync_inherited_seed1',24),('sync_inherited_seed2',87),('sync_both_inherited_seeds',6)]:
  assert arms[n]['steps'][1]['Y'][0][2]==w,(n,w,arms[n]['steps'][1]['Y'][0][2]); print('seed control',n,arms[n]['materials'],arms[n]['states'][-1][0][0][2],flush=True)
 # Single-cell alternative value from same ternary domain; no other new
 # patch, no new input or time horizon.
 arms['field16_value2']=run(patch(X,[(0,16,2)]),patch(H,[(0,16,2)]),set(),tape,'field16_value2')
 # Is the second SET0 expression (1021) itself necessary? Single t1 WRITE
 # cut removes field15 update, preserving t1 SET0 and other producers.
 arms['cut_first_WRITE_only']=run(Xc,Hc,set(),tape,'cut_first_WRITE_only',{1:{W}})
 alt=arms['cut_first_WRITE_only']
 assert alt['steps'][1]['Y'][0][15]==1 and alt['steps'][2]['Y'][0][31]==2
 assert all(not (r.actor==0 and r.address==4 and r.word==(1,0,2,1)) for z in alt['steps'] for r in z['q']['offers'])
 assert alt['states'][-1][0][0][2]==22
 # Precise prior-source cuts on stage0 and re-derive t1. Two contributions
 # required for address 22, either one suffices for SET0 activation.
 source_ablation=[]
 for rm in (set(),{O1},{O2},{O1,O2}):
  z0=finish(cand['steps'][0]['q'],select(cand['steps'][0]['q'],rm));q1=prep(z0['Y'],z0['Hn'],1,tape[1]);z1=finish(q1)
  s=next(r for r in q1['offers'] if (r.actor,r.address,r.kind)==S)
  addr_read=[q1['pre'][0][k] for k in range(9,14)];v=sum(x*3**i for i,x in enumerate(addr_read))%92
  assert s.writes==(((0,2),v),)
  source_ablation.append(dict(removed=sorted(rm),address_digits=addr_read,SET0_derived_value=v,SET0_eligible= s in q1['eligible'],SET0_committed=s in z1['commit'],SET0_support=sorted(eff(s)&q1['delta'].keys()),P0_post=z1['Y'][0][2],GET_values=sorted(q1['gets'][mapkey(s)].items())))
 assert [v['P0_post'] for v in source_ablation]==[22,24,87,6]
 assert [v['SET0_eligible'] for v in source_ablation]==[True,True,True,False]
 # Direct source -> consumer; stage1 SET0 single cut, rederive stage2,
 # and stage2 WRITE single cut with identical preimage.
 z1=cand['steps'][1];z2=cand['steps'][2]
 s1=finish(z1['q'],select(z1['q'],{S}));q2=prep(s1['Y'],s1['Hn'],2,tape[2]);n2=finish(q2)
 c2=finish(z2['q'],select(z2['q'],{W}));wr=next(r for r in z2['commit'] if (r.actor,r.address,r.kind)==W)
 assert z2['q']['gets'][mapkey(wr)][(0,2)]==22 and wr.writes==(((0,31),2),)
 assert (z2['Y'][0][31],n2['Y'][0][31],c2['Y'][0][31])==(2,0,0)
 edge=dict(source_tick=1,consumer_tick=2,actual_P0_GET=22,actual_field31=2,producer_cut_field31=n2['Y'][0][31],consumer_cut_field31=c2['Y'][0][31],producer_cut_new_commit=[mapkey(r) for r in n2['commit']])
 # SET0 exists already at patched tick0; old products activate the
 # preconstructed expression, not de novo expression formation at t1.
 initialS=next(r for r in cand['steps'][0]['q']['offers'] if (r.actor,r.address,r.kind)==S)
 assert initialS.word==(1,0,1,1) and initialS not in cand['steps'][0]['q']['eligible']
 # Audit actual post-production readers of 31, disambiguate same-value
 # read of prior target on WRITE from downstream novel material effect.
 field31_readers=[]
 for i in range(3,10):
  z=cand['steps'][i];q=z['q']
  for rr in q['offers']:
   k=mapkey(rr);field=(0,31)
   if field in eff(rr):
    field31_readers.append(dict(tick=i,offer=k,actual_GET=q['gets'][k].get(field),effective_read=True,eligible=rr in q['eligible'],committed=rr in z['commit'],field31_support=field in q['delta'],actual_changes=[x for x in z['all_changes'] if (x[0],x[1]) in {c for c,v in rr.writes}]))
 assert all(not z['commit'] and not z['all_changes'] for z in cand['steps'][4:])
 assert all(z['q']['H']==z['q']['pre'] for z in cand['steps'][4:])
 assert all(x['offer'][:2]==(0,0) and not x['actual_changes'] for x in field31_readers)
finally:sys.setprofile(None)
assert not forbidden

# Independently derive the revision's new fields from actual branch preimages
# and records; never trust the revision's summaries for control identity.
cor=a['D_AUD1036_1040_corrections'];counts=collections.Counter();mismatches=[]
def compare(actual,reported,field):
    if canon(actual)==canon(reported):counts['matched']+=1
    else:
        counts['mismatched']+=1
        mismatches.append(dict(field=field,independent=actual,reported=reported))
seed_table={}
for name,arm in [('keep_both','candidate'),('sync_row1_field2_P0','sync_inherited_seed1'),('sync_row2_field2_P0','sync_inherited_seed2'),('sync_both_inherited_controls','sync_both_inherited_seeds')]:
    v=arms[arm];first=v['steps'][0]['q'];d0=coords(first['H'],first['before'])
    f31=[i for i,z in enumerate(v['steps']) if [0,31,0,2] in z['mat']]
    exp=dict(initial_HX_diff_coords=d0,field31_first_changed_to_2_stage=f31[0] if f31 else None,field31_final_value=v['states'][-1][0][0][31],material_fields=v['materials'],stages_with_any_commit=[i for i,z in enumerate(v['steps']) if z['commit']],final_P0_row0=v['states'][-1][0][0][2],all_legal=all(st.legal(z['Y'],i) and z['requested_cost']<=st.GRANT for i,z in enumerate(v['steps'])))
    seed_table[name]=exp
    for k,val in exp.items():compare(val,cor['inherited_seed_negative_controls'][name][k],name+'.'+k)
v=arms['field16_value2']
exp=dict(stage_material_fields=[(i,z['mat']) for i,z in enumerate(v['steps']) if z['mat']],field31_present=(0,31) in v['materials'],field98_present=(0,98) in v['materials'],all_legal=all(st.legal(z['Y'],i) and z['requested_cost']<=st.GRANT for i,z in enumerate(v['steps'])))
for k,val in exp.items():compare(val,cor['alternative_patch_field16_2_XH_synced'][k],'value2.'+k)
v=arms['cut_first_WRITE_only'];exp_cut=dict(stage1_committed_maps=[mapkey(r) for r in v['steps'][1]['commit']],stage2_material_changes=v['steps'][2]['mat'],field31_stage2_value=v['states'][2][0][0][31],word1021_present_stage2=any(r.kind=='SET0' and r.word==(1,0,2,1) for r in v['steps'][2]['q']['offers']),all_legal=all(st.legal(z['Y'],i) and z['requested_cost']<=st.GRANT for i,z in enumerate(v['steps'])))
for k,val in exp_cut.items():compare(val,cor['stage1_actor0_WRITE_cut_then_stage2_rederive'][k],'WRITE_cut.'+k)
read_events=[]
for i,z in enumerate(cand['steps']):
    for r in z['commit']:
        actual=z['q']['gets'][mapkey(r)]
        if (0,31) in actual:read_events.append(dict(stage=i,reader=mapkey(r)[:4],read_value=actual[(0,31)]))
compare(read_events,cor['field31_actual_reader_events_in_10_stages'],'field31_committing_GETs')
compare(initialS.word,cor['SET0_word1011_at_initial_state'],'initial_SET0_word')
compare(initialS.kind=='SET0',cor['SET0_word1011_preexisting_derived_at_candidate_initial_state'],'initial_SET0_preexists')
compare(False,cor['field31_productively_consumed'],'field31_productive_use')
compare(any(c[:2]==[0,9] for z in cand['steps'][1:] for c in z['mat']),cor['old_field9_cycle_preserved_beyond_stage0'],'old_field9_cycle')
compare(initial_delta,a['construction']['inherited_initial_H_to_X_differences'],'construction.inherited_initial_H_to_X_differences')
assert [x['field'] for x in mismatches]==['sync_row2_field2_P0.initial_HX_diff_coords','sync_both_inherited_controls.initial_HX_diff_coords'],mismatches
assert counts=={'matched':41,'mismatched':2},counts
assert a['status']=='ZERO_NATIVE_TRANSITION_PURE_CONSTRUCTED_CANDIDATE_SEED_NEUTRAL'
assert a['seed_neutral_activation_by_history_products'] is True
assert a['scope_evaluation']['seed_free_autonomous_start_proven'] is False
archive_kinds=sorted({r.kind for z in base['steps'] for r in z['q']['offers']})
candidate_kinds=sorted({r.kind for z in cand['steps'] for r in z['q']['offers']})
assert sorted(set(candidate_kinds)-set(archive_kinds))==['SET0']
# Versioned prior D verifier must remain pinned; old acceptance input hashes differ from v2.
old_file_hashes={'candidate_program':'22c8e3bd5f0aabe5edab093e983042d45874062fde3187361c9110c161ca0f25','candidate_result':'70c5d2723f270a3a4b6917cd6373626642d22ece3fba54193b29286b34f06b63'}
current_file_hashes={'candidate_program':sha((HERE/'jcc1b_seed_neutral_set0_candidate.py').read_bytes()),'candidate_result':sha(A.read_bytes())}
assert all(old_file_hashes[k]!=current_file_hashes[k] for k in old_file_hashes)
result=dict(audit='AUD-1041--1044',audited_commit='74067f7d892a6f8907e029c83b5f1e640bef5b00',decision='LIMITED_ACCEPTANCE_CALCULATIONS_REPRODUCED__REJECT_CONTROL_METADATA_AND_AMBIGUOUS_STATUS__NO_NEW_SCIENCE_OR_NATIVE_ADMISSION',verified_raw_files=45,verified_manifest=44,verified_locked_sources=18,raw_checkpoint_restores=11,raw_checkpoint_successors=10,prior_A_fields_compared=matches,raw_fields_compared=raw_matches,revision_fields=dict(counts),mismatches=mismatches,corrected_initial_control_table=seed_table,alternative_value2=exp,first_WRITE_cut=exp_cut,field31_committing_GETs=read_events,field31_postproduction_readers=field31_readers,archive_offer_kinds=archive_kinds,candidate_offer_kinds=candidate_kinds,novel_archive_relative_kind=['SET0'],new_frozen_primitive_count=0,unchanged_scope_flags={'status':a['status'],'seed_neutral_activation_by_history_products':a['seed_neutral_activation_by_history_products'],'scope_note':a['scope_evaluation']['note'],'seed_free_autonomous_start_proven':a['scope_evaluation']['seed_free_autonomous_start_proven']},prior_D_input_pinned_commit='97b2d5017cc0814ef762af500c065c60b3e34c36',prior_D_commit='b8a16eafb6dbb00868c2f7930938714d054aa423',old_file_hashes=old_file_hashes,current_file_hashes=current_file_hashes,prior_D_result_sha256=sha(prior.read_bytes()),helper_counts=dict(helper_counts),native_entry_calls=len(forbidden),scope='12 arms x 10 stages, 4 source-cut pairs, 1 source-to-consumer re-derive pair, 1 same-preimage consumer cut; existing 10 ABSENT input indices only. No new natural or native run. No global reachability claim.')
(HERE/'jcc1b_set0_inherited_seed_boundary_revision_audit_result.json').write_text(json.dumps(result,sort_keys=True,indent=1)+'\n')
print(json.dumps(dict(matches=matches,raw_matches=raw_matches,revision_fields=dict(counts),mismatches=mismatches,helper_counts=dict(helper_counts),native_entry_calls=len(forbidden)),sort_keys=True))
