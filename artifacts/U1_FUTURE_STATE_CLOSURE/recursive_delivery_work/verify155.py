"""§155 v2 zero-step verifier. Reads raw records only; never advances the machine."""
from __future__ import annotations
import gzip,hashlib,json,os
from collections import Counter,defaultdict
from pathlib import Path

from checkpoint import verify_checkpoint
from incremental_checkpoint import apply_delta
from run155 import SOURCE, checkpoint_snapshot, decode, ns, reconstruct_candidate, restore_checkpoint
P=Path(__file__).resolve().parent; RUN=P/"run155"; ARM=RUN/"candidate"
CUT,END,CAPACITY,PROGRAM_BASE=22565,26245,3,48

def H(b): return hashlib.sha256(b).hexdigest()
def gun(path): return gzip.decompress(Path(path).read_bytes())
def loadgz(path): return json.loads(gun(path))
def linesgz(path): return [json.loads(x) for x in gun(path).decode().splitlines() if x]

def manifest():
    d={}
    for line in (RUN/"SHA256SUMS").read_text().splitlines():
        h,n=line.split(maxsplit=1);d[n]=h
    assert set(d)=={"attempts.jsonl","end.json","events.json.gz","migration.json","preflight.json","start-delta.json","start.json","states.jsonl.gz"}
    assert H(gun(ARM/"attempts.jsonl.gz"))==d["attempts.jsonl"]
    assert H(gun(ARM/"end.json.gz"))==d["end.json"]
    assert H((ARM/"events.json.gz").read_bytes())==d["events.json.gz"]
    for name in ("migration.json","preflight.json","start-delta.json"):
        assert H((RUN/name).read_bytes())==d[name]
    assert H(gun(ARM/"start.json.gz"))==d["start.json"]
    assert H((ARM/"states.jsonl.gz").read_bytes())==d["states.jsonl.gz"]
    return d

def main():
    m=manifest()
    mig=json.loads((RUN/"migration.json").read_text())
    assert mig["input_checkpoint_git_blob"]=="eab082c2db58c6d2e63eacca3584be1181d15736"
    assert mig["cut"]==CUT and mig["physics_change"] is False
    start = loadgz(ARM/"start.json.gz")
    end = loadgz(ARM/"end.json.gz")
    start_payload = verify_checkpoint(start)
    end_payload = verify_checkpoint(end)
    old = verify_checkpoint(loadgz(SOURCE))
    for row in json.loads((RUN/"start-delta.json").read_text()):
        old = apply_delta(old, row)
    assert old == start_payload
    assert start_payload["next_tick"] == CUT+1 and end_payload["next_tick"] == END+1
    for cp in (start, end):
        target,_,_ = reconstruct_candidate()
        restore_checkpoint(target, cp)
        assert checkpoint_snapshot(target, cp["payload"]["run_id"]) == cp
    attempts=linesgz(ARM/"attempts.jsonl.gz")
    assert len(attempts)==2*(END-CUT)
    for i,t in enumerate(range(CUT+1,END+1)):
        assert attempts[2*i]==["attempt",t] and attempts[2*i+1]==["done",t]
    states=linesgz(ARM/"states.jsonl.gz")
    assert len(states)==END-CUT and [x[0] for x in states]==list(range(CUT+1,END+1))
    assert ns(target)==states[-1][1]
    events=loadgz(ARM/"events.json.gz")
    trace=events.get("trace",[])
    per=Counter(e["tick"] for e in trace)
    assert max(per.values(),default=0)<=CAPACITY
    births=[e for e in events.get("events",[]) if e[0]=="BIRTH"]
    assert any(e[:4]==["BIRTH",24230,7,8] for e in births)
    assert any(e[:4]==["BIRTH",25793,8,9] for e in births)
    exchange=events.get("exchange_events",[])
    assert len(exchange)==1 and (exchange[0]["parent"],exchange[0]["child"])==(8,9)
    allocations=[e for e in events.get("events",[]) if e[0]=="ALLOC" and e[2]==9]
    assert allocations and allocations[0][:4]==["ALLOC",25801,9,10]
    delivery=events.get("delivery_events",[])
    grants=[e for e in delivery if e.get("kind")=="grant"]
    seed=next(e for e in grants if e.get("uid")==9 and e.get("origin")=="final_cross_program_relation")
    assert (seed["producer"], seed["relation_tick"], seed["source"], seed["destination"], seed["stride"]) == (
        8, 25582, 90, 49, 51,
    )
    advances=[e for e in delivery if e.get("kind")=="advance"]
    idx=defaultdict(list)
    for e in trace: idx[(e["tick"],e["uid"])].append(e)
    for e in advances:
        p,c=e["pair"]
        hits=[x for x in idx[(e["tick"],p)] if x["op"]==2 and x["arg"]==0 and x["child"]==c and x["ptr"]==e["address"] and x["reg"]==e["source"]["value"]]
        assert hits and e["target"]==(e["address"]+e["stride"])%92 and e["source"]["op"] in (1,6)
    writes=[e for e in trace if e["uid"]==9 and e["op"]==2 and e["arg"]==0 and e["child"]==10]
    pw=[e for e in writes if e["ptr"]>=PROGRAM_BASE]
    paddr=sorted({e["ptr"] for e in pw})
    b910=[e for e in births if e[2]==9 and e[3]==10]
    recursive=[e for e in grants if e.get("uid")==10 and e.get("origin")=="completed_delivery_relation"]
    work=events.get("work_events",[])
    spends=[e for e in work if e.get("kind")=="spend" and e.get("executed")]
    end10=next((n for n in map(decode,end_payload["nodes"]) if n["uid"]==10),None)
    if b910:
        assert len(paddr)==44 and end10 is not None
        verdict="PRODUCTIVE_RECURSIVE_ORGANIZATION_POSITIVE" if recursive else "PRODUCTIVE_BIRTH_WITHOUT_RELATION_REGRANT"
    elif pw:
        verdict="PROGRAM_DELIVERY_POSITIVE_NO_BIRTH"
    else:
        verdict="CONSTRUCTION_NEGATIVE_NO_PROGRAM_DELIVERY"
    result={
      "prereg_commit":os.environ.get("SECTION155_PREREG_COMMIT"),
      "new_steps":END-CUT,"manifest":m,
      "resource_exchange":{"tick":exchange[0]["tick"],"retired":exchange[0]["retired"],"parent":8,"child":9},
      "allocation_9_to_10":allocations[0],
      "history_relation_seed":seed,
      "work":{"executed_extra_slots":len(spends),"max_trace_slots_per_tick":max(per.values(),default=0)},
      "delivery":{"advances":len(advances),"child_writes":len(writes),"program_writes":len(pw),"unique_program_addresses":len(paddr),"program_addresses":paddr},
      "postbirth_parent_contributions":events.get("contribution_events",[]),
      "birth_9_to_10":b910,"recursive_relation_grants":recursive,
      "endpoint_child10_filled":sum(v is not None for v in end10["mem"]) if end10 else None,
      "verdict":verdict,
      "boundary":"One engineered fixed meta-law on the preregistered matched historical input; no opening-state generality or autonomous invention claim."
    }
    print(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2))

if __name__=="__main__": main()
