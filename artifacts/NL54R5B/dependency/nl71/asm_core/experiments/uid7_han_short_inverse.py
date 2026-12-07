"""Solve a bounded input sequence and rank it by sources retained at seal."""
import csv
from copy import deepcopy
from hashlib import sha256

from asm_core.csv_export import write_bundle
from asm_core.experiments.uid7_han_copy_retention import (
    FollowProbe, ROOT, address, decode_code, flat, follow, replace, tape_for_choice0, unpack,
)

CUT, END, WATCH = 88993, 92530, 59


def candidates(pool, tick, active, source, exclude, limit):
    node = pool.nodes[7]
    state = unpack(node.mem[:48])
    result = {}
    for cp in range(0x4e00, 0x5e00):
        char = chr(cp)
        if char == pool.input_tape[tick]:
            continue
        updated = flat(pool.step_fn(state, char))
        target = address(updated)
        if target in exclude or (target in active and target != source) or target in result:
            continue
        if int.from_bytes(sha256(bytes(updated)).digest()[:8], "big") % 27 == 0:
            continue
        result[target] = char
        if len(result) == limit:
            break
    return [(target, char) for target, char in sorted(
        result.items(), key=lambda item: (item[0] != source, item[0] < 48, item[0]))]


def advance(pool, tick, active):
    start, checks, events = len(pool.writes), len(pool.copy_checks), len(pool.events)
    pool.step(tick)
    actual = {(c["tick"], c["ptr"]) for c in pool.copy_checks[checks:]
              if c["writer"] == 7 and c["recipient"] == 9 and c["actual_read"]}
    for w in pool.writes[start:]:
        a = w["address"]
        if w["uid"] == 9 and a >= 48:
            if (tick, a) in actual:
                active.add(a)
            else:
                active.discard(a)
    return next((e for e in pool.events[events:] if e[0] == "BIRTH" and e[2:4] == (7, 9)), None)


def run(prefix, initial, first=None, second=False):
    pool, active = deepcopy(prefix), initial.copy()
    edits, birth = [], None
    for tick in range(CUT, END + 1):
        node = pool.nodes.get(7)
        if not node:
            break
        source = pool.reg_source.get(7)
        options = []
        if tick == CUT and first:
            options = [first]
        elif (second and len(edits) == 1 and CUT < tick <= CUT + 180 and source
              and source["op"] == 1 and node.pc == 4 and not node.halt and not node.fault):
            op, arg = decode_code(node.mem[64:68])
            if op == 3 and arg % 3 == 1:
                target = address(flat(pool.step_fn(unpack(node.mem[:48]), pool.input_tape[tick])))
                if target in active and target != source["ptr"]:
                    options = candidates(pool, tick, active, source["ptr"], {WATCH}, 4)
        if options:
            target, char = options[0]
            replace(pool, tick, char)
            edits.append((tick, target, char))
        birth = advance(pool, tick, active)
        if options:
            move = next(e for e in reversed(pool.flow_events) if e["tick"] == tick and e["uid"] == 7)
            assert move["next_ptr"] == target
        if birth:
            break
    return pool.input_tape, dict(tape_sha=pool.input_tape_sha256, seal=birth[1] if birth else None,
                                 observed_through=tick, final_sources=len(active),
                                 retained_59=WATCH in active, edits=len(edits)), edits


def main():
    text = list(tape_for_choice0())
    with (ROOT / "uid7_han_copy_retention_edits.csv").open(encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            text[int(row["tick"])] = row["replacement"]
    prefix = FollowProbe("".join(text))
    active = set()
    for tick in range(CUT):
        advance(prefix, tick, active)
    assert WATCH in active and len(active) == 11
    source = prefix.reg_source[7]["ptr"]
    assert source == 1
    options = candidates(prefix, CUT, active, source, {WATCH}, 6)
    results = [run(prefix, active)]
    for first in options:
        results.extend(run(prefix, active, first, second) for second in (False, True))
    assert (results[0][1]["seal"], results[0][1]["final_sources"]) == (89159, 10)
    best = max((r for r in results if r[1]["seal"]), key=lambda r: (
        r[1]["retained_59"], r[1]["final_sources"], -r[1]["edits"]))
    checked, *_ = follow(best[0], "verification", end=END)
    assert (checked["seal"], checked["final_sources"], checked["tape_sha"]) == (
        best[1]["seal"], best[1]["final_sources"], best[1]["tape_sha"])
    rows, edits = [], []
    for i, (_, summary, changes) in enumerate(results):
        name = "control" if i == 0 else f"sequence{i}"
        rows.append(dict(run_id=name, **summary, replay_verified=summary is best[1]))
        edits.extend(dict(run_id=name, tick=t, uid=7, target=a, replacement=c) for t, a, c in changes)
    write_bundle(ROOT, dict(runs=rows, tables={
        "edits": dict(columns=list(edits[0]), rows=edits)}), prefix="uid7_han_short_inverse_")


if __name__ == "__main__":
    main()
