"""§155 v2 one-shot runner: direct restore from sealed §138 cut checkpoint.

This adapter changes only how the already-preregistered candidate is loaded.
No machine step from §155 was executed before this adapter was frozen.
"""
from __future__ import annotations
import copy, gzip, hashlib, json, random, sys
from collections import Counter, defaultdict
from pathlib import Path

from asm_core._bootstrap.node import Node
from asm_core._bootstrap.state import candidate_step as bootstrap_candidate_step
from asm_core.state import candidate_step as widened_candidate_step
from engineering.candidates.u1_recursive_delivery import RecursiveDeliveryPool

P=Path(__file__).resolve().parent
CUT,END=22565,26245
SOURCE=P.parent/"allocation_arc_continuity"/"run138"/"arc"/"start.json.gz"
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


def checkpoint_snapshot(pool,run_id):
    # A simple lossless scientific snapshot; the sealed input remains the canonical restart source.
    return {"run_id":run_id,"last_completed_tick":pool._next_tick-1,
            "next_tick":pool._next_tick,"nodes":ns(pool),
            "rng_state":repr(pool.rng.getstate()),
            "input_cursor":pool._next_tick,
            "input_tape_sha256":hashlib.sha256(pool._input_tape.encode()).hexdigest(),
            "profile":pool.profile_record(),
            "runtime":{k:v for k,v in vars(pool).items()
                       if k not in {"nodes","rng","step_fn","_input_tape"}
                       and not isinstance(v,list)}}


def gz_write(path,data):
    with path.open("wb") as raw:
        with gzip.GzipFile(filename="",mode="wb",fileobj=raw,compresslevel=9,mtime=0) as z:
            z.write(data)


def h(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def preflight():
    pool,cp,p= reconstruct_candidate()
    assert cp["sha256"]==sha256_bytes(canonical(p))
    assert len(pool.nodes)<=pool.capacity
    # No target UID/address/tick is configured in the candidate.
    assert not pool.delivery_stride and not pool.work_credit and not pool.relation_builders
    print(enc({"preflight":"PASS","cut":CUT,"nodes":[x[0] for x in ns(pool)],
               "input_checkpoint_sha256":cp["sha256"],
               "candidate_profile":pool.profile_record()["profile"]}))


def run():
    pool,cp,payload=reconstruct_candidate()
    assert not OUT.exists()
    arm=OUT/"candidate"; arm.mkdir(parents=True)
    migration={
      "input_checkpoint_git_blob":"eab082c2db58c6d2e63eacca3584be1181d15736",
      "input_checkpoint_sha256":cp["sha256"],"cut":CUT,
      "candidate_class":"engineering.candidates.u1_recursive_delivery:RecursiveDeliveryPool",
      "added_state":["exchange_events","contribution_events","exchange_config","relation_builders",
                     "delivery_stride","delivery_counts","work_credit","delivery_events","work_events"],
      "physics_change":False,
      "reason":"direct checkpoint adapter after Actions failed before step zero"
    }
    (OUT/"migration.json").write_text(json.dumps(migration,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    start=checkpoint_snapshot(pool,"155-start")
    start_bytes=(json.dumps(start,ensure_ascii=False,sort_keys=True,indent=2)+"\n").encode()
    gz_write(arm/"start.json.gz",start_bytes)

    ledgers=list_ledgers(pool); offsets={k:len(v) for k,v in ledgers.items()}
    attempts=[]
    with (arm/"states.jsonl.gz").open("wb") as raw:
      with gzip.GzipFile(filename="",mode="wb",fileobj=raw,compresslevel=9,mtime=0) as z:
        for t in range(CUT+1,END+1):
          attempts.append(["attempt",t])
          pool.step(t)
          attempts.append(["done",t])
          z.write((enc([t,ns(pool)])+"\n").encode())
    gz_write(arm/"attempts.jsonl.gz",("".join(enc(x)+"\n" for x in attempts)).encode())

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
      "start.json":sha256_bytes(start_bytes),
      "states.jsonl.gz":h(arm/"states.jsonl.gz")
    }
    order=["attempts.jsonl","end.json","events.json.gz","migration.json","start.json","states.jsonl.gz"]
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
