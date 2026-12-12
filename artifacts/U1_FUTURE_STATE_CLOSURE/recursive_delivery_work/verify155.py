"""§155 zero-step verifier and outcome classifier. Never advances the machine."""
import gzip
import hashlib
import json
import os
from collections import Counter, defaultdict
from pathlib import Path

P = Path(__file__).resolve().parent
RUN = P / "run155"
ARM = RUN / "candidate"
CONTROL = P.parent / "topological_resource_exchange" / "run148" / "exchange"
CUT, END, CAPACITY = 22565, 26245, 3
N, PROGRAM_BASE = 92, 48


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def read_gz(path):
    with gzip.open(path, "rb") as stream:
        return stream.read()


def verify_manifest():
    entries = {}
    for line in (RUN / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, name = line.split(None, 1)
        entries[name.strip()] = digest
    expected = {
        "attempts.jsonl", "end.json", "events.json.gz",
        "start-delta.json", "start.json", "states.jsonl.gz",
    }
    assert set(entries) == expected
    for name, digest in entries.items():
        if name == "start-delta.json":
            data = (RUN / name).read_bytes()
        elif name in ("events.json.gz", "states.jsonl.gz"):
            data = (ARM / name).read_bytes()
        else:
            data = read_gz(ARM / (name + ".gz"))
        assert sha_bytes(data) == digest, name
    return entries


def load_states(path):
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        rows = [json.loads(line) for line in stream if line.strip()]
    return dict(rows)


def node(states, tick, uid):
    return next((row for row in states[tick] if row[0] == uid), None)


def main():
    manifest = verify_manifest()
    with gzip.open(ARM / "events.json.gz", "rt", encoding="utf-8") as stream:
        events = json.load(stream)
    with gzip.open(CONTROL / "events.json.gz", "rt", encoding="utf-8") as stream:
        control_events = json.load(stream)
    states = load_states(ARM / "states.jsonl.gz")
    control_states = load_states(CONTROL / "states.jsonl.gz")
    assert list(states) == list(range(CUT + 1, END + 1))
    assert list(control_states) == list(states)

    attempts = read_gz(ARM / "attempts.jsonl.gz").decode("utf-8").splitlines()
    assert len(attempts) == 2 * (END - CUT)
    for index, tick in enumerate(range(CUT + 1, END + 1)):
        assert json.loads(attempts[2 * index]) == ["attempt", tick]
        assert json.loads(attempts[2 * index + 1]) == ["done", tick]

    trace = events["trace"]
    per_tick = Counter(entry["tick"] for entry in trace)
    assert max(per_tick.values(), default=0) <= CAPACITY

    ordinary_births = [
        event for event in events["events"]
        if event[0] == "BIRTH" and event[1] <= 25793
    ]
    control_births = [
        event for event in control_events["events"]
        if event[0] == "BIRTH" and event[1] <= 25793
    ]
    assert ordinary_births == control_births
    assert any(event[:4] == ["BIRTH", 25793, 8, 9]
               for event in ordinary_births)

    exchanges = events.get("exchange_events", [])
    assert len(exchanges) == 1
    exchange = exchanges[0]
    assert (exchange["parent"], exchange["child"]) == (8, 9)
    allocations = [
        event for event in events["events"]
        if event[0] == "ALLOC" and event[2] == 9
    ]
    assert allocations and allocations[0][3] == 10

    delivery = events.get("delivery_events", [])
    grants = [event for event in delivery if event["kind"] == "grant"]
    seed_grants = [
        event for event in grants
        if event.get("origin") == "final_cross_program_relation"
    ]
    assert seed_grants
    seed = next(event for event in seed_grants if event["uid"] == 9)
    assert seed["producer"] == 8
    assert seed["stride"] and seed["stride"] % 2 == 1

    trace_index = defaultdict(list)
    for entry in trace:
        trace_index[(entry["tick"], entry["uid"])].append(entry)
    advances = [event for event in delivery if event["kind"] == "advance"]
    for event in advances:
        assert event["target"] == (event["address"] + event["stride"]) % N
        assert event["source"]["op"] in (1, 6)
        parent, child = event["pair"]
        hits = [
            entry for entry in trace_index[(event["tick"], parent)]
            if entry["op"] == 2 and entry["arg"] == 0
            and entry["child"] == child and entry["ptr"] == event["address"]
            and entry["reg"] == event["source"]["value"]
        ]
        assert hits, event

    work = events.get("work_events", [])
    grants_work = [event for event in work if event["kind"] == "grant"]
    assert grants_work and grants_work[0]["uid"] == 9
    spends = [
        event for event in work
        if event["kind"] == "spend" and event["executed"]
    ]

    first_diff = next(
        (tick for tick in states if states[tick] != control_states[tick]), None)

    child_writes = [
        entry for entry in trace
        if entry["uid"] == 9 and entry["op"] == 2 and entry["arg"] == 0
        and entry["child"] == 10
    ]
    program_writes = [
        entry for entry in child_writes if entry["ptr"] >= PROGRAM_BASE
    ]
    unique_program = sorted({entry["ptr"] for entry in program_writes})
    unique_all = sorted({entry["ptr"] for entry in child_writes})

    births_910 = [
        event for event in events["events"]
        if event[0] == "BIRTH" and event[2] == 9 and event[3] == 10
    ]
    birth_tick = births_910[0][1] if births_910 else None
    recursive_grants = [
        event for event in grants
        if event.get("uid") == 10
        and event.get("origin") == "completed_delivery_relation"
    ]

    if birth_tick is not None:
        born = node(states, birth_tick, 10)
        assert born is not None and all(value is not None for value in born[3])
        assert len(unique_program) == 44
        verdict = (
            "PRODUCTIVE_RECURSIVE_ORGANIZATION_POSITIVE"
            if recursive_grants else
            "PRODUCTIVE_BIRTH_WITHOUT_RELATION_REGRANT"
        )
    elif program_writes:
        verdict = "PROGRAM_DELIVERY_POSITIVE_NO_BIRTH"
    else:
        verdict = "CONSTRUCTION_NEGATIVE_NO_PROGRAM_DELIVERY"

    result = dict(
        prereg_commit=os.environ.get("SECTION155_PREREG_COMMIT"),
        new_steps=END - CUT,
        manifest=manifest,
        first_difference_vs_archived_exchange=first_diff,
        resource_exchange=dict(
            tick=exchange["tick"], retired=exchange["retired"],
            parent=exchange["parent"], child=exchange["child"]),
        allocation_9_to_10=allocations[0],
        history_relation_seed=seed,
        work=dict(
            grants=len(grants_work),
            executed_extra_slots=len(spends),
            max_trace_slots_per_tick=max(per_tick.values(), default=0)),
        delivery=dict(
            advances=len(advances),
            child_writes=len(child_writes),
            unique_child_addresses=len(unique_all),
            program_writes=len(program_writes),
            unique_program_addresses=len(unique_program),
            program_addresses=unique_program),
        postbirth_parent_contributions=events.get("contribution_events", []),
        birth_9_to_10=births_910,
        recursive_relation_grants=recursive_grants,
        endpoint_child10_filled=(
            sum(value is not None for value in node(states, END, 10)[3])
            if node(states, END, 10) is not None else None),
        verdict=verdict,
        boundary=(
            "Single matched history and engineered fixed meta-law. The stride "
            "is generated from actual prior production history; work credit "
            "reallocates a retired live instruction opportunity. This does not "
            "prove opening-state generality or autonomous invention of the meta-law."
        ),
    )
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
