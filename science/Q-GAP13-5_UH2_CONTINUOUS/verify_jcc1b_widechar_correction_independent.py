#!/usr/bin/env python3
"""D-method correction audit: inherits the independently implemented frozen projection from AUD-997--1002.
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
assert sha(A.read_bytes())=="5e5011c5243305be34d11ce060b1efa071370a1389661ad880fb9f83462c7cf0"
assert sha((HERE/"jcc1b_next_widechar_design_analysis.py").read_bytes())=="c7afa5c5c9459d482bbc0f6abde55cdde950184211d28612b45e1b33573cb8ef"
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
     adj.append({"product_stage":i,"reader_stage":n,"product_coord":c,"product_value":v,"reader_actual_get_value":got,"value_identity_immediate":got==v,"value_retained_through_phases_to_reader":retained_A,"reader_own_realized_material_count":len(local),"reader_own_material_realized":bool(local),"adjacent_strict_chain_candidate":bool(got==v and retained_A and local)})
    if not local:continue
    alt=finish(q,{mapkey(r)});lost=reader_output_losses(z,r,alt)
    candidates.append({"product_stage":i,"reader_stage":n,"producer":mapkey(producer),"reader":mapkey(r),"product_coord":c,"product_value":v,"reader_actual_get_value":got,"value_retained_to_GET":retained,"retained_including_post_reader_Y":retained_A,"reader_local_material":local,"single_cut_lost_output_values":lost,"cut_material_result_changed":z["mat"]!=alt["mat"],"reader_output_necessary":bool(lost),"strict_product_value_reader_output_necessary":bool(got==v and retained and lost)})
 eq(adj,ca["adjacent_edges"],"adjacent edges finite window")
 assert len(candidates)==ca["all_candidate_count"]==5
 counterexamples=[]
 for c,b in zip(candidates,ca["all_product_before_read_candidates"]):
  for k in ("product_stage","reader_stage","producer","reader","product_coord","product_value","reader_actual_get_value"):eq(c[k],b[k],k)
  eq(c["retained_including_post_reader_Y"],b["all_intermediate_phases_value_equal"],"A temporal flag")
  eq(c["cut_material_result_changed"],b["reader_single_cut_test"]["material_result_changed"],"A cut material result")
  eq(len(c["reader_local_material"]),b["reader_single_cut_test"]["baseline_reader_realized_count"],"reader change count")
  c["A_reader_single_cut_necessary"]=b["reader_single_cut_necessary"]
  if b["reader_single_cut_necessary"] and not c["reader_output_necessary"]:counterexamples.append(c)
 assert sum(c["value_retained_to_GET"] and c["reader_actual_get_value"]==c["product_value"] for c in candidates)==0
 assert sum(c["strict_product_value_reader_output_necessary"] for c in candidates)==ca["all_candidates_necessary_complete_chain_count"]==0
 assert len(counterexamples)==2
 # Actual projected redundancy negative control: joint removal at s7 DOES lose output.
 s7=base[7];r7=[r for r in s7["commit"] if r.actor==1 and r.address in (20,36) and outputs(s7,r,s7["q"]["pre"])]
 assert len(r7)==2
 joint=finish(s7["q"],{mapkey(r) for r in r7})
 assert coords(s7["Y"],joint["Y"],9,101)==[[1,9,0,1]]
 # Logic fixture, NOT a machine state or run: GET may use a retained value and
 # then overwrite it. The reader's post-commit Y is not a pre-reader condition.
 val=1; before=((1,),);after=((0,),)
 fixture=[{"q":dict(before=before,after_input=before,after_age=before,pre=before),"Y":before},
          {"q":dict(before=before,after_input=before,after_age=before,pre=before),"Y":after}]
 assert retained_to_get(fixture,0,1,(0,0),val)
 assert not retained_including_target_write(fixture,0,1,(0,0),val)
finally:sys.setprofile(None)
assert not forbidden
result={"audit":"AUD-1003--1006","audited_commit":"63b66cf239a8e535fbc3280d5d802cf5becfbd27","scope":"zero native finite projection; no native admission; no new machine ability",
 "decision":"ACCEPT_FINITE_CORRECTION__BLOCK_GENERAL_CONSUMER_PREDICATE_REUSE",
 "A_stage_fields_matched":checks,"A_stages_matched":16,"A_boundary_summaries_matched":A_boundary_count,"prior_D_full_boundaries_recomputed":archive_boundaries,"locked_files_matched":len(p["locked_files"]),"actual_raw_files_verified":len(rd["files"]),"manifest_verified":manifest,
 "native_transition_calls":0,"forbidden_entry_calls":forbidden,"physical_helper_calls":dict(helper_counts),
 "blocked_keys":blocked,"rejected_relations":reject,"old_realized":old_real,"new_realized":new_real,"new_relation_word_source":source_words,
 "local_old_material_diff_stages":material,"local_old_history_only_stages":history,"local_old_no_diff_stages":none,"sustained_old_cut_diff_stages":sustained,
 "adjacent_edges":adj,"all_candidates":candidates,"A_reader_necessity_true":sum(x["A_reader_single_cut_necessary"] for x in candidates),"true_reader_output_necessity_count":sum(x["reader_output_necessary"] for x in candidates),
 "false_reader_necessity_count":len(counterexamples),"false_reader_necessity_records":counterexamples,"s7_joint_cut_material_diff":coords(s7["Y"],joint["Y"],9,101),
 "strict_value_preserved_candidate_count":sum(x["value_retained_to_GET"] for x in candidates),"strict_necessary_output_chain_count":sum(x["strict_product_value_reader_output_necessary"] for x in candidates),
 "logic_fixture":{"description":"synthetic value continuity until GET, permitted post-GET overwrite; not machine run","until_GET":True,"including_reader_post_Y":False},
 "remaining_obligation":"Reader relation cut is not intervention on the particular consumed upstream value. For any future positive claim, distinguish actual GET, source-value causal dependence, output necessity (possibly group), and origin. Need matched product-value control and legal preimage; revalidate before reuse."}
(HERE/"jcc1b_widechar_correction_independent_result.json").write_text(json.dumps(result,sort_keys=True,indent=1)+"\n")
print(json.dumps({k:v for k,v in result.items() if k in ("A_stage_fields_matched","A_stages_matched","A_boundary_summaries_matched","prior_D_full_boundaries_recomputed","A_reader_necessity_true","true_reader_output_necessity_count","false_reader_necessity_count","strict_necessary_output_chain_count","native_transition_calls")},sort_keys=True))
