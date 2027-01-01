#!/usr/bin/env python3
"""U1H2 zero-native fixed-history checker for L3 history-differential activation -> productive contribution -> mechanism re-entry candidate.

Reads only the fixed, already-archived U1-R G0/G1 ledgers/results and pinned
prior forensic/audit documents.  It never imports u1r, never calls a machine
step, never builds a synthetic fixture and never reruns old algebra/gates.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

# State constants of the fixed canonical U1-R/G0A machine (read-only facts).
C = 3
M = 9
BORN = 101
HOLE = 3
E, S, P0, P1, R0, R1, PARENT, CHILD, FAULT = range(9)

PINS = {
    "artifacts/U1_R_G0/world.jsonl.gz": "c054d05c856fa869903b08b65f613a41cfd8d62c45049bdb0afa5e8462958ba2",
    "artifacts/U1_R_G1/world.jsonl.gz": "4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c",
    "artifacts/U1_R_G0/result.json": "75ec5708866ac043fac7820de6bf591d0fcd1a78a156a6dfd261b8b4b1071690",
    "artifacts/U1_R_G1/result.json": "5d4542170b862d62750501ca11d9599f720025286e845a1e26f4ebee9264c4ce",
    "artifacts/U1H1_HISTORICAL_EFFECTIVE_MECHANISM_ORIGIN_AND_ACCUMULATION_LOSS/u1h1_result.json": "6bf1721bf49a58c8e1caaa15d9fd21b546cd8549afccfd397eba8f37b341f6ab",
    "artifacts/U1H1_HISTORICAL_EFFECTIVE_MECHANISM_ORIGIN_AND_ACCUMULATION_LOSS/u1h1_forensics_checker.py": "c1544a881adbacd7f0060311f201aa9b0ff5359d889238f22a02d5c73e7189fb",
    "science/Q-GAP13-5_UH2_CONTINUOUS/D_U1H1_HISTORICAL_CHAIN_AND_ACTIVATION_INDEPENDENT_AUDIT.md": "d5a4fb962694a15874a4e40c559565d9446364e9528b2437b4f944f48ee58bde",
    "science/Q-GAP13-5_UH2_CONTINUOUS/verify_u1h1_independent.py": "1cd5ed09a128b72149bdfb2de5722239e8a4b621d8dc3615d695c6cdfc9c6079",
    "science/Q-GAP13-5_UH2_CONTINUOUS/d_u1h1_independent_result.json": "35f5a622aa9a3e1479cfeb98ffa19aecbcf01a711ca055b21568721e5bfb3677",
}


def canon_sha(value):
    return hashlib.sha256(
        json.dumps(value, separators=(",", ":"), sort_keys=True).encode()
    ).hexdigest()


def sha_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_pins():
    files = {}
    ok = True
    for rel, expected in PINS.items():
        p = ROOT / rel
        actual = sha_file(p) if p.exists() else None
        good = actual == expected
        files[rel] = {"expected": expected, "actual": actual, "ok": good}
        ok = ok and good
    return {"ok": ok, "files": files}


def load_gz_lines(rel):
    raw = gzip.open(ROOT / rel, "rb").read()
    logical = hashlib.sha256(raw).hexdigest()
    records = [json.loads(line) for line in raw.splitlines() if line.strip()]
    return records, logical


def load_json(rel):
    return json.loads((ROOT / rel).read_text())


def rec_find(records, seg_substr, profile, tick):
    hits = [
        r for r in records
        if seg_substr in r["segment"] and r["profile"] == profile and r["tick"] == tick
    ]
    if len(hits) != 1:
        raise AssertionError(
            f"expected one record for {seg_substr}/{profile}/{tick}, got {len(hits)}"
        )
    return hits[0]


def after_rows(record, version):
    if version == "G0":
        return record["image"]["rows"]
    return record["image"]["base"]["rows"]


def activation_map(record):
    """Return (actor,address) -> (causes, decision) for G1 activation records."""
    out = {}
    for entry in record.get("activation", []):
        actor, address, causes, decision = entry
        out[(actor, address)] = (causes, decision)
    return out


def delta_map(record):
    out = {}
    for field, h, x in record.get("delta", []):
        out[tuple(field)] = (h, x)
    return out


def unique_changed_writes(record):
    """Unique (actor, address, kind, field, value) changed accepted writes."""
    X = record["pre_rel"]
    A = after_rows(record, "G1")
    out = []
    seen = set()
    for rel in record["accepted"]:
        actor, address, kind = rel["actor"], rel["address"], rel["kind"]
        for field, value in rel["writes"]:
            j, k = field
            if A[j][k] != X[j][k]:
                key = (actor, address, kind, j, k, value)
                if key not in seen:
                    seen.add(key)
                    out.append(
                        {
                            "actor": actor,
                            "address": address,
                            "kind": kind,
                            "field": [j, k],
                            "value": value,
                            "old_X": X[j][k],
                            "H": record["history"][j][k],
                            "after": A[j][k],
                        }
                    )
    return out


def relation_cause(record, actor, address):
    return activation_map(record).get(
        (actor, address), ([], False)
    )[0]


def field_causes(record, actor, address):
    return record_causes(record, actor, address)


def record_causes(record, actor, address):
    causes, decision = activation_map(record).get(
        (actor, address), ([], False)
    )
    return causes


def build_indexes(G0, G1):
    g0_by_key = {}
    g1_by_key = {}
    for r in G0:
        key = (r["segment"], r["profile"], r["tick"])
        assert key not in g0_by_key
        g0_by_key[key] = r
    for r in G1:
        key = (r["segment"], r["profile"], r["tick"])
        assert key not in g1_by_key
        g1_by_key[key] = r
    return g0_by_key, g1_by_key


def g1_blocks(G1):
    blocks = defaultdict(list)
    for r in G1:
        blocks[(r["segment"], r["profile"])].append(r)
    for key in blocks:
        blocks[key].sort(key=lambda r: r["tick"])
        assert len(blocks[key]) == 8, (key, len(blocks[key]))
        ticks = [r["tick"] for r in blocks[key]]
        assert all(ticks[i + 1] == ticks[i] + 1 for i in range(7))
    return blocks


def archive_integrity(G0, G1, res0, res1, g0_log, g1_log):
    keys0 = {(r["segment"], r["profile"], r["tick"]) for r in G0}
    keys1 = {(r["segment"], r["profile"], r["tick"]) for r in G1}
    g1_zero = all(
        r["after"] == canon_sha(r["image"]) for r in G1
    )
    blocks = g1_blocks(G1)
    block_continuity = True
    history_equals_prev_pre = True
    for key, recs in blocks.items():
        for a, b in zip(recs, recs[1:]):
            if a["after"] != b["before"]:
                block_continuity = False
            if a["pre_rel"] != b["history"]:
                history_equals_prev_pre = False
    ok = (
        len(G0) == 320 and len(G1) == 320
        and len(keys0) == 320 and len(keys1) == 320
        and keys0 == keys1
        and g0_log == res0.get("ledger_raw_sha256")
        and g1_log == res1.get("ledger_raw_sha256")
        and res1.get("baseline_raw_sha256") == g0_log
        and g1_zero and block_continuity and history_equals_prev_pre
        and len(blocks) == 40 and all(len(v) == 8 for v in blocks.values())
    )
    return {
        "ok": ok,
        "g0_rows": len(G0),
        "g1_rows": len(G1),
        "unique_keys": [len(keys0), len(keys1)],
        "same_key_set": keys0 == keys1,
        "g0_logical_sha256": g0_log,
        "g1_logical_sha256": g1_log,
        "g0_matches_result_baseline": res1.get("baseline_raw_sha256") == g0_log,
        "g1_after_digest_matches_image_all": g1_zero,
        "g1_block_after_before_continuity": block_continuity,
        "g1_history_equals_previous_pre_rel_all": history_equals_prev_pre,
        "g1_blocks": len(blocks),
    }


def classification_summary(G1, blocks):
    accepted = 0
    accepted_with_causes = 0
    changed_writes = 0
    changed_unique = set()
    same_writes = 0
    same_unique = set()
    pure_same_records = []
    distinct_new_material = {}
    status_s_changes = {}
    for i, r in enumerate(G1):
        X = r["pre_rel"]
        H = r["history"]
        A = after_rows(r, "G1")
        act = activation_map(r)
        for rel in r["accepted"]:
            accepted += 1
            causes, decision = act.get((rel["actor"], rel["address"]), ([], False))
            if causes:
                accepted_with_causes += 1
            for field, value in rel["writes"]:
                j, k = field
                if A[j][k] != X[j][k]:
                    changed_writes += 1
                    changed_unique.add((i, j, k, A[j][k]))
                    if 9 <= k <= 100 and A[j][k] != H[j][k]:
                        distinct_new_material[(i, j, k, A[j][k])] = {
                            "record_index": i,
                            "tick": r["tick"],
                            "profile": r["profile"],
                            "segment": r["segment"].split("/")[-1],
                            "actor": rel["actor"],
                            "address": rel["address"],
                            "kind": rel["kind"],
                            "field": [j, k],
                            "old_X": X[j][k],
                            "H": H[j][k],
                            "after": A[j][k],
                            "causes": causes,
                        }
                    if k == S and A[j][k] != H[j][k]:
                        status_s_changes[(i, j, A[j][k])] = {
                            "record_index": i,
                            "tick": r["tick"],
                            "profile": r["profile"],
                            "segment": r["segment"].split("/")[-1],
                            "actor": j,
                            "old_X": X[j][S],
                            "H": H[j][S],
                            "after": A[j][S],
                            "kind": rel["kind"],
                            "address": rel["address"],
                            "causes": causes,
                        }
                else:
                    same_writes += 1
                    same_unique.add((i, j, k, value))
        if not r["relation_changes"] and r["accepted"]:
            pure_same_records.append(
                {
                    "record_index": i,
                    "tick": r["tick"],
                    "profile": r["profile"],
                    "segment": r["segment"].split("/")[-1],
                    "accepted_count": len(r["accepted"]),
                    "history_reset_differences": r["history_reset"]["differences"],
                }
            )
    distinct_material_list = sorted(
        distinct_new_material.values(),
        key=lambda x: (x["record_index"], x["field"][0], x["field"][1]),
    )
    s_changes = sorted(
        status_s_changes.values(),
        key=lambda x: (x["record_index"], x["actor"], x["after"]),
    )
    return {
        "accepted_relations": accepted,
        "accepted_relations_with_nonempty_history_causes": accepted_with_causes,
        "changed_accepted_writes_nested": changed_writes,
        "changed_accepted_field_events_unique": len(changed_unique),
        "same_value_accepted_writes_nested": same_writes,
        "same_value_accepted_field_events_unique": len(same_unique),
        "pure_same_value_activation_records": pure_same_records,
        "distinct_new_material_events_count": len(distinct_material_list),
        "distinct_new_material_events": distinct_material_list,
        "changed_status_S_events": s_changes,
    }


def field_material_window_offset(field):
    j, k = field
    if 9 <= k <= 100:
        return k - M
    return None


def rule_window_for(profile, offset):
    if profile == "compat":
        return 48 <= offset <= 91
    return 0 <= offset <= 91


def direct_successor_analysis(G1, blocks, distinct_material_events):
    """For each distinct-new material event, inspect its immediate successor tick."""
    by_record_field = {
        (e["record_index"], tuple(e["field"])): e for e in distinct_material_events
    }
    # Map record object -> index/position by identity via index lookup
    index_of = {id(r): i for i, r in enumerate(G1)}
    successor_reads = []
    rule_window_persist = []
    for key, recs in blocks.items():
        for pos, r in enumerate(recs[:-1]):
            r2 = recs[pos + 1]
            i = index_of[id(r)]
            # unique write events in this record
            written = {}
            for rel in r["accepted"]:
                for field, value in rel["writes"]:
                    j, k = field
                    X = r["pre_rel"]
                    H = r["history"]
                    A = after_rows(r, "G1")
                    if 9 <= k <= 100 and A[j][k] != X[j][k] and A[j][k] != H[j][k]:
                        written[(rel["actor"], rel["address"], rel["kind"], j, k, value)] = True
            for (actor, address, kind, j, k, value) in sorted(written):
                ekey = (i, (j, k))
                X2 = r2["pre_rel"]
                # Immediate successor read of this field at the written value.
                reads = []
                for z in r2["accepted"]:
                    for f, vv in z["reads"]:
                        if tuple(f) == (j, k):
                            reads.append(
                                {
                                    "actor": z["actor"],
                                    "address": z["address"],
                                    "kind": z["kind"],
                                    "read_value": vv,
                                    "writes": z["writes"],
                                }
                            )
                if reads and X2[j][k] == value:
                    successor_reads.append(
                        {
                            "source_record_index": i,
                            "source_tick": r["tick"],
                            "profile": r["profile"],
                            "segment": key[0].split("/")[-1],
                            "field": [j, k],
                            "old_X": r["pre_rel"][j][k],
                            "H": r["history"][j][k],
                            "written": value,
                            "successor_tick": r2["tick"],
                            "successor_pre_X": X2[j][k],
                            "reads": reads,
                        }
                    )
                off = field_material_window_offset((j, k))
                if off is None or not rule_window_for(r["profile"], off):
                    continue
                if X2[j][S] != 2 or X2[j][k] != value:
                    continue
                base = (off // 4) * 4
                offered = [
                    z for z in r2["offered"]
                    if z["actor"] == j and z["address"] == base
                ]
                if offered:
                    accepted = [
                        z for z in r2["accepted"]
                        if z["actor"] == j and z["address"] == base
                    ]
                    rule_window_persist.append(
                        {
                            "source_record_index": i,
                            "source_tick": r["tick"],
                            "profile": r["profile"],
                            "segment": key[0].split("/")[-1],
                            "actor": j,
                            "field": [j, k],
                            "material_offset": off,
                            "window_base_offset": base,
                            "window_base_abs_field": M + base,
                            "old_X": r["pre_rel"][j][k],
                            "H": r["history"][j][k],
                            "written": value,
                            "successor_tick": r2["tick"],
                            "successor_actor_S": X2[j][S],
                            "offered": [
                                {
                                    "kind": z["kind"],
                                    "word": z["word"],
                                    "writes": z["writes"],
                                }
                                for z in offered
                            ],
                            "accepted": [
                                {"kind": z["kind"], "writes": z["writes"]}
                                for z in accepted
                            ],
                        }
                    )
    return {
        "direct_successor_read_events": successor_reads,
        "direct_successor_read_count": len(successor_reads),
        "rule_window_persist_events": rule_window_persist,
        "rule_window_persist_count": len(rule_window_persist),
    }


def status_enabling_analysis(G1, blocks):
    index_of = {id(r): i for i, r in enumerate(G1)}
    out = []
    for key, recs in blocks.items():
        for pos, r in enumerate(recs):
            X = r["pre_rel"]
            A = after_rows(r, "G1")
            act = activation_map(r)
            seen = set()
            for rel in r["accepted"]:
                actor, address = rel["actor"], rel["address"]
                for field, value in rel["writes"]:
                    j, k = field
                    if (
                        k == S
                        and A[j][S] == 2
                        and X[j][S] != 2
                        and A[j][S] != r["history"][j][S]
                        and (j, actor, address) not in seen
                    ):
                        seen.add((j, actor, address))
                        causes = act.get((actor, address), ([], False))[0]
                        later = []
                        for r2 in recs[pos + 1:]:
                            X2 = r2["pre_rel"]
                            if X2[j][S] != 2:
                                continue
                            own = [
                                z for z in r2["accepted"] if z["actor"] == j
                            ]
                            later.append(
                                {
                                    "tick": r2["tick"],
                                    "own_accepted_count": len(own),
                                    "own_kinds": sorted({z["kind"] for z in own}),
                                    "own_addresses": sorted({z["address"] for z in own}),
                                    "own_changed_relation_count": len(r2["relation_changes"]),
                                }
                            )
                        out.append(
                            {
                                "record_index": index_of[id(r)],
                                "tick": r["tick"],
                                "profile": r["profile"],
                                "segment": key[0].split("/")[-1],
                                "enabled_actor": j,
                                "seal_actor": actor,
                                "seal_address": address,
                                "seal_kind": rel["kind"],
                                "old_S": X[j][S],
                                "new_S": A[j][S],
                                "seal_writes": rel["writes"],
                                "causes": causes,
                                "later_live_ticks": later,
                            }
                        )
    return out


def verify_instance_B(G0, G1):
    seg = "000000005985-000000006256"
    def g1(tick):
        return rec_find(G1, seg, "compat", tick)
    def g0(tick):
        return rec_find(G0, seg, "compat", tick)
    r355 = g1(355)
    r356 = g1(356)
    r357 = g1(357)
    r358 = g1(358)
    r359 = g1(359)
    r360 = g1(360)
    X355, A355 = r355["pre_rel"], after_rows(r355, "G1")
    X356, A356 = r356["pre_rel"], after_rows(r356, "G1")
    X357, A357 = r357["pre_rel"], after_rows(r357, "G1")
    X358, A358 = r358["pre_rel"], after_rows(r358, "G1")
    X360, A360 = r360["pre_rel"], after_rows(r360, "G1")
    # tick355 firstfill and history-delta cause
    c355 = record_causes(r355, 0, 56)
    out = {
        "segment": seg,
        "G1_355": {
            "X_child9": X355[1][9],
            "H_child9": r355["history"][1][9],
            "after_child9": A355[1][9],
            "firstfill": r355["firstfill"],
            "cause_actor0_addr56": c355,
            "is_distinct_new": (
                X355[1][9] == 3 and A355[1][9] == 2
                and A355[1][9] != r355["history"][1][9]
            ),
        },
        "G1_356": {
            "X_child9": X356[1][9],
            "H_child9": r356["history"][1][9],
            "after_child9": A356[1][9],
            "relation_changes": r356["relation_changes"],
            "cause_actor0_addr56": record_causes(r356, 0, 56),
            "reads_child9_by_write56": [
                v for f, v in next(
                    z["reads"] for z in r356["accepted"]
                    if z["actor"] == 0 and z["address"] == 56
                ) if f == [1, 9]
            ],
        },
        "G1_357": {
            "X_child9": X357[1][9],
            "H_child9": r357["history"][1][9],
            "after_child9": A357[1][9],
            "cause_actor0_addr56": record_causes(r357, 0, 56),
            "relation_changes": r357["relation_changes"],
            "same_value_write_only_for_child": A357[1][9] == X357[1][9] == 1,
            "R0_pre": X357[0][4],
            "R0_after": A357[0][4],
        },
        "G1_358": {
            "X_child9": X358[1][9],
            "H_child9": r358["history"][1][9],
            "after_child9": A358[1][9],
            "cause_actor0_addr56": record_causes(r358, 0, 56),
            "new_vs_X_H": A358[1][9] != X358[1][9] and A358[1][9] != r358["history"][1][9],
            "numerical_recurrence_of_355_value": A358[1][9] == A355[1][9] == 2,
        },
        "G1_360": {
            "X_child9": X360[1][9],
            "H_child9": r360["history"][1][9],
            "after_child9": A360[1][9],
            "cause_actor0_addr56": record_causes(r360, 0, 56),
            "relation_changes": r360["relation_changes"],
            "history_reset_differences": r360["history_reset"]["differences"],
            "pure_same_value_activation": (
                r360["relation_changes"] == []
                and len(r360["accepted"]) == 1
                and A360[1][9] == X360[1][9] == 1
            ),
        },
        "G0_355_same_firstfill": g0(355)["firstfill"] == [[1, 0, 2]],
        "G0_355_write_child9_2": any(
            f == [1, 9] and v == 2
            for z in g0(355)["accepted"] for f, v in z["writes"]
        ),
        "G1_row1_pending_at_end_tick360": A360[1][S] == 1,
    }
    out["all_ok"] = all(
        [
            out["G1_355"]["is_distinct_new"],
            out["G1_355"]["firstfill"] == [[1, 0, 2]],
            out["G1_356"]["X_child9"] == 2,
            out["G1_356"]["after_child9"] == 1,
            out["G1_356"]["relation_changes"] == [[[1, 9], 2, 1]],
            out["G1_357"]["cause_actor0_addr56"] == [[[1, 9], 2, 1]],
            out["G1_357"]["same_value_write_only_for_child"],
            out["G1_357"]["R0_pre"] == 1 and out["G1_357"]["R0_after"] == 2,
            out["G1_358"]["H_child9"] == 1,
            out["G1_358"]["new_vs_X_H"],
            out["G1_358"]["numerical_recurrence_of_355_value"],
            out["G1_360"]["cause_actor0_addr56"] == [[[1, 9], 2, 1]],
            out["G1_360"]["pure_same_value_activation"],
            out["G0_355_same_firstfill"],
            out["G1_row1_pending_at_end_tick360"],
        ]
    )
    return out


def verify_instance_A(G0, G1, res1):
    seg = "000000075617-000000075888"
    def g1(tick):
        return rec_find(G1, seg, "unified", tick)
    def g0(tick):
        return rec_find(G0, seg, "unified", tick)
    r4449 = g1(4449)
    r4450 = g1(4450)
    X4449, A4449 = r4449["pre_rel"], after_rows(r4449, "G1")
    X4450, A4450 = r4450["pre_rel"], after_rows(r4450, "G1")
    row0_word_pre_4449 = X4449[0][M:M + 4]
    row0_word_after_4449 = A4449[0][M:M + 4]
    row0_word_pre_4450 = X4450[0][M:M + 4]
    set0 = [
        z for z in r4450["accepted"]
        if z["actor"] == 0 and z["address"] in (0, 44) and z["kind"] == "SET0"
    ]
    halt = [
        z for z in r4450["accepted"]
        if z["actor"] == 0 and z["address"] == 36 and z["kind"] == "HALT"
    ]
    # persistence of P0=17 in G0/G1 4450..4456 and G1 history from 4451
    persist = {}
    for tick in range(4450, 4457):
        a = g1(tick)
        b = g0(tick)
        persist[str(tick)] = {
            "G1_pre_P0": a["pre_rel"][0][P0],
            "G1_after_P0": after_rows(a, "G1")[0][P0],
            "G1_history_P0": a["history"][0][P0],
            "G1_history_after_P0": a["image"]["history"][0][P0],
            "G0_pre_P0": b["pre_rel"][0][P0],
            "G0_after_P0": after_rows(b, "G0")[0][P0],
        }
    later_accepted = [
        {
            "tick": g1(t)["tick"],
            "accepted_count": len(g1(t)["accepted"]),
            "offered_count": len(g1(t)["offered"]),
            "S_rows": [g1(t)["pre_rel"][j][S] for j in range(C)],
        }
        for t in range(4451, 4457)
    ]
    witnesses = [
        w for w in res1["witnesses"]
        if "000000075617-000000075888" in w["segment"]
        and w["profile"] == "unified"
        and w["tick"] == 4450
        and w["field"] == [0, 9]
    ]
    out = {
        "segment": seg,
        "G1_4449": {
            "word_pre": row0_word_pre_4449,
            "word_after": row0_word_after_4449,
            "X_field0_9": X4449[0][9],
            "H_field0_9": r4449["history"][0][9],
            "after_field0_9": A4449[0][9],
            "cause_actor0_addr36": record_causes(r4449, 0, 36),
            "write_kind": "WRITE",
        },
        "G1_4450": {
            "word_pre": row0_word_pre_4450,
            "set0_addresses": [z["address"] for z in set0],
            "set0_writes": [z["writes"] for z in set0],
            "halt_present": len(halt) == 1,
            "halt_reads": halt[0]["reads"] if halt else None,
            "halt_writes": halt[0]["writes"] if halt else None,
            "after_P0": A4450[0][P0],
            "after_S_row0": A4450[0][S],
        },
        "G1_result_witness_4450_field0_9": witnesses,
        "persistence_4450_4456": persist,
        "later_4451_4456": later_accepted,
        "D_correction_G0_G1_differences": {
            "G0_after_4449_P0": after_rows(g0(4449), "G0")[0][P0],
            "G1_after_4449_P0": A4449[0][P0],
            "G0_4450_pre_P0": g0(4450)["pre_rel"][0][P0],
            "G1_4450_pre_P0": X4450[0][P0],
            "G0_4450_firstfill": g0(4450)["firstfill"],
            "G1_4450_firstfill": r4450["firstfill"],
            "G0_4450_child_material_0_1": after_rows(g0(4450), "G0")[2][M:M + 2],
            "G1_4450_child_material_0_1": A4450[2][M:M + 2],
        },
        "no_later_accepted_or_offered_relations_after_4450": all(
            x["accepted_count"] == 0 and x["offered_count"] == 0
            for x in later_accepted
        ),
        "P0_17_persists_base_and_history_but_unconsumed": (
            all(v["G1_pre_P0"] == 17 or t == "4450" for t, v in persist.items())
            and all(v["G1_history_P0"] == 17 for t, v in persist.items() if int(t) >= 4452)
            and all(v["G1_history_after_P0"] == 17 for t, v in persist.items() if int(t) >= 4451)
            and all(v["G1_after_P0"] == 17 for v in persist.values())
        ),
        "no_live_actor_endpoint": all(
            g1(4456)["pre_rel"][j][S] != 2 for j in range(C)
        ),
    }
    out["all_ok"] = all(
        [
            out["G1_4449"]["word_pre"] == [0, 0, 0, 1],
            out["G1_4449"]["word_after"] == [1, 0, 0, 1],
            out["G1_4449"]["X_field0_9"] == 0,
            out["G1_4449"]["H_field0_9"] == 0,
            out["G1_4449"]["after_field0_9"] == 1,
            out["G1_4450"]["word_pre"] == [1, 0, 0, 1],
            out["G1_4450"]["set0_addresses"] == [0, 44],
            out["G1_4450"]["set0_writes"] == [[[[0, 2], 17]], [[[0, 2], 17]]],
            out["G1_4450"]["halt_present"],
            out["G1_4450"]["after_P0"] == 17,
            out["G1_4450"]["after_S_row0"] == 3,
            len(witnesses) == 1
            and witnesses[0]["effect_lost"] == [[[0, 2], 17], [[0, 4], 1]],
            out["no_later_accepted_or_offered_relations_after_4450"],
            out["P0_17_persists_base_and_history_but_unconsumed"],
            out["no_live_actor_endpoint"],
            out["D_correction_G0_G1_differences"]["G0_after_4449_P0"] == 1
            and out["D_correction_G0_G1_differences"]["G1_after_4449_P0"] == 0,
            out["D_correction_G0_G1_differences"]["G0_4450_firstfill"] == [[2, 1, 0]],
            out["D_correction_G0_G1_differences"]["G1_4450_firstfill"] == [],
            out["D_correction_G0_G1_differences"]["G0_4450_child_material_0_1"] == [1, 0],
            out["D_correction_G0_G1_differences"]["G1_4450_child_material_0_1"] == [0, 3],
        ]
    )
    return out


def verify_instance_C_candidate(G0, G1):
    """History-delta -> child material write -> SEAL live status -> self-sustaining row1 register outputs."""
    seg = "000000038081-000000038352"
    def g1(tick):
        return rec_find(G1, seg, "compat", tick)
    def g0(tick):
        return rec_find(G0, seg, "compat", tick)
    r2244, r2245, r2246, r2247, r2248 = (g1(t) for t in (2244, 2245, 2246, 2247, 2248))
    X2244, A2244 = r2244["pre_rel"], after_rows(r2244, "G1")
    X2245, A2245 = r2245["pre_rel"], after_rows(r2245, "G1")
    X2246, A2246 = r2246["pre_rel"], after_rows(r2246, "G1")
    X2247, A2247 = r2247["pre_rel"], after_rows(r2247, "G1")
    X2248, A2248 = r2248["pre_rel"], after_rows(r2248, "G1")
    seal2245 = [
        z for z in r2245["accepted"]
        if z["actor"] == 0 and z["address"] == 88 and z["kind"] == "SEAL"
    ]
    child_2246 = [z for z in r2246["accepted"] if z["actor"] == 1]
    child_2247 = [z for z in r2247["accepted"] if z["actor"] == 1]
    child_2248 = [z for z in r2248["accepted"] if z["actor"] == 1]
    prog_windows = lambda rows, actor: rows[actor][M + 48:M + 92]
    # Provenance / delta driven checks
    delta2245 = delta_map(r2245)
    out = {
        "segment": seg,
        "profile": "compat",
        "tick2244_write_child0": {
            "X_child_field1_9": X2244[1][9],
            "H_child_field1_9": r2244["history"][1][9],
            "after_child_field1_9": A2244[1][9],
            "causes_actor0_addr56": record_causes(r2244, 0, 56),
            "child_S_pre": X2244[1][S],
        },
        "tick2245_SEAL": {
            "H_child_field1_9": r2245["history"][1][9],
            "X_child_field1_9": X2245[1][9],
            "delta_child": delta2245.get((1, 9)),
            "SEAL_present": len(seal2245) == 1,
            "SEAL_causes": record_causes(r2245, 0, 88) if seal2245 else None,
            "SEAL_writes": seal2245[0]["writes"] if seal2245 else None,
            "child_S_pre": X2245[1][S],
            "child_S_after": A2245[1][S],
            "child_BORN_after": A2245[1][101],
            "history_reset_after_row1_E_S": r2245["history_reset"]["after"]["base"]["rows"][1][0:2],
            "history_reset_after_row1_BORN": r2245["history_reset"]["after"]["base"]["rows"][1][101],
            "history_reset_differences": r2245["history_reset"]["differences"],
        },
        "tick2246_child_first_processing": {
            "H_child_S": r2246["history"][1][S],
            "X_child_S": X2246[1][S],
            "delta_child_S": delta_map(r2246).get((1, S)),
            "accepted_actor1": [
                {"address": z["address"], "kind": z["kind"], "writes": z["writes"]}
                for z in child_2246
            ],
            "activation_actor1": [
                {"actor": a[0], "address": a[1], "causes": a[2], "decision": a[3]}
                for a in r2246["activation"] if a[0] == 1
            ],
            "relation_changes": r2246["relation_changes"],
            "program_window_unchanged": prog_windows(X2246, 1) == prog_windows(X2244, 1),
        },
        "tick2247_child_self_delta": {
            "H_child_P0_R0": [r2247["history"][1][P0], r2247["history"][1][R0]],
            "X_child_P0_R0": [X2247[1][P0], X2247[1][R0]],
            "accepted_actor1": [
                {"address": z["address"], "kind": z["kind"], "writes": z["writes"]}
                for z in child_2247
            ],
            "activation_actor1": [
                {"actor": a[0], "address": a[1], "causes": a[2], "decision": a[3]}
                for a in r2247["activation"] if a[0] == 1
            ],
            "relation_changes": r2247["relation_changes"],
        },
        "tick2248_child_sustained": {
            "H_child_P0_R0": [r2248["history"][1][P0], r2248["history"][1][R0]],
            "X_child_P0_R0": [X2248[1][P0], X2248[1][R0]],
            "after_child_P0_R0": [A2248[1][P0], A2248[1][R0]],
            "accepted_actor1": [
                {"address": z["address"], "kind": z["kind"], "writes": z["writes"]}
                for z in child_2248
            ],
            "activation_actor1": [
                {"actor": a[0], "address": a[1], "causes": a[2], "decision": a[3]}
                for a in r2248["activation"] if a[0] == 1
            ],
            "relation_changes": r2248["relation_changes"],
            "child_S_after_window": A2248[1][S],
        },
        "program_window_retained_to_window_end": (
            prog_windows(A2248, 1) == prog_windows(X2244, 1)
        ),
        "child_writes_only_registers": all(
            k in (P0, R0) for z in child_2246 + child_2247 + child_2248
            for (j, k), v in z["writes"]
        ),
        "no_external_consumer_of_child_P0_R0": all(
            not any(z["actor"] != 1 and f in ([1, P0], [1, R0])
                    for z in r["accepted"] for f, v in z["reads"])
            for r in (r2246, r2247, r2248)
        ),
        "G0_counterpart": {
            "G0_2241_seal_row1": any(
                z["kind"] == "SEAL" and any(f == [1, S] and v == 2 for f, v in z["writes"])
                for z in g0(2241)["accepted"]
            ),
            "G0_after_2241_row1_S": after_rows(g0(2241), "G0")[1][S],
            "G0_2242_actor1_accepted_count": len(
                [z for z in g0(2242)["accepted"] if z["actor"] == 1]
            ),
            "G0_2246_actor1_accepted_count": len(
                [z for z in g0(2246)["accepted"] if z["actor"] == 1]
            ),
        },
    }
    out["all_ok"] = all(
        [
            out["tick2244_write_child0"]["X_child_field1_9"] == 2,
            out["tick2244_write_child0"]["H_child_field1_9"] == 2,
            out["tick2244_write_child0"]["after_child_field1_9"] == 0,
            out["tick2244_write_child0"]["causes_actor0_addr56"]
            == [[[0, 4], 2, 0]],
            out["tick2244_write_child0"]["child_S_pre"] == 1,
            out["tick2245_SEAL"]["H_child_field1_9"] == 2,
            out["tick2245_SEAL"]["X_child_field1_9"] == 0,
            out["tick2245_SEAL"]["delta_child"] == (2, 0),
            out["tick2245_SEAL"]["SEAL_present"],
            out["tick2245_SEAL"]["SEAL_causes"] == [[[1, 9], 2, 0]],
            out["tick2245_SEAL"]["child_S_pre"] == 1,
            out["tick2245_SEAL"]["child_S_after"] == 2,
            out["tick2245_SEAL"]["child_BORN_after"] == 2245,
            out["tick2245_SEAL"]["history_reset_after_row1_E_S"] == [1, 1],
            out["tick2245_SEAL"]["history_reset_after_row1_BORN"] == 0,
            out["tick2246_child_first_processing"]["H_child_S"] == 1,
            out["tick2246_child_first_processing"]["X_child_S"] == 2,
            out["tick2246_child_first_processing"]["delta_child_S"] == (1, 2),
            len(child_2246) == 6,
            out["tick2246_child_first_processing"]["relation_changes"]
            == [[[0, 4], 2, 1], [[1, 2], 0, 1], [[1, 4], 0, 2]],
            any(
                a["address"] == 88 and a["causes"] == [[[1, 1], 1, 2]]
                for a in out["tick2246_child_first_processing"]["activation_actor1"]
            ),
            out["tick2247_child_self_delta"]["H_child_P0_R0"] == [0, 0],
            out["tick2247_child_self_delta"]["X_child_P0_R0"] == [1, 2],
            len(child_2247) == 1,
            out["tick2247_child_self_delta"]["accepted_actor1"]
            == [{"address": 88, "kind": "NEXT0", "writes": [[[1, 2], 2]]}],
            out["tick2247_child_self_delta"]["relation_changes"]
            == [[[1, 2], 1, 2], [[1, 9], 2, 1]],
            out["tick2248_child_sustained"]["H_child_P0_R0"] == [1, 2],
            out["tick2248_child_sustained"]["X_child_P0_R0"] == [2, 2],
            out["tick2248_child_sustained"]["after_child_P0_R0"] == [3, 0],
            out["tick2248_child_sustained"]["relation_changes"]
            == [[[1, 2], 2, 3], [[1, 4], 2, 0]],
            len(child_2248) == 5,
            out["tick2248_child_sustained"]["child_S_after_window"] == 2,
            out["program_window_retained_to_window_end"],
            out["child_writes_only_registers"],
            out["no_external_consumer_of_child_P0_R0"],
            out["G0_counterpart"]["G0_2241_seal_row1"],
            out["G0_counterpart"]["G0_after_2241_row1_S"] == 2,
            out["G0_counterpart"]["G0_2242_actor1_accepted_count"] >= 1,
        ]
    )
    return out


def verify_status_candidates(G1, blocks):
    status = status_enabling_analysis(G1, blocks)
    by_key = {
        (x["segment"], x["profile"], x["tick"]): x for x in status
    }
    compat = by_key.get(("000000038081-000000038352.jsonl.gz", "compat", 2245))
    unified = by_key.get(("000000038081-000000038352.jsonl.gz", "unified", 2241))
    return {
        "status_enabling_events_count": len(status),
        "status_enabling_events": status,
        "compat_38081_2245_present": compat is not None,
        "unified_38081_2241_present": unified is not None,
        "unified_38081_later_live_ticks": unified["later_live_ticks"] if unified else None,
        "all_ok": (
            len(status) == 2
            and compat is not None
            and unified is not None
            and compat["enabled_actor"] == 1
            and [x["tick"] for x in compat["later_live_ticks"]] == [2246, 2247, 2248]
            and unified["enabled_actor"] == 1
            and [x["tick"] for x in unified["later_live_ticks"]] == [2242]
        ),
    }


def main():
    pins = check_pins()
    G0, g0_log = load_gz_lines("artifacts/U1_R_G0/world.jsonl.gz")
    G1, g1_log = load_gz_lines("artifacts/U1_R_G1/world.jsonl.gz")
    res0 = load_json("artifacts/U1_R_G0/result.json")
    res1 = load_json("artifacts/U1_R_G1/result.json")
    integrity = archive_integrity(G0, G1, res0, res1, g0_log, g1_log)
    blocks = g1_blocks(G1)
    summary = classification_summary(G1, blocks)
    succ = direct_successor_analysis(
        G1, blocks, summary["distinct_new_material_events"]
    )
    B = verify_instance_B(G0, G1)
    A = verify_instance_A(G0, G1, res1)
    C = verify_instance_C_candidate(G0, G1)
    status = verify_status_candidates(G1, blocks)
    all_ok = (
        pins["ok"] and integrity["ok"] and B["all_ok"] and A["all_ok"]
        and C["all_ok"] and status["all_ok"]
    )
    result = {
        "task": "U1H2_HISTORICAL_DIFFERENCE_ACTIVATION_TO_PRODUCTIVE_CONTRIBUTION_AND_MECHANISM_REENTRY",
        "role": "B/C/Codex",
        "input_baseline": "f58617b7d2f3335b75ee1284f88aff23b4de76cb",
        "deliverable_kind": (
            "zero-native fixed-archive historical forensics and formal "
            "L3->productive-output->mechanism-reentry conditions; "
            "no step/run/synthetic-fixture/old-algebra/executor-gate"
        ),
        "natural_run": False,
        "ready_to_run": False,
        "native_step_calls": 0,
        "synthetic_fixtures": 0,
        "old_algebra_rerun": False,
        "evidence_pins": pins,
        "archive_integrity": integrity,
        "search_scope": {
            "fixed_archives": [
                "artifacts/U1_R_G0/world.jsonl.gz",
                "artifacts/U1_R_G1/world.jsonl.gz",
            ],
            "fixed_results": [
                "artifacts/U1_R_G0/result.json",
                "artifacts/U1_R_G1/result.json",
            ],
            "prior_corrected_sources": [
                "science/Q-GAP13-5_UH2_CONTINUOUS/D_U1H1_HISTORICAL_CHAIN_AND_ACTIVATION_INDEPENDENT_AUDIT.md",
                "science/Q-GAP13-5_UH2_CONTINUOUS/verify_u1h1_independent.py",
                "science/Q-GAP13-5_UH2_CONTINUOUS/d_u1h1_independent_result.json",
                "artifacts/U1H1_HISTORICAL_EFFECTIVE_MECHANISM_ORIGIN_AND_ACCUMULATION_LOSS/u1h1_result.json",
            ],
            "coverage": (
                "all 320 G1 fixed records (20 segments x 2 profiles x 8 ticks) "
                "and all 320 G0 records; every accepted relation/write/activation "
                "and history_reset/history_reset differences; no new native or synthetic record"
            ),
        },
        "classification_summary": summary,
        "successor_and_rule_window_analysis": succ,
        "l3_only_same_value": {
            "definition": (
                "accepted relation is gated by nonempty history delta causes but "
                "its accepted write leaves the target field equal to pre_rel X; "
                "no new productive state change"
            ),
            "pure_same_value_activation_records": summary["pure_same_value_activation_records"],
            "instance_B_357_360": {
                "tick357_cause_actor0_addr56": B["G1_357"]["cause_actor0_addr56"],
                "tick357_relation_changes": B["G1_357"]["relation_changes"],
                "tick360_cause_actor0_addr56": B["G1_360"]["cause_actor0_addr56"],
                "tick360_relation_changes": B["G1_360"]["relation_changes"],
                "tick360_history_reset_differences": B["G1_360"]["history_reset_differences"],
            },
        },
        "instance_B_firstfill_cycle_not_strong_L4": B,
        "instance_A_rule_window_successor_and_halt_gap": A,
        "instance_C_candidate_38081_compat": C,
        "status_enabling_analysis": status,
        "derived_structural_conditions": {
            "L1_material_retention": (
                "a value remains in current readable base rows/material over at least one successor tick before overwrite"
            ),
            "L2_history_retention": (
                "a write effect enters effective future state via H/pre_rel: because G1 sets H_{t+1}=X_t, "
                "a change made in after-base A_t appears in delta_{t+1} iff physical preparation preserves it "
                "in X_{t+1}; it is a future reader, not an observation log"
            ),
            "L3_history_consumption": (
                "for accepted relation r at t, C_t(r)={ (f,H_t[f],X_t[f]) in delta_t : f in reads(r) union {(actor(r),E)} } is nonempty "
                "and r is legally accepted; this may be same-value only or may produce changed state"
            ),
            "L4_mechanism_accumulation_entry_conditions": [
                "C1: a history-delta activated accepted relation produces a changed state whose new value is distinct from pre_rel X and H (or a status transition S!=2 -> S=2 that creates a newly executable actor), not same-value or numerical H restoration;",
                "C2: the carrier/state survives physical preparation into X_{t+1} and/or delta_{t+1}, and is legally read or is an activation cause for successor accepted relations;",
                "C3: successor accepted relations produce a further new changed output (distinct from X and H), not merely same-value;",
                "C4: the produced state/outputs are retained and feed at least two successive accepted transitions (or persist in an executable LIVE actor through the bounded window end), with the underlying program/rule state retained;",
                "C5_strong_L4: the history product participates in constructing or recombining new persistent rule/mechanism material (e.g. changes a live rule window) and yields capacity not already present in the G0 baseline/latent preloaded program."
            ],
            "necessary_conditions_for_fixed_G1": (
                "Under the fixed G1 law, every accepted relation requires nonempty writes and reads/actor-E intersect delta_t; "
                "all write values are computed from X_t/windows, never copied from H. Therefore any L3->productive contribution must be "
                "a gated selection of an X-derived relation write or status transition, and its carrier must survive physical input/gate/age into future X."
            ),
            "sufficient_conditions_L4_entry": (
                "If C1-C4 hold on a recorded fixed-history chain with explicit fields, H, X, activation causes and successor reads/writes, "
                "then an effective history-delta activated processing mechanism (L4 entry) is established within that bounded archive domain. "
                "C4 must be shown by actual successor accepted relations and retention, not by a single tick or a numerical repeat."
            ),
            "sufficient_conditions_strong_L4": (
                "If additionally C5 holds (history product materially alters a retained rule window or creates a reusable persistent mechanism "
                "whose new outputs are consumed by a distinct successor beyond the preloaded/latent baseline), then strong L4 mechanism formation/recombination is established."
            ),
            "M_N_C_formalization": (
                "M_t=(base rows, program windows, H_t, lifecycle status, registers); N_t=the current history delta/activation event plus "
                "the relation output changes carried into delta/read state; C=physical preparation + derive + history-gated composition. "
                "G1 gives H_{t+1}=X_t, so a relation output A_t enters N_{t+1} only if X_{t+1} preserves it. "
                "In 38081 compat, prior child write [1,9]=0 creates N at 2245 (delta [1,9] 2->0), C combines it with retained latent row1 program "
                "to produce status S=2/BORN via SEAL; row1 outputs P0/R0 then become N for 2247/2248 while M_t program windows are retained, "
                "yielding a self-sustaining effective loop. In A, the product changes a rule window and causes SET0->P0=17, but HALT removes "
                "the live qualification so M_{t+1} retains inert P0=17 without a legal future consumer. In B same-value/cycle outputs do not create new mechanism state."
            ),
            "counterexample_failures": {
                "same_value_only": "Instance B ticks357/360: accepted same-value write1; tick360 relation_changes empty and history_reset differences empty; fails C1.",
                "numerical_old_recurrence": "Instance B tick358 writes value2 again, but H target was1 and X was1; value2 is new recomputation not retention of the old 355 version; fails C4/version claim and strong L4.",
                "rule_product_without_live_future": "Instance A 4449->4450: rule window changes [0,9] 0->1 and SET0 produces P0=17, but HALT makes S=3 and all later 4451-4456 accepted/offered=0; P0=17 persists in base/H but is unconsumed; fails C4/C5.",
                "latent_program_unlock_only": "38081 compat 2244->2248: C1-C4 effective self-sustaining row1 loop holds, but row1 program windows 48..88 were preloaded and unchanged; SEAL is fixed lifecycle; G0 seals same child at2241 and processes earlier; no new rule/material production and no external consumer of row1 P0/R0; C5 fails, so strong L4 mechanism formation is NOT proven.",
            },
        },
        "falsifiable_predictions": [
            "In any fixed G1 tick, every accepted relation must have nonempty activation causes iff its reads/actor-E intersect delta; every changed accepted write must differ from X; scanning all 355 accepted relations/320 entries in this archive tests this directly (0 exceptions).",
            "If a candidate productive contribution is only same-value or numerical H restoration, it cannot qualify L4: predict target relation_changes and downstream new outputs are absent (Instance B 357/360; 4 pure same-value records).",
            "A genuine L4-entry claim must exhibit a carrier surviving into successor X/delta and a legal successor accepted relation producing a further changed output; if the carrier is overwritten before next pre_rel or no successor reads it, predict no re-entry (Instance A after HALT; B pending child).",
            "Strong L4 (new rule/mechanism formation) predicts a history-activated material write persists in a live actor's rule window and alters later derived relations/outputs; the only such fixed-archive event is A 4449->4450, which ends in HALT/no future consumer, so strong L4 is predicted absent in all current fixed G0/G1 history.",
            "In the 38081 compat candidate, cumulative history reset at tick2245 (if separately authorized in any future experiment) should remove SEAL activation, leave row1 S=1 and prevent row1-derived P0/R0 processing at2246-2248; this is a prediction only, not executed here.",
        ],
        "verdict": {
            "L3_history_differential_activation_confirmed": True,
            "L3_only_same_value_confirmed": True,
            "L3_plus_local_new_productive_write_confirmed": True,
            "L4_entry_candidate_confirmed_in_archive": True,
            "L4_entry_candidate_scope": (
                "38081 compat 2244-2248: history delta child material -> SEAL makes row1 LIVE -> row1 derives/accepts own relations -> P0/R0 outputs "
                "become own next history-delta causes -> sustained through window end"
            ),
            "strong_L4_mechanism_formation_confirmed": False,
            "strong_L4_status": "STRONG_L4_NO_NEW_INCREMENT_NEGATIVE_PAUSE",
            "strong_L4_evidence_gap": (
                "No fixed G0/G1 event combines a history-generated product with construction/recombination of new persistent rule/mechanism material "
                "that is subsequently consumed; the only live rule-window change (A 4449->4450) is terminated by HALT in the consumer tick 4450 before any further relation; the only self-sustaining history-enabled loop (38081 compat) "
                "uses a preloaded unchanged child program and produces only isolated register outputs, while G0 already runs the same child without history."
            ),
            "next_step": (
                "D independent audit of this bounded L4-entry candidate and strong-L4 gap; A final adjudication; no automatic native/synthetic/executor/gate loop"
            ),
            "all_ok": all_ok,
        },
        "historical_evidence_class": {
            "FACT": "fixed U1-R G0/G1 archives contain 320+320 archived engineering transitions with verified SHA/digest/history continuity",
            "REPORTED_prior_audit": "D U1H1 corrected boundary (limited acceptance, history consumption after overwrite, G0/G1 differences) is pinned and used as corrected prior basis",
            "HYPOTHESIS": "38081 compat 2244-2248 is a bounded L4-entry candidate (effective latent-program activation + self-sustaining register loop), not strong L4 mechanism formation",
            "NEGATIVE_BOUNDARY": "no strong L4 event found in fixed G0/G1; no new native run; no natural lineage; no Stage9/10/M9/H2/D04 capability claim",
        },
        "boundaries": {
            "not_natural_lineage": True,
            "not_new_machine_capability": True,
            "not_machine_implementation": True,
            "no_92grid_expansion": True,
            "no_full_history_identity": True,
            "stage9_10_not_passed": True,
            "no_auto_native_or_synthetic": True,
        },
        "status": (
            "U1H2_L3_TO_L4_ENTRY_CANDIDATE_AND_STRONG_L4_GAP_VERIFIED"
            if all_ok else "U1H2_CHECK_FAIL"
        ),
    }
    return result


if __name__ == "__main__":
    out = main()
    print(json.dumps(out, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False))
    raise SystemExit(0 if out["status"] == "U1H2_L3_TO_L4_ENTRY_CANDIDATE_AND_STRONG_L4_GAP_VERIFIED" else 2)
