"""Reconcile the attempted §135 comparison without any machine replay."""

import csv
import gzip
import json
from pathlib import Path
import sys


def load(path):
    with gzip.open(path, "rt") as stream:
        return json.load(stream)


def frames(path):
    with gzip.open(path, "rt") as stream:
        return dict(map(json.loads, stream))


def verify(run, original, table):
    sealed = original / "run134/11"
    fact = frames(run / "fact/states.jsonl.gz")
    other = frames(run / "withdraw/states.jsonl.gz")
    baseline = frames(sealed / "states.jsonl.gz")
    assert list(fact) == list(other) == list(range(22566, 23056))
    assert fact == other and all(row == baseline[tick] for tick, row in fact.items())
    for arm in ("fact", "withdraw"):
        with (run / arm / "attempts.jsonl").open() as stream:
            for tick in range(22566, 23056):
                assert json.loads(next(stream)) == ["attempt", tick]
                assert json.loads(next(stream)) == ["done", tick]
            assert not stream.read()
    events = load(run / "fact/events.json.gz")
    source_events = load(sealed / "events.json.gz")
    mutation, = [e for e in events["generic_writes"] if e["tick"] == 22671 and e["uid"] == 6]
    revival, = [e for e in events["revivals"] if e["tick"] == 22671 and e["uid"] == 6]
    read, = [e for e in events["trace"] if e["tick"] == 22671 and e["uid"] == 6]
    assert (mutation["address"], mutation["old"], mutation["new"], mutation["changed"]) == (61, 1, 0, 1)
    assert mutation in source_events["generic_writes"]
    assert revival in source_events["revivals"] and revival["old_pc"] == 11
    assert (read["pc"], read["op"]) == (0, 1)
    assert next(row for row in fact[22670] if row[0] == 6)[6] == 11
    alloc, = [e for e in events["events"] if e[0] == "ALLOC" and e[2] == 6]
    birth, = [e[:5] for e in events["events"] if e[0] == "BIRTH" and e[2] == 6]
    checks = [e for e in events["copy_checks"] if e["writer"] == 6 and
              e["recipient"] == 7 and e["actual_read"]]
    assert alloc == ["ALLOC", 22674, 6, 7] and birth == ["BIRTH", 23055, 6, 7, 7]
    assert len(checks) == 45 and {(e["source"]["pc"], e["pc"]) for e in checks} == {(7, 5)}
    with (original / "final_sources134.csv").open() as stream:
        sources = {int(row["address"]): row for row in csv.DictReader(stream)
                   if row["parent"] == "5" and row["child"] == "6"}
    assert tuple(int(sources[i]["value"]) for i in (60, 61)) == (0, 1)
    assert all(next(row for row in baseline[t] if row[0] == 6)[3][60:62] == [0, 1]
               for t in range(22565, 22671))
    with table.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("tick", "uid", "phase", "pc", "action"))
        writer.writerows([(22569, 6, "ISA", 3, "inherited READ"),
                          (22671, 6, "gate", 11, "address 61 changes 1 to 0"),
                          (22671, 6, "ISA", 0, "READ after revival"),
                          (22674, 6, "ISA", 3, "ALLOC UID7"),
                          (23055, 6, "ISA", 6, "SEAL UID7")])
    return dict(paired_attempts=980, equal_node_rows_per_arm=490, gate_pc=11,
                post_revival_dispatch_pc=0, factual_alloc=alloc, factual_birth=birth,
                factual_verified_reads=45, status="INVALID_INTERVENTION",
                scoped_source_rows=[sources[60], sources[61]])


if __name__ == "__main__":
    print(json.dumps(verify(*(Path(arg).resolve() for arg in sys.argv[1:])), sort_keys=True))
