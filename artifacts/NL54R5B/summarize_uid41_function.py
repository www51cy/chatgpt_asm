"""Extract observed mechanism and bounded production outcomes from the raw ledgers."""

import argparse
from collections import defaultdict
import csv
import json
from pathlib import Path

from uid41_function import READS, dump, replay_from_manifest
from checkpoint import _decode

OVERWRITES = {608852: 608854, 608854: 608855, 608894: 608896}


def records(path):
    with (path / "ledger.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            yield row["ledger"], json.loads(row["record"])


def uid41_gates(rows):
    gates = defaultdict(list)
    for ledger, row in rows:
        if ledger in ("generic_writes", "blocks") and row["uid"] == 41:
            gates[row["tick"]].append({
                "record": ledger, "address": row["address"], "old": row["old"], "new": row["new"],
                "changed": row.get("changed"),
            })
    return gates


def port_context(rows, first, last):
    return {name: [row for label, row in rows if label == name and first <= row["tick"] <= last
                   and row.get("uid", row.get("writer")) == 41]
            for name in ("trace", "flow_events", "soft_events", "copy_writes",
                         "selfwrites_all", "generic_writes", "blocks", "provenance")}


def post_tick(path, tick):
    with (path / "phases.csv").open(encoding="utf-8-sig", newline="") as stream:
        return next(row for row in csv.DictReader(stream)
                    if int(row["tick"]) == tick and row["phase"] == "post_tick")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    d = args.evidence
    results = json.loads((d / "results.json").read_text())
    arms = {arm["arm"]: arm for arm in results["arms"]}
    baseline = arms["material20"]
    gates = uid41_gates(records(d / "material20"))
    materials = []
    for a in range(3):
        for b in range(3):
            name = f"material{a}{b}"
            arm = arms[name]
            other = uid41_gates(records(d / name))
            first = next((t for t in sorted(gates.keys() | other.keys()) if gates[t] != other[t]), None)
            changed = next((t for t in sorted(gates.keys() | other.keys())
                            if [r for r in gates[t] if r["changed"]] !=
                               [r for r in other[t] if r["changed"]]), None)
            materials.append(dict(trits=[a, b], produces=arm["uid41_produces"],
                                  births=arm["births"], missing_reads=arm["missing_reads"],
                                  first_gate_difference=None if first is None else dict(
                                      tick=first, natural=gates[first], edited=other[first]),
                                  first_applied_value_change_difference=changed))

    terminal = replay_from_manifest(d / "material20/checkpoints")["payload"]
    terminal_native = _decode(terminal["pool_state"])
    ports = []
    for tick, pc, address, natural in READS:
        overwrite = OVERWRITES[tick]
        reference_frame = post_tick(d / "material20", overwrite)
        trials = []
        for value in range(3):
            arm = f"read{tick}_{value}"
            assert arms[arm]["births"] == baseline["births"]
            context = port_context(list(records(d / arm)), tick, overwrite)
            assert not context["copy_writes"] and not context["selfwrites_all"] and not context["provenance"]
            after = post_tick(d / arm, overwrite)
            assert after["nodes"] == reference_frame["nodes"] and after["reg_source"] == reference_frame["reg_source"]
            payload = replay_from_manifest(d / arm / "checkpoints")["payload"]
            native = _decode(payload["pool_state"])
            assert set(native) == set(terminal_native)
            assert all(value == payload[key] for key, value in terminal.items()
                       if key not in ("run_id", "pool_state"))
            differs = sorted(key for key in native if native[key] != terminal_native[key])
            assert differs == ([] if value == natural else ["trace"])
            trials.append(dict(value=value, birth_matches=True, convergence_post_tick=overwrite,
                               terminal_native_differences=differs, **context))
        ports.append(dict(read_tick=tick, pc=pc, address=address, natural=natural, by_return_value=trials))
    dump(args.output, dict(anchor=results["anchor"], bounds=results["bounds"],
                           birth_material_arms=materials, read_port_arms=ports))


if __name__ == "__main__":
    assert __debug__
    main()
