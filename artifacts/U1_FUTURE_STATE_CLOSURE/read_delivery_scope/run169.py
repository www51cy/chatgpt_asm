"""One exact §168 replay and one matched READ-admission counterfactual."""

import gzip
import json
from pathlib import Path
import sys

from asm_core._bootstrap.node import Node
from checkpoint import capture_checkpoint
from engineering.candidates.u1_read_delivery_scope import ReadDeliveryScopePool

TASK = Path(__file__).resolve().parent
ROOT = TASK.parents[2]
PREVIOUS = TASK.parent / "pending_slot_step"
OUT = TASK / "run169"
sys.path.insert(0, str(PREVIOUS))

from run168 import assert_restore, checkpoint_delta, enc, gz, H, load, ns
from run168 import prepare as prepare_reference
from verify_run163 import frames, validate_files


def dump(path, obj):
    path.write_text(enc(obj) + "\n")


def prepare():
    spec = json.loads((TASK / "protocol169.json").read_text())
    for name, digest in spec["inputs"].items():
        assert H((ROOT / name).read_bytes()) == digest, name
    pool, start, fresh, _, _ = prepare_reference()
    raw = PREVIOUS / "run168"
    assert validate_files(raw) == 7
    assert start == load(raw / "start.json.gz")
    end = load(raw / "end.json.gz")
    states = frames(raw, 0, spec["end"])
    events = load(raw / "events.json.gz")
    pair = tuple(spec["pair"])
    uid, child = pair
    assert ["ALLOC", spec["cut"], uid, child] in events["events"]
    grant, = [g for g in events["delivery_events"] if g["kind"] == "grant" and g["uid"] == uid]
    assert grant["tick"] < spec["cut"] and grant["stride"] == 85
    writes = [r for r in events["trace"]
              if (r["uid"], r["child"], r["op"], r["arg"]) == (uid, child, 2, 0)]
    first = writes[0]
    reader, = [r for r in events["trace"]
               if r["uid"] == uid and spec["cut"] <= r["tick"] < first["tick"] and r["op"] in (1, 6)]
    assert reader["op"] == 1
    assert not [r for r in events["delivery_events"] if r["kind"] == "advance" and tuple(r["pair"]) == pair]

    # Reuse the actual first READ and the preceding node rows to test scope only.
    test = fresh()
    test.nodes = {row[0]: Node(*row) for row in states[first["tick"] - 1]}
    test.trace = [reader]
    test.delivery_stride[uid] = grant["stride"]
    node = test.nodes[uid]
    node.pc, node.ptr, node.reg = first["pc"], first["ptr"], first["reg"]
    source = dict(reader, value=first["reg"])
    assert test._scope(node, source) is None
    test.__class__ = ReadDeliveryScopePool
    test.read_scope_pair = pair
    assert test._scope(node, source) == pair
    assert test._scope(node, dict(source, value=(source["value"] + 1) % 3)) is None
    test.trace = []
    assert test._scope(node, source) is None
    projection = dict(pair=pair, cut=spec["cut"], donor_tick=reader["tick"], first_write=first["tick"],
                      scope_control=False, scope_admitted=True, parent_grant=grant,
                      original_native_writes=len(writes), original_native_address=first["ptr"])
    return spec, pool, start, fresh, end, states, events, projection


def run():
    assert not OUT.exists()
    spec, pool, start, fresh, original_end, control, old_events, projection = prepare()
    OUT.mkdir()
    dump(OUT / "preflight.json", projection)
    gz(OUT / "factual_start.json.gz", enc(start).encode())
    offsets = {key: len(rows) for key, rows in vars(pool).items() if isinstance(rows, list)}
    cut = None
    journal = OUT / "factual_attempts.jsonl"
    with journal.open("x", encoding="utf-8", buffering=1) as trace:
        for tick in range(spec["end"] + 1):
            trace.write(enc(["attempt", tick]) + "\n")
            pool.step(tick)
            trace.write(enc(["done", tick]) + "\n")
            assert ns(pool) == control[tick], tick
            if tick == spec["cut"]:
                cut = capture_checkpoint(pool, run_id="169-factual-cut")
                gz(OUT / "cut.json.gz", enc(cut).encode())
    replayed = {key: rows[offsets[key]:] for key, rows in vars(pool).items() if isinstance(rows, list)}
    assert json.loads(enc(replayed)) == old_events
    assert capture_checkpoint(pool, run_id="168-end") == original_end
    gz(OUT / "factual_attempts.jsonl.gz", journal.read_bytes())
    journal.unlink()
    dump(OUT / "fact.json", dict(steps=spec["end"] + 1, ledger_families=len(replayed),
                                 identical_rows=len(control), exact_end=original_end["sha256"]))

    run_arm(spec, fresh, cut)


def run_arm(spec, fresh, cut):
    assert not (OUT / "start.json.gz").exists() and not (OUT / "attempts.jsonl").exists()
    pool = assert_restore(cut, fresh)
    pool.__class__ = ReadDeliveryScopePool
    pool.read_scope_pair = list(spec["pair"])
    arm = capture_checkpoint(pool, run_id=cut["payload"]["run_id"])
    checkpoint_delta(cut, arm, ("pool_class", "pool_mro", "profile_record"), (), ("read_scope_pair",))
    def fresh_intervention():
        candidate = fresh()
        candidate.__class__ = ReadDeliveryScopePool
        candidate.read_scope_pair = []
        return candidate

    pool = assert_restore(arm, fresh_intervention)
    gz(OUT / "start.json.gz", enc(arm).encode())
    offsets = {key: len(rows) for key, rows in vars(pool).items() if isinstance(rows, list)}
    done = 0
    peak = 0
    journal = OUT / "attempts.jsonl"
    with journal.open("x", encoding="utf-8", buffering=1) as trace, \
            gzip.open(OUT / "states.jsonl.gz", "wt", encoding="utf-8") as states:
        for tick in range(spec["cut"] + 1, spec["end"] + 1):
            if not any(n.live for n in pool.nodes.values()):
                break
            before = len(pool.trace) + len(pool.flow_events)
            trace.write(enc(["attempt", tick]) + "\n")
            pool.step(tick)
            trace.write(enc(["done", tick]) + "\n")
            states.write(enc([tick, ns(pool)]) + "\n")
            done += 1
            peak = max(peak, len(pool.trace) + len(pool.flow_events) - before)
            assert peak <= pool.capacity and len(pool.nodes) <= pool.capacity
    terminal = capture_checkpoint(pool, run_id="169-end")
    gz(OUT / "end.json.gz", enc(terminal).encode())
    assert_restore(terminal, fresh_intervention)
    events = {key: rows[offsets[key]:] for key, rows in vars(pool).items() if isinstance(rows, list)}
    gz(OUT / "events.json.gz", enc(events).encode())
    gz(OUT / "attempts.jsonl.gz", journal.read_bytes())
    journal.unlink()
    result = dict(arm_steps=done, last=pool._next_tick - 1, peak_slots=peak,
                  lifecycle=[x[:5] for x in events["events"] if x[0] in ("ALLOC", "BIRTH", "RECLAIM")])
    assert done + spec["end"] + 1 <= spec["max_steps"]
    dump(OUT / "result.json", result)
    names = ("preflight.json", "factual_start.json", "factual_attempts.jsonl", "fact.json",
             "cut.json", "start.json", "end.json", "attempts.jsonl", "states.jsonl.gz",
             "events.json.gz", "result.json")
    lines = []
    for name in names:
        path = OUT / name
        data = path.read_bytes() if path.exists() else gzip.decompress(path.with_name(name + ".gz").read_bytes())
        lines.append(f"{H(data)}  {name}\n")
    if (OUT / "failure.json").exists():
        lines.append(f"{H((OUT / 'failure.json').read_bytes())}  failure.json\n")
    (OUT / "SHA256SUMS").write_text("".join(lines))
    print(enc(result), flush=True)


def resume_arm():
    spec, _, start, fresh, reference_end, states, events, _ = prepare()
    failure = json.loads((OUT / "failure.json").read_text())
    for name, digest in failure["preserved_artifacts"].items():
        assert H((OUT / name).read_bytes()) == digest, name
    assert failure["arm_steps"] == 0
    assert load(OUT / "factual_start.json.gz") == start
    fact = json.loads((OUT / "fact.json").read_text())
    assert fact["steps"] == fact["identical_rows"] == len(states)
    assert fact["ledger_families"] == len(events) and fact["exact_end"] == reference_end["sha256"]
    with gzip.open(OUT / "factual_attempts.jsonl.gz", "rt") as trace:
        for tick in states:
            assert json.loads(next(trace)) == ["attempt", tick]
            assert json.loads(next(trace)) == ["done", tick]
        assert not trace.read()
    cut = load(OUT / "cut.json.gz")
    recovered = assert_restore(cut, fresh)
    assert recovered._next_tick == spec["cut"] + 1 and ns(recovered) == states[spec["cut"]]
    run_arm(spec, fresh, cut)


if __name__ == "__main__":
    assert __debug__
    if sys.argv[1:] == ["--preflight"]:
        print(enc(prepare()[-1]))
    elif sys.argv[1:] == ["--resume-arm"]:
        resume_arm()
    else:
        assert not sys.argv[1:]
        run()
