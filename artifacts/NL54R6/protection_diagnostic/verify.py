"""Read the seven sealed diagnostic arms and compare the recorded causal ports."""

import argparse
from itertools import zip_longest
import json
from pathlib import Path

from diagnose import (
    TARGET, STOP, ADDR, UID, csv_rows, digest, load, replay_from_manifest, save,
)
from checkpoint import _decode

ARMS = ("N", "S", "R", "M", "V", "M_sham", "V_sham")
PORT_TICK = 636431


def verify_arm(path):
    cp_dir = path / "checkpoints"
    manifest = load(cp_dir / "manifest.json")
    items = manifest["checkpoints"] + manifest["segments"]
    assert all(digest(cp_dir / item["file"]) == item["sha256"] for item in items)
    restored = replay_from_manifest(cp_dir)
    assert restored["payload"]["next_tick"] == STOP
    summary = load(path / "result.json")
    end = {row["tick"]: row for row in csv_rows(path / "endpoints.csv") if int(row["tick"]) in (PORT_TICK - 1, PORT_TICK)}
    assert {k: json.loads(x["holes"]) for k, x in end.items()} == summary["endpoint_holes"]
    writes = []
    births = []
    for row in csv_rows(path / "ledger.csv"):
        tick, kind = int(row["tick"]), row["ledger"]
        if tick < TARGET or kind not in ("copy_writes", "events"):
            continue
        native = json.loads(row["record"])
        if kind == "copy_writes" and native["writer"] == UID and native["recipient"] == 43 and native["address"] == ADDR:
            writes.append({"ref": f"{kind}:{row['ordinal']}", "record": native})
        elif kind == "events" and native[:1] == ["BIRTH"] and native[2] == UID:
            births.append(native)
    assert [b[1:5] for b in births] == [
        [b["tick"], b["parent"], b["child"], b["generation"]] for b in summary["births"]]
    assert bool(births) == summary["Y"]
    child = next((_decode(n) for n in restored["payload"]["nodes"] if _decode(n)["uid"] == 43), None)
    summary["terminal_uid43_holes"] = None if child is None else [
        pos for pos, value in enumerate(child["mem"]) if value is None]
    summary["terminal_uid43_live"] = None if child is None else child["live"]
    summary["last_hole_writes_to_addr60"] = writes
    summary["gate"] = load(path / "gate.json") if (path / "gate.json").exists() else None
    summary["checkpoint_hash_verified"] = restored["sha256"]
    return summary, restored["payload"]


def pairwise(arm_dirs, payloads, left, right):
    a, b = payloads[left], payloads[right]
    assert a.keys() == b.keys()
    differences = sorted(k for k in a if k not in ("run_id", "pool_state") and a[k] != b[k])
    native_a, native_b = _decode(a["pool_state"]), _decode(b["pool_state"])
    assert native_a.keys() == native_b.keys()
    native = sorted(k for k in native_a if native_a[k] != native_b[k])
    count, first, last = 0, None, None
    for r, s in zip_longest(csv_rows(arm_dirs[left] / "phases.csv"), csv_rows(arm_dirs[right] / "phases.csv")):
        assert r is not None and s is not None and (r["tick"], r["phase"]) == (s["tick"], s["phase"])
        if r != s:
            boundary = [int(r["tick"]), r["phase"]]
            first = first or boundary
            last = boundary
            count += 1
    return dict(left=left, right=right, terminal_payload_differences=differences,
                terminal_native_field_differences=native, unequal_phase_rows=count,
                first_phase_difference=first, last_phase_difference=last)


def verify(root, output):
    dirs = {name: root / ("preflight" if name in ("N", "S") else "formal") / name for name in ARMS}
    results, payloads = {}, {}
    for arm, path in dirs.items():
        results[arm], payloads[arm] = verify_arm(path)
    comparisons = [pairwise(dirs, payloads, left, right) for left, right in (
        ("N", "S"), ("R", "M_sham"), ("N", "V_sham"), ("N", "M"), ("R", "V"), ("N", "R"))]
    for item in comparisons[:3]:
        assert not item["terminal_native_field_differences"]
        assert not item["terminal_payload_differences"] and not item["unequal_phase_rows"]
    for arm, released, raw, outer in (
        ("S", False, 0, 0), ("R", True, 2, 2), ("M", True, 2, 0),
        ("V", False, 0, 2), ("M_sham", True, 2, 2), ("V_sham", False, 0, 0),
    ):
        gate = results[arm]["gate"]
        assert gate["gate_return"] == released and gate["raw_inner_return_trit"] == raw
        assert gate["value_returned_to_outer_gate"] == outer
        assert len(gate["query"]) == 1 and len(gate["veto_calls"]) == int(released)
    save(output, dict(arms=results, comparisons=comparisons,
                      restored_trajectory_only=True, historical_nl53_fingerprint_verified=False))
    print("PASS 7 arms, checkpoint/delta hashes and three clean control comparisons")
    for name, result in results.items():
        pc3 = result["first_pc3"]
        print(name, "Y=", result["Y"], "full=", result["first_full_tick"],
              "holes=", result["endpoint_holes"], "first_pc3=", (pc3["tick"], pc3["effective"]) if pc3 else None)
    for item in comparisons:
        print(item["left"], item["right"], item["terminal_native_field_differences"], item["unequal_phase_rows"])


if __name__ == "__main__":
    assert __debug__
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    verify(args.root, args.output)
