"""One fixed original-opening reciprocal-use calculation."""

import csv
import gzip
import json
from pathlib import Path
import sys

from asm_core._bootstrap.state import candidate_step, flat, unpack
from checkpoint import capture_checkpoint
from engineering.candidates.u1_reciprocal_relation_use import ReciprocalRelationUsePool, return_address

TASK = Path(__file__).resolve().parent
ROOT = TASK.parents[2]
SOURCE = TASK.parent / "production_relation_causality"
OUT = TASK / "run164"
sys.path.insert(0, str(SOURCE))

from run163 import assert_restore, checkpoint_delta, enc, gz, H, load, ns
from run163 import preflight as baseline


def forecast(ctx, fact):
    """Derive a candidate activation and native-law prediction from sealed events."""
    parent, sender = ctx["pair"]
    birth, = [e for e in fact["events"] if e[0] == "BIRTH" and tuple(e[2:4]) == (parent, sender)]
    grant, = [e for e in fact["delivery_events"] if e["kind"] == "grant" and e["uid"] == sender]
    if birth[5][ctx["witness"]["base"] - 48:ctx["witness"]["base"] - 44] != ctx["witness"]["word"]:
        return None
    soft = {(e["tick"], e["pc"]) for e in fact["soft_events"] if e["uid"] == sender}
    for index, slot in enumerate(fact["trace"]):
        tick, value = slot["tick"], slot["reg"]
        if (slot["uid"] != sender or tick <= birth[1]
                or (slot["pc"], slot["op"], slot["arg"], slot["child"])
                != (ctx["witness"]["writer_pc"], 2, 0, -1) or value not in (1, 2)
                or (tick, slot["pc"]) not in soft):
            continue
        receipt = next(e for e in reversed(fact["trace"][:index]) if e["uid"] == sender and e["op"] in (1, 6))
        address = receipt["arg"] if receipt["op"] == 6 and receipt["arg"] < 8 else receipt["ptr"]
        target = return_address(address, grant["stride"])
        if target is None:
            continue
        row = next(node for node in ctx["states"][tick] if node[0] == parent)
        return dict(tick=tick, sender=sender, producer=parent, stride=grant["stride"],
                    writer_pc=slot["pc"], source_tick=receipt["tick"], source_address=address,
                    target=target, value=value, before=row[3][target],
                    after=(row[3][target] + value) % 3)


def native_update(memory, tape_char):
    return list(flat(candidate_step(unpack(memory), tape_char)))


def prepare():
    spec = json.loads((TASK / "protocol164.json").read_text())
    for name, sha in spec["inputs"].items():
        assert H((ROOT / name).read_bytes()) == sha, name
    ctx = baseline()
    assert spec["end"] == max(ctx["states"]) and spec["max_steps"] == spec["end"] + 1
    fact = load(SOURCE / "run163/fact/events.json.gz")
    negative = load(SOURCE / "run163/writer_use_off/events.json.gz")
    assert fact == ctx["events"]
    with (SOURCE / "evidence_run163.csv").open() as stream:
        paired = list(csv.DictReader(stream))
    actual = [r for r in fact["delivery_events"] if r["kind"] == "advance"]
    assert len(paired) == len(actual) == 92
    assert [(int(r["write_tick"]), int(r["value"]), int(r["factual_address"])) for r in paired] == [
        (r["tick"], r["source"]["value"], r["address"]) for r in actual
    ]
    positive = forecast(ctx, fact)
    assert positive is not None and forecast(ctx, negative) is None
    assert (positive["after"] - positive["value"]) % 3 == positive["before"]

    old = assert_restore(ctx["start"], ctx["fresh"])
    old.__class__ = ReciprocalRelationUsePool
    old.reciprocal_receipts = {}
    old.reciprocal_events = []
    start = capture_checkpoint(old, run_id="164-opening")
    checkpoint_delta(ctx["start"], start, ("run_id", "pool_class", "pool_mro", "profile_record"),
                     (), ("reciprocal_receipts", "reciprocal_events"))
    fresh = lambda: ctx["fresh"](ReciprocalRelationUsePool)
    assert_restore(start, fresh)
    tick = positive["tick"]
    producer = positive["producer"]
    previous = next(node[3][:48] for node in ctx["states"][tick] if node[0] == producer)
    predicted = previous.copy()
    predicted[positive["target"]] = positive["after"]
    next_char = old.input_tape[tick + 1]
    result = native_update(predicted, next_char)
    control = native_update(previous, next_char)
    differences = [[i, a, b] for i, (a, b) in enumerate(zip(control, result, strict=True)) if a != b]
    assert differences
    return ctx, old, start, fresh, dict(expected_return=positive, predicted_next_state_changes=differences,
                                       input_codepoint=ord(next_char), matched_prior_supplies=len(paired))


def run():
    assert not OUT.exists()
    ctx, pool, start, fresh, projection = prepare()
    OUT.mkdir()
    end_tick = max(ctx["states"])
    (OUT / "preflight.json").write_text(enc(projection) + "\n")
    gz(OUT / "start.json.gz", enc(start).encode())
    offsets = {key: len(rows) for key, rows in vars(pool).items() if isinstance(rows, list)}
    with (OUT / "attempts.jsonl").open("x", encoding="utf-8", buffering=1) as trace, \
            gzip.open(OUT / "states.jsonl.gz", "wt", encoding="utf-8") as states:
        for tick in range(end_tick + 1):
            trace.write(enc(["attempt", tick]) + "\n")
            pool.step(tick)
            trace.write(enc(["done", tick]) + "\n")
            row = ns(pool)
            states.write(enc([tick, row]) + "\n")
            if not pool.reciprocal_events:
                assert row == ctx["states"][tick], tick
    events = {key: rows[offsets[key]:] for key, rows in vars(pool).items() if isinstance(rows, list)}
    gz(OUT / "events.json.gz", enc(events).encode())
    end = capture_checkpoint(pool, run_id="164-end")
    gz(OUT / "end.json.gz", enc(end).encode())
    assert_restore(end, fresh)
    spool = OUT / "attempts.jsonl"
    gz(OUT / "attempts.jsonl.gz", spool.read_bytes())
    spool.unlink()
    files = ("attempts.jsonl", "start.json", "end.json", "states.jsonl.gz",
             "events.json.gz", "preflight.json")
    checks = []
    for name in files:
        path = OUT / name
        data = path.read_bytes() if path.exists() else gzip.decompress(path.with_name(name + ".gz").read_bytes())
        checks.append(f"{H(data)}  {name}\n")
    (OUT / "SHA256SUMS").write_text("".join(checks))
    print(enc(dict(steps=end_tick + 1, returns=pool.reciprocal_events)), flush=True)


if __name__ == "__main__":
    assert __debug__
    if sys.argv[1:] == ["--preflight"]:
        print(enc(prepare()[-1]))
    else:
        assert not sys.argv[1:]
        run()
