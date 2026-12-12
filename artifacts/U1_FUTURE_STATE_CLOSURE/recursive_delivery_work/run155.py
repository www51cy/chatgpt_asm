"""§155 one-shot bounded run: recursive delivery relation + conserved work recycle."""
import copy
import gzip
import hashlib
import json
import sys
from pathlib import Path

P = Path(__file__).resolve().parent
sys.path.insert(0, str(P.parent / "allocation_arc_continuity"))
import run138 as old

from engineering.candidates.u1_allocation_arc_continuity import AllocationArcContinuityPool
from engineering.candidates.u1_recursive_delivery import RecursiveDeliveryPool, derive_stride
from incremental_checkpoint import _diff, apply_delta, canonical_json

r = old.r
CUT, END = 22565, 26245
SOURCE = P.parent / "allocation_arc_continuity" / "run138" / "arc"
OUT = P / "run155"


def H(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_json_gz(path):
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        return json.load(stream)


def deterministic_gzip(src, dst):
    src, dst = Path(src), Path(dst)
    with src.open("rb") as source, dst.open("wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw,
                           compresslevel=9, mtime=0) as target:
            for chunk in iter(lambda: source.read(1024 * 1024), b""):
                target.write(chunk)


def gzip_text_bytes(path, data):
    path = Path(path)
    with path.open("wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw,
                           compresslevel=9, mtime=0) as target:
            target.write(data)


def prepare():
    _, _, fresh = r.prepare()
    restore = old.previous.prior.f.restore
    cp = load_json_gz(SOURCE / "start.json.gz")
    control = restore(cp, lambda: fresh(AllocationArcContinuityPool))
    assert control._next_tick == CUT + 1
    old.audit_matrix(control, cp, CUT)

    candidate = copy.deepcopy(control)
    candidate.__class__ = RecursiveDeliveryPool
    candidate.exchange_events = []
    candidate.contribution_events = []
    candidate.exchange_config = {"ablate": False}
    candidate.relation_builders = {}
    candidate.delivery_stride = {}
    candidate.delivery_counts = {}
    candidate.work_credit = {}
    candidate.delivery_events = []
    candidate.work_events = []

    alt = r.capture_checkpoint(candidate, run_id=cp["payload"]["run_id"])
    before = dict(cp["payload"]["pool_state"]["items"])
    after = dict(alt["payload"]["pool_state"]["items"])
    added = set(after) - set(before)
    assert added == {
        "exchange_events", "contribution_events", "exchange_config",
        "relation_builders", "delivery_stride", "delivery_counts",
        "work_credit", "delivery_events", "work_events",
    }
    assert all(after[key] == value for key, value in before.items())

    rebuilt = copy.deepcopy(cp["payload"])
    delta = []
    for op, path, old_value, new_value in _diff(cp["payload"], alt["payload"]):
        row = dict(
            op=op, path=path,
            before_json="" if op == "add" else canonical_json(old_value),
            after_json="" if op == "remove" else canonical_json(new_value),
        )
        rebuilt = apply_delta(rebuilt, row)
        delta.append(row)
    assert rebuilt == alt["payload"]

    factory = lambda: fresh(RecursiveDeliveryPool)
    candidate = restore(alt, factory)
    assert old.audit_matrix(candidate, alt, CUT) == old.audit_matrix(control, cp, CUT)
    return candidate, alt, delta, factory, restore


def preflight():
    prepare()
    events = load_json_gz(SOURCE / "events.json.gz")
    observed = {}
    for birth in [event for event in events["events"] if event[0] == "BIRTH"]:
        parent, child, tick = birth[2], birth[3], birth[1]
        checks = [
            check for check in events["copy_checks"]
            if check["writer"] == parent and check["recipient"] == child
            and check["tick"] <= tick
        ]
        observed[f"{parent}->{child}"] = derive_stride(checks)
    assert observed.get("7->8") is None
    assert observed.get("8->9") is not None
    print(json.dumps(dict(preflight="PASS", relation_seeds=observed),
                     ensure_ascii=False, sort_keys=True))


def run():
    pool, start_cp, delta, factory, restore = prepare()
    OUT.mkdir(exist_ok=False)
    arm = OUT / "candidate"
    arm.mkdir()

    start_plain = arm / "start.json"
    r.write_checkpoint(start_plain, start_cp)
    logical = {"start.json": H(start_plain)}
    deterministic_gzip(start_plain, arm / "start.json.gz")
    start_plain.unlink()

    delta_path = OUT / "start-delta.json"
    delta_path.write_text(r.enc(delta) + "\n", encoding="utf-8")
    logical["start-delta.json"] = H(delta_path)

    offsets = {name: len(values) for name, values in r.logs(pool).items()}
    custom_offsets = dict(
        delivery_events=len(pool.delivery_events),
        work_events=len(pool.work_events),
    )

    attempts_plain = arm / "attempts.jsonl"
    states_path = arm / "states.jsonl.gz"
    with attempts_plain.open("x", encoding="utf-8", buffering=1) as ledger:
        with states_path.open("wb") as raw:
            with gzip.GzipFile(filename="", mode="wb", fileobj=raw,
                               compresslevel=9, mtime=0) as gz:
                for tick in range(CUT + 1, END + 1):
                    ledger.write(r.enc(["attempt", tick]) + "\n")
                    pool.step(tick)
                    ledger.write(r.enc(["done", tick]) + "\n")
                    gz.write((r.enc([tick, r.ns(pool)]) + "\n").encode("utf-8"))

    logical["attempts.jsonl"] = H(attempts_plain)
    deterministic_gzip(attempts_plain, arm / "attempts.jsonl.gz")
    attempts_plain.unlink()
    logical["states.jsonl.gz"] = H(states_path)

    events = {
        name: values[offsets[name]:]
        for name, values in r.logs(pool).items()
    }
    events["delivery_events"] = pool.delivery_events[custom_offsets["delivery_events"]:]
    events["work_events"] = pool.work_events[custom_offsets["work_events"]:]
    events_path = arm / "events.json.gz"
    gzip_text_bytes(events_path, r.enc(events).encode("utf-8"))
    logical["events.json.gz"] = H(events_path)

    end_cp = r.capture_checkpoint(pool, run_id="155-candidate-end")
    end_plain = arm / "end.json"
    r.write_checkpoint(end_plain, end_cp)
    logical["end.json"] = H(end_plain)
    old.audit_matrix(restore(end_cp, factory), end_cp, END)
    deterministic_gzip(end_plain, arm / "end.json.gz")
    end_plain.unlink()

    manifest_order = [
        "attempts.jsonl", "end.json", "events.json.gz",
        "start-delta.json", "start.json", "states.jsonl.gz",
    ]
    (OUT / "SHA256SUMS").write_text(
        "".join(f"{logical[name]}  {name}\n" for name in manifest_order),
        encoding="utf-8",
    )

    births = [event for event in events["events"] if event[0] == "BIRTH"]
    summary = dict(
        new_steps=END - CUT,
        births=births,
        exchanges=events.get("exchange_events", []),
        delivery_grants=[
            event for event in events["delivery_events"]
            if event["kind"] == "grant"
        ],
        delivery_advances=sum(
            event["kind"] == "advance" for event in events["delivery_events"]),
        program_delivery_advances=sum(
            event["kind"] == "advance" and event["program_write"]
            for event in events["delivery_events"]),
        work_spends=sum(
            event["kind"] == "spend" and event["executed"]
            for event in events["work_events"]),
    )
    (OUT / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True))


def main():
    if sys.argv[1:] == ["--preflight"]:
        preflight()
        return
    assert not sys.argv[1:]
    run()


if __name__ == "__main__":
    main()
