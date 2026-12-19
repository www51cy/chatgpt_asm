"""Reconstruct section 196 effects from raw states, writes and actual instructions."""
import csv
import gzip
import json
from pathlib import Path
import sys
import run196 as r
from asm_core._bootstrap.isa import decode_code


def verify(dest):
    for line in (r.OUT/"SHA256SUMS").read_text().splitlines():
        digest,name=line.split()
        assert r.H((r.OUT/name).read_bytes())==digest
    status=r.load(r.OUT/"status.json")
    s=r.target()
    hit,=status["hit"]
    assert s==status["spec"]
    t=s["tick"]
    producer,child=s["pair"]
    address=s["address"]
    start=r.load(r.OUT/"common.json.gz")
    state=r._decode(r.verify_checkpoint(start)["pool_state"])
    r.exact(start,state,r.Base)
    assert start["payload"]["next_tick"]==t
    assert dict(state["production_contracts"][tuple(s["pair"])]["cells"])[address]==s["value"]
    reference=r.load(r.RAW/"events.json.gz")
    candidate=r.load(r.OUT/"events.json.gz")
    end=r.load(r.OUT/"end.json.gz")
    pool=r.exact(end,r._decode(r.verify_checkpoint(end)["pool_state"]),r.Withdrawal)
    assert all(json.loads(r.enc(getattr(pool,k)))==v for k,v in candidate.items())
    first=None
    differences=0
    preimage=None
    continuity=True
    with gzip.open(r.OUT/"attempts.jsonl.gz","rt") as log,gzip.open(r.OUT/"states.jsonl.gz","rt") as states:
        for i in range(2):
            with gzip.open(r.RAW/f"seg{i:02d}/states.jsonl.gz","rt") as ref:
                for line in ref:
                    at,base=json.loads(line)
                    tick,rows=json.loads(next(states))
                    assert at==tick
                    assert json.loads(next(log))==["attempt",at] and json.loads(next(log))==["done",at]
                    if s["ancestor"]["tick"]<=at<=s["condition_created"]:
                        n,=[n for n in base if n[0]==producer]
                        continuity=continuity and n[3][address]==s["value"]
                    if at==t-1:
                        preimage=base
                    if rows!=base:
                        differences+=1
                        if first is None:first=at
        assert not log.read() and not states.read()
    assert preimage==r.row(r.exact(start,state,r.Base)) and first==status["first"]
    def collect(ev):
        writes=[w for w in ev["trace"] if w["uid"]==producer and w["child"]==child and (w["op"],w["arg"])==(2,0)]
        slot,=[w for w in writes if w["tick"]==t]
        born=[e for e in ev["events"] if e[0]=="BIRTH" and e[2:4]==s["pair"]]
        pc=s["writer_pc"]
        word=born[0][5][4*pc:4*pc+4] if born else None
        executed=sorted((f for k in ("flow_events","trace") for f in ev[k] if f["uid"]==child and f["pc"]==pc),key=lambda e:e["tick"])
        return dict(write=slot,word=word,decoded=decode_code(word) if word else None,
                    executed=executed[:1],birth=born[0] if born else None,
                    condition_cell_writes=[w for w in writes if w["ptr"]==address],
                    next_alloc=[e[:4] for e in ev["events"] if e[0]=="ALLOC" and e[2]==child],
                    next_advances=[e["tick"] for e in ev["delivery_events"] if e["kind"]=="advance" and e["pair"][0]==child],
                    births=[e[:5] for e in ev["events"] if e[0]=="BIRTH"])
    a,b=collect(reference),collect(candidate)
    assert a["write"]["ptr"]==hit["normal"] and b["write"]["ptr"]==hit["withdrawn"]
    assert a["write"]["reg"]==b["write"]["reg"]==s["value"]
    changes=[48+i for i,(x,y) in enumerate(zip(a["birth"][5],b["birth"][5])) if x!=y] if a["birth"] and b["birth"] else None
    r.write(dest,dict(control=a,withdrawal=b,changed_birth_addresses=changes,condition_value_continuous_at_tick_boundaries=continuity,
                      first=first,different_node_ticks=differences,steps=status["steps"],peak=status["peak"]))
    with dest.with_suffix(".csv").open("w",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(["arm","tick","value","write_address","birth_tick","writer_word","first_writer_execution","next_allocations","next_deliveries"])
        for arm,result in (("control",a),("withdrawal",b)):
            writer.writerow([arm,t,result["write"]["reg"],result["write"]["ptr"],result["birth"][1] if result["birth"] else "",
                             r.enc(result["word"]),result["executed"][0]["tick"] if result["executed"] else "",len(result["next_alloc"]),len(result["next_advances"])])


if __name__=="__main__":
    r.Withdrawal.__module__="__main__"
    verify(Path(sys.argv[1]))
