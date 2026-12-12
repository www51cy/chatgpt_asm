"""§155 v2 one-shot runner: direct restore from sealed §138 cut checkpoint.

This adapter changes only how the already-preregistered candidate is loaded.
No machine step from §155 was executed before this adapter was frozen.
"""
from __future__ import annotations
import copy, gzip, hashlib, json, random, sys
from collections import Counter, defaultdict
from pathlib import Path

from checkpoint import capture_checkpoint, restore_checkpoint
from incremental_checkpoint import _diff, apply_delta, canonical_json
from state_matrix import capture_node_tables, memory_rows_to_matrix
from asm_core._bootstrap.node import Node
from asm_core._bootstrap.state import candidate_step as bootstrap_candidate_step
from asm_core.state import candidate_step as widened_candidate_step
from engineering.candidates.u1_recursive_delivery import RecursiveDeliveryPool, derive_stride

P=Path(__file__).resolve().parent
CUT,END=22565,26245
SOURCE=P.parent/"allocation_arc_continuity"/"run138"/"arc"/"start.json.gz"
SOURCE_EVENTS=SOURCE.with_name("events.json.gz")
OUT=P/"run155"
NODE_FIELDS=("uid","parent","gen","mem","born","live","pc","ptr","reg","child","halt","fault")


def enc(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"))


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def git_blob_sha(b):
    return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()


def decode(v):
    if isinstance(v,list):
        return [decode(x) for x in v]
    if not isinstance(v,dict) or "__asm_type__" not in v:
        return v
    k=v["__asm_type__"]; items=v.get("items",[])
    if k=="bytes": return bytes.fromhex(v["hex"])
    if k=="counter": return Counter({decode(a):decode(b) for a,b in items})
    if k=="defaultdict":
        fs={None:None,"int":int,"float":float,"str":str,"list":list,"set":set,"dict":dict,"bool":bool}
        d=defaultdict(fs[v.get("factory")])
        for a,b in items:d[decode(a)]=decode(b)
        return d
    if k=="tuple": return tuple(decode(x) for x in items)
    if k=="list": return [decode(x) for x in items]
    if k=="set": return set(decode(x) for x in items)
    if k=="dict": return {decode(a):decode(b) for a,b in items}
    raise ValueError("unknown checkpoint type "+repr(k))


def canonical(payload):
    return json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()


def verify_envelope(cp):
    assert set(cp)=={"payload","sha256"}
    p=cp["payload"]
    assert p["format"]=="asm-pool-checkpoint" and p["format_version"]==1
    assert sha256_bytes(canonical(p))==cp["sha256"]
    assert p["last_completed_tick"]==CUT and p["next_tick"]==CUT+1
    return p


def read_input():
    raw=SOURCE.read_bytes()
    assert git_blob_sha(raw)=="eab082c2db58c6d2e63eacca3584be1181d15736"
    with gzip.open(SOURCE,"rt",encoding="utf-8") as f: cp=json.load(f)
    return cp,verify_envelope(cp),raw


def reconstruct_candidate():
    cp,payload,_=read_input()
    state=decode(payload["pool_state"])
    assert isinstance(state,dict)
    nodes={}
    for row in payload["nodes"]:
        fields=decode(row); assert set(fields)==set(NODE_FIELDS)
        n=Node(**fields); assert n.uid not in nodes; nodes[n.uid]=n
    rng=random.Random(); rng.setstate(decode(payload["rng_state"]))
    step_id=payload["step_fn_id"]
    if step_id=="asm_core._bootstrap.state:candidate_step":
        step_fn=bootstrap_candidate_step
    elif step_id=="asm_core.state:candidate_step":
        step_fn=widened_candidate_step
    else:
        raise ValueError("unexpected step function "+repr(step_id))
    state["nodes"]=nodes; state["rng"]=rng; state["step_fn"]=step_fn
    pool=object.__new__(RecursiveDeliveryPool)
    pool.__dict__.update(state)
    assert pool._next_tick==CUT+1 and not pool._ran and not pool._stepping
    # §148 state + §155 state are new at the cut and must start empty.
    added={
      "exchange_events":[],"contribution_events":[],"exchange_config":{"ablate":False},
      "relation_builders":{},"delivery_stride":{},"delivery_counts":{},
      "work_credit":{},"delivery_events":[],"work_events":[]
    }
    for k in added: assert k not in pool.__dict__
    pool.__dict__.update(copy.deepcopy(added))
    # Full inherited node matrix is byte-for-byte the checkpoint node payload.
    expected={decode(x)["uid"]:decode(x)["mem"] for x in payload["nodes"]}
    assert {u:n.mem for u,n in pool.nodes.items()}==expected
    # Input tape and RNG are inherited state, not regenerated.
    tape=pool._input_tape
    assert isinstance(tape,str) and len(tape)>END
    assert hashlib.sha256(tape.encode()).hexdigest()==payload["input_tape_sha256"]
    return pool,cp,payload


def ns(pool):
    return [[n.uid,n.parent,n.gen,list(n.mem),n.born,n.live,n.pc,n.ptr,n.reg,n.child,n.halt,n.fault]
            for _,n in sorted(pool.nodes.items())]


def list_ledgers(pool):
    return {k:v for k,v in vars(pool).items() if isinstance(v,list)}


def checkpoint_snapshot(pool, run_id):
    snapshot = capture_checkpoint(pool, run_id=run_id)
    clone, _, _ = reconstruct_candidate()
    restore_checkpoint(clone, json.loads(canonical(snapshot)))
    assert capture_checkpoint(clone, run_id=run_id) == snapshot
    table, _ = capture_node_tables(pool, run_id=run_id, tick=pool._next_tick - 1)
    uids, matrix = memory_rows_to_matrix(table)
    assert list(uids) == sorted(pool.nodes)
    assert [list(row) for row in matrix] == [n[3] for n in ns(clone)]
    assert capture_checkpoint(pool, run_id=run_id) == snapshot
    return snapshot


def migration_delta(original, start):
    old = original["payload"]
    new = start["payload"]
    old_fields = dict(old["pool_state"]["items"])
    new_fields = dict(new["pool_state"]["items"])
    assert set(new_fields) - set(old_fields) == {
        "exchange_events", "contribution_events", "exchange_config", "relation_builders",
        "delivery_stride", "delivery_counts", "work_credit", "delivery_events", "work_events",
    }
    assert all(new_fields[k] == v for k, v in old_fields.items())
    assert all(old[k] == new[k] for k in old
               if k not in {"run_id", "pool_class", "pool_mro", "profile_record", "pool_state"})
    rebuilt = copy.deepcopy(old)
    rows = []
    for op, path, before, after in _diff(old, new):
        row = dict(op=op, path=path,
                   before_json="" if op == "add" else canonical_json(before),
                   after_json="" if op == "remove" else canonical_json(after))
        rebuilt = apply_delta(rebuilt, row)
        rows.append(row)
    assert rebuilt == new
    return rows


def gz_write(path,data):
    with path.open("wb") as raw:
        with gzip.GzipFile(filename="",mode="wb",fileobj=raw,compresslevel=9,mtime=0) as z:
            z.write(data)


def h(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def prepare():
    pool, cp, payload = reconstruct_candidate()
    assert len(pool.nodes) <= pool.capacity == 3
    assert not pool.delivery_stride and not pool.work_credit and not pool.relation_builders
    start = checkpoint_snapshot(pool, "155-start")
    delta = migration_delta(cp, start)
    raw = SOURCE_EVENTS.read_bytes()
    assert git_blob_sha(raw) == "b408323ed1e4f2e85902eae79c64d34fd34fe690"
    events = json.loads(gzip.decompress(raw))
    fixture, _, _ = reconstruct_candidate()
    grants = []
    for producer, child in ((7, 8), (8, 9)):
        birth, = [e for e in events["events"] if e[0] == "BIRTH" and e[2:4] == [producer, child]]
        reads = [e for e in events["copy_checks"] if e["writer"] == producer
                 and e["recipient"] == child and e["tick"] <= birth[1]]
        expected = None if child == 8 else dict(tick=25582, destination=49, source=90, stride=51)
        assert derive_stride(reads) == expected
        for receipt in reads:
            fixture._update_relation_builder(receipt)
        fixture._grant_birth_relation(birth[1], producer, child)
        assert fixture.delivery_stride.get(child) == (None if expected is None else expected["stride"])
        grants.append(dict(pair=[producer, child], relation=expected))
    report = dict(preflight="PASS", cut=CUT, nodes=sorted(pool.nodes),
                  input_checkpoint_sha256=cp["sha256"], start_checkpoint_sha256=start["sha256"],
                  candidate_profile=pool.profile_record()["profile"], expected_relations=grants)
    return pool, cp, start, delta, report


def preflight():
    print(enc(prepare()[-1]))


def run():
    assert not OUT.exists()
    pool, cp, start, delta, admission = prepare()
    arm=OUT/"candidate"; arm.mkdir(parents=True)
    migration={
      "input_checkpoint_git_blob":"eab082c2db58c6d2e63eacca3584be1181d15736",
      "input_checkpoint_sha256":cp["sha256"],"cut":CUT,
      "candidate_class":"engineering.candidates.u1_recursive_delivery:RecursiveDeliveryPool",
      "added_state":["exchange_events","contribution_events","exchange_config","relation_builders",
                     "delivery_stride","delivery_counts","work_credit","delivery_events","work_events"],
      "physics_change":False,
      "reason":"typed full checkpoint adapter at zero machine steps"
    }
    (OUT/"migration.json").write_text(json.dumps(migration,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (OUT/"start-delta.json").write_text(enc(delta)+"\n",encoding="utf-8")
    (OUT/"preflight.json").write_text(enc(admission)+"\n",encoding="utf-8")
    start_bytes=(json.dumps(start,ensure_ascii=False,sort_keys=True,indent=2)+"\n").encode()
    gz_write(arm/"start.json.gz",start_bytes)

    ledgers=list_ledgers(pool); offsets={k:len(v) for k,v in ledgers.items()}
    attempt_spool = arm/"attempts.jsonl.partial"
    with attempt_spool.open("x", encoding="utf-8", buffering=1) as attempts:
      with (arm/"states.jsonl.gz").open("wb") as raw:
        with gzip.GzipFile(filename="",mode="wb",fileobj=raw,compresslevel=9,mtime=0) as z:
          for t in range(CUT+1,END+1):
            attempts.write(enc(["attempt",t])+"\n")
            pool.step(t)
            attempts.write(enc(["done",t])+"\n")
            z.write((enc([t,ns(pool)])+"\n").encode())
    gz_write(arm/"attempts.jsonl.gz",attempt_spool.read_bytes())
    attempt_spool.unlink()


    ledgers2=list_ledgers(pool)
    events={k:ledgers2[k][offsets.get(k,0):] for k in sorted(ledgers2)}
    gz_write(arm/"events.json.gz",enc(events).encode())

    end=checkpoint_snapshot(pool,"155-end")
    end_bytes=(json.dumps(end,ensure_ascii=False,sort_keys=True,indent=2)+"\n").encode()
    gz_write(arm/"end.json.gz",end_bytes)

    logical={
      "attempts.jsonl":sha256_bytes(gzip.decompress((arm/"attempts.jsonl.gz").read_bytes())),
      "end.json":sha256_bytes(end_bytes),
      "events.json.gz":h(arm/"events.json.gz"),
      "migration.json":h(OUT/"migration.json"),
      "preflight.json":h(OUT/"preflight.json"),
      "start-delta.json":h(OUT/"start-delta.json"),
      "start.json":sha256_bytes(start_bytes),
      "states.jsonl.gz":h(arm/"states.jsonl.gz")
    }
    order=sorted(logical)
    (OUT/"SHA256SUMS").write_text("".join(f"{logical[n]}  {n}\n" for n in order),encoding="utf-8")

    births=[e for e in events.get("events",[]) if e[0]=="BIRTH"]
    result={"new_steps":END-CUT,"births":births,
            "delivery_grants":[e for e in events.get("delivery_events",[]) if e.get("kind")=="grant"],
            "delivery_advances":sum(e.get("kind")=="advance" for e in events.get("delivery_events",[])),
            "program_delivery_advances":sum(e.get("kind")=="advance" and e.get("program_write") for e in events.get("delivery_events",[])),
            "work_spends":sum(e.get("kind")=="spend" and e.get("executed") for e in events.get("work_events",[]))}
    (OUT/"summary.json").write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,ensure_ascii=False,sort_keys=True))


if __name__=="__main__":
    if sys.argv[1:]==["--preflight"]: preflight()
    elif not sys.argv[1:]: run()
    else: raise SystemExit("usage: run155.py [--preflight]")
