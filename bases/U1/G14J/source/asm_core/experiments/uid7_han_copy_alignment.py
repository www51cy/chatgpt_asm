"""Check whether input selection can repeatedly align UID7 program reads and writes."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from hashlib import sha256

from asm_core._bootstrap.isa import decode_code
from asm_core._bootstrap.state import flat, unpack
from asm_core.csv_export import write_bundle
from asm_core.experiments.uid4_first_verified_copy_screen import replace
from asm_core.experiments.uid4_guarded_input_tape import ROOT, address
from asm_core.experiments.uid7_han_early_seal_followthrough import FollowProbe
from asm_core.experiments.uid5_han_joint_window import han_tape
from asm_core.tests.reproduce_d12 import coverage

START, END, LIMIT, ATTEMPTS = 85854, 90000, 16, 24


def choose(pool, node, tick, target, rank, alphabet_end):
    state = unpack(node.mem[:48])
    if address(flat(pool.step_fn(state, pool.input_tape[tick]))) == target:
        return None
    first = None
    for code in range(0x4e00, alphabet_end):
        char = chr(code)
        updated = flat(pool.step_fn(state, char))
        if address(updated) != target:
            continue
        if int.from_bytes(sha256(bytes(updated)).digest()[:8], "big") % 27 == 0:
            continue
        if first is None:
            first = char
        if rank == 0:
            return char
        rank -= 1
    return first


def follow(prefix, rank, wide):
    pool = deepcopy(prefix)
    name = "control" if rank is None else f"choice{rank}"
    edits = []
    attempts = 0
    for tick in range(START, END + 1):
        node = pool.nodes.get(7)
        if not node:
            break
        char = None
        source = pool.reg_source.get(7)
        if (rank is not None and len(edits) < LIMIT and (wide or attempts < ATTEMPTS) and node.pc == 4
                and not node.halt and not node.fault and source and source["op"] == 1
                and source["tick"] == tick - 1 and 48 <= source["ptr"] < 92):
            op, arg = decode_code(node.mem[64:68])
            if op == 3 and arg % 3 == 1:
                attempts += 1
                char = choose(pool, node, tick, source["ptr"], rank, 0xa000 if wide else 0x5e00)
                if char:
                    replace(pool, tick, char)
        pool.step(tick)
        if char:
            event = next(e for e in reversed(pool.flow_events)
                         if e["uid"] == 7 and e["tick"] == tick)
            assert event["next_ptr"] == source["ptr"]
            edits.append(dict(run_id=name, tick=tick, uid=7, address=source["ptr"],
                              source_tick=source["tick"], replacement=char))
        if any(e[0] == "BIRTH" and e[2:4] == (7, 9) for e in pool.events):
            break

    birth = next((e for e in pool.events if e[0] == "BIRTH" and e[2:4] == (7, 9)), None)
    actual = {(e["tick"], e["ptr"]): e["source"]["tick"] for e in pool.copy_checks
              if e["writer"] == 7 and e["recipient"] == 9 and e["actual_read"]}
    current, peak = set(), 0
    rows = []
    for w in pool.writes:
        if w["uid"] != 9 or w["address"] < 48:
            continue
        a, t = w["address"], w["tick"]
        if (t, a) in actual:
            current.add(a)
            peak = max(peak, len(current))
            rows.append(dict(run_id=name, tick=t, uid=9, address=a, source_tick=actual[t, a],
                             program_sources=len(current)))
        else:
            current.discard(a)
    if birth:
        assert len(current) == coverage(pool, 9, 7, birth[1], birth[-1])
    for edit in edits:
        edit["read_became_verified_write"] = edit["source_tick"] in actual.values()
    return dict(run_id=name, tape_sha=pool.input_tape_sha256, observed_through=tick,
                screened_occurrences=attempts, edits=len(edits),
                edits_with_verified_write=sum(e["read_became_verified_write"] for e in edits),
                verified_writes=len(rows), peak_program_sources=peak, last_program_sources=len(current),
                seal=birth[1] if birth else None), edits, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wide", action="store_true")
    wide = parser.parse_args().wide
    tape = list(han_tape())
    tape[76254], tape[76255] = "笍", "憡"
    pool = FollowProbe("".join(tape))
    for tick in range(START):
        pool.step(tick)
    with ProcessPoolExecutor(max_workers=3) as workers:
        results = list(workers.map(follow, [pool] * 3, (None, 0, 1), [wide] * 3))
    runs = [r for r, _, _ in results]
    assert (runs[0]["seal"], runs[0]["verified_writes"], runs[0]["last_program_sources"]) == (87520, 1, 0)
    tables = {"edits": [row for _, rows, _ in results for row in rows],
              "verified_writes": [row for _, _, rows in results for row in rows]}
    write_bundle(ROOT, dict(runs=runs, tables={
        name: dict(columns=list(rows[0]) if rows else ["run_id", "tick", "uid"], rows=rows)
        for name, rows in tables.items()}), prefix="uid7_han_copy_alignment_" if wide
                 else "uid7_han_copy_alignment_bounded_")


if __name__ == "__main__":
    main()
