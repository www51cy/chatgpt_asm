"""Complete the original fixed-law lifetime on its already sealed input tape."""

import gzip
import json
from pathlib import Path
import sys

from checkpoint import capture_checkpoint

TASK = Path(__file__).resolve().parent
ROOT = TASK.parents[2]
PREVIOUS = TASK.parent / "production_relation_causality"
OUT = TASK / "run165"
sys.path.insert(0, str(PREVIOUS))

from run163 import assert_restore, enc, gz, H, load, ns
from run163 import preflight as original_run


def prepare():
    spec = json.loads((TASK / "protocol165.json").read_text())
    for name, digest in spec["inputs"].items():
        assert H((ROOT / name).read_bytes()) == digest, name
    original = original_run()
    start = original["terminal"]
    factual = PREVIOUS / "run163" / "fact"
    assert load(factual / "end.json.gz") == start
    pool = assert_restore(start, original["fresh"])
    tape = pool.input_tape
    assert pool._next_tick == spec["first"]
    assert H(tape.encode()) == start["payload"]["input_tape_sha256"]
    assert len(tape) == pool.budget == spec["end"] + 1
    assert len(tape) - pool._next_tick == spec["max_steps"]
    assert pool.capacity == 3 and pool.ttl == 40000
    prefix = original["events"]
    archived = load(factual / "events.json.gz")
    assert prefix == archived
    with gzip.open(factual / "states.jsonl.gz", "rt") as stream:
        last_tick, last_nodes = None, None
        for line in stream:
            last_tick, last_nodes = json.loads(line)
    assert last_tick + 1 == pool._next_tick
    assert last_nodes == ns(pool) == original["states"][last_tick]

    evidence = json.loads((PREVIOUS / "evidence_run163.json").read_text())["factual"]
    grant, = evidence["successor_grant"]
    assert grant in prefix["delivery_events"]
    recipient = grant["uid"]
    assert pool.delivery_stride[recipient] == grant["stride"]
    assert not evidence["successor_allocations"] and evidence["successor_relation_uses"] == 0
    assert len(pool.nodes) == pool.capacity
    expires = [
        dict(uid=uid, born=node.born, deadline=node.born + pool.ttl)
        for uid, node in sorted(pool.nodes.items())
    ]
    assert all(pool._next_tick < u["deadline"] < len(tape) for u in expires)
    report = dict(cut=start["sha256"], first=pool._next_tick, last_input=len(tape) - 1,
                  max_steps=spec["max_steps"], deadline_if_still_resident=expires,
                  inherited_unused_grant=grant, capacity=pool.capacity, ttl=pool.ttl,
                  tape_sha256=start["payload"]["input_tape_sha256"])
    return original, pool, start, report


def run():
    assert not OUT.exists()
    original, pool, start, report = prepare()
    OUT.mkdir()
    (OUT / "preflight.json").write_text(enc(report) + "\n")
    gz(OUT / "start.json.gz", enc(start).encode())
    offsets = {key: len(rows) for key, rows in vars(pool).items() if isinstance(rows, list)}
    status = "TAPE_COMPLETE"
    completed = 0
    spool = OUT / "attempts.jsonl"
    with spool.open("x", encoding="utf-8", buffering=1) as journal, \
            gzip.open(OUT / "states.jsonl.gz", "wt", encoding="utf-8") as states:
        for tick in range(report["first"], report["last_input"] + 1):
            if not any(node.live for node in pool.nodes.values()):
                status = "NO_LIVE"
                break
            journal.write(enc(["attempt", tick]) + "\n")
            pool.step(tick)
            completed += 1
            journal.write(enc(["done", tick]) + "\n")
            states.write(enc([tick, ns(pool)]) + "\n")
    gz(OUT / "attempts.jsonl.gz", spool.read_bytes())
    spool.unlink()
    events = {key: rows[offsets[key]:] for key, rows in vars(pool).items() if isinstance(rows, list)}
    gz(OUT / "events.json.gz", enc(events).encode())
    terminal = capture_checkpoint(pool, run_id="165-end")
    gz(OUT / "end.json.gz", enc(terminal).encode())
    assert_restore(terminal, original["fresh"])
    result = dict(status=status, done=completed, last=pool._next_tick - 1,
                  ttl_removals=events["removed"],
                  lifecycle=[x[:5] for x in events["events"] if x[0] in ("ALLOC", "BIRTH", "RECLAIM")])
    (OUT / "status.json").write_text(enc(result) + "\n")
    names = ("preflight.json", "start.json", "end.json", "attempts.jsonl",
             "states.jsonl.gz", "events.json.gz", "status.json")
    lines = []
    for name in names:
        path = OUT / name
        data = path.read_bytes() if path.exists() else gzip.decompress(path.with_name(name + ".gz").read_bytes())
        lines.append(f"{H(data)}  {name}\n")
    (OUT / "SHA256SUMS").write_text("".join(lines))
    print(enc(result), flush=True)


if __name__ == "__main__":
    assert __debug__
    if sys.argv[1:] == ["--preflight"]:
        print(enc(prepare()[-1]))
    else:
        assert not sys.argv[1:]
        run()
