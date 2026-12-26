#!/usr/bin/env python3
"""D-method audit: independent finite physical-helper projection and composition.
No native transition entry; no new authorization or claim. Only archived raw source.
"""
import collections,gzip,hashlib,json,pathlib,sys
HERE=pathlib.Path(__file__).resolve().parent
ROOT=HERE.parents[1]
RAW=ROOT/"artifacts/U1_R_UNIFIED/unified_history_v2/jcc1b_native10_run"
A=HERE/"jcc1b_next_widechar_design_result.json"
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
assert sha(A.read_bytes())=="4ab5822ee64332d00d0e27905fe906abde03ecd5a769d264f7ae503987dbf286"
assert sha((HERE/"jcc1b_next_widechar_design_analysis.py").read_bytes())=="38c259f89ae3e2e79f14f58ec5895a7feaa1257c9e11fd152e3435e560ad4e98"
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
def compare_to_A(z,ar):
 q=z["q"];inp=coords(q["before"],q["after_input"],9,57)
 converted=[[j,k-9,u,v] for j,k,u,v in inp]
 checks={"tick":q["t"],"token":q["token"],"status":"COMMIT","requested_cost":z["requested_cost"],"within_GRANT":True,
 "blocked_keys":sorted(z["blocked"]),"input_changes_count":len(inp),"input_changes_sample":converted[:8],
 "age_releases":q["releases"],"gate_events":len(q["gates"]),"offered_count":len(q["offers"]),"eligible_count":len(z["eligible"]),
 "committed_maps":[rdict(r) for r in z["commit"]],"material_changes":z["mat"],"control_changes":z["ctrl"],"delta_keys":sorted(q["delta"])}
 for k,v in checks.items():eq(ar[k],v,k)
 return len(checks)
def serialize_stage(z,i):
 q=z["q"]
 return {"stage":i,"tick":q["t"],"token":q["token"],"pre_rel_rows":q["pre"],"history_before":q["H"],"input_changes_absolute":coords(q["before"],q["after_input"],9,57),
 "age_releases":q["releases"],"gate_events":q["gates"],"age_changes":coords(q["after_input"],q["after_age"]),"gate_changes":coords(q["after_age"],q["pre"]),
 "offers":[rdict(r) for r in q["offers"]],"eligible":[rdict(r) for r in z["eligible"]],"committed":[rdict(r) for r in z["commit"]],
 "rejected":[rdict(r) for r in z["rejected"]],"blocked":[{"key":k,"reason":v} for k,v in sorted(z["blocked"].items())],
 "requested_cost":z["requested_cost"],"relation_material_changes":z["mat"],"relation_all_changes":z["all_changes"],"composition_lookups":z["lookups"],
 "history_cleared":z["cleared"],"history_retained":z["retained"]}
sys.setprofile(guard)
try:
 ep_bytes=gzip.decompress((RAW/"boundary_10.json.gz").read_bytes());ep=uh.restore_uh2(ep_bytes)
 assert sha(ep_bytes)=="c83874dd161d4fcb70e74d0b717b83fcd5aa5d4355d4a593ad15c98994472675" and ep.digest()=="c1d9a071179df9763dda5b753c4a6fcb495c5826981c6426acbcd231de9aee3f"
 X0,H0=ep.base.rows,ep.inner.history;t0=ep.base.tick
 assert t0==ep.base.cursor==len(ep.base.tape)==10 and ep.base.credit==12527
 tokens=[st.ABSENT,26126,26126,65]*2;ext=ep.base.tape+tuple(tokens)
 start=boundary(X0,H0,t0,ext,10,12527);ai=a["extension_experiment"]["new_identity_checkpoint"]
 eq(start["image"],ai["new_experiment_checkpoint_image"],"new full image")
 eq(start["world_digest"],ai["new_experiment_world_digest"],"new digest")
 eq(start["checkpoint_sha256"],ai["new_experiment_checkpoint_sha256"],"new checkpoint")
 assert start["world_digest"]!=ep.digest()
 eq(start["image"]["world"]["base"]["rows"],X0,"no rows edited");eq(start["image"]["world"]["history"],H0,"no history edited")
 arms={};boundaries={};checks=0
 for name,remove in [("baseline",frozenset()),("old_cut",old)]:
  X,H=X0,H0;zs=[];bs=[start]
  for i,tok in enumerate(tokens):
   z=finish(prep(X,H,t0+i,tok),remove)
   checks+=compare_to_A(z,a["pure_stage_results"][name+"_stages"][i])
   X,H=z["Y"],z["Hn"];b=boundary(X,H,t0+i+1,ext,11+i,st.GRANT-z["requested_cost"]);bs.append(b)
   if name=="baseline":
    ar=a["extension_experiment"]["predicted_boundary_summary"][i]
    for k in ("tick","cursor","credit","world_digest","checkpoint_sha256"):eq(b[k],ar[k],k)
   zs.append(z)
  arms[name]=zs;boundaries[name]=bs
 base=arms["baseline"];cut=arms["old_cut"]
 # Reproduce A's pre-input metric and compute corrected pre-relation metric.
 old_changes=[];new_changes=[];wrong_old=[];wrong_new=[];differences=[];seen=set(prior_offered)
 for i,z in enumerate(base):
  for r in z["commit"]:
   k=mapkey(r);bad=outputs(z,r,z["q"]["before"]);good=outputs(z,r,z["q"]["pre"])
   item={"stage":i,"map":rdict(r),"realized_material":good,"pre_input_metric":bad,"previously_offered_in_actual_archive":k in prior_offered}
   if bad!=good:differences.append(item)
   if k in old:
    if good:old_changes.append(item)
    if bad:wrong_old.append(item)
   elif k not in prior_committed:
    if good:new_changes.append(item)
    if bad:wrong_new.append(item)
  seen.update(mapkey(r) for r in z["q"]["offers"])
 eq(len(wrong_new),a["pure_stage_results"]["new_relation_realized_count"],"reproduce wrong attribution metric")
 # Sustained old suppression vs matched baseline single-stage old removal.
 matched=[]
 for i,z in enumerate(base):
  alt=finish(z["q"],old)
  matched.append({"stage":i,"eligible_old_count":sum(mapkey(r) in old for r in z["q"]["eligible"]),
   "rows_diff":len(coords(z["Y"],alt["Y"])),"material_diff":coords(z["Y"],alt["Y"],9,101),
   "history_diff":len(coords(z["Hn"],alt["Hn"])),"alt_requested_cost":alt["requested_cost"],
   "sustained_cut_material_diff":len(coords(z["Y"],cut[i]["Y"],9,101))})
 # Reader edge audit: actual-get coordinate overlap, value continuity through next
 # physical phase, reader-local relation material realization, single reader cut.
 edges=[]
 for i in range(1,len(base)):
  pre,cur=base[i-1],base[i];changed={(j,k):v for j,k,_,v in pre["mat"]}
  if not changed or not cur["mat"]:continue
  for r in cur["commit"]:
   gets=cur["q"]["gets"][mapkey(r)];overlap=sorted(changed.keys()&gets.keys())
   if not overlap:continue
   preserved=[k for k in overlap if gets[k]==changed[k] and cur["q"]["pre"][k[0]][k[1]]==changed[k]]
   local=outputs(cur,r,cur["q"]["pre"]);alt=finish(cur["q"],{mapkey(r)})
   lost=[list((j,k)) for j,k,_,v in local if alt["Y"][j][k]!=v]
   edges.append({"from_stage":i-1,"to_stage":i,"reader":rdict(r),"overlap":[{"coord":k,"prior_product_value":changed[k],"actual_get_value":gets[k],"value_preserved":k in preserved} for k in overlap],
      "reader_local_material_realized":local,"single_reader_cut_lost_material_fields":lost,"strict_value_preserved_reader_local":bool(preserved and local),"strict_value_preserved_reader_local_necessary":bool(preserved and lost)})
 # Check for delayed actual-get edges as well: source product must retain its
 # value at every intervening actual modeled physical and relationship phase.
 delayed=[]
 for i,z in enumerate(base):
  for j,k,oldval,v in z["mat"]:
   for n in range(i+1,len(base)):
    cur=base[n]
    continuous=True
    for z2 in base[i+1:n+1]:
     q2=z2["q"]
     if any(q2[phase][j][k]!=v for phase in ("before","after_input","after_age","pre")):continuous=False
     if z2 is not cur and z2["Y"][j][k]!=v:continuous=False
    for r in cur["commit"]:
     if (j,k) not in cur["q"]["gets"][mapkey(r)]:continue
     local=outputs(cur,r,cur["q"]["pre"])
     if not local:continue
     alt=finish(cur["q"],{mapkey(r)})
     delayed.append({"source_stage":i,"target_stage":n,"coord":[j,k],"produced_value":v,
       "get_value":cur["q"]["gets"][mapkey(r)][j,k],"uninterrupted_value":continuous,
       "reader":rdict(r),"reader_local_material_realized":local,
       "single_reader_cut_lost_output_fields":[[a,b] for a,b,_,val in local if alt["Y"][a][b]!=val]})
 # Matched same-phase single new-relation cuts, and joint cuts of the four
 # corrected productive records; inspect actual word source across INPUT.
 new_cuts=[]
 for i,z in enumerate(base):
  q=z["q"]
  productive=[r for r in z["commit"] if mapkey(r) not in prior_committed and outputs(z,r,q["pre"])]
  if not productive:continue
  joint=finish(q,{mapkey(r) for r in productive})
  for r in productive:
   alt=finish(q,{mapkey(r)})
   j,f=r.actor,9+r.address
   local=outputs(z,r,q["pre"])
   new_cuts.append({"stage":i,"actor":r.actor,"address":r.address,"word_before_input":q["before"][j][f:f+4],
     "word_after_input":q["after_input"][j][f:f+4],"word_pre_rel":q["pre"][j][f:f+4],
     "relation_layer_output":local,"single_cut_material_diff":coords(z["Y"],alt["Y"],9,101),
     "single_cut_lost_output_fields":[[a,b] for a,b,_,v in local if alt["Y"][a][b]!=v],
     "joint_cut_material_diff":coords(z["Y"],joint["Y"],9,101)})
 # Additional direct formation identity classification: no earlier offered (not merely committed)
 offered_seen=set(prior_offered);formed=[]
 for i,z in enumerate(base):
  for r in z["commit"]:
   if mapkey(r) not in offered_seen and outputs(z,r,z["q"]["pre"]):
    formed.append({"stage":i,"map":rdict(r),"realized_material":outputs(z,r,z["q"]["pre"]),"source":"first observed map identity relative to archived offered and earlier design stages, not natural origin"})
  offered_seen.update(mapkey(r) for r in z["q"]["offers"])
finally:sys.setprofile(None)
assert not forbidden
out={"audit":"AUD-997--1002","audited_commit":"0ee99d0fcdd7998c7a1e078564a805b96a89465c",
 "decision":"LIMITED_ACCEPTANCE_PURE_TRAJECTORY__CORRECT_ATTRIBUTION_AND_CAUSAL_CLAIMS__NO_NATIVE_ADMISSION",
 "native_transition_calls":0,"forbidden_entry_calls":forbidden,"physical_helper_calls":dict(helper_counts),
 "locked_files_matched":len(p["locked_files"]),"actual_raw_files_verified":len(rd["files"]),"actual_manifest_matched":manifest,
 "independently_matched_stages":16,"stage_field_checks":checks,"full_baseline_boundaries_matched":9,"complete_boundary_chains":boundaries,
 "independent_stage_records":{name:[serialize_stage(z,i) for i,z in enumerate(zs)] for name,zs in arms.items()},
 "blocked_stage_counts":{name:[len(z["blocked"]) for z in zs] for name,zs in arms.items()},
 "rejected_relation_counts":{name:[len(z["rejected"]) for z in zs] for name,zs in arms.items()},
 "baseline_distinct_rows_H_poststates":len({(z["Y"],z["Hn"]) for z in base}),"baseline_distinct_rows_H_including_start":len({(X0,H0)}|{(z["Y"],z["Hn"]) for z in base}),
 "baseline_material_change_stages":[i for i,z in enumerate(base) if z["mat"]],
 "baseline_local_material_changes_total":sum(len(z["mat"]) for z in base),
 "correct_old_realized_records":old_changes,"A_pre_input_old_realized_records":wrong_old,
 "correct_new_realized_records":new_changes,"A_pre_input_new_realized_records":wrong_new,
 "attribution_differences":differences,"same_preimage_old_exact_cuts":matched,
 "reader_edge_value_and_local_output":edges,"first_observed_productive_map_identities":formed,"same_preimage_new_relation_cuts":new_cuts,"all_window_product_reader_involving_local_output":delayed,
 "scope":"Pure helper projection only; no new native transitions, no new natural history, no admission or user authorization."}
details=canon(out)+b"\n"
compressed=gzip.compress(details,mtime=0)
(HERE/"jcc1b_next_widechar_independent_details.json.gz").write_bytes(compressed)
summary={k:v for k,v in out.items() if k not in ("complete_boundary_chains","independent_stage_records")}
summary["details_raw_sha256"]=sha(details);summary["details_gzip_sha256"]=sha(compressed)
summary["strict_value_preserved_reader_local_count"]=sum(x["strict_value_preserved_reader_local"] for x in edges)
summary["strict_value_preserved_reader_local_necessary_count"]=sum(x["strict_value_preserved_reader_local_necessary"] for x in edges)
summary["all_window_uninterrupted_value_reader_local_count"]=sum(x["uninterrupted_value"] for x in delayed)
summary["all_window_uninterrupted_value_reader_local_necessary_count"]=sum(x["uninterrupted_value"] and bool(x["single_reader_cut_lost_output_fields"]) for x in delayed)
summary["boundary_summary"]={name:[{k:v for k,v in b.items() if k!="image"} for b in bs] for name,bs in boundaries.items()}
(HERE/"jcc1b_next_widechar_independent_result.json").write_text(json.dumps(summary,sort_keys=True,indent=1)+"\n")
print(json.dumps({"stages":summary["independently_matched_stages"],"checks":summary["stage_field_checks"],"native":0,"old_realized":len(old_changes),"new_realized":len(new_changes),"strict_reader":summary["strict_value_preserved_reader_local_count"],"details_sha256":summary["details_raw_sha256"]},sort_keys=True))
