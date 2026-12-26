#!/usr/bin/env python3
"""Read-only manager re-verification of the once-only native JCC1b archive.
Checks actual returned original events and checkpoint bytes, without invoking
the runner or any native transition. Optional argument: exact remote readback directory.
"""
import collections
import csv
import gzip
import hashlib
import json
import pathlib
import sys

HERE=pathlib.Path(__file__).resolve().parent
ROOT=HERE.parents[1]
RAW=pathlib.Path(sys.argv[1]).resolve() if len(sys.argv)==2 else ROOT/"artifacts/U1_R_UNIFIED/unified_history_v2/jcc1b_native10_run"
COMMIT="34e9f5e9091dec4b2076641c287c7457bf03e130"
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def check(a,b,label):
    if canon(a)!=canon(b):raise ValueError(label)
def read(p):return json.loads(p.read_bytes())
def uncompressed(name):return gzip.decompress((RAW/(name+".gz")).read_bytes())
def changes(x,y):return [[[j,k],a,b] for j,(r,s) in enumerate(zip(x,y)) for k,(a,b) in enumerate(zip(r,s)) if a!=b]
def relsort(rs):return sorted(rs,key=lambda r:(r["actor"],r["address"]))
def effective(r):
    keys={tuple(k) for k,_ in r["reads"]}
    keys.add((r["actor"],0))
    for (j,k),_ in r["writes"]:
        if 9<=k<101:
            first=9+4*((k-9)//4)
            keys.update((j,i) for i in range(first,first+4))
    return keys
def fmt(x):return json.dumps(x,separators=(",",":"),ensure_ascii=False)

# All raw evidence is bound by the actual run manifest and the remote readback.
manifest={}
for line in (RAW/"SHA256SUMS").read_text().splitlines():
    h,n=line.split("  ",1);assert n not in manifest;manifest[n]=h
    path=RAW/n; b=path.read_bytes() if path.exists() else uncompressed(n)
    assert sha(b)==h,n
assert len(manifest)==44 and len([p for p in RAW.iterdir() if p.is_file()])==45
remote=read(HERE/"jcc1b_native10_raw_readback_result.json")
assert remote["remote_commit"]==COMMIT and remote["raw_files_exact_byte_readback"]==45 and remote["uncompressed_manifest_items_verified"]==44
for r in remote["files"]:
    assert r["byte_equal"] and sha((RAW/r["filename"]).read_bytes())==r["sha256"]
p=read(HERE/"jcc1b_native_acceptance_prereg_v2.json")
for path,h in p["locked_files"].items():assert sha((ROOT/path).read_bytes())==h,path
r=read(RAW/"result.json")
check(r["state"],"PASS_JCC1B_NATIVE_10","run status")
check(r["counts"],dict(attempted=10,boundary_persisted=10,event_persisted=10,returned=10,verified=10),"actual counts")
check(r["attempt_with_unknown_return"],False,"unknown return")
check(r["no_retry"],True,"no retry")
claim=read(RAW/"local_claim.json")
receipt=read(RAW/"remote_claim_receipt.json")
check(receipt["file_sha256"],sha((RAW/"local_claim.json").read_bytes()),"claim copy hash")
check(receipt["commit"],"dcfe663ecbcb9d83af94027897289bff2a2f056e","remote claim commit")
check(claim["state"],"CONSUMED_NO_RETRY","budget consumption")
check(claim["binding"]["budget_transitions"],10,"budget")
check(claim["binding"]["prereg_sha256"],sha((HERE/"jcc1b_native_acceptance_prereg_v2.json").read_bytes()),"prereg")
check(claim["binding"]["runner_sha256"],sha((HERE/"run_jcc1b_native_acceptance_v2.py").read_bytes()),"runner")
check(claim["review_receipt_sha256"],sha((HERE/"JCC1B_NATIVE_V2_REVIEW_RECEIPT.json").read_bytes()),"review")
check(claim["user_authorization_sha256"],sha((HERE/"JCC1B_NATIVE_V2_USER_AUTHORIZATION.json").read_bytes()),"actual authorization")
v1=read(HERE/"jcc1b_native_acceptance_prereg_v1.json")["predicted_boundary_chain"]
D=next(x for x in read(HERE/"jcc1_v60_independent_result.json")["native_boundary_mapping_predictions"] if x["label"]=="JCC1b_W4_synced_H")
# Restore only; profiler fails any entry into a production transition.
sys.path.insert(0,str(ROOT/"bases/U1-R/src"))
from u1r import unified_history_v2 as uh
forbidden=[]
def guard(frame,event,arg):
    if event=="call" and "/u1r/" in frame.f_code.co_filename.replace("\\","/"):
        n=frame.f_code.co_name
        if n.startswith(("step","advance","prepare","_prepare","evolve","_evolve")) or n in ("_successor","physical","_physical"):
            forbidden.append(n);raise RuntimeError("forbidden native entry "+n)
images=[];digests=[];cp_sha=[];frames=[];matrix=[];stages=[];ledger=[]
sys.setprofile(guard)
try:
    for i in range(11):
        b=uncompressed(f"boundary_{i:02}.json")
        doc=json.loads(b);im=doc["image"]; payload=canon(im)
        assert b==b'{"image":'+payload+b',"sha256":"'+sha(payload).encode()+b'"}'
        w=uh.restore_uh2(b);assert w.checkpoint()==b
        check(w.digest(),sha(payload),"native digest")
        check(im,v1["boundary_images"][i],"v1 full image")
        check(im,D["boundary_images"][i]["image"],"D full image")
        check(sha(b),v1["boundary_checkpoint_sha256"][i],"v1 checkpoint SHA")
        check(sha(b),D["boundary_images"][i]["checkpoint_sha256"],"D checkpoint SHA")
        check(w.digest(),v1["boundary_world_digests"][i],"v1 digest")
        check(w.digest(),D["boundary_images"][i]["world_digest"],"D digest")
        check([w.base.tick,w.base.cursor],[i,i],"tick cursor")
        check(list(w.base.tape),[1114112]*10,"ABSENT tape")
        if not i:assert b==(HERE/"jcc1b_absent10_prestart_d_verified.json").read_bytes()
        frames.append(w);images.append(im["world"]);digests.append(w.digest());cp_sha.append(sha(b))
        for slot,row in enumerate(im["world"]["base"]["rows"]):
            matrix.append([i,slot,row[0],row[1],row[2],*row[9:101]])
    for i in range(10):
        step=i+1
        raw=uncompressed(f"event_{step:02}.json");e=json.loads(raw);assert raw==canon(e)
        attempt=read(RAW/f"attempt_{step:02}.json");verified=read(RAW/f"verified_{step:02}.json")
        check(attempt,{"step":step,"before":digests[i],"before_checkpoint_sha256":cp_sha[i],"state":"ABOUT_TO_CALL_NO_RETRY"},"attempt")
        check(verified,{"step":step,"world_digest":digests[step],"checkpoint_sha256":cp_sha[step],"event_sha256":sha(raw)},"verified record")
        X=images[i]["base"]["rows"];H=images[i]["history"];Y=images[step]["base"]["rows"]
        actual=changes(X,Y);delta=changes(H,X);dm={tuple(k):(a,b) for k,a,b in delta}
        material=[{"field":k,"pre":a,"value":b} for k,a,b in actual if 9<=k[1]<101]
        s=D["stages"][i]
        expected={"candidate_id":"U1-R-UH-2","profile":"unified","tick":i,"token":1114112,
            "before":digests[i],"after":digests[step],"before_inner":frames[i].inner.digest(),"status":"COMMIT",
            "input_changes":[],"age_releases":[],"gate":[],"conflict":[],
            "pre_rel":X,"history_before":H,"history_after":images[step]["history"],"delta":delta,
            "offered":relsort(s["offered"]),"activated":relsort(s["eligible"]),
            "attempted_participating":relsort(s["committed"]),"committed_participating":relsort(s["committed"]),"accepted":relsort(s["committed"]),
            "relation_changes":actual,"latent_cleared":s["latent_cleared"],"image":frames[step].image()}
        for k,v in expected.items():check(e[k],v,f"step{step} {k}")
        check(material,s["changed_material"],"D material differences")
        # Independently derive activation from actual declared reads + target-window and epoch physical rule.
        support=[];eligible=[]
        for rel in e["offered"]:
            for (j,k),v in rel["reads"]:assert X[j][k]==v,"stale actual read"
            es=effective(rel);hkeys=sorted(es.intersection(dm));enabled=bool(rel["writes"] and hkeys)
            support.append([rel["actor"],rel["address"],[[list(k),*dm[k]] for k in hkeys],enabled])
            if enabled:eligible.append(rel)
        check(e["activation"],support,"actual history support")
        check(e["activated"],eligible,"eligible recompute")
        check(e["accepted"],eligible,"all eligible commit in this run")
        for k in ("rejected_noncomposable_conflict","nonmaterial_conflict","nonternary_material_conflict","invalid_table_conflict"):check(e[k],[],"no rejection")
        # Independently evaluate actual committed raw proposals and local content table from preimage.
        proposal=collections.defaultdict(set)
        for rel in e["accepted"]:
            for k,v in rel["writes"]:proposal[tuple(k)].add(v)
        union={};lookups=[]
        table_index={(0,1):0,(0,2):1,(1,2):2,(0,1,2):3}
        for (j,k),values in sorted(proposal.items()):
            if len(values)==1:v=next(iter(values))
            else:
                assert 9<=k<101
                vs=tuple(sorted(values));idx=table_index[vs];base=4*((k-9)//4)
                word=X[j][9+base:13+base];v=word[idx]
                assert v in (0,1,2)
                lookups.append({"field":[j,k],"values":list(vs),"table_window":[j,base],"table_word":word,"table_index":idx,"result":v})
            union[j,k]=v
        for k in ("material_table_lookups","composed_conflicts_attempted","composed_conflicts_committed"):check(e[k],lookups,"actual composition table")
        check(e["committed_writes"],[{"field":list(k),"value":v} for k,v in sorted(union.items())],"commit union including same value")
        recomposed=[row[:] for row in X]
        for (j,k),v in union.items():recomposed[j][k]=v
        check(recomposed,Y,"actual full 306-field post from raw write union")
        realized=[];productive=[]
        for rel in e["accepted"]:
            wr=[]
            for k,v in rel["writes"]:
                j,f=k;actual_v=union[j,f];realized.append((rel["actor"],rel["address"],list(k),v,actual_v))
                wr.append({"field":k,"raw":v,"committed":actual_v,"realized":v==actual_v})
                changed=bool(v==actual_v and X[j][f]!=actual_v and 9<=f<101)
                if changed:productive.append({"actor":rel["actor"],"address":rel["address"],"kind":rel["kind"],"field":k,"before":X[j][f],"after":actual_v})
                ledger.append([i,rel["actor"],rel["address"],rel["kind"],fmt(rel["word"]),fmt(rel["reads"]),j,f,v,actual_v,int(v==actual_v),int(changed)])
            check(next(x for x in e["raw_write_realization"] if (x["actor"],x["address"])==(rel["actor"],rel["address"])),{"actor":rel["actor"],"address":rel["address"],"writes":wr},"raw realization")
        assert len(e["raw_write_realization"])==len(e["accepted"])
        cleared=set().union(*(effective(rel).intersection(dm) for rel in e["accepted"]))
        check(e["latent_cleared"],[list(k) for k in sorted(cleared)],"actual H clearance")
        HH=[row[:] for row in X];retained=[]
        for j,(old,row) in enumerate(zip(H,X)):
            if row[1]==0 or old[1]==0 or old[0]!=row[0] or old[1]!=row[1]:continue
            for k in range(9,101):
                if (j,k) in dm and (j,k) not in cleared:
                    HH[j][k]=old[k];retained.append([j,k])
        check(e["latent_retained"],retained,"actual retained")
        check(HH,images[step]["history"],"actual history boundary")
        active=sum(row[1] in (2,3) for row in X);occupied=sum(row[1]!=0 for row in X)
        basecost=2048+32*3+active*6144+occupied*512+3*23*256 # ABSENT, unified 23 windows
        cc=sum(4+2*len(t["values"]) for t in lookups)
        components={"base_cost":basecost,"compare_cost":sum(1+len(effective(rel)) for rel in e["offered"]),
                    "history_fixed_cost":612,"latent_retention_cost":276,"composition_cost":cc}
        check(e["cost_components"],components,"actual abstract cost components")
        cost=sum(components.values());check(cost,s["requested_and_charged_cost"],"D cost")
        for k in ("cost","requested_cost","charged_cost"):check(e[k],cost,"native cost")
        check(images[step]["base"]["credit"],53248-cost,"credit")
        stages.append({"tick":i,"step":step,"cost":cost,"material_changes":material,"productive_raw_realizations":productive,
                       "offered":len(e["offered"]),"activated":len(e["activated"]),"committed":len(e["accepted"]),
                       "latent_cleared":e["latent_cleared"],"latent_retained":retained,"table_lookups":lookups,
                       "actual_delta":delta,"row0_word0_before":X[0][9:13],"row0_word0_after":Y[0][9:13],
                       "epoch_or_status_changes":[c for c in actual if c[0][1] in (0,1,101)]})
finally:sys.setprofile(None)
assert not forbidden
p2=[(i,i+2) for i in range(9) if (images[i]["base"]["rows"],images[i]["history"])==(images[i+2]["base"]["rows"],images[i+2]["history"])]
active_material=[s["tick"] for s in stages if s["material_changes"]]
event1=json.loads(uncompressed("event_01.json"));event2=json.loads(uncompressed("event_02.json"))
reader=next(r for r in event2["accepted"] if (r["actor"],r["address"])==(0,0))
check(reader["word"],[0,2,0,1],"new reader word")
assert not any((r["actor"],r["address"])==(0,0) for r in event1["offered"])
assert [[0,9],0] in reader["reads"] and [[0,12],1] in reader["reads"] and [[0,15],2] in reader["writes"]
check(images[0]["base"]["rows"][0][9:13],[2,2,0,0],"old word")
check(images[1]["base"]["rows"][0][9:13],reader["word"],"formed word")
check(active_material,[0,1,3,5,6,7,8,9],"actual productive stages")
assert len(set(digests))==11 and p2==[(6,8),(7,9),(8,10)]
check([frames[-1].base.tick,frames[-1].base.cursor,frames[-1].base.credit],[10,10,12527],"terminal")
assert all(not s["epoch_or_status_changes"] for s in stages)
productive_by_actor={str(a):[s["tick"] for s in stages if any(x["actor"]==a for x in s["productive_raw_realizations"])] for a in range(3)}
output={"schema":"jcc1b-native10-manager-actual-recheck-v1","raw_remote_commit":COMMIT,"raw_files_exact":45,"manifest_raw_sha_matches":44,
        "actual_native_transitions":10,"new_native_transitions_in_verifier":0,"forbidden_native_entry_calls":forbidden,
        "complete_checkpoint_matches":11,"actual_event_and_D_stage_matches":10,"actual_full_row_history_and_cost_reconstruction":10,
        "initial_digest":digests[0],"endpoint_digest":digests[-1],"endpoint_checkpoint_sha256":cp_sha[-1],
        "endpoint_tick_cursor_credit":[10,10,12527],"external_EOF":True,"distinct_full_world_digests":11,
        "actual_material_change_ticks":active_material,"actual_material_changed_field_count":sum(len(s["material_changes"]) for s in stages),
        "material_productive_raw_realization_ticks_by_actor":productive_by_actor,
        "actual_rows_history_period2_boundary_pairs":p2,"actual_composition_ticks":[s["tick"] for s in stages if s["table_lookups"]],
        "new_reader_witness":{"tick":1,"actor":0,"address":0,"word_before":[2,2,0,0],"word_after":reader["word"],
            "actual_reads_from_tick0_old_product":[[[0,9],0],[[0,12],1]],"actual_write":[[0,15],2],
            "prior_tick_not_offered":True,"scope":"actual within externally constructed candidate; prior independent D causal cuts are predictions, not newly run matched controls"},
        "epoch_status_birth_change_count":0,"stages":stages,
        "boundary":"Single real constructed-state 10xABSENT trace; not natural genesis, natural lineage, continuous widechar or recursive accumulation."}
(HERE/"jcc1b_native10_actual_recheck.json").write_text(json.dumps(output,sort_keys=True,indent=2)+"\n")
with (HERE/"jcc1b_native10_material_matrix.csv").open("w",newline="") as f:
    z=csv.writer(f);z.writerow(["boundary","slot","epoch","status","P0"]+[f"absolute_field_{i}" for i in range(9,101)]);z.writerows(matrix)
with (HERE/"jcc1b_native10_relation_realization.csv").open("w",newline="") as f:
    z=csv.writer(f);z.writerow(["tick","actor","address","kind","word","declared_reads","target_slot","absolute_field","raw_value","committed_value","raw_realized","material_value_changed"]);z.writerows(ledger)
print(json.dumps({k:v for k,v in output.items() if k!="stages"},sort_keys=True))
