#!/usr/bin/env python3
"""Manager's reproducible software controls; no D signature/user authorization/claim.
Synthetic returns are projections from pre-existing D60 prediction, NOT native events.
"""
import copy
import gzip
import hashlib
import json
import pathlib
import runpy
import subprocess
import sys
import tempfile

HERE=pathlib.Path(__file__).resolve().parent
r=runpy.run_path(str(HERE/"run_jcc1b_native_acceptance_v2.py"),run_name="test_dormant")
guard_hits=[]
def guard(f,event,arg):
    if event!="call":return
    name=f.f_code.co_name
    path=f.f_code.co_filename.replace("\\","/")
    if "/u1r/" in path and (name.startswith(("step","advance","evolve","_evolve","prepare","_prepare")) or name in ("_successor","physical","_physical")):
        guard_hits.append(name)
        raise RuntimeError("forbidden native call: "+name)
def reject(fn):
    try:fn()
    except (r["Refused"],ValueError,OSError,KeyError,TypeError):return
    raise AssertionError("negative control unexpectedly accepted")
def progress():return {"attempted":0,"returned":0,"event_persisted":0,"boundary_persisted":0,"verified":0}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def as_tuple(x):
    if isinstance(x,list):return tuple(map(as_tuple,x))
    if isinstance(x,dict):return {k:as_tuple(v) for k,v in x.items()}
    return x
def raw(p):return gzip.decompress(p.read_bytes())
sys.setprofile(guard)
try:
    p,uh,chain,events,w=r["check_preflight"]()
    r["check_paths"]()
    assert not r["LOCAL_LOCK"].exists() and not r["RUN"].exists()
    worlds=[uh.restore_uh2(r["envelope"](img)) for img in chain["boundary_images"]]
    # 11 real restores: raw tuple/list inequality no longer triggers false FAIL.
    assert all(world.image()!=img for world,img in zip(worlds,chain["boundary_images"]))
    for i,world in enumerate(worlds):
        r["check_boundary"](uh,world,chain["boundary_images"][i],chain["boundary_world_digests"][i],chain["boundary_checkpoint_sha256"][i])
        reject(lambda: r["check_boundary"](uh,world,chain["boundary_images"][i],chain["boundary_world_digests"][i],"0"*64))
    # Mutate each required event field separately, including input, age, gate and read/write maps.
    event_injections=0
    for e in events:
        r["check_event"](as_tuple(e),e)
        for key,val in e.items():
            bad=copy.deepcopy(e)
            bad[key]={"invalid_field":"synthetic mutation"}
            reject(lambda: r["check_event"](bad,e))
            event_injections+=1
    # Actual durable writer and the actual fixed-loop implementation, but
    # ONLY synthetic returns from restored predictions. No receipts/claims created.
    with tempfile.TemporaryDirectory(prefix="jcc1b-zero-fixture-") as tmp:
        base=pathlib.Path(tmp)
        def make(name):
            out=base/name
            r["durable_mkdir"](out)
            return out
        out=make("synthetic_success")
        counts=progress()
        calls=[]
        def synthetic_success(x):
            i=len(calls);calls.append(i)
            assert x.digest()==worlds[i].digest()
            return worlds[i+1],as_tuple(events[i])
        final=r["run_steps"](uh,chain,events,w,out,synthetic_success,counts)
        assert counts=={k:10 for k in counts} and calls==list(range(10))
        assert final.digest()==chain["boundary_world_digests"][-1]
        r["manifest"](out)
        lines=(out/"SHA256SUMS").read_text().splitlines()
        assert len(lines)==41  # 11 boundaries + 10 attempts + 10 events + 10 verification records
        for line in lines:
            h,name=line.split("  ",1)
            f=out/name
            b=f.read_bytes() if f.exists() else raw(out/(name+".gz"))
            assert hashlib.sha256(b).hexdigest()==h
        out=make("synthetic_bad_return");counts=progress();calls=[]
        def synthetic_bad(x):
            calls.append(0)
            e=copy.deepcopy(events[0]);e["input_changes"]=[[0,0,0,1]]
            return worlds[1],e
        reject(lambda:r["run_steps"](uh,chain,events,w,out,synthetic_bad,counts))
        assert calls==[0] and counts=={"attempted":1,"returned":1,"event_persisted":1,"boundary_persisted":1,"verified":0}
        assert json.loads(raw(out/"event_01.json.gz"))["input_changes"]==[[0,0,0,1]]
        assert raw(out/"boundary_01.json.gz")==worlds[1].checkpoint()
        assert (out/"attempt_01.json").exists() and not (out/"attempt_02.json").exists() and not (out/"verified_01.json").exists()
        bad_counts=counts.copy()
        out=make("synthetic_interrupted");counts=progress();calls=[]
        def synthetic_interrupt(x):
            calls.append(0);raise KeyboardInterrupt
        try:r["run_steps"](uh,chain,events,w,out,synthetic_interrupt,counts)
        except KeyboardInterrupt:pass
        else:raise AssertionError("interruption lost")
        assert calls==[0] and counts=={"attempted":1,"returned":0,"event_persisted":0,"boundary_persisted":0,"verified":0}
        assert (out/"attempt_01.json").exists() and not (out/"event_01.json.gz").exists() and not (out/"attempt_02.json").exists()
        interrupt_counts=counts.copy()
        out=make("exclusive")
        f=out/"exclusive.json"
        r["persist"](f,b"original")
        reject(lambda:r["persist"](f,b"overwrite"))
        assert f.read_bytes()==b"original"
        reject(lambda:r["durable_mkdir"](out))
    # Strict scope control: malformed synthetic documents in memory NEVER
    # serialized as credentials or passed to main/authoritative/arm.
    scope=r["bound_scope"](p)
    malformed_review={"schema":"u1r-uh2-jcc1b-v2-review","decision":"ADMIT_JCC1B_NATIVE_10","binding":dict(scope,budget_transitions=100)}
    reject(lambda:r["validate_receipt_fields"](p,malformed_review,{},b"TEST_ONLY"))
    reject(lambda:r["validate_receipt_fields"](p,{}, {},b"TEST_ONLY"))
    # No actual access to the production runner execution path in tests.
    assert not r["LOCAL_LOCK"].exists() and not r["RUN"].exists()
finally:
    sys.setprofile(None)
assert not guard_hits
bad_cli=subprocess.run([sys.executable,"-I","-B",str(HERE/"run_jcc1b_native_acceptance_v2.py"),"--execute-after-d-admission"],capture_output=True,text=True)
assert bad_cli.returncode==2 and "usage" in bad_cli.stderr
out={"schema":"jcc1b-v2-manager-zero-transition-retest","review_status":"MANAGER_SOFTWARE_REVIEW_NOT_INDEPENDENT_D_NOT_ADMISSION",
     "input_commit":"6e696162901174722ef374bb54f591b04c3fd849",
     "runner_sha256":digest(HERE/"run_jcc1b_native_acceptance_v2.py"),
     "prereg_sha256":digest(HERE/"jcc1b_native_acceptance_prereg_v2.json"),
     "original_v1_plus_D_locked_files":len(p["locked_files"]),
     "native_transitions":0,"native_entry_guard_hits":guard_hits,
     "complete_checkpoint_restores":11,"raw_tuple_vs_JSON_list_unequal_but_canonical_pass":11,
     "checkpoint_hash_mutation_rejected":11,"synthetic_required_event_field_mutations_rejected":event_injections,
     "synthetic_success":{"calls":10,"verification_records":10,"manifest_raw_files_verified":41},
     "synthetic_mismatch_first_return":{"calls":1,"counts":bad_counts,"raw_event_and_actual_checkpoint_preserved":True,"second_call":False},
     "synthetic_interruption":{"calls":1,"counts":interrupt_counts,"attempt_persisted_unknown_return":True,"second_call":False},
     "overwrite_and_duplicate_claim_directory_refused":True,"malformed_receipts_rejected":2,"old_cli_refused":True,
     "production_claim_absent":True,"production_result_absent":True,
     "boundary":"synthetic fixtures only, native execution and actual production not observed"}
f=HERE/"jcc1b_native_acceptance_v2_zero_result.json"
f.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
print(json.dumps(out,sort_keys=True))
