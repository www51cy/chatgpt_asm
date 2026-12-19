"""Compare inherited instruction expression with reproduction in an RC3 archive."""
import argparse
from collections import defaultdict
import csv
import gzip
import io
import json
from pathlib import Path
from zipfile import ZipFile

from asm_core._bootstrap.isa import decode_code
from asm_core.csv_export import write_bundle
from asm_core.tests.run_u1_rc2_multifunction_panel import reachable

PREFIX = "ASM_U1_RC3_v1/"
SWITCH = 58186


def semantic(word):
    op, arg = decode_code(list(map(int, word)))
    if op == 2:
        arg %= 2
    elif op == 3:
        arg = (0, 2, 3)[arg % 3]
    elif op in (0, 1, 4, 5):
        arg = None
    return op, arg


def load_csv(package, name):
    return list(csv.DictReader(io.StringIO(package.read(PREFIX + name).decode("utf-8-sig"))))


def load_ledger(package, name):
    return json.loads(gzip.decompress(package.read(PREFIX + name + ".json.gz")))


def analyze(ledger, history, known_births):
    births = [e for e in ledger["events"] if e[0] == "BIRTH"]
    reference = next(e[-1] for e in births if e[4] == 3)
    fetches = defaultdict(list)
    by_node = defaultdict(list)
    changes = defaultdict(list)
    blocks = defaultdict(list)
    for source in ("trace", "flow_events"):
        for event in ledger[source]:
            fetches[event["uid"], event["pc"]].append(event)
            by_node[event["uid"]].append(event)
    previous_fetch = {}
    for uid, events in by_node.items():
        ordered = sorted(events, key=lambda event: event["tick"])
        for previous, current in zip(ordered, ordered[1:]):
            previous_fetch[uid, current["tick"]] = previous
    for source, uid_key, address_key in (("generic_writes", "uid", "address"),
                                         ("provenance", "recipient", "ptr")):
        for event in ledger[source]:
            if event["changed"] and event[address_key] >= 48:
                changes[event[uid_key], (event[address_key] - 48) // 4].append(
                    (event["tick"], source == "generic_writes"))
    for event in ledger["blocks"]:
        if event["address"] >= 48:
            blocks[event["uid"], (event["address"] - 48) // 4].append(event["tick"])

    rows = []
    for _, tick, parent, uid, _, program in births:
        if tick < SWITCH:
            continue
        info = known_births[history, uid]
        assert tick == int(info["tick"])
        assert "".join(map(str, program)) == info["program"]
        offspring = [e[1] for e in births if e[2] == uid]
        first_child = min(offspring, default=None)
        allocation = next((e[1] for e in ledger["events"] if e[0] == "ALLOC" and e[2] == uid), None)
        pcs, _ = reachable(program)
        for pc in range(11):
            begin = 4 * pc
            d3_word = "".join(map(str, reference[begin:begin + 4]))
            word = "".join(map(str, program[begin:begin + 4]))
            # Gates run before the tick's fetch; instruction writes run after fetch.
            first_change = min(((t, not gate) for t, gate in changes[uid, pc] if t > tick),
                               default=None)
            observed = sorted(e["tick"] for e in fetches[uid, pc] if e["tick"] > tick)
            clean = [t for t in observed if first_change is None or (t, False) < first_change]
            first_clean = next(iter(clean), None)
            preceding = previous_fetch.get((uid, first_clean), {})
            before_birth = [t for t in observed if first_child is not None and t <= first_child]
            rows.append(dict(run_id=history, tick=tick, uid=uid, parent=parent, pc=pc,
                             coverage=int(info["coverage"]), d3_word=d3_word, birth_word=word,
                             semantic_difference=int(semantic(word) != semantic(d3_word)),
                             statically_reachable=int(pc in pcs),
                             first_fetch=next(iter(observed), None),
                             first_write_change=first_change[0] if first_change else None,
                             first_unmodified_fetch=first_clean,
                             preceding_fetch_tick=preceding.get("tick"),
                             preceding_pc=preceding.get("pc"), preceding_op=preceding.get("op"),
                             fetches_through_first_child=len(before_birth),
                             protected_writes_through_first_child=sum(
                                 first_child is not None and tick < t <= first_child
                                 for t in blocks[uid, pc]),
                             first_allocation=allocation, first_child_birth=first_child,
                             direct_births=len(offspring), reclaim_tick=info["reclaim_tick"] or None))
    return rows


def entry_paths(package, expressed):
    rows = []
    for history, uid, pc, tick in sorted(expressed):
        ledger = load_ledger(package, f"rc2/{history}_0_ledger")
        arms = [load_ledger(package, f"{history}_0_acute_{arm}") for arm in ("sham", "restore")]
        sham, restore = arms
        assert sham["pre"] == restore["pre"]
        pre = sham["pre"]
        assert (sham["start"], pre["node"]["uid"], pre["node"]["pc"]) == (tick, uid, pc)
        fetched = sorted((s for key in ("trace", "flow_events") for s in ledger[key]
                          if s["uid"] == uid and s["tick"] <= tick), key=lambda s: s["tick"])
        assert (fetched[-1]["tick"], fetched[-1]["pc"]) == (tick, pc)
        upstream = next(s for s in reversed(fetched[:-1]) if s["pc"] == 5)
        birth = next(e for e in ledger["events"] if e[0] == "BIRTH" and e[3] == uid)
        upstream_writes = [e for e in ledger["generic_writes"]
                           if e["uid"] == uid and birth[1] < e["tick"] <= upstream["tick"]
                           and e["changed"] and 68 <= e["address"] < 72]
        gate = max(upstream_writes, key=lambda e: e["tick"])
        assert not any(e["recipient"] == uid and 68 <= e["ptr"] < 72 and e["changed"]
                       and gate["tick"] <= e["tick"] < upstream["tick"] for e in ledger["provenance"])
        word = gate["program_after"][20:24]
        assert semantic(word) == semantic(
            "".join(map(str, pre["node"]["mem"][68:72])))
        assert semantic(word)[0] == upstream["op"]
        for arm in arms:
            future = arm["ledgers"]["events"]
            rows.append(dict(run_id=history, tick=tick, uid=uid, pc=pc, arm=arm["arm"],
                             upstream_pc5_tick=upstream["tick"], birth_pc5_word="".join(map(str, birth[-1][20:24])),
                             last_pc5_gate_tick=gate["tick"], last_pc5_gate_address=gate["address"],
                             gate_before_word=gate["program_before"][20:24], executed_pc5_word=word,
                             entry_route="|".join(str(s["pc"]) for s in fetched if s["tick"] >= upstream["tick"]),
                             occupied_before=pre["occ"], child_before=pre["child"]["uid"] if pre["child"] else None,
                             child_filled_before=pre["fill"], executed_word=arm["word"],
                             immediate_pc=arm["immediate"]["node"]["pc"],
                             immediate_halt=int(arm["immediate"]["node"]["halt"]),
                             first_later_allocation=next((e[1] for e in future
                                                          if e[0] == "ALLOC" and e[2] == uid), None),
                             first_later_release=next((e[1] for e in future if e[0] == "RECLAIM"), None),
                             max_fill=arm["maxfill"], target_births=len(arm["target_births"]),
                             target_reclaims=len(arm["reclaims"])))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parents[1] / "tests")
    args = parser.parse_args()
    with ZipFile(args.archive) as package:
        births = {(r["history"], int(r["uid"])): r for r in load_csv(package, "rc2/BIRTHS.csv")}
        summary = load_csv(package, "rc2/SUMMARY.csv")
        productive = load_csv(package, "PRODUCTIVE.csv")
        candidates = load_csv(package, "rc2/CANDIDATES.csv")
        rows = [row for r in summary for row in analyze(
            load_ledger(package, f"rc2/{r['history']}_0_ledger"), r["history"], births)]
        entries = entry_paths(package, {(r["history"], int(r["uid"]), int(r["pc"]),
                                        int(r["first_fetch_tick"])) for r in candidates
                                       if r["semantic_difference"] == "True"})
    assert {(r["run_id"], r["uid"]) for r in rows} == births.keys()
    assert sum(r["semantic_difference"] for r in rows) == sum(
        int(r["semantic_changed_slots"]) for r in births.values())
    expressed = {(r["run_id"], r["uid"], r["pc"], r["first_unmodified_fetch"])
                 for r in rows if r["semantic_difference"] and r["first_unmodified_fetch"] is not None}
    assert expressed == {(r["history"], int(r["uid"]), int(r["pc"]), int(r["first_fetch_tick"]))
                         for r in candidates if r["semantic_difference"] == "True"}
    for entry in productive:
        slots = [r for r in rows if r["run_id"] == entry["history"] and r["uid"] == int(entry["uid"])]
        assert [r["pc"] for r in slots if r["fetches_through_first_child"]] == json.loads(entry["pcs"])
        assert sum(r["protected_writes_through_first_child"] for r in slots) == int(entry["blocks"])
    runs = [dict(run_id=r["history"], source_archive=args.archive.name, split_tick=SWITCH,
                 post_split_births=int(r["post_births"]), post_split_reclaims=int(r["post_reclaims"]),
                 alloc_denials=int(r["denials"])) for r in summary]
    write_bundle(args.output, dict(runs=runs, tables={
        "slots": dict(columns=list(rows[0]), rows=rows),
        "entries": dict(columns=list(entries[0]), rows=entries)}), prefix="rc3_natural_opportunities_")


if __name__ == "__main__":
    main()
