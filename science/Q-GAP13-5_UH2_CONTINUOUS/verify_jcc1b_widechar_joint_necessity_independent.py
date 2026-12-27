#!/usr/bin/env python3
"""D-method group-necessity audit: inherits independent frozen projection from AUD-997--1006.
No native transition entry; no new authorization or claim. Only archived raw source.
"""
import collections,gzip,hashlib,itertools,json,pathlib,sys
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
assert sha(A.read_bytes())=="c9ed98db80bd236d0281d4261add2b83ac08186c4d766f16ebd84e954660dc34"
assert sha((HERE/"jcc1b_next_widechar_design_analysis.py").read_bytes())=="64f4c57433dfb4f0e043c302d70a53238b79be8a665b79f977abc411aa95e6f8"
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

# Pinned previous D evidence must not be silently relabeled by a new A result.
old_details=HERE/"jcc1b_next_widechar_independent_details.json.gz"
assert sha(old_details.read_bytes())=="45dcb2dc98032329c5713a9d15580c6e689353426ea094b90f2f10ed095b07b2"
old_raw=gzip.decompress(old_details.read_bytes())
assert sha(old_raw)=="65b605fcee45fb65ef7f29abc5a17582756528ff713d01cb6179baeb644aaf8d"
archive=json.loads(old_raw)

def compare_stage(z,ar):
 q=z["q"];inp=coords(q["before"],q["after_input"],9,57)
 getvals={repr(mapkey(r)):[[k,v] for k,v in q["gets"][mapkey(r)].items()] for r in z["commit"]}
 real={repr(mapkey(r)):[{"coord":[j,k],"pre_G":u,"post_Y":v} for j,k,u,v in outputs(z,r,q["pre"])] for r in z["commit"]}
 expected={"tick":q["t"],"token":q["token"],"status":"COMMIT","requested_cost":z["requested_cost"],
    "raw_total_before_comp":q["base"]+612+276+q["compare"],"within_GRANT":True,
    "blocked_keys":sorted(z["blocked"]),"blocked_key_count":len(z["blocked"]),"rejected_relation_count":len(z["rejected"]),
    "input_changes_count":len(inp),"input_changes_sample":[[j,k-9,u,v] for j,k,u,v in inp][:8],
    "age_releases":q["releases"],"gate_event_count":len(q["gates"]),"offered_count":len(q["offers"]),
    "eligible_count":len(z["eligible"]),"eligible_all_count":len(q["eligible"]),
    "committed_maps":[rdict(r) for r in z["commit"]],"material_changes_vs_post_physical_G":z["mat"],
    "control_changes_vs_post_physical_G":z["ctrl"],
    "material_changes_vs_pre_physical_X_NOT_ATTRIBUTION":coords(q["before"],z["Y"],9,101),
    "delta_keys":sorted(q["delta"]),"read_values":getvals,"reads_coords":{k:[x[0] for x in v] for k,v in getvals.items()},
    "writes_props":{repr(mapkey(r)):r.writes for r in z["commit"]},"realized_by_map":real}
 eq(set_safe(ar),set_safe(expected),"field coverage")
 for k,v in expected.items():eq(v,ar[k],k)
 return len(expected)

def set_safe(d):return sorted(d)
def record(i,r,z):return {"stage":i,"map_key":mapkey(r),"realized_material":[{"coord":[j,k],"pre_G":u,"post_Y":v} for j,k,u,v in outputs(z,r,z["q"]["pre"])]}
def reader_output_losses(z,r,alt):
 return [[j,k,u,v,alt["Y"][j][k]] for j,k,u,v in outputs(z,r,z["q"]["pre"]) if alt["Y"][j][k]!=v]

def retained_to_get(stages,source,target,coord,value):
 j,k=coord
 for n in range(source+1,target+1):
  z=stages[n];q=z["q"]
  if any(q[phase][j][k]!=value for phase in ("before","after_input","after_age","pre")):return False
  # The consumer may overwrite its input at commit; retention ends at GET.
  if n<target and z["Y"][j][k]!=value:return False
 return True

def retained_including_target_write(stages,source,target,coord,value):
 j,k=coord
 return retained_to_get(stages,source,target,coord,value) and stages[target]["Y"][j][k]==value

sys.setprofile(guard)
try:
 ep_bytes=gzip.decompress((RAW/"boundary_10.json.gz").read_bytes());ep=uh.restore_uh2(ep_bytes)
 assert sha(ep_bytes)=="c83874dd161d4fcb70e74d0b717b83fcd5aa5d4355d4a593ad15c98994472675"
 assert ep.digest()=="c1d9a071179df9763dda5b753c4a6fcb495c5826981c6426acbcd231de9aee3f"
 X0,H0=ep.base.rows,ep.inner.history;t0=ep.base.tick
 assert t0==ep.base.cursor==len(ep.base.tape)==10 and ep.base.credit==12527
 tokens=[st.ABSENT,26126,26126,65]*2;ext=ep.base.tape+tuple(tokens)
 eq(tokens,a["extension_experiment"]["tokens"],"tokens")
 initial=boundary(X0,H0,t0,ext,10,12527);ai=a["extension_experiment"]["new_identity_checkpoint"]
 for k in ("world_digest","checkpoint_sha256","tick","cursor","credit"):eq(initial[k],ai[k],k)
 eq(initial["image"],ai["checkpoint_image"],"initial complete image")
 arms={};checks=0;archive_boundaries=0;A_boundary_count=1
 for name,remove in (("baseline",set()),("old_cut",old)):
  stages=[];X,H=X0,H0;bs=[initial]
  for i,tok in enumerate(tokens):
   z=finish(prep(X,H,t0+i,tok),remove);stages.append(z)
   checks+=compare_stage(z,a["phase_results"][name+"_stages"][i])
   X,H=z["Y"],z["Hn"];b=boundary(X,H,t0+i+1,ext,11+i,st.GRANT-z["requested_cost"]);bs.append(b)
   if name=="baseline":
    ab=a["extension_experiment"]["predicted_boundaries"][i]
    for k in ("world_digest","checkpoint_sha256","tick","cursor","credit"):eq(b[k],ab[k],k)
    A_boundary_count+=1
  for x,y in zip(bs,archive["complete_boundary_chains"][name]):eq(x,y,"previous D complete boundary");archive_boundaries+=1
  arms[name]=stages
 base=arms["baseline"];cut=arms["old_cut"];att=a["corrected_production_attribution"];ca=a["consumer_and_causal_tests"]
 blocked=[len(z["blocked"]) for z in base];reject=[len(z["rejected"]) for z in base]
 eq(blocked,a["phase_results"]["blocked_keys_counts_baseline"],"blocked");eq(reject,a["phase_results"]["rejected_relation_counts_baseline"],"rejected")
 eq(sum(blocked),a["phase_results"]["blocked_keys_total_baseline"],"blocked sum");eq(sum(reject),a["phase_results"]["rejected_relation_total_baseline"],"rejected sum")
 old_real=[];new_real=[];source_words=[];all_products=[];seen=set(prior_offered)
 for i,z in enumerate(base):
  q=z["q"]
  for r in z["commit"]:
   k=mapkey(r);local=outputs(z,r,q["pre"])
   if not local:continue
   all_products.extend((i,r,(j,k),v) for j,k,u,v in local)
   if k in old:old_real.append(record(i,r,z))
   elif k not in prior_committed:
    new_real.append(record(i,r,z));f=9+r.address
    source_words.append({"stage":i,"actor":r.actor,"address":r.address,"first_offered":k not in seen,"before_input":q["before"][r.actor][f:f+4],"after_input":q["after_input"][r.actor][f:f+4],"pre_rel":q["pre"][r.actor][f:f+4]})
  seen.update(mapkey(r) for r in q["offers"])
 eq(old_real,att["old_exact_realized_records"],"old full records");eq(new_real,att["new_relation_realized_records"],"new full records")
 assert len(old_real)==att["old_exact_realized_count"]==4 and len(new_real)==att["new_relation_realized_count"]==4
 assert all(q["first_offered"] and q["before_input"]!=q["after_input"]==q["pre_rel"] for q in source_words)
 local_cuts=[];material=[];history=[];none=[];sustained=[]
 for i,z in enumerate(base):
  alt=finish(z["q"],old)
  if alt["mat"]!=z["mat"]:material.append(i)
  elif alt["Y"]==z["Y"] and alt["Hn"]!=z["Hn"]:history.append(i)
  elif alt["Y"]==z["Y"] and alt["Hn"]==z["Hn"]:none.append(i)
  if (z["Y"],z["Hn"])!=(cut[i]["Y"],cut[i]["Hn"]):sustained.append(i)
  expected={"stage":i,"token":z["q"]["token"],"rows_equal_baseline":alt["Y"]==z["Y"],"history_equal_baseline":alt["Hn"]==z["Hn"],"base_material_changes_vs_G":z["mat"],"cut_material_changes_vs_G":alt["mat"],"baseline_realized_material_total":sum(len(outputs(z,r,z["q"]["pre"])) for r in z["commit"]),"cut_realized_material_total":sum(len(outputs(alt,r,z["q"]["pre"])) for r in alt["commit"]),"material_result_differs":alt["mat"]!=z["mat"],"state_or_history_differs":(alt["Y"],alt["Hn"])!=(z["Y"],z["Hn"]),"cut_status":"COMMIT","base_status":"COMMIT"}
  eq(expected,ca["local_same_preimage_old_identity_cut"][i],"local old cut")
  local_cuts.append(expected)
 for value,k in [(material,"local_cut_material_diff_stages"),(history,"local_cut_history_only_diff_stages"),(none,"local_cut_no_state_diff_stages"),(sustained,"sustained_from_start_old_cut_state_diff_stages")]:eq(value,ca[k],k)
 # All actual GET candidates, not a stage-level coincidence. Count distinct
 # producer records, then retain exact source/reader identities for comparison.
 adj=[];candidates=[]
 for i,producer,c,v in all_products:
  for n in range(i+1,len(base)):
   z=base[n];q=z["q"]
   for r in z["commit"]:
    got=q["gets"][mapkey(r)].get(c);local=outputs(z,r,q["pre"])
    if got is None:continue
    retained=retained_to_get(base,i,n,c,v)
    retained_A=retained_including_target_write(base,i,n,c,v)
    if n==i+1:
     adj.append({"product_stage":i,"reader_stage":n,"product_coord":c,"product_value":v,"reader_actual_get_value":got,"value_identity_immediate":got==v,"value_retained_through_phases_to_reader":retained,"reader_own_realized_material_count":len(local),"reader_own_material_realized":bool(local),"adjacent_strict_chain_candidate":bool(got==v and retained and local)})
    if not local:continue
    alt=finish(q,{mapkey(r)});lost=reader_output_losses(z,r,alt)
    candidates.append({"product_stage":i,"reader_stage":n,"producer":mapkey(producer),"reader":mapkey(r),"product_coord":c,"product_value":v,"reader_actual_get_value":got,"value_retained_to_GET":retained,"retained_including_post_reader_Y":retained_A,"reader_local_material":local,"single_cut_lost_output_values":lost,"cut_material_result_changed":z["mat"]!=alt["mat"],"reader_output_necessary":bool(lost),"strict_product_value_reader_output_necessary":bool(got==v and retained and lost)})
 eq(adj,ca["adjacent_edges"],"adjacent edges finite window")
 assert len(candidates)==ca["all_candidate_count"]==5
 # Confirm per-candidate L(r) exactly, not just totals, and separate
 # intermediate end-of-stage retention from reader pre-read retention.
 candidate_checks=0
 for c,b in zip(candidates,ca["all_product_before_read_candidates"]):
  for k in ("product_stage","reader_stage","producer","reader","product_coord","product_value","reader_actual_get_value"):eq(c[k],b[k],k);candidate_checks+=1
  i,n=c["product_stage"],c["reader_stage"];j,f=c["product_coord"];v=c["product_value"]
  z=base[n];r=next(r for r in z["commit"] if mapkey(r)==c["reader"]);alt=finish(z["q"],{mapkey(r)})
  intermediate=all(retained_to_get(base,i,m,(j,f),v) and base[m]["Y"][j][f]==v for m in range(i+1,n))
  reader_pre=all(z["q"][p][j][f]==v for p in ("after_input","after_age","pre"))
  expected={"status":"COMMIT","baseline_reader_realized_count":len(c["reader_local_material"]),"cut_reader_realized_count":0,"baseline_material_changes":z["mat"],"cut_material_changes":alt["mat"],"material_result_changed":z["mat"]!=alt["mat"],"reader_target_product_value_necessity_set_L":[{"coord":[a,b],"baseline_reader_product_value":v,"cut_value":w} for a,b,u,v,w in c["single_cut_lost_output_values"]],"reader_target_product_value_necessary":c["reader_output_necessary"],"reader_specific_realization_lost":True,"reader_specific_identity_change_is_not_necessity":True,"complete_state_changed":(z["Y"],z["Hn"])!=(alt["Y"],alt["Hn"])}
  for k,v in expected.items():eq(v,b["reader_single_cut_test"][k],k);candidate_checks+=1
  flags={"value_identity":c["reader_actual_get_value"]==c["product_value"],"intermediate_stages_all_phases_and_boundaries_equal":intermediate,"reader_stage_pre_read_phases_equal_excluding_post_reader_Y":reader_pre,"reader_own_realized_material_count":len(c["reader_local_material"]),"candidate_product_before_read_with_own_reader_change":True,"strict_sustained_value_identity_chain_candidate":c["value_retained_to_GET"] and c["reader_actual_get_value"]==c["product_value"],"reader_single_cut_necessary_product_value":c["reader_output_necessary"],"reader_single_cut_necessary":c["reader_output_necessary"],"complete_strict_chain":c["strict_product_value_reader_output_necessary"]}
  for k,v in flags.items():eq(v,b[k],k);candidate_checks+=1
 assert sum(c["reader_output_necessary"] for c in candidates)==ca["all_candidates_product_value_single_cut_necessary_count"]==3
 assert sum(c["value_retained_to_GET"] and c["reader_actual_get_value"]==c["product_value"] for c in candidates)==0
 assert sum(c["strict_product_value_reader_output_necessary"] for c in candidates)==ca["all_candidates_necessary_complete_chain_count"]==0
 # Exhaustively reproduce the A candidate-reader group cut lattice; check
 # inclusion-minimal loss separately for each target product.
 by_stage=collections.defaultdict(set)
 for c in candidates:by_stage[c["reader_stage"]].add(c["reader"])
 group_results=[];group_tests=0;group_fields=0
 for i,reader_keys in sorted(by_stage.items()):
  z=base[i];keys=sorted(reader_keys,key=repr);rr={mapkey(r):r for r in z["commit"]};targets={(a,b):v for k in keys for a,b,u,v in outputs(z,rr[k],z["q"]["pre"])}
  outcomes=[];loss_sets={};per_target=collections.defaultdict(list)
  for n in range(1,len(keys)+1):
   for inds in itertools.combinations(range(len(keys)),n):
    alt=finish(z["q"],{keys[k] for k in inds})
    L=[{"coord":c,"baseline_group_product_value":v,"cut_value":alt["Y"][c[0]][c[1]]} for c,v in sorted(targets.items()) if alt["Y"][c[0]][c[1]]!=v]
    outcomes.append({"reader_indices":inds,"keys":[keys[k] for k in inds],"group_product_necessity_set_L":L,"material_result_changed":bool(L),"cut_material_changes":alt["mat"],"status":"COMMIT"})
    if L:
     loss_sets[frozenset(inds)]=L
     for l in L:per_target[tuple(l["coord"])].append(frozenset(inds))
  minimal=[{"reader_keys_idx":x["reader_indices"],"keys":x["keys"],"group_product_necessity_set_L":x["group_product_necessity_set_L"],"cut_material_changes":x["cut_material_changes"]} for x in outcomes if x["material_result_changed"] and not any(k < frozenset(x["reader_indices"]) for k in loss_sets)]
  expected={"stage":i,"reader_count":len(keys),"reader_keys":keys,"baseline_material_changes":z["mat"],"subset_tests":outcomes,"minimal_material_helping_sets":minimal,"single_necessary_keys":[x["keys"] for x in outcomes if len(x["reader_indices"])==1 and x["material_result_changed"]],"has_joint_only_helpful_pair_or_group":any(len(x["reader_keys_idx"])>1 for x in minimal)}
  found=next(g for g in ca["joint_reader_minimal_cut_groups"] if g["stage"]==i)
  for k,v in expected.items():eq(v,found[k],f"group {i} {k}");group_fields+=1
  group_tests+=len(outcomes)
  group_results.append({"stage":i,"reader_keys":keys,"subsets":outcomes,"per_target_minimal_loss_sets":[{"coord":k,"baseline_value":targets[k],"minimal_sets":[sorted(x) for x in vs if not any(y<x for y in vs)]} for k,vs in sorted(per_target.items())]})
 assert group_tests==5 and len(group_results)==3
 # Expand the stage 7 analysis to ALL 12 eligible relations, not just the
 # two candidate readers. Pure composition calls with fixed G/H; NOT native.
 s7=base[7];q=s7["q"];target=(1,9);v=s7["Y"][1][9]
 eligible=sorted(q["eligible"],key=lambda r:repr(mapkey(r)));assert len(eligible)==12
 eligible_keys=[mapkey(r) for r in eligible]
 r7=[r for r in s7["commit"] if r.actor==1 and r.address in (20,36) and outputs(s7,r,q["pre"])]
 cut_pair=frozenset(eligible_keys.index(mapkey(r)) for r in r7);assert len(cut_pair)==2
 sweep=[];lost_masks=[];invalid=collections.Counter()
 for mask in range(1<<len(eligible)):
  inds=[j for j in range(len(eligible)) if mask>>j&1]
  try:alt=finish(q,{eligible_keys[j] for j in inds})
  except AssertionError as exc:
   # Outside independent COMMIT projection: do not infer a loss.
   invalid[str(exc) or "Q_REJECT_or_other_assertion"]+=1
   sweep.append([mask,None,None]);continue
  val=alt["Y"][1][9];sweep.append([mask,val,alt["requested_cost"]])
  if val!=v:lost_masks.append(mask)
 # All subsets were legal and affordable in this finite scope (assert below or
 # report excluded). Use strict inclusion rather than a size-only criterion.
 ordered=sorted(lost_masks,key=lambda m:(m.bit_count(),m));mins=[]
 for mask in ordered:
  if not any(mask & m==m for m in mins):mins.append(mask)
 actual_pair_mask=sum(1<<j for j in cut_pair)
 assert actual_pair_mask in mins
 # Exact Boolean identity, not merely a count or an inclusion-minimal witness.
 assert not invalid
 assert all((x[1]!=v)==((x[0]&actual_pair_mask)==actual_pair_mask) for x in sweep)
 sweep_raw=canon(sweep)
 sweep_gzip=gzip.compress(sweep_raw,mtime=0)
 (HERE/"jcc1b_stage7_all_eligible_cut_sweep.json.gz").write_bytes(sweep_gzip)
 expanded={"stage":7,"target":target,"baseline_value":v,"eligible_relation_keys":eligible_keys,"pair_indices":sorted(cut_pair),"tested_subsets":len(sweep),"COMMIT_subsets":len(sweep)-sum(invalid.values()),"outside_projection":dict(invalid),"output_loss_subsets":len(lost_masks),"output_preserving_subsets":len(sweep)-sum(invalid.values())-len(lost_masks),"inclusion_minimal_loss_masks":mins,"minimum_cut_cardinality_in_COMMIT_domain":min(m.bit_count() for m in mins),"minimal_groups":[{"mask":m,"keys":[eligible_keys[j] for j in range(len(eligible)) if m>>j&1]} for m in mins],"sweep_sha256":sha(sweep_raw),"sweep_gzip_sha256":sha(sweep_gzip),"loss_iff_pair_both_removed":True}
 # The target value itself is read by WRITE for old-value bookkeeping and
 # potential dormant recovery. Is it causally needed for its proposed value
 # in this exact LIVE preimage? Legal matched G variations, no new machine
 # transitions and no claim these modified rows are reachable history.
 target_value_probes=[]
 active=tuple(j for j,r in enumerate(q["before"]) if r[1] in (2,3));occ=tuple(j for j,r in enumerate(q["before"]) if r[1])
 for x in (0,1,2):
  G=[list(r) for r in q["pre"]];G[1][9]=x;G=tuple(map(tuple,G))
  assert st.legal(G,q["t"])
  probes=[]
  for r in r7:
   tr={};rr=rel.derive(G,r.actor,r.address,q["t"],occ,active,audit=tr);assert rr is not None
   gets=dict(tr["consumed"]);assert gets[target]==x
   probes.append({"actor":r.actor,"address":r.address,"GET_target_value":gets[target],"proposal_same_as_original":mapkey(rr)==mapkey(r),"writes":rr.writes})
  target_value_probes.append({"G_target":x,"legal_G":True,"reader_results":probes})
 assert all(p["proposal_same_as_original"] for x in target_value_probes for p in x["reader_results"])
 # Reconstruct the five source-to-reader value histories to expose the first
 # actual observed phase mismatch rather than merely zero final counts.
 histories=[]
 for c in candidates:
  i,n=c["product_stage"],c["reader_stage"];j,f=c["product_coord"]
  phases=[]
  for m in range(i+1,n+1):
   z=base[m];q=z["q"];phases.append({"stage":m,**{p:q[p][j][f] for p in ("before","after_input","after_age","pre")},"after_commit":z["Y"][j][f]})
  histories.append({"source":i,"reader_stage":n,"coord":[j,f],"source_value":c["product_value"],"GET":c["reader_actual_get_value"],"phases":phases})
 # Logical illustration (not a machine trajectory): union-of-target minimality
 # cannot substitute for per-target minimality when multiple targets exist.
 example={frozenset([0]):{"P"},frozenset([1]):set(),frozenset([0,1]):{"P","Q"}}
 union_min=[sorted(k) for k,vs in example.items() if vs and not any(l<k and w for l,w in example.items())]
 Q_min=[sorted(k) for k,vs in example.items() if "Q" in vs and not any(l<k and "Q" in w for l,w in example.items())]
 assert union_min==[[0]] and Q_min==[[0,1]]
finally:sys.setprofile(None)
assert not forbidden
result={"audit":"AUD-1007--1010","audited_commit":"31d370fd08501e7e26a58661b42b6fab71d70823","decision":"ACCEPT_FINITE_NECESSITY_CORRECTION__NO_NATIVE_ADMISSION","scope":"independent finite helper projection and explicit counterfactual composition/derive only; not new machine history",
 "A_stage_fields_matched":checks,"A_stages_matched":16,"A_boundary_summaries_matched":A_boundary_count,"prior_D_full_boundaries_recomputed":archive_boundaries,"locked_files_matched":len(p["locked_files"]),"actual_raw_files_verified":len(rd["files"]),"manifest_verified":manifest,
 "native_transition_calls":0,"forbidden_entry_calls":forbidden,"physical_helper_calls":dict(helper_counts),
 "blocked_keys":blocked,"rejected_relations":reject,"old_realized":old_real,"new_realized":new_real,"new_relation_word_source":source_words,
 "local_old_material_diff_stages":material,"local_old_history_only_stages":history,"local_old_no_diff_stages":none,"sustained_old_cut_diff_stages":sustained,
 "adjacent_edges":adj,"all_candidates":candidates,"candidate_fields_matched":candidate_checks,"reader_output_necessity_count":sum(x["reader_output_necessary"] for x in candidates),
 "strict_value_preserved_candidate_count":sum(x["value_retained_to_GET"] for x in candidates),"strict_necessary_output_chain_count":sum(x["strict_product_value_reader_output_necessary"] for x in candidates),
 "A_group_fields_matched":group_fields,"A_group_subsets_matched":group_tests,"candidate_reader_group_results":group_results,"expanded_stage7_composition_sweep":expanded,"target_value_local_derive_probes":target_value_probes,"product_value_histories":histories,
 "group_minimality_logic_fixture":{"scope":"logical only, not machine evidence","union_minimal":union_min,"Q_target_minimal":Q_min},
 "remaining_boundary":"Group cut necessity is output dependence on relation inclusion, not on the prior product value, which is unretained here. Group enumeration must be per target; general positive claim needs target-source value control and legal reachable preimage. The G value probes are local legal counterfactuals, not transitions or reachable history."}
(HERE/"jcc1b_widechar_joint_necessity_independent_result.json").write_text(json.dumps(result,sort_keys=True,indent=1)+"\n")
print(json.dumps({k:v for k,v in result.items() if k in ("A_stage_fields_matched","A_group_subsets_matched","candidate_fields_matched","reader_output_necessity_count","strict_necessary_output_chain_count","native_transition_calls")}|{"sweep":{k:v for k,v in expanded.items() if k not in ("eligible_relation_keys","minimal_groups")}},sort_keys=True))
