#!/usr/bin/env python3
"""Independent finite projection audit of constructed NEXT0 migration.
No native transition; all analytical arms use archived input indices 5..9."""
import collections,gzip,hashlib,itertools,json,pathlib,sys
HERE=pathlib.Path(__file__).resolve().parent;ROOT=HERE.parents[1]
RAW=ROOT/'artifacts/U1_R_UNIFIED/unified_history_v2/jcc1b_native10_run'
A=HERE/'jcc1b_minimal_next0_successor_candidate_result.json'
F=HERE/'jcc1b_rso1_successor_frontier_result.json'
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def eq(x,y,label):assert canon(x)==canon(y),label
def coords(x,y,lo=0,hi=102):return [[j,k,u,v] for j,(a,b) in enumerate(zip(x,y)) for k,(u,v) in enumerate(zip(a,b)) if lo<=k<hi and u!=v]
for f,h in [(A,'b15e977b6d77bcf15e91a258d76affe5b40acd419d3883baf3ea648b2a15f001'),(F,'1d33103a03db44adc0596bf11d8a44920f975baee9e73bc51bd9bffd87b35d91'),(HERE/'jcc1b_minimal_next0_successor_candidate.py','8ff46d6f0b1cb9b77a960760580ca9348032d34e632966f224e4cba0873b666d'),(HERE/'jcc1b_rso1_successor_frontier_analysis.py','d81de40b1971dfbd99c4a84559005ae71cd94b5e5743de1fb06d0d72d47791f5'),(HERE/'jcc1b_rso1_frontier_independent_result.json','9482edc7ac176a39b01df4022feb36874fe69cd6f406adb74f3a786301118ed8')]:
 assert sha(f.read_bytes())==h,f
a=read(A);f=read(F);p=read(HERE/'jcc1b_native_acceptance_prereg_v2.json');d=read(HERE/'jcc1b_native10_raw_readback_result.json')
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
def ref(z):
 q=z['q'];rr=z['commit'];reads={repr(mapkey(r)):sorted(q['gets'][mapkey(r)].items()) for r in rr}
 realized={repr(mapkey(r)):[dict(coord=k,pre_G=q['pre'][k[0]][k[1]],value=v) for k,v in r.writes if 9<=k[1]<101 and z['Y'][k[0]][k[1]]==v and q['pre'][k[0]][k[1]]!=v] for r in rr}
 return dict(tick=q['t'],token=q['token'],status=z['status'],requested_cost=z['requested_cost'],within_GRANT=z['requested_cost']<=st.GRANT and z['status']=='COMMIT',blocked_count=len(z['blocked']),rejected_count=len(z['rejected']),gate_events=q['gates'],committed_maps=[mapkey(r) for r in rr],expressions=[mapkey(r)[:4] for r in rr],material_changes_vs_G=z['mat'],control_changes_vs_G=z['ctrl'],realized_by_map=realized,reads=reads,writes={repr(mapkey(r)):r.writes for r in rr})
def material(steps):return sorted({(j,k) for z in steps for j,k,u,v in z['mat']})
def select(q,which):
 return {mapkey(r) for r in q['eligible'] if ((r.actor,r.address,r.kind) in which)}
S=(1,4,'NEXT0');C=(1,48,'WRITE');L=(0,0,'LOAD')
def run(X,H,which,tape,mode):
 records=[];steps=[];states=[]
 for i in range(5):
  q=prep(X,H,5+i,tape[5+i]);z=finish(q,select(q,which));X,H=z['Y'],z['Hn']
  assert not q['releases']
  w,b=checkpoint(X,H,6+i,tape,6+i,st.GRANT-z['requested_cost'])
  records.append(dict(tick=5+i,checkpoint_digest=w.digest(),checkpoint_sha256=sha(b),P0_actor1=X[1][2],R0_actor0=X[0][4],word_actor0_addr0=X[0][9:13],word_actor1_addr4=X[1][13:17],material_changes=z['mat'],control_changes=z['ctrl'],gate_events=q['gates'],commit=[mapkey(r) for r in z['commit']],support=[[mapkey(r),sorted(eff(r)&q['delta'].keys())] for r in q['eligible']],cost=z['requested_cost'],blocked_count=len(z['blocked']),status=z['status']))
  steps.append(z);states.append((X,H))
 return dict(name=mode,records=records,steps=steps,states=states,materials=material(steps))
def product(z,loc):
 r=next((r for r in z['commit'] if (r.actor,r.address,r.kind)==loc),None)
 if not r:return []
 return [[list(k),z['q']['pre'][k[0]][k[1]],v] for k,v in r.writes if z['Y'][k[0]][k[1]]==v and z['q']['pre'][k[0]][k[1]]!=v]
sys.setprofile(guard)
try:
 bg=[(RAW/f'boundary_{i:02}.json.gz').read_bytes() for i in range(11)];eg=[(RAW/f'event_{i:02}.json.gz').read_bytes() for i in range(1,11)]
 b=list(map(gzip.decompress,bg));e=list(map(gzip.decompress,eg));ev=list(map(json.loads,e));ws=[uh.restore_uh2(x) for x in b]
 assert all(w.checkpoint()==x for w,x in zip(ws,b))
 for i,name in [(0,'start'),(10,'end')]:
  eq(ws[i].digest(),f[f'{name}_boundary_world_digest'],name+' digest')
  eq(sha(b[i]),f[f'{name}_boundary_checkpoint_sha256'],name+' bytes')
 X=ws[5].base.rows;H=ws[5].history;tape=ws[5].base.tape
 assert ws[5].base.tick==ws[5].base.cursor==5 and len(tape)==10 and all(v==st.ABSENT for v in tape)
 source=ws[3].base.rows[0][13:17];assert source==(1,0,2,0) and X[1][13:17]==(2,1,0,0)
 patch_items=[(1,13+i,v) for i,v in enumerate(source) if X[1][13+i]!=v];assert len(patch_items)==3
 Xc=patch(X,patch_items);wc,cp=checkpoint(Xc,H,5,tape,5,ws[5].base.credit)
 eq(wc.image(),a['construction']['complete_checkpoint_image'],'checkpoint image')
 eq(wc.digest(),a['construction']['new_checkpoint_world_digest'],'checkpoint digest');eq(sha(cp),a['construction']['new_checkpoint_sha256'],'checkpoint bytes')
 # EXACT source origin, retain original byte identity and seed delta.
 original_sha=sha(b[5]);source_sha=sha(b[3]);seed_coords=coords(H,Xc)
 assert coords(X,Xc)==[[1,13,2,1],[1,14,1,0],[1,15,0,2]]
 prefix=set()
 for i in range(10):
  p0=prep(ws[i].base.rows,ws[i].history,i,tape[i]);eq([rdict(r) for r in p0['offers']],ev[i]['offered'],'prefix raw offers')
  prefix|={mapkey(r)[:4] for r in p0['offers']}
 assert len(prefix)==6
 # A's 5 arms, independent implementation, exact full boundary readback of
 # unpatched baseline, all stage-level A outputs/GETs and primary candidate.
 arms={}
 for name,init,his,rm in [('candidate',Xc,H,set()),('baseline',X,H,set()),('cutS',Xc,H,{S}),('cutC',Xc,H,{C}),('cutBoth',Xc,H,{S,C})]:
  arms[name]=run(init,his,rm,tape,name)
 matches=0
 for name,field in [('candidate','candidate_trajectory_stages'),('baseline','baseline_boundary5_unpatched_stages')]:
  for i,z in enumerate(arms[name]['steps']):
   for k,v in ref(z).items():eq(v,a[field][i][k],f'{name} {i} {k}');matches+=1
 for i,rec in enumerate(arms['baseline']['records']):eq(rec['checkpoint_sha256'],sha(b[6+i]),'baseline full byte equality')
 eq(arms['candidate']['states'][-1][0],a['candidate_states_final_rows_history']['final_rows'],'candidate end rows')
 eq(arms['candidate']['states'][-1][1],a['candidate_states_final_rows_history']['final_history'],'candidate end H')
 for name,tag in [('cutS','cut_supplier_actor1_next0'),('cutC','cut_consumer_old_actor1_writer'),('cutBoth','cut_both')]:
  v=a['negative_controls'][tag];eq(arms[name]['materials'],v['material_fields'],name)
  eq([i for i,z in enumerate(arms[name]['steps']) if z['mat']],v['stages_material'],name+' changing stages')
  matches+=2
 eq(arms['cutS']['states'][-1][0]==arms['baseline']['states'][-1][0],a['negative_controls']['cut_supplier_actor1_next0']['final_rows_equal_baseline_original_boundary5'],'cutS rows equality')
 cand=arms['candidate']['steps'];base=arms['baseline']['steps'];closed={(0,2),(0,9),(0,12)}
 newcoords=sorted(set(arms['candidate']['materials'])-closed);assert newcoords==[(0,10),(0,13)]
 newexpr=[]
 for z in cand:
  for rr in z['commit']:
   ekey=mapkey(rr)[:4]
   if ekey not in prefix and ekey not in newexpr:newexpr.append(ekey)
 eq(newexpr,a['summary']['new_expressions'],'new expressions');eq([r['cost'] for r in arms['candidate']['records']],a['summary']['candidate_requests_costs'],'cost sequence')
 eq([r['P0_actor1'] for r in arms['candidate']['records']],[1,2,3,4,5],'P0 progression')
 # Audit initial seed dependence with equalized history ONLY on patch cells,
 # and control/output necessity of novel LOAD in the authorized analysis window.
 Hneutral=patch(H,patch_items)
 arms['seed_neutral']=run(Xc,Hneutral,set(),tape,'seed_neutral')
 arms['cutLOAD']=run(Xc,H,{L},tape,'cutLOAD')
 assert not (set(arms['seed_neutral']['materials'])-closed)
 assert all(z['P0_actor1']==0 for z in arms['seed_neutral']['records'])
 eq(arms['candidate']['materials'],arms['cutLOAD']['materials'],'LOAD not necessary for material targets')
 for x,y in zip(cand,arms['cutLOAD']['steps']):eq([r[9:101] for r in x['Y']],[r[9:101] for r in y['Y']],'LOAD cut equal material at each boundary')
 # Three changed cells: full subset deletion test on this exact migration,
 # not arbitrary word search or a new original experiment.
 variants=[]
 for mask in range(8):
  use=[p for j,p in enumerate(patch_items) if mask>>j&1];V=patch(X,use)
  arm=run(V,H,set(),tape,'patch_subset_'+str(mask))
  new=sorted(set(arm['materials'])-closed)
  same_outputs=all(x['mat']==y['mat'] and x['ctrl']==y['ctrl'] for x,y in zip(arm['steps'],cand))
  variants.append(dict(mask=mask,patch=use,word=V[1][13:17],changed_cell_count=len(use),new_material_coordinates=new,P0=[x['P0_actor1'] for x in arm['records']],R0=[x['R0_actor0'] for x in arm['records']],same_stage_output_changes_as_full=same_outputs,records=arm['records']))
 assert [v['mask'] for v in variants if v['new_material_coordinates']]==[3,7]
 assert [v['mask'] for v in variants if v['same_stage_output_changes_as_full']]==[3,7]
 supplier_support=[]
 for i,z in enumerate(cand):
  rr=next(r for r in z['commit'] if (r.actor,r.address,r.kind)==S);ks=sorted(eff(rr)&z['q']['delta'].keys());supplier_support.append(dict(tick=5+i,support=ks))
 assert supplier_support[0]['support']==[(1,13),(1,14),(1,15)] and all(v['support']==[(1,2)] for v in supplier_support[1:])
 # Targeted same-preimage source/consumer cuts + next-stage rederive.
 edges=[]
 for i,source_loc,consumer_loc,out in [(0,S,C,(0,10)),(1,C,L,(0,4)),(3,C,L,(0,4))]:
  z=cand[i];q=z['q'];next_actual=cand[i+1]
  alt=finish(q,select(q,{source_loc}));qp=prep(alt['Y'],alt['Hn'],6+i,tape[6+i]);n=finish(qp)
  local=finish(next_actual['q'],select(next_actual['q'],{consumer_loc}))
  j,k=out;assert n['Y'][j][k]!=next_actual['Y'][j][k] and local['Y'][j][k]!=next_actual['Y'][j][k]
  edges.append(dict(source_tick=5+i,source=source_loc,consumer_tick=6+i,consumer=consumer_loc,coord=out,actual_value=next_actual['Y'][j][k],source_cut_next_value=n['Y'][j][k],consumer_cut_value=local['Y'][j][k],source_cut_changed_coords=coords(z['Y'],alt['Y']),next_cut_commit=[mapkey(r) for r in n['commit']]))
 # Old phase contribution loss, not just missing identity.
 oldloss=[]
 for i in (1,3):
  z=base[i];zc=cand[i];cut=finish(z['q'],select(z['q'],{C}))
  assert z['Y'][0][9]==0 and cut['Y'][0][9]==2 and zc['Y'][0][9]==2
  oldloss.append(dict(tick=5+i,baseline_field9=z['Y'][0][9],baseline_old1_cut_field9=cut['Y'][0][9],candidate_field9=zc['Y'][0][9],candidate_old1_realized_outputs=product(zc,C)))
 # Newly displaced actor0 original write plus old actor2 recovery role.
 old0loss=[]
 for i in (2,4):
  z=base[i];zc=cand[i];cut=finish(z['q'],select(z['q'],{(0,0,'WRITE')}))
  assert z['Y'][0][9]==2 and cut['Y'][0][9]==0 and not any((r.actor,r.address,r.kind)==(0,0,'WRITE') for r in zc['commit'])
  old0loss.append(dict(tick=5+i,baseline_field9=z['Y'][0][9],baseline_actor0_WRITE_cut_field9=cut['Y'][0][9],candidate_field9_pre=zc['q']['pre'][0][9],candidate_field9_post=zc['Y'][0][9]))
 old2cut=finish(cand[4]['q'],select(cand[4]['q'],{(2,48,'WRITE')}))
 assert cand[4]['Y'][0][12]==1 and old2cut['Y'][0][12]==0
 old2recovery=dict(tick=9,actual_field12=1,cut_actor2_field12=0)
 # New expression LOAD2000 is transient at the real EOF; its next consumer
 # is not observable in this tape. Distinguish proposal from output.
 load_outputs=[dict(tick=z['q']['t'],outputs=product(z,L)) for z in cand]
 assert load_outputs[2]['outputs'] and load_outputs[4]['outputs']
 assert arms['candidate']['states'][-1][0][0][9:13]==(2,0,0,1)
finally:sys.setprofile(None)
assert not forbidden
result=dict(audit='AUD-1031--1035',audited_commit='624f25e98c4f37cfa57ebb5edf97e37170d374e0',decision='LIMITED_ACCEPTANCE_CONSTRUCTED_FRONTIER_OPEN__SEED_DEPENDENT__OLD_FUNCTION_LOSS__NO_NATIVE_ADMISSION',verified_raw_files=45,verified_manifest=44,verified_locked_sources=18,raw_checkpoint_restores=11,A_fields_compared=matches,baseline_full_checkpoint_matches=5,constructed_checkpoint_digest=wc.digest(),constructed_checkpoint_sha256=sha(cp),original_boundary5_world_digest=ws[5].digest(),original_boundary5_checkpoint_sha256=original_sha,source_boundary3_checkpoint_sha256=source_sha,exact_patch_changes=coords(X,Xc),constructed_initial_delta=seed_coords,primary_and_new_arms=[dict(name=n,materials=v['materials'],records=v['records']) for n,v in arms.items()],partial_patch_all_8=variants,source_consumer_edges=edges,old_phase_contribution_loss=oldloss,old_actor0_phase_contribution_loss=old0loss,old_actor2_recovery_contribution=old2recovery,supplier_seed_then_self_support=supplier_support,LOAD_control_outputs=load_outputs,new_material_coordinates=newcoords,new_expressions=newexpr,helper_counts=dict(helper_counts),native_entry_calls=len(forbidden),scope='Five-stage analytic trajectories and local pairwise cuts only at archived indices 5..9, no new native execution or admission; externally constructed seed and exact source word not natural origin; partial patch/seed equalization/LOAD cut are explicit mathematical counterfactuals')
(HERE/'jcc1b_minimal_next0_candidate_independent_result.json').write_text(json.dumps(result,sort_keys=True,indent=1)+'\n')
print(json.dumps({k:result[k] for k in ('A_fields_compared','baseline_full_checkpoint_matches','native_entry_calls','helper_counts','new_material_coordinates','old_phase_contribution_loss','source_consumer_edges')},sort_keys=True))
for v in variants:print('SUBSET',v['mask'],v['word'],v['changed_cell_count'],v['new_material_coordinates'],v['P0'],v['R0'],v['same_stage_output_changes_as_full'])
for n in ('seed_neutral','cutLOAD'):print(n,arms[n]['materials'],[x['P0_actor1'] for x in arms[n]['records']],[x['R0_actor0'] for x in arms[n]['records']])
