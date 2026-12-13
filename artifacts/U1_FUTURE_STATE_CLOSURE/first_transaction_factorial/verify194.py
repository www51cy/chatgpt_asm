"""Rebuild the four-arm result from raw event ledgers without machine steps."""
import csv
import gzip
import json
from pathlib import Path
import sys
import trial194 as trial

base = trial.base
task = trial.TASK


def measure(ledger, pair):
    uid, child = pair
    events = ledger["events"]
    delivery = ledger["delivery_events"]
    def birth(p, c):
        return next((e[1] for e in events if e[0] == "BIRTH" and e[2:4] == [p,c]), None)
    def advances(p, c):
        return sum(e["kind"] == "advance" and e["pair"] == [p,c] for e in delivery)
    hits = ledger.get("withdrawal_hits", [])
    branch = [e for e in ledger["relation_branch_events"] if [e["uid"],e["child"]] == pair]
    return dict(branch=len(branch), branch_withdrawn=sum("relation_hit" in e for e in hits),
                scope_withdrawn=sum("native_ptr" in e for e in hits), advances=advances(uid,child),
                native_child_writes=sum(e["uid"]==uid and e["child"]==child and (e["op"],e["arg"])==(2,0)
                                        for e in ledger["trace"]),
                first_birth=birth(uid,child), grant=next((e["stride"] for e in delivery
                if e["kind"]=="grant" and e["uid"]==child), None),
                next_advances=advances(child,child+1), next_birth=birth(child,child+1))


def verify(destination):
    ref = base.load(base.RAW / "events.json.gz")
    with (base.REFERENCE / "chain191.csv").open() as f:
        first = next(csv.DictReader(f))
    pair = [int(first[k]) for k in ("parent","child")]
    rows = []
    for arm, directory in (("11",base.RAW),("01",base.OUT),("10",task/"10"),("00",task/"00")):
        ledger = base.load(directory/"events.json.gz")
        if arm.endswith("0"):
            for line in (directory/"SHA256SUMS").read_text().splitlines():
                digest, name = line.split()
                assert base.H((directory/name).read_bytes()) == digest
            start = base.load(directory/"start.json.gz")
            original = base.load(base.RAW/"start.json.gz")
            for key in ("nodes","rng_state","next_tick"):
                assert start["payload"][key] == original["payload"][key]
            start_state = base._decode(base.verify_checkpoint(start)["pool_state"])
            assert start_state.pop("withdrawal") == {"pair":pair}
            assert start_state.pop("withdrawal_hits") == []
            assert start_state == base._decode(original["payload"]["pool_state"])
            before = [e for e in ref["events"] if e[0]=="BIRTH"][:12]
            assert [e for e in ledger["events"] if e[0]=="BIRTH"][:12] == before
            with gzip.open(directory/"attempts.jsonl.gz","rt") as log:
                for tick in range(57344,68488):
                    for tag in ("attempt","done"):
                        assert json.loads(next(log)) == [tag,tick]
                assert not log.read()
            cp = base.load(directory/"end.json.gz")
            state = base._decode(base.verify_checkpoint(cp)["pool_state"])
            cls = trial.DeliveryWithdrawalPool if arm=="10" else trial.BothWithdrawn
            pool = base.exact(cp,state,cls)
            assert all(json.loads(base.enc(getattr(pool,k)))==v for k,v in ledger.items())
            assert pool._next_tick == 68488
        rows.append(dict(arm=arm,**measure(ledger,pair)))
    with destination.open("w",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__=="__main__":
    trial.BothWithdrawn.__module__ = "__main__"
    verify(Path(sys.argv[1]))
