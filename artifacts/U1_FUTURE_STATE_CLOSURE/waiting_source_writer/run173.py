"""Single original-opening trial against archived §172."""
import csv
import gzip
import json
from pathlib import Path
import sys
from checkpoint import capture_checkpoint
from engineering.candidates.u1_waiting_source_writer import WaitingSourceWriterPool, child_writer

TASK = Path(__file__).resolve().parent
ROOT = TASK.parents[2]
PREVIOUS = TASK.parent / "native_resource_handoff"
OUT = TASK / "run173"
sys.path.insert(0, str(PREVIOUS))
from run172 import assert_restore, checkpoint_delta, dump, enc, gz, H, load, ns
from run172 import prepare as prepare_reference
from verify_run163 import frames, validate_files


def prepare():
    spec = json.loads((TASK / "protocol173.json").read_text())
    for name, digest in spec["inputs"].items():
        assert H((ROOT / name).read_bytes()) == digest, name
    raw = PREVIOUS / "run172"
    _, _, _, _, base_start, _, base_factory = prepare_reference()
    assert load(raw / "start.json.gz") == base_start and validate_files(raw) == 7
    states = frames(raw, 0, spec["end"])
    events = load(raw / "events.json.gz")
    with (PREVIOUS / "overlap172.csv").open(newline="") as stream:
        changes = list(csv.DictReader(stream))
    lost = next(row for row in changes if not row["child_writer_pcs"])
    uid, tick = int(lost["producer"]), int(lost["tick"])
    memory = lambda t: next(row[3] for row in states[t] if row[0] == uid)
    before, after = memory(tick - 1), memory(tick)
    ports = [pc for pc in range(11) if child_writer(before, pc)]
    assert len(ports) == 1 and not any(child_writer(after, pc) for pc in range(11))
    writes = [r for r in events["trace"] if r["uid"] == uid and r["tick"] < tick
              and r["child"] == -1 and r["pc"] == ports[0] and (r["op"], r["arg"]) == (2, 0)]
    assert writes
    def fresh():
        p = base_factory()
        p.__class__ = WaitingSourceWriterPool
        p.waiting_writer_events = []
        return p
    pool = assert_restore(base_start, base_factory)
    pool.__class__ = WaitingSourceWriterPool
    pool.waiting_writer_events = []
    start = capture_checkpoint(pool, run_id="173-opening")
    checkpoint_delta(base_start, start, ("run_id", "pool_class", "pool_mro", "profile_record"), (),
                     ("waiting_writer_events",))
    projection = dict(reference=base_start["sha256"], first_absent=tick, writer=ports[0],
                      last_attempt=writes[-1], start=start["sha256"])
    return spec, states, events, projection, start, assert_restore(start, fresh), fresh


def run():
    assert not OUT.exists()
    spec, control, _, projection, start, pool, fresh = prepare()
    OUT.mkdir()
    dump(OUT / "preflight.json", projection)
    gz(OUT / "start.json.gz", enc(start).encode())
    offsets = {key: len(rows) for key, rows in vars(pool).items() if isinstance(rows, list)}
    done = 0
    peak = 0
    modified = False
    journal = OUT / "attempts.jsonl"
    with (
        journal.open("x", encoding="utf-8", buffering=1) as trace,
        gzip.open(OUT / "states.jsonl.gz", "wt", encoding="utf-8") as states,
    ):
        for tick in range(spec["end"] + 1):
            if not any(node.live for node in pool.nodes.values()):
                break
            slots_before = len(pool.trace) + len(pool.flow_events)
            handoff_before = len(pool.waiting_writer_events)
            trace.write(enc(["attempt", tick]) + "\n")
            pool.step(tick)
            trace.write(enc(["done", tick]) + "\n")
            row = ns(pool)
            states.write(enc([tick, row]) + "\n")
            modified |= len(pool.waiting_writer_events) > handoff_before
            if not modified:
                assert row == control[tick], tick
            done += 1
            peak = max(peak, len(pool.trace) + len(pool.flow_events) - slots_before)
            assert peak <= pool.capacity and len(row) <= pool.capacity

    terminal = capture_checkpoint(pool, run_id="173-terminal")
    gz(OUT / "end.json.gz", enc(terminal).encode())
    assert_restore(terminal, fresh)
    events = {key: rows[offsets[key]:] for key, rows in vars(pool).items() if isinstance(rows, list)}
    gz(OUT / "events.json.gz", enc(events).encode())
    gz(OUT / "attempts.jsonl.gz", journal.read_bytes())
    journal.unlink()
    status = dict(done=done, last=pool._next_tick - 1, peak_slots=peak,
                  lifecycle=[x[:5] for x in events["events"] if x[0] in ("ALLOC", "BIRTH", "RECLAIM")])
    dump(OUT / "status.json", status)
    names = ("preflight.json", "start.json", "end.json", "attempts.jsonl",
             "states.jsonl.gz", "events.json.gz", "status.json")
    lines = []
    for name in names:
        path = OUT / name
        data = path.read_bytes() if path.exists() else gzip.decompress(path.with_name(name + ".gz").read_bytes())
        lines.append(f"{H(data)}  {name}\n")
    (OUT / "SHA256SUMS").write_text("".join(lines))
    print(enc(status), flush=True)


if __name__ == "__main__":
    assert __debug__
    if sys.argv[1:] == ["--preflight"]:
        print(enc(prepare()[3]))
    else:
        assert not sys.argv[1:]
        run()
