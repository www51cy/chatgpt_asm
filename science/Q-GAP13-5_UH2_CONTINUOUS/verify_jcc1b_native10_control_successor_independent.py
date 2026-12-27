#!/usr/bin/env python3
"""D-method successor audit: independent frozen projection of archived raw boundaries only.
No native transition entry; no new authorization or claim. Only archived raw source.
"""
import collections,gzip,hashlib,itertools,json,pathlib,sys
HERE=pathlib.Path(__file__).resolve().parent
ROOT=HERE.parents[1]
RAW=ROOT/"artifacts/U1_R_UNIFIED/unified_history_v2/jcc1b_native10_run"
A=HERE/"jcc1b_native10_complete_effective_state_control_result.json"
P=HERE/"jcc1b_native_acceptance_prereg_v2.json"
D=HERE/"jcc1b_native10_raw_readback_result.json"
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def sha(x):return hashlib.sha256(x).hexdigest()
def read(f):return json.loads(f.read_bytes())
def eq(a,b,label):
    assert canon(a)==canon(b),label
def jsonify(x):return json.loads(canon(x))
def coords(x,y,lo=0,hi=102):return [[j,k,u,v] for j,(a,b) in enumerate(zip(x,y)) for k,(u,v) in enumerate(zip(a,b)) if lo<=k<hi and u!=v]
a=read(A);p=read(P)
assert sha(A.read_bytes())=="cde964a7e233effb095488aae321af3f7a4609e2d51f7f2eb85f3dc6893a152e"
assert sha((HERE/"jcc1b_native10_complete_effective_state_control_analysis.py").read_bytes())=="98eb80b13cc4cecab910ec39eb765e0ffd2eaa2c6db8b2014f77f999402242c6"
for f,h in p["locked_files"].items():assert sha((ROOT/f).read_bytes())==h,f
rd=read(D)
for r in rd["files"]:assert sha((RAW/r["filename"]).read_bytes())==r["sha256"],r["filename"]
manifest=0
for line in (RAW/"SHA256SUMS").read_text().splitlines():
 h,n=line.split("  ",1);f=RAW/n;b=f.read_bytes() if f.exists() else gzip.decompress((RAW/(n+".gz")).read_bytes())
 assert sha(b)==h,n;manifest+=1
assert manifest==44 and len(rd["files"])==45
run=read(RAW/"result.json")
assert run["state"]=="PASS_JCC1B_NATIVE_10" and run["counts"]["verified"]==run["counts"]["attempted"]==10
assert read(HERE/"JCC1B_NATIVE_ONE_SHOT_CLAIM.json")["state"]=="CONSUMED_NO_RETRY"
sys.path.insert(0,str(ROOT/"bases/U1-R/src"))
from u1r import state as st,physics,relations as rel,unified_history_v2 as uh
from u1r.state import HistoryWorld
forbidden=[];helper_counts=collections.Counter()
def guard(frame,event,arg):
 if event!="call":return
 n=frame.f_code.co_name
 if "/u1r/" not in frame.f_code.co_filename.replace("\\","/"):return
 if n.startswith(("step","advance","evolve","_evolve","prepare","_prepare")) or n in ("_successor","physical","_physical"):
  forbidden.append(n);raise RuntimeError("forbidden native entry "+n)
 if n in ("input_one","age_one","gate_one","derive"):helper_counts[n]+=1

def mapkey(r):return (r.actor,r.address,r.kind,r.word,r.writes)
def jsonkey(r):return (r["actor"],r["address"],r["kind"],tuple(r["word"]),tuple((tuple(k),v) for k,v in r["writes"]))
def rdict(r):return {"actor":r.actor,"address":r.address,"kind":r.kind,"word":r.word,"reads":r.reads,"writes":r.writes}
def eff(r):
 keys={k for k,v in r.reads}|{(r.actor,0)}
 for (j,k),v in r.writes:
  if 9<=k<101:
   f=9+4*((k-9)//4);keys|={(j,z) for z in range(f,f+4)}
 return keys
# Historical actual raw committed and offered identities, not merely last event.
prior_committed=set();prior_offered=set()
for n in range(1,11):
 ev=json.loads(gzip.decompress((RAW/f"event_{n:02}.json.gz").read_bytes()))
 prior_committed.update(jsonkey(r) for r in ev["committed_participating"])
 prior_offered.update(jsonkey(r) for r in ev["offered"])
old={(1,48,"WRITE",(0,2,0,2),(((0,9),0),)),(2,48,"WRITE",(0,2,0,2),(((0,12),1),))}
assert old<=prior_committed and len(prior_committed)==9

# Separate fixed physical phases using only explicit frozen single-actor helpers.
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
def outputs(z,r,reference):
 return [[j,k,reference[j][k],v] for (j,k),v in r.writes if 9<=k<101 and z["Y"][j][k]==v and reference[j][k]!=v]
def boundary(X,H,t,tape,cursor,credit):
 w=uh.UH2World(HistoryWorld(st.World("unified",X,t,tape,cursor,credit),H))
 b=w.checkpoint();assert uh.restore_uh2(b).checkpoint()==b
 return {"image":w.image(),"world_digest":w.digest(),"checkpoint_sha256":sha(b),"tick":t,"cursor":cursor,"credit":credit}

# Raw products and the control-mediated continuation which A did not count.
def local_products(z,r,lo=9,hi=101):
 G=z["q"]["pre"]
 return [[j,k,G[j][k],v] for (j,k),v in r.writes if lo<=k<hi and z["Y"][j][k]==v and G[j][k]!=v]
def locus(r):return (r.actor,r.address)
def locus_map(q,loc):
 return next((r for r in q["offers"] if locus(r)==loc),None)
def modified_q(z,c,v):
 q=z["q"]
 G=[list(r) for r in q["pre"]];G[c[0]][c[1]]=v;G=tuple(map(tuple,G))
 assert st.legal(G,q["t"]) and st.legal(q["H"],q["t"])
 # Only local G intervention; confirm ABSENT/AGE/GATE identity on these
 # exact alternative states, so helper projection does not alter the probe.
 x=prep(G,q["H"],q["t"],q["token"])
 assert x["pre"]==G and x["after_age"]==G and x["after_input"]==G
 return x
def cut_locus(q,loc):
 return finish(q,{mapkey(r) for r in q["eligible"] if locus(r)==loc})
def v_at(z,c):return z["Y"][c[0]][c[1]]
def product_record(i,r,f):
 return {"stage":i,"producer":mapkey(r),"coord":f[:2],"pre_G":f[2],"value":f[3]}

# Compare entire admitted archive and evaluate the exact finite recurrence.
sys.setprofile(guard)
try:
 raw_bounds=[gzip.decompress((RAW/f"boundary_{i:02}.json.gz").read_bytes()) for i in range(11)]
 raw_events=[gzip.decompress((RAW/f"event_{i:02}.json.gz").read_bytes()) for i in range(1,11)]
 worlds=[uh.restore_uh2(b) for b in raw_bounds]
 for w,b in zip(worlds,raw_bounds):assert w.checkpoint()==b
 eq([sha(x) for x in raw_bounds],a["source_boundary_gzip_sha256"],"decompressed boundary SHA (A name misleading)")
 eq([sha(x) for x in raw_events],a["source_event_gzip_sha256"],"decompressed event SHA (A name misleading)")
 eq(worlds[0].digest(),a["start_digest"],"start");eq(worlds[-1].digest(),a["end_digest"],"end")
 evs=list(map(json.loads,raw_events));base=[];raw_fields=0;A_fields=0;ident=collections.defaultdict(list);variants=collections.defaultdict(set)
 offers_by_key=collections.defaultdict(list);eligible_by_key=collections.defaultdict(list);realized_by_key=collections.defaultdict(list)
 for i,e in enumerate(evs):
  b=worlds[i];Yb=worlds[i+1];q=prep(b.base.rows,b.inner.history,b.base.tick,e["token"]);z=finish(q);base.append(z)
  assert e["token"]==st.ABSENT and q["before"]==q["after_input"]==q["after_age"]==q["pre"]
  assert not q["releases"] and not q["gates"]
  rebuilt=boundary(z["Y"],z["Hn"],i+1,b.base.tape,b.base.cursor+1,st.GRANT-z["requested_cost"])
  eq(rebuilt["image"],Yb.image(),"complete image");eq(rebuilt["checkpoint_sha256"],sha(raw_bounds[i+1]),"envelope")
  raw_expected={"tick":q["t"],"token":q["token"],"before":b.digest(),"after":Yb.digest(),"image":Yb.image(),"pre_rel":q["pre"],"history_before":q["H"],"history_after":z["Hn"],"input_changes":[],"age_releases":[],"gate":[],"offered":[rdict(r) for r in q["offers"]],"activated":[rdict(r) for r in q["eligible"]],"committed_participating":[rdict(r) for r in z["commit"]],"requested_cost":z["requested_cost"],"charged_cost":z["requested_cost"],"status":"COMMIT","delta":[[k,*q["delta"][k]] for k in sorted(q["delta"])],"latent_cleared":z["cleared"],"latent_retained":z["retained"],"relation_changes":[[[j,k],u,v] for j,k,u,v in z["all_changes"]],"rejected_noncomposable_conflict":[rdict(r) for r in z["rejected"]]}
  for k,v in raw_expected.items():eq(v,e[k],f"raw {i} {k}");raw_fields+=1
  for r in q["offers"]:offers_by_key[mapkey(r)].append(i)
  for r in q["eligible"]:eligible_by_key[mapkey(r)].append(i)
  for r in z["commit"]:
   rk=mapkey(r);ident[rk].append(i);variants[rk].add(canon(rdict(r)))
   if local_products(z,r,0,101):realized_by_key[rk].append(i)
  ar=a["stage_effective_states"][i]
  expected={"stage":i,"tick":i,"token":q["token"],"input_changes_count":0,"age_releases":[],"gate":[],"status":"COMMIT","committed_map_keys":[mapkey(r) for r in z["commit"]],"offered_count_pure":len(q["offers"]),"eligible_count_pure":len(q["eligible"]),"material_changes":z["mat"],"control_changes":z["ctrl"],"p0_before":[r[st.P0] for r in q["pre"]],"p0_after":[r[st.P0] for r in z["Y"]],"controlled_map_participants":[{"actor":r.actor,"address":r.address,"kind":r.kind,"word":r.word,"writes":r.writes} for r in z["commit"] if r.actor==0 and r.address in (0,4) and any(k==(0,2) for k,v in r.writes)],"new_structural_identities_first_seen_here":sorted([k for k,v in ident.items() if v[0]==i],key=repr),"boundary_rows_digest":sha(json.dumps(z["Y"]).encode()),"boundary_history_digest":sha(json.dumps(z["Hn"]).encode())}
  for k,v in expected.items():eq(v,ar[k],f"A {i} {k}");A_fields+=1
 expected_rep={repr(k):{"key":k,"stages":v,"full_read_variants_count":len(variants[k])} for k,v in ident.items()}
 eq(expected_rep,a["structural_identity_repertoire"],"repertoire full")
 assert len(ident)==a["structural_identity_count"]==9 and len(offers_by_key)==10
 # Distinguish a new output-bound call identity from a new expression.
 expr_stages=collections.defaultdict(set);kind_stages=collections.defaultdict(set)
 for k,v in ident.items():
  expr_stages[k[:4]].update(v);kind_stages[k[:3]].update(v)
 assert len(expr_stages)==5 and len(kind_stages)==5
 assert sorted(set(min(v) for v in expr_stages.values()))==[0,1,2,4]
 expr_first=[{"expression_identity":k,"stages":sorted(v),"first_stage":min(v)} for k,v in expr_stages.items()]
 for n in [4,5]:eq(sorted([k for k,v in ident.items() if v[0]>n],key=repr),a[f"new_structural_identities_after_stage{n}"],"new suffix")
 zero_keys=[k for k in ident if k[2]=="ZERO0"];eq(zero_keys,a["zero0_control_identities"],"ZERO0 identities")
 assert len(zero_keys)==1;zero=zero_keys[0]
 assert offers_by_key[zero]==[4,5,6,7,8,9] and eligible_by_key[zero]==ident[zero]==[4,5] and realized_by_key[zero]==[4]
 # Actual P0 sequence and complete checkpoint comparisons; include cursor,
 # tape suffix, tick and credit, not only rows/H.
 pairs=[];eq_details=[]
 for i in range(11):
  for j in range(i+1,11):
   x,y=worlds[i],worlds[j]
   if x.base.rows!=y.base.rows or x.inner.history!=y.inner.history:continue
   pairs.append([i,j]);eq_details.append({"pair":[i,j],"rows_H_equal":True,"whole_checkpoint_equal":raw_bounds[i]==raw_bounds[j],"tick":[x.base.tick,y.base.tick],"cursor":[x.base.cursor,y.base.cursor],"remaining_tokens":[len(x.base.tape)-x.base.cursor,len(y.base.tape)-y.base.cursor],"credit":[x.base.credit,y.base.credit],"EOF":[x.base.cursor==len(x.base.tape),y.base.cursor==len(y.base.tape)]})
 eq(pairs,a["complete_rows_history_equal_boundary_pairs"],"projected pairs");assert not any(x["whole_checkpoint_equal"] for x in eq_details)
 p0seq=[[w.base.tick,[r[st.P0] for r in w.base.rows]] for w in worlds];eq(p0seq,a["summary"]["control_path_p0_sequence_boundaries"],"P0 sequence")
 assert [v[1][0] for v in p0seq]==[6,6,6,7,8,0,0,0,0,0,0]
 assert worlds[-1].base.cursor==len(worlds[-1].base.tape)
 # Explicit support ledger for ZERO0, separate existence, activation,
 # participation and realized write. After t5 only the field9 delta remains.
 zero_ledger=[]
 for i in range(4,10):
  z=base[i];q=z["q"];r=next(r for r in q["offers"] if mapkey(r)==zero)
  support=sorted(eff(r)&q["delta"].keys());cut=cut_locus(q,locus(r))
  zero_ledger.append({"stage":i,"offered":True,"effective_read_delta_support":[[k,*q["delta"][k]] for k in support],"eligible":r in q["eligible"],"committed":r in z["commit"],"actual_control_changes":local_products(z,r,0,9),"P0_before":q["pre"][0][2],"P0_after":z["Y"][0][2],"cut_P0":cut["Y"][0][2],"cut_rows_H_equal":(cut["Y"],cut["Hn"])==(z["Y"],z["Hn"])})
 assert zero_ledger[0]["cut_P0"]==8 and all(x["P0_after"]==0 for x in zero_ledger)
 # Closure of the actual two-state projection and target contribution at
 # each phase. No extra native step and no extension of archived tape.
 recurrent=[];old1=next(k for k in old if k[0]==1);old2=next(k for k in old if k[0]==2)
 new9=next(k for k in ident if k[0:2]==(0,0) and k[-1]==(((0,9),2),))
 for i in range(6,10):
  z=base[i];q=z["q"];cuts=[]
  for key in [old1,old2,new9]:
   alt=finish(q,{key})
   cuts.append({"key":key,"eligible_before":any(mapkey(r)==key for r in q["eligible"]),"target9_G":q["pre"][0][9],"target9_Y":z["Y"][0][9],"target9_cut":alt["Y"][0][9],"target12_Y":z["Y"][0][12],"target12_cut":alt["Y"][0][12],"rows_H_equal_after_cut":(alt["Y"],alt["Hn"])==(z["Y"],z["Hn"]),"composition_cost_delta":alt["requested_cost"]-z["requested_cost"]})
  recurrent.append({"stage":i,"field9_G":q["pre"][0][9],"field9_Y":z["Y"][0][9],"delta":[[k,*v] for k,v in sorted(q["delta"].items())],"word0":q["pre"][0][9:13],"lookups":z["lookups"],"committed":[mapkey(r) for r in z["commit"]],"old_new_single_cut":cuts})
 assert [x["field9_Y"] for x in recurrent]==[0,2,0,2]
 assert [x["old_new_single_cut"][0]["target9_cut"] for x in recurrent]==[2,2,2,2]
 assert [x["old_new_single_cut"][2]["target9_cut"] for x in recurrent]==[0,0,0,0]
 # Explicitly bounded counterfactuals from actual boundary4, continuing
 # only through the already archived 4..9 input indices; no native budget.
 # No claim that a removal arm is an autonomous natural trajectory.
 arms=[]
 for name,cut_stages in [("baseline",set()),("cut_ZERO0_once_t4",{4}),("cut_ZERO0_once_t5",{5}),("cut_ZERO0_sustained_t4_to_t9",set(range(4,10)))]:
  X=worlds[4].base.rows;H=worlds[4].inner.history;seen=set(k for k,stages in ident.items() if stages[0]<4)
  steps=[];states=[(X,H)]
  for i in range(4,10):
   q=prep(X,H,i,worlds[4].base.tape[i]);rm={mapkey(r) for r in q["eligible"] if r.actor==0 and r.address==4 and r.kind=="ZERO0"} if i in cut_stages else set()
   z=finish(q,rm);X,H=z["Y"],z["Hn"];states.append((X,H))
   ks={mapkey(r) for r in z["commit"]};new=sorted(ks-seen,key=repr);seen|=ks
   steps.append({"stage":i,"removed":sorted(rm,key=repr),"P0_after":X[0][2],"field9_after":X[0][9],"material_changes":z["mat"],"control_changes":z["ctrl"],"new_committed_identities":new,"committed":sorted(ks,key=repr),"rows_H_equal_actual":(X,H)==(worlds[i+1].base.rows,worlds[i+1].inner.history),"delta":[[k,*v] for k,v in sorted(q["delta"].items())],"ZERO0_effective_support":[[k,*q["delta"][k]] for r in q["offers"] if r.actor==0 and r.address==4 and r.kind=="ZERO0" for k in sorted(eff(r)&q["delta"].keys())],"projected_boundary_digest":boundary(X,H,i+1,worlds[4].base.tape,i+1,st.GRANT-z["requested_cost"])["world_digest"]})
  rpair=[[i+4,j+4] for i in range(len(states)) for j in range(i+1,len(states)) if states[i]==states[j]]
  arms.append({"arm":name,"steps":steps,"rows_H_equal_pairs":rpair})
 assert all(x["rows_H_equal_actual"] for x in arms[0]["steps"])
 # NCS structural novelty is not identical to output necessity, much less
 # source-mediated control renewal. This script verifies only the observed
 # finite negative, not a sufficient general NCS certificate.
 result={"audit":"AUD-1015--1018","audited_commit":"3baa6a0eb849022efe5dba623112753558fea8c8","decision":"LIMITED_ACCEPTANCE_FINITE_PROJECTED_RECURRENCE__NO_NATIVE_ADMISSION",
 "raw_files_verified":len(rd["files"]),"manifest_verified":manifest,"locked_files_verified":len(p["locked_files"]),"complete_original_boundaries_verified":11,"raw_event_fields_matched":raw_fields,"A_stage_fields_matched":A_fields,"native_transition_calls":0,"forbidden_entry_calls":forbidden,"physical_helper_calls":dict(helper_counts),
 "structural_offer_count":len(offers_by_key),"structural_committed_count":len(ident),"committed_expression_identity_count":len(expr_stages),"committed_locus_kind_count":len(kind_stages),"expression_first_seen":expr_first,"identity_ledger":[{"key":k,"offered":v,"eligible":eligible_by_key[k],"committed":ident[k],"material_or_control_value_change":realized_by_key[k]} for k,v in offers_by_key.items()],
 "rows_H_equal_pairs":pairs,"full_checkpoint_pair_differences":eq_details,"source_hash_classes":{"A_named_gzip_fields_actually_decompressed":True,"actual_boundary_gzip_sha256":[sha((RAW/f"boundary_{i:02}.json.gz").read_bytes()) for i in range(11)],"actual_event_gzip_sha256":[sha((RAW/f"event_{i:02}.json.gz").read_bytes()) for i in range(1,11)]},"P0_sequence":p0seq,"zero0_lifecycle_support_and_cut":zero_ledger,"recurrence_phase_specific_old_new_controls":recurrent,
 "bounded_zero0_removal_arms":arms,
 "scope":"Pure helper projection, comparison and explicitly local removal counterfactuals only within archived tape indices; no new native execution. Rows+H recurrence is not whole checkpoint equality. EOF prohibits a further step; TTL/age and future token/context bound periodicity.",
 "remaining_boundary":"A NCS flags are useful finite screening; counts and absence of a repeated pair do not prove productive mechanism identity or source-causal renewal. Keep two-phase production and control support distinct from durable recursive accumulation."}
finally:sys.setprofile(None)
assert not forbidden
(HERE/"jcc1b_native10_control_successor_independent_result.json").write_text(json.dumps(result,sort_keys=True,indent=1)+"\n")
print(json.dumps({k:v for k,v in result.items() if k in ("raw_event_fields_matched","A_stage_fields_matched","structural_offer_count","structural_committed_count","rows_H_equal_pairs","native_transition_calls")}|{"arms":[[r["arm"],[(s["stage"],s["P0_after"],s["field9_after"],s["rows_H_equal_actual"]) for s in r["steps"]],r["rows_H_equal_pairs"]] for r in arms]},sort_keys=True))
