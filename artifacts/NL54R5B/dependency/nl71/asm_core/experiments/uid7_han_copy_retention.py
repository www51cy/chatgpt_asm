"""Trace and test protection of previously verified program writes through input."""
import argparse
import csv
from hashlib import sha256

from asm_core._bootstrap.state import flat, unpack
from asm_core.csv_export import write_bundle
from asm_core.experiments.uid7_han_copy_alignment import (
    FollowProbe, ROOT, address, decode_code, han_tape, replace,
)


def tape_for_choice0():
    text = list(han_tape())
    text[76254], text[76255] = "笍", "憡"
    with (ROOT / "uid7_han_copy_alignment_edits.csv").open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if row["run_id"] == "choice0":
                text[int(row["tick"])] = row["replacement"]
    tape = "".join(text)
    assert sha256(tape.encode()).hexdigest() == "ca6c86f37a962f5edad7715716ceb60904918c7fe5b7a9190a0433d71815d95d"
    return tape


def select(pool, node, tick, active, source, *, combined=False):
    state = unpack(node.mem[:48])
    destination = address(flat(pool.step_fn(state, pool.input_tape[tick])))
    threat = destination in active and destination != source
    can_add = combined and source >= 48 and source not in active and destination != source
    if not (threat or can_add):
        return None
    fallback = None
    for code in range(0x4e00, 0x5e00):
        char = chr(code)
        updated = flat(pool.step_fn(state, char))
        selected = address(updated)
        if selected in active or selected < 48:
            continue
        if int.from_bytes(sha256(bytes(updated)).digest()[:8], "big") % 27 == 0:
            continue
        if selected == source:
            return char, destination, selected
        if threat and fallback is None:
            fallback = char, destination, selected
    return fallback


def follow(tape, name, start=None, *, combined=False, end=90000):
    pool = FollowProbe(tape)
    active, losses, edits = {}, [], []
    peak, peak_tick, attempts = 0, None, 0
    for tick in range(end + 1):
        node = pool.nodes.get(7)
        source = pool.reg_source.get(7)
        choice = None
        if (start is not None and tick >= start and attempts < (48 if combined else 24)
                and node and not node.halt
                and not node.fault and node.pc == 4 and source and source["op"] == 1
                and decode_code(node.mem[64:68])[0] == 3
                and decode_code(node.mem[64:68])[1] % 3 == 1):
            state = flat(pool.step_fn(unpack(node.mem[:48]), pool.input_tape[tick]))
            destination = address(state)
            threat = destination in active and destination != source["ptr"]
            can_add = combined and source["ptr"] >= 48 and source["ptr"] not in active \
                and destination != source["ptr"]
            if threat or can_add:
                attempts += 1
                choice = select(pool, node, tick, active, source["ptr"], combined=combined)
                if choice:
                    replace(pool, tick, choice[0])
        before, checks, event_count = len(pool.writes), len(pool.copy_checks), len(pool.events)
        pool.step(tick)
        if choice:
            event = next(e for e in reversed(pool.flow_events) if e["uid"] == 7 and e["tick"] == tick)
            assert event["next_ptr"] == choice[2]
            edits.append(dict(run_id=name, tick=tick, uid=7, replacement=choice[0],
                              avoided=choice[1], selected=choice[2], read_address=source["ptr"]))
        verified = {(c["tick"], c["ptr"]) for c in pool.copy_checks[checks:]
                    if c["writer"] == 7 and c["recipient"] == 9 and c["actual_read"]}
        for w in pool.writes[before:]:
            a = w["address"]
            if w["uid"] != 9 or a < 48:
                continue
            if (tick, a) in verified:
                active[a] = tick
                if len(active) > peak:
                    peak, peak_tick = len(active), tick
            elif a in active:
                losses.append(dict(run_id=name, tick=tick, uid=9, address=a,
                                   overwritten_verified_tick=active.pop(a), read_tick=w["source_tick"],
                                   read_address=w["source_address"], write_pc=w["pc"],
                                   remaining_verified=len(active)))
        birth = next((e for e in pool.events[event_count:] if e[:1] == ("BIRTH",)
                      and e[2:4] == (7, 9)), None)
        if birth:
            break
    return dict(run_id=name, tape_sha=pool.input_tape_sha256, seal=birth[1] if birth else None,
                observed_through=tick,
                peak_sources=peak, first_peak=peak_tick, final_sources=len(active),
                losses=len(losses), screened=attempts, edits=len(edits)), losses, edits, pool.input_tape


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--combined", action="store_true")
    combined = parser.parse_args().combined
    tape = tape_for_choice0()
    control = follow(tape, "alignment_control")
    assert (control[0]["peak_sources"], control[0]["final_sources"], control[0]["seal"]) == (8, 0, 88705)
    test = follow(tape, "combined" if combined else "avoid_overwrite", control[0]["first_peak"] + 1,
                  combined=combined)
    reproduced = follow(test[3], "fixed_replay")
    keys = ("tape_sha", "seal", "peak_sources", "first_peak", "final_sources", "losses")
    assert all(test[0][k] == reproduced[0][k] for k in keys)
    rows = [control[0], test[0], reproduced[0]]
    losses, edits = control[1] + test[1], test[2]
    write_bundle(ROOT, dict(runs=rows, tables={
        "losses": dict(columns=list(losses[0]), rows=losses),
        "edits": dict(columns=list(edits[0]) if edits else ["run_id", "tick", "uid"], rows=edits)}),
                 prefix="uid7_han_copy_combined_" if combined else "uid7_han_copy_retention_")


if __name__ == "__main__":
    main()
