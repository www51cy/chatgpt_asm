"""Reconstruct section 195 from checkpoints and raw ledgers with zero steps."""
import csv
from collections import Counter
import gzip
import json
from pathlib import Path
import sys
import run195 as r


def verify(dest):
    for line in (r.O/"SHA256SUMS").read_text().splitlines():
        digest,name=line.split()
        assert digest==r.H((r.O/name).read_bytes())
    status=r.load(r.O/"status.json")
    for x in range(3):
        for v in range(3):
            assert (((x-v)%3)==0)==(x==v)
            assert (((x-v)%3)!=x)==(v!=0)
    opening=r.load(r.O/"start.json.gz")
    original=r.load(r.A/"start.json.gz")
    for key in ("nodes","rng_state","next_tick"):
        assert opening["payload"][key]==original["payload"][key]
    initial=r._decode(r.verify_checkpoint(opening)["pool_state"])
    old=r._decode(r.verify_checkpoint(original)["pool_state"])
    for k in old.keys()-{"_input_tape","input_tape_sha256"}:
        assert old[k]==initial[k]
    assert initial["_input_tape"]==r._decode(r.verify_checkpoint(r.load(r.B/"start.json.gz"))["pool_state"])["_input_tape"]
    end=r.load(r.O/"end.json.gz")
    p=r.exact(end,r._decode(r.verify_checkpoint(end)["pool_state"]),r.C)
    ev=r.load(r.O/"events.json.gz")
    assert all(json.loads(r.enc(getattr(p,k)))==v for k,v in ev.items())
    first=None
    with gzip.open(r.O/"states.jsonl.gz","rt") as states,gzip.open(r.O/"attempts.jsonl.gz","rt") as log:
        ref=r.reference()
        for t in range(68488):
            at,rows=json.loads(next(states))
            bt,base=json.loads(next(ref))
            assert t==at==bt
            assert json.loads(next(log))==["attempt",t] and json.loads(next(log))==["done",t]
            if rows!=base and first is None:
                first=t
        assert not states.read() and not log.read() and next(ref,None) is None
        assert rows==r.row(p) and status["first_difference"]==first
    control=r.load(r.B/"events.json.gz")
    births=lambda ledger:[e for e in ledger["events"] if e[0]=="BIRTH"]
    base_births=births(control)
    result_births=births(ev)
    deliveries=ev["delivery_events"]
    branches=ev["relation_branch_events"]
    facts=[]
    compares=ev["comparison_events"]
    for e in compares:
        kind=e["kind"]
        tick=e["tick"]
        uid,child=e["pair"]
        rec=dict(kind=kind,tick=tick,producer=uid,child=child,source_tick=None,native=None,
                 material=None,result=None)
        if kind=="grant":
            trigger,when=e["witness"]
            assert any(b[1:4]==[tick,uid,child] for b in result_births)
            assert any(d["kind"]=="grant" and d["tick"]==tick and d["uid"]==child for d in deliveries)
            assert any(d["kind"]=="advance" and d["pair"]==[uid,child] and d["tick"]<=tick for d in deliveries)
            if trigger=="branch":
                assert any(b["tick"]==when and b["uid"]==uid and b["child"]==child and b["native_hit"]!=b["relation_hit"] for b in branches)
            else:
                assert trigger=="changed_write" and any(w["kind"]==trigger and w["tick"]==when and w["pair"]==[uid,child] for w in compares)
            rec["source_tick"]=when
        elif kind=="consume":
            prod=e["product"]
            assert any(d["kind"]=="advance" and d["pair"]==[uid,child] and d["tick"]==prod["tick"] and d["address"]==prod["address"] and d["source"]["value"]==prod["value"] for d in deliveries)
            assert any(g["kind"]=="grant" and g["tick"]==e["grant_tick"] and g["pair"][1]==uid for g in compares)
            assert (e["native"]-prod["value"])%3==e["result"]
            assert any(t["op"]==1 and t["tick"]==tick and t["uid"]==uid and t["ptr"]==e["ptr"] for t in ev["trace"])
            rec.update(source_tick=prod["tick"],native=e["native"],material=prod["value"],result=e["result"])
        else:
            assert kind=="changed_write"
            assert any(d["kind"]=="advance" and d["pair"]==[uid,child] and d["tick"]==tick and d["source"]["tick"]==e["read_tick"] and d["source"]["value"]==e["value"] for d in deliveries)
            assert any(t["op"]==2 and t["arg"]==0 and t["tick"]==tick and t["uid"]==uid and t["ptr"]==e["address"] and t["reg"]==e["value"] for t in ev["trace"])
            rec.update(source_tick=e["read_tick"],result=e["value"])
        facts.append(rec)
    with dest.with_suffix(".csv").open("w",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=("kind","tick","producer","child","source_tick","native","material","result"),lineterminator="\n")
        writer.writeheader()
        writer.writerows(facts)
    same_ledgers=[k for k in control if control[k]==ev.get(k)]
    successor=compares[-1]["pair"][1]
    def outcome(ledger):
        birth,=[b for b in births(ledger) if b[3]==successor]
        return dict(program=birth[5],alloc=[e[:4] for e in ledger["events"] if e[0]=="ALLOC" and e[2]==successor],
                    grants=[d for d in ledger["delivery_events"] if d["kind"]=="grant" and d["uid"]==successor],
                    advances=[d["tick"] for d in ledger["delivery_events"] if d["kind"]=="advance" and d["pair"][0]==successor])
    before,after=outcome(control),outcome(ev)
    differences=[48+i for i,(a,b) in enumerate(zip(before["program"],after["program"])) if a!=b]
    r.write(dest,dict(counts=dict(Counter(e["kind"] for e in compares)),births=[b[:5] for b in result_births],
        control_successor=before,candidate_successor=after,differing_birth_addresses=differences,
        first13_exact=base_births[:13]==result_births[:13],exact_births=base_births==result_births,common_exact_ledgers=same_ledgers,
        common_changed_ledgers=sorted(set(control)-set(same_ledgers)),first_difference=first,
        steps=p._next_tick,peak=status["peak"]))


if __name__=="__main__":
    verify(Path(sys.argv[1]))
