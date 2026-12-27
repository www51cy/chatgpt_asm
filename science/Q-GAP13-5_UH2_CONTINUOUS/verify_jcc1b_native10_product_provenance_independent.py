#!/usr/bin/env python3
"""D-method native provenance audit: independent frozen projection of archived raw boundaries only.
No native transition entry; no new authorization or claim. Only archived raw source.
"""
import collections,gzip,hashlib,itertools,json,pathlib,sys
HERE=pathlib.Path(__file__).resolve().parent
ROOT=HERE.parents[1]
RAW=ROOT/"artifacts/U1_R_UNIFIED/unified_history_v2/jcc1b_native10_run"
A=HERE/"jcc1b_native10_product_provenance_result.json"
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
assert sha(A.read_bytes())=="5d4af8437fd6b759351e3c445a99c35f2cf05c3f481f6215f323405da3e31cc2"
assert sha((HERE/"jcc1b_native10_product_provenance_analysis.py").read_bytes())=="9a6d60a9bd53a849ebb5d9db02ea6a3b96b9466dbe1b2cc62f87535b600c2cc8"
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

sys.setprofile(guard)
try:
 raw_bounds=[gzip.decompress((RAW/f"boundary_{i:02}.json.gz").read_bytes()) for i in range(11)]
 raw_events=[gzip.decompress((RAW/f"event_{i:02}.json.gz").read_bytes()) for i in range(1,11)]
 worlds=[uh.restore_uh2(b) for b in raw_bounds]
 for w,b in zip(worlds,raw_bounds):assert w.checkpoint()==b
 eq([sha(x) for x in raw_bounds],a["endpoint_files"]["boundary_files_sha256"],"bound SHA")
 eq([sha(x) for x in raw_events],a["endpoint_files"]["event_files_sha256"],"event SHA")
 eq(worlds[0].digest(),a["endpoint_files"]["start_digest"],"start")
 eq(worlds[-1].digest(),a["endpoint_files"]["end_digest"],"end")
 eq(sha(raw_bounds[0]),a["endpoint_files"]["start_envelope_sha256"],"start SHA")
 eq(sha(raw_bounds[-1]),a["endpoint_files"]["end_envelope_sha256"],"end SHA")
 evs=list(map(json.loads,raw_events));base=[];products=[];ctrl_products=[];raw_fields=0;A_stage_fields=0
 for i,e in enumerate(evs):
  b=worlds[i];Yb=worlds[i+1];q=prep(b.base.rows,b.inner.history,b.base.tick,e["token"]);z=finish(q);base.append(z)
  assert e["token"]==st.ABSENT and q["before"]==q["after_input"]==q["after_age"]==q["pre"]
  assert not q["releases"] and not q["gates"]
  rebuilt=boundary(z["Y"],z["Hn"],i+1,b.base.tape,b.base.cursor+1,st.GRANT-z["requested_cost"])
  eq(rebuilt["image"],Yb.image(),"complete boundary");eq(rebuilt["checkpoint_sha256"],sha(raw_bounds[i+1]),"envelope")
  # Direct raw evidence equality, including complete offers and actual
  # committed reads/writes, costs, history, phases and all material/control writes.
  raw_expected={"tick":q["t"],"token":q["token"],"before":b.digest(),"after":Yb.digest(),"image":Yb.image(),"pre_rel":q["pre"],"history_before":q["H"],"history_after":z["Hn"],"input_changes":[],"age_releases":[],"gate":[],"offered":[rdict(r) for r in q["offers"]],"activated":[rdict(r) for r in q["eligible"]],"committed_participating":[rdict(r) for r in z["commit"]],"requested_cost":z["requested_cost"],"charged_cost":z["requested_cost"],"status":"COMMIT","delta":[[k,*q["delta"][k]] for k in sorted(q["delta"])],"latent_cleared":z["cleared"],"latent_retained":z["retained"],"relation_changes":[[[j,k],u,v] for j,k,u,v in z["all_changes"]],"rejected_noncomposable_conflict":[rdict(r) for r in z["rejected"]]}
  for k,v in raw_expected.items():eq(v,e[k],f"raw {i} {k}");raw_fields+=1
  st_expected={"stage":i,"tick":q["t"],"input_changes_count":0,"token":q["token"],"status":"COMMIT","event_status":e["status"],"pure_rows_equal_boundary_after":z["Y"]==Yb.base.rows,"pure_history_equal_boundary_after":z["Hn"]==Yb.inner.history,"pure_committed_equal_event_committed":True,"material_changes_vs_G":z["mat"],"control_changes_vs_G":z["ctrl"],"blocked_key_count":len(z["blocked"]),"rejected_relation_count":len(z["rejected"])}
  for k,v in st_expected.items():eq(v,a["baseline_stage_pure_recomputation"][i][k],k);A_stage_fields+=1
  for r in z["commit"]:
   products.extend(product_record(i,r,x) for x in local_products(z,r))
   ctrl_products.extend(product_record(i,r,x) for x in local_products(z,r,0,9))
 eq(products,a["product_events"],"all material product records");assert len(products)==9
 assert len({(p["stage"],*p["coord"]) for p in products})==9
 assert sum(len(z["mat"]) for z in base)==9
 # Enumerate independently source material -> downstream material reader
 # and preserve the exact per-alternative intersection of proposal and output.
 candidates=[];pair_checks=0;alt_checks=0;extended=[]
 for p0 in products:
  i=p0["stage"];c=tuple(p0["coord"]);v=p0["value"]
  for j in range(i+1,len(base)):
   if any(base[k]["q"]["pre"][c[0]][c[1]]!=v for k in range(i+1,j+1)):continue
   z=base[j];q=z["q"]
   for r in z["commit"]:
    rk=mapkey(r)
    if q["gets"][rk].get(c)!=v:continue
    own=local_products(z,r)
    if not own:continue
    cut=finish(q,{rk});L=[{"coord":[a,b],"baseline_reader_product":val,"cut_value":cut["Y"][a][b]} for a,b,u,val in own if cut["Y"][a][b]!=val]
    record={"source_stage":i,"source_producer":p0["producer"],"source_coord":c,"source_value":v,"reader_stage":j,"reader_map":rk,"reader_actual_get_value":v,"retention_boundary_values":[[k,v] for k in range(i+1,j+1)],"retention_to_G_actual_read":True,"reader_own_realized_material":[{"coord":[a,b],"pre_G":u,"value":val} for a,b,u,val in own],"reader_target_necessity_L":L,"reader_target_necessary":bool(L),"strict_retention_GET_own_L_chain":bool(L)}
    alts=[];four=[]
    for x in range(3):
     if x==v:continue
     qv=modified_q(z,c,x);zv=finish(qv);rv=locus_map(qv,locus(r));rvkey=None if rv is None else mapkey(rv)
     same=rvkey==rk
     vals0=[{"coord":[a,b],"baseline_Y":val,"source_changed_Y":zv["Y"][a][b],"changed":zv["Y"][a][b]!=val} for a,b,u,val in own]
     changed=any(x["changed"] for x in vals0);self_target=any(c==k for k,w in r.writes)
     entry={"alt_value":x,"legal_preimage":True,"H_unchanged_legal":True,"reader_exact_key_still_committed":any(mapkey(rr)==rk for rr in zv["commit"]),"reader_same_locus_maps_after_source_change":[mapkey(rr) for rr in zv["commit"] if locus(rr)==locus(r)],"reader_direct_derive_proposal_present":rv is not None,"reader_direct_derive_proposal_key":rvkey,"reader_derivation_proposal_equal_baseline_key":same,"target_output_values":vals0,"target_output_changed":changed,"source_is_reader_write_target":self_target,"reader_proposal_or_derivation_changed":not same,"classification":"reader_derivation_or_proposal_changed" if not same else ("proposal_same_target_old_value_realization_only" if self_target and changed else ("proposal_same_no_target_output_change" if not changed else "proposal_same_context_target_output_changed"))}
     alts.append(entry)
     # Compare the target with source fixed and reader locus cut in both arms.
     # Alternative G rederives ALL offers/eligible; log differences explicitly.
     cv=cut_locus(qv,locus(r));base_locus_cut=cut_locus(q,locus(r))
     other0={mapkey(rr) for rr in q["offers"] if locus(rr)!=locus(r)}
     other1={mapkey(rr) for rr in qv["offers"] if locus(rr)!=locus(r)}
     el0={mapkey(rr) for rr in q["eligible"] if locus(rr)!=locus(r)}
     el1={mapkey(rr) for rr in qv["eligible"] if locus(rr)!=locus(r)}
     other_commit0={mapkey(rr) for rr in z["commit"] if locus(rr)!=locus(r)}
     other_commit1={mapkey(rr) for rr in zv["commit"] if locus(rr)!=locus(r)}
     fours=[{"coord":[a,b],"source_is_target":(a,b)==c,"baseline":val,"baseline_locus_cut":v_at(base_locus_cut,(a,b)),"alt":v_at(zv,(a,b)),"alt_locus_cut":v_at(cv,(a,b)),"alt_G":qv["pre"][a][b]} for a,b,u,val in own]
     four.append({"alt_value":x,"other_offers_exact_keys_changed":len(other0^other1),"other_eligible_exact_keys_changed":len(el0^el1),"other_committed_exact_keys_changed":len(other_commit0^other_commit1),"reader_writes_changed":rv is None or rv.writes!=r.writes,"targets":fours,"same_alt_derivation_and_output_change":not same and changed})
    record["source_value_counterfactuals"]=alts
    record["source_proposal_or_derivation_changed_for_some_alt"]=any(x["reader_proposal_or_derivation_changed"] for x in alts)
    record["target_output_changed_for_some_alt"]=any(x["target_output_changed"] for x in alts)
    record["strict_chain_plus_source_derivation_causality"]=bool(L) and record["source_proposal_or_derivation_changed_for_some_alt"]
    candidates.append(record)
    extended.append({"source_stage":i,"source_coord":c,"reader_stage":j,"reader":rk,"four_way_local_counterfactuals":four})
 for actual,expected in zip(candidates,a["candidate_source_reader_chains"]):
  for k,v in actual.items():
   if k=="source_value_counterfactuals":
    for r,b in zip(v,expected[k]):
     for f,w in r.items():eq(w,b[f],f"alt {f}");alt_checks+=1
   else:eq(v,expected[k],f"pair {k}");pair_checks+=1
 assert len(candidates)==len(a["candidate_source_reader_chains"])==12
 assert sum(x["strict_chain_plus_source_derivation_causality"] for x in candidates)==10
 # Independently enumerate control-mediated continuation: output necessity
 # on the actual control coordinate, including material->P0 and P0->material.
 expanded=[]
 for p0 in products+ctrl_products:
  i=p0["stage"];c=tuple(p0["coord"]);v=p0["value"]
  for j in range(i+1,len(base)):
   if any(base[k]["q"]["pre"][c[0]][c[1]]!=v for k in range(i+1,j+1)):continue
   z=base[j];q=z["q"]
   for r in z["commit"]:
    if q["gets"][mapkey(r)].get(c)!=v:continue
    for tar in local_products(z,r,0,9)+local_products(z,r):
     a0,b0,u,val=tar;target=(a0,b0)
     if c[1]>=9 and b0>=9:continue # already counted material->material
     cut=finish(q,{mapkey(r)})
     if v_at(cut,target)==val:continue
     allowed=(0,1,2) if c[1]>=9 else tuple(sorted({v,0,6,7,8,9}))
     alts=[]
     for x in allowed:
      if x==v:continue
      qv=modified_q(z,c,x);zv=finish(qv);rv=locus_map(qv,locus(r));cv=cut_locus(qv,locus(r))
      alts.append({"source_value":x,"reader_direct_map":None if rv is None else mapkey(rv),"reader_eligible":rv is not None and rv in qv["eligible"],"reader_committed":rv is not None and rv in zv["commit"],"target_Y":v_at(zv,target),"target_Y_cut_reader":v_at(cv,target),"target_G":qv["pre"][a0][b0],"reader_writes_equal":rv is not None and rv.writes==r.writes,"target_output_changed":v_at(zv,target)!=val})
     expanded.append({"source":p0,"reader_stage":j,"reader":mapkey(r),"GET":v,"target":tar,"cut_target":v_at(cut,target),"source_alt_probes":alts})
 # Bind selected actual chain exactly and verify the content-to-control-to-content path.
 def select(source,sc,reader,target):
  hits=[r for r in expanded if r["source"]["stage"]==source and r["source"]["coord"]==sc and r["reader_stage"]==reader and r["target"][:2]==target]
  assert len(hits)==1,(source,sc,reader,target,len(hits));return hits[0]
 chain=[select(1,[0,15],2,[0,2]),select(2,[0,2],3,[0,16]),select(3,[0,16],4,[0,2]),select(4,[0,2],5,[0,9])]
 # Material field15 changes history eligibility but NEXT0 writes same proposal
 # for all three trits. Field16 genuinely changes control opcode and write.
 assert all(x["reader_writes_equal"] for x in chain[0]["source_alt_probes"])
 assert any(not x["reader_eligible"] and x["target_output_changed"] for x in chain[0]["source_alt_probes"])
 assert all(not x["reader_writes_equal"] and x["target_output_changed"] for x in chain[2]["source_alt_probes"])
 # Two-source joint value test at the first actual new WRITE. All nine
 # legal trit combinations; control other fields and H, rederive all offers.
 first=base[1];fq=first["q"];loc=(0,0);first_target=(0,15);factorial=[]
 for a0,b0 in itertools.product(range(3),repeat=2):
  G=[list(r) for r in fq["pre"]];G[0][9]=a0;G[0][12]=b0;G=tuple(map(tuple,G));assert st.legal(G,fq["t"])
  qf=prep(G,fq["H"],fq["t"],fq["token"]);assert qf["pre"]==G
  fz=finish(qf);fr=locus_map(qf,loc)
  factorial.append({"source_9":a0,"source_12":b0,"reader_map":None if fr is None else mapkey(fr),"reader_committed":fr is not None and fr in fz["commit"],"target_G":G[0][15],"target_Y":fz["Y"][0][15],"target_Y_cut_reader_locus":v_at(cut_locus(qf,loc),first_target)})
 assert all((x["target_Y"]==2)==(x["source_9"]==0 and x["source_12"]==1) for x in factorial)
 # Stronger origin control: cut actual producers at t0, then pure-project t1
 # from the resulting whole legal state, including its actual modified H.
 # This is a two-stage analytical intervention, not a natural run or re-run.
 prod0=[r for r in base[0]["commit"] if local_products(base[0],r)]
 assert len(prod0)==2
 origin_cut=[]
 for mask in range(4):
  removed={mapkey(r) for j,r in enumerate(prod0) if mask>>j&1}
  z0=finish(base[0]["q"],removed)
  q1=prep(z0["Y"],z0["Hn"],1,st.ABSENT);z1=finish(q1)
  origin_cut.append({"removed":[mapkey(r) for j,r in enumerate(prod0) if mask>>j&1],"t0_post_source_9":z0["Y"][0][9],"t0_post_source_12":z0["Y"][0][12],"t0_history_matches_baseline":z0["Hn"]==base[0]["Hn"],"t1_target_Y":z1["Y"][0][15],"t1_commits":[mapkey(r) for r in z1["commit"]]})
 assert origin_cut[0]["t1_target_Y"]==2 and all(x["t1_target_Y"]==1 for x in origin_cut[1:])
finally:sys.setprofile(None)
assert not forbidden
positive_alts=[x for r in extended for x in r["four_way_local_counterfactuals"] if x["same_alt_derivation_and_output_change"]]
assert len(positive_alts)==18
assert sum(x["other_eligible_exact_keys_changed"]>0 for x in positive_alts)==8
assert all(all(y["baseline_locus_cut"]==y["alt_locus_cut"] for y in x["targets"]) for x in positive_alts)
result={"audit":"AUD-1011--1014","audited_commit":"fd826e0b6f3e874410b1172e5efb4ec917493543","decision":"LIMITED_ACCEPTANCE_ARCHIVED_NATIVE_PRODUCT_PROVENANCE__CONTROL_MEDIATED_CONTINUATION__NO_NATIVE_ADMISSION","scope":"independent projection of immutable native10 archive and explicitly local legal G controls, not new machine transitions, no new reachable trajectory claim",
 "raw_files_verified":len(rd["files"]),"manifest_verified":manifest,"locked_files_verified":len(p["locked_files"]),"complete_original_boundaries_verified":11,"raw_event_fields_matched":raw_fields,"A_stage_fields_matched":A_stage_fields,"candidate_fields_matched":pair_checks,"alternative_fields_matched":alt_checks,"native_transition_calls":0,"forbidden_entry_calls":forbidden,"physical_helper_calls":dict(helper_counts),
 "material_product_records":products,"control_product_records":ctrl_products,"A_material_candidates":candidates,"four_way_material_source_controls":extended,"material_candidate_count":len(candidates),"material_source_derivation_causal_count":sum(x["strict_chain_plus_source_derivation_causality"] for x in candidates),
 "same_alt_derivation_and_output_change_count":sum(any(x["same_alt_derivation_and_output_change"] for x in e["four_way_local_counterfactuals"]) for e in extended),"positive_alt_count":len(positive_alts),"positive_alt_other_eligible_changes":sum(x["other_eligible_exact_keys_changed"]>0 for x in positive_alts),"positive_alt_both_locus_cut_target_equal":sum(all(y["baseline_locus_cut"]==y["alt_locus_cut"] for y in x["targets"]) for x in positive_alts),
 "expanded_control_edges":expanded,"selected_control_mediated_chain":chain,"joint_source_factorial_t1":factorial,"actual_producer_cut_t0_to_t1":origin_cut,
 "boundary":"A 10 edges are finite value-dependent source-to-proposal plus specified target dependence, not 10 distinct mechanisms or proof of exclusive reader mediation. Re-derived all candidates in alt controls. Control path has finite evidence from actual original records, not a persistent nonperiodic new organization or recursive accumulation."}
(HERE/"jcc1b_native10_product_provenance_independent_result.json").write_text(json.dumps(result,sort_keys=True,indent=1)+"\n")
print(json.dumps({k:v for k,v in result.items() if k in ("raw_event_fields_matched","A_stage_fields_matched","candidate_fields_matched","alternative_fields_matched","native_transition_calls","material_candidate_count","material_source_derivation_causal_count","same_alt_derivation_and_output_change_count")}|{"control_edges":len(expanded),"selected_chain":[[x["source"]["stage"],x["source"]["coord"],x["reader_stage"],x["target"],x["cut_target"]] for x in chain]},sort_keys=True))
