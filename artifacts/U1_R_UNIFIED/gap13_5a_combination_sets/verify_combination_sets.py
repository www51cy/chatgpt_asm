#!/usr/bin/env python3
"""Set-level composition check on the fixed 64 Q-GAP13-5a witnesses.

This follows AUD-73--77 and the v2 fixed-archive result.  It does NOT rescan
archives.  For each fixed witness field p=(j,k) at t+1 it identifies the full
accepted writer group G_p = {r in R_t : r writes p} (all such writes must carry
the witness value v), then evaluates:

  * removal of each single member r in G_p (state rows and field p);
  * removal of the complete group G_p;
  * keeping exactly one member in G_p (alternative supply arms);
  * the next-tick t+2 pair (p,v) read roles and full reader identities;
  * successor pair-reader identity persistence under single-d removal
    (AUD-77: this is distinct from the middle relation's own identity).

All actual events are replayed with the frozen u1r transition and checked
against the archived event object.  Counterfactual arms re-use the same X1,
tick, tape, cursor, credit, offered/activated cost context and next token.
Fixed archive only; zero new machine or natural run.
"""
if not __debug__:
    raise RuntimeError("acceptance requires enabled assertions; do not use -O")

import collections
import csv
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
sys.path.insert(0, str(ROOT / "bases/U1-R/tests"))

from u1r import state as st, transition as tr  # noqa: E402
from u1r.observe import observe_history  # noqa: E402
from u1r.relations import Rel, _compose_derived  # noqa: E402
import verify_structural_trial as vst  # noqa: E402

G1 = ROOT / "artifacts/U1_R_G1/world.jsonl.gz"
FORMATION = ROOT / "artifacts/U1_R_UNIFIED/formation_integration_world.jsonl.gz"
WITNESS_JSON = ROOT / "artifacts/U1_R_UNIFIED/gap13_5a_chain_witnesses/chain_witness_result.json"
WITNESS_CSV = ROOT / "artifacts/U1_R_UNIFIED/gap13_5a_chain_witnesses/chain_witnesses.csv"
EXPECTED = {
    "G1": "4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c",
    "formation": "8c4f34afa8188087a519b03521f256d0229e9aa2889fbd1e4c39eb4d4656e2db",
    "witness_json": "f1aaf6a55aca7eb7da120b061c021f930e55837a8f4e1ed398c1b1b7ae0df685",
    "witness_csv": "711c75c4b2476a67d21c5b01b52fd613c4544b536913d2862696ef9c1beb1686",
}
CONTROL_NAMES = ("E", "S", "P0", "P1", "R0", "R1", "PARENT", "CHILD", "FAULT")
CSV_COLS = [
    "label", "window", "normalized_window", "t", "next_tick", "later_tick",
    "actor", "address", "kind", "word", "write_field", "write_value",
    "field_class", "pre_value", "post_value", "value_changed",
    "writer_group_size", "all_group_members_write_only_p",
    "any_member_single_removal_rows_changed",
    "group_remove_rows_changed", "group_remove_p_changed",
    "group_remove_pair_roles", "keep_one_all_rows_equal_actual",
    "keep_one_all_pair_roles_equal_actual",
    "single_d_rows_changed", "single_d_pair_roles",
    "actual_pair_reader_count", "actual_pair_reader_same_word_offered",
    "actual_pair_reader_same_struct_offered",
    "actual_relation_changes", "group_remove_relation_changes",
    "group_remove_firstfill", "group_remove_state_output_diff",
    "group_remove_firstfill_diff", "group_remove_accepted_count_diff",
    "strict_collective_group_dependency", "all_arms_admissible_status_commit",
    "combination_class",
]


def sha(path):
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()


def enc(x):
    return st.enc(x)


def field_class(k):
    if k < st.M:
        return "control:" + CONTROL_NAMES[k]
    if st.M <= k < st.M + 48:
        return "content"
    if st.M + 48 <= k < st.BORN:
        return "program"
    return "born"


def normalize_window(window):
    parts = window.split("|")
    if parts and parts[0] in ("screen", "holdout"):
        return "|".join(parts[1:])
    return window


def ident(rr):
    return (rr.actor, rr.address, rr.kind, tuple(rr.word))


def ident_dict(rr):
    return (rr["actor"], rr["address"], rr["kind"], tuple(rr["word"]))


def sk_dict(rr):
    return (rr["actor"], rr["address"], rr["kind"], tuple(rr["word"]),
            tuple(tuple(k) for k, _ in rr["reads"]),
            tuple(tuple(k) for k, _ in rr["writes"]))


def sk_rel(rr):
    return (rr.actor, rr.address, rr.kind, tuple(rr.word),
            tuple(tuple(k) for k, _ in rr.reads),
            tuple(tuple(k) for k, _ in rr.writes))


def to_rel(rr):
    return Rel(rr["actor"], rr["address"], tuple(rr["word"]), rr["kind"],
               tuple((tuple(k), v) for k, v in rr["reads"]),
               tuple((tuple(k), v) for k, v in rr["writes"]))


def read_pairs(rr):
    return {(tuple(k), v) for k, v in rr["reads"]}


def role_hits(ev, role, pair):
    return [rr for rr in ev[role] if pair in read_pairs(rr)]


def role_presence(ev, pair):
    return [role for role in ("offered", "activated", "accepted")
            if role_hits(ev, role, pair)]


def role_counts(ev, pair):
    return {role: len(role_hits(ev, role, pair))
            for role in ("offered", "activated", "accepted")}


def row_diff(a, b):
    return [f"{j}:{k}:{a[j][k]}->{b[j][k]}"
            for j in range(st.C) for k in range(st.BORN + 1)
            if a[j][k] != b[j][k]]


def output_summary(ev, after):
    return {
        "tick": ev["tick"], "status": ev["status"],
        "accepted_count": len(ev["accepted"]),
        "relation_changes": ev["relation_changes"],
        "firstfill": ev["firstfill"], "allocation": ev["allocation"],
        "seal": ev["seal"], "released": ev["released"],
        "after_digest": after.digest(),
    }


def output_diff(actual_out, other_out):
    state_fields = ("status", "relation_changes", "firstfill",
                    "allocation", "seal", "released")
    fields = [f for f in state_fields if actual_out[f] != other_out[f]]
    return {
        "state_output_fields_diff": fields,
        "state_output_diff": bool(fields),
        "firstfill_diff": actual_out["firstfill"] != other_out["firstfill"],
        "accepted_count_diff": (
            actual_out["accepted_count"] != other_out["accepted_count"]),
    }


def main(outdir):
    out = pathlib.Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    for name, path in (("G1", G1), ("formation", FORMATION),
                       ("witness_json", WITNESS_JSON),
                       ("witness_csv", WITNESS_CSV)):
        if sha(path) != EXPECTED[name]:
            raise SystemExit(name + " input hash mismatch")

    wj = json.loads(WITNESS_JSON.read_text())
    if (wj.get("schema") != "gap13-5a-chain-witnesses-v1" or
            len(wj["witnesses"]) != 64):
        raise SystemExit("unexpected fixed witness input")
    witnesses = wj["witnesses"]
    with WITNESS_CSV.open(newline="") as f:
        csv_rows = list(csv.DictReader(f))
    prior_cols = ["label", "window", "t", "next_tick", "later_tick", "actor",
                  "address", "kind", "word", "write_field", "write_value",
                  "later_roles"]
    if list(csv_rows[0].keys()) != prior_cols:
        raise SystemExit("unexpected witness CSV header")
    if csv_rows != [{c: str(w[c]) for c in prior_cols} for w in witnesses]:
        raise SystemExit("witness CSV/JSON disagree")

    group_maps = {
        "G1": {"|".join(map(str, k)): rs
               for k, rs in vst.archive("G1")[0].items()},
        "formation": {"|".join(map(str, k)): rs
                      for k, rs in vst.formation_groups()[0].items()},
    }
    replay_cache = {}

    def replay_group(label, window):
        ck = (label, window)
        if ck in replay_cache:
            return replay_cache[ck]
        trial = (label == "formation")
        rs = group_maps[label][window]
        w = vst.root(rs)
        events = []
        states = []
        for ref in rs:
            after, *tail = tr.evolve_history(w, formation_trial=trial)
            if after.digest() != ref["after"]:
                raise AssertionError(("replay after mismatch", label, window))
            ev = observe_history(w, after, tail)
            if enc(ev) != enc({k: ref[k] for k in ev}):
                raise AssertionError(("replay event mismatch", label, window))
            events.append(ev)
            states.append(after)
            w = after
        replay_cache[ck] = (trial, events, states)
        return replay_cache[ck]

    stats = collections.Counter()
    records = []

    for rec in witnesses:
        label = rec["label"]
        window = rec["window"]
        trial, events, states = replay_group(label, window)
        ticks = [ev["tick"] for ev in events]
        if rec["t"] not in ticks:
            raise AssertionError(("witness tick missing", rec))
        idx = ticks.index(rec["t"])
        if idx + 2 >= len(events):
            raise AssertionError(("witness lacks t+2", rec))
        a1, a2 = events[idx + 1], events[idx + 2]
        T1 = states[idx + 1]
        if (a1["tick"], a2["tick"]) != (rec["next_tick"], rec["later_tick"]):
            raise AssertionError(("witness ticks", rec))
        j, k = map(int, rec["write_field"].split(":"))
        v = rec["write_value"]
        pair = ((j, k), v)
        X1 = tuple(tuple(r) for r in a1["pre_rel"])
        post_rows = T1.base.rows
        if post_rows[j][k] != v:
            raise AssertionError(("witness post value", rec))

        accepted = [to_rel(rr) for rr in a1["accepted"]]
        # The fixed witness relation d.
        didx = None
        for ix, rr in enumerate(accepted):
            if (rr.actor, rr.address, rr.kind, tuple(rr.word)) != (
                    rec["actor"], rec["address"], rec["kind"],
                    tuple(map(int, rec["word"]))):
                continue
            if any((jj, kk) == (j, k) and vv == v for (jj, kk), vv in rr.writes):
                if didx is not None:
                    raise AssertionError(("duplicate witness relation", rec))
                didx = ix
        if didx is None:
            raise AssertionError(("witness relation missing", rec))
        # All accepted writers of p must carry the same value under _compose_derived.
        p_values = {vv for rr in accepted for (jj, kk), vv in rr.writes
                    if (jj, kk) == (j, k)}
        if p_values != {v}:
            raise AssertionError(("conflicting accepted writes to p", rec, p_values))
        G = [ix for ix, rr in enumerate(accepted)
             if any((jj, kk) == (j, k) and vv == v for (jj, kk), vv in rr.writes)]
        if didx not in G:
            raise AssertionError(("witness relation not in group", rec))
        group_idents = []
        for ix in G:
            rr = accepted[ix]
            group_idents.append({
                "actor": rr.actor, "address": rr.address, "kind": rr.kind,
                "word": "".join(map(str, rr.word)),
                "writes": [f"{jj}:{kk}={vv}" for (jj, kk), vv in rr.writes],
            })
        all_group_members_write_only_p = all(
            [(jj, kk) for (jj, kk), _ in accepted[ix].writes] == [(j, k)]
            for ix in G)

        def state_after_t1(rows):
            return st.HistoryWorld(
                st.World(T1.base.profile, rows, T1.base.tick, T1.base.tape,
                         T1.base.cursor, T1.base.credit), T1.history)

        def step(rows):
            state = state_after_t1(rows)
            after, *tail = tr.evolve_history(state, formation_trial=trial)
            return after, observe_history(state, after, tail)

        # Verify actual-state recomposition and full restore before interventions.
        rows_recomp, acc_recomp, conf_recomp, status_recomp = _compose_derived(
            X1, tuple(accepted), a1["tick"])
        if (rows_recomp != post_rows or status_recomp != a1["status"] or
                sorted(sk_rel(x) for x in acc_recomp) !=
                sorted(sk_rel(x) for x in accepted)):
            raise AssertionError(("actual recomposition mismatch", rec))
        after_full, ev_full = step(rows_recomp)
        if enc(ev_full) != enc(a2) or after_full.digest() != states[idx + 2].digest():
            raise AssertionError(("full restore mismatch", rec))
        stats["actual_recompose_and_restore_exact"] += 1

        # Single-member removals for every member of the writer group.
        member_rows_changed = []
        member_p_changed = []
        member_pair_roles = []
        for ix in G:
            rows_s, _, _, status_s = _compose_derived(
                X1, tuple(rr for n, rr in enumerate(accepted) if n != ix),
                a1["tick"])
            if status_s != a1["status"]:
                raise AssertionError(("single-member status changed", rec))
            _, ev_s = step(rows_s)
            member_rows_changed.append(rows_s != post_rows)
            member_p_changed.append(rows_s[j][k] != post_rows[j][k])
            member_pair_roles.append(role_presence(ev_s, pair))
        # Single-d removal is the witness relation's member arm.
        d_pos = G.index(didx)
        rows_s, _, _, _ = _compose_derived(
            X1, tuple(rr for n, rr in enumerate(accepted) if n != didx),
            a1["tick"])
        after_s, ev_s = step(rows_s)
        single_roles = role_presence(ev_s, pair)

        # Complete writer-group removal.
        rows_g, acc_g, conflict_g, status_g = _compose_derived(
            X1, tuple(rr for n, rr in enumerate(accepted) if n not in G),
            a1["tick"])
        if status_g != a1["status"]:
            raise AssertionError(("group removal status changed", rec))
        after_g, ev_g = step(rows_g)
        group_roles = role_presence(ev_g, pair)
        group_p_changed = rows_g[j][k] != post_rows[j][k]
        group_rows_changed = rows_g != post_rows

        # Keep-one-writer arms: remove G \ {keep}.
        keep_one = []
        for keep in G:
            rows_k, _, _, status_k = _compose_derived(
                X1, tuple(rr for n, rr in enumerate(accepted)
                          if n not in G or n == keep), a1["tick"])
            if status_k != a1["status"]:
                raise AssertionError(("keep-one status changed", rec))
            after_k, ev_k = step(rows_k)
            keep_one.append({
                "member": group_idents[G.index(keep)],
                "rows_equal_actual": rows_k == post_rows,
                "pair_roles_equal_actual": role_presence(ev_k, pair) == role_presence(a2, pair),
                "event_equals_actual": enc(ev_k) == enc(a2),
            })
        keep_one_all_rows = all(x["rows_equal_actual"] for x in keep_one)
        keep_one_all_roles = all(x["pair_roles_equal_actual"] for x in keep_one)
        keep_one_all_events = all(x["event_equals_actual"] for x in keep_one)

        actual_roles = role_presence(a2, pair)
        value_changed = post_rows[j][k] != X1[j][k]
        # AUD-77: successor pair-reader identities under single-d removal.
        actual_pair_readers = [
            rr for rr in a2["offered"] if pair in read_pairs(rr)]
        ref_offered = ev_s["offered"]
        reader_persistence = []
        for rr in actual_pair_readers:
            sw = any(ident_dict(x) == ident_dict(rr) for x in ref_offered)
            ss = any(sk_dict(x) == sk_dict(rr) for x in ref_offered)
            reader_persistence.append({
                "identity": {
                    "actor": rr["actor"], "address": rr["address"],
                    "kind": rr["kind"], "word": "".join(map(str, rr["word"])),
                },
                "same_word_identity_offered_after_single_d_remove": sw,
                "same_struct_identity_offered_after_single_d_remove": ss,
            })
        same_word_count = sum(x["same_word_identity_offered_after_single_d_remove"]
                              for x in reader_persistence)
        same_struct_count = sum(x["same_struct_identity_offered_after_single_d_remove"]
                                for x in reader_persistence)
        same_word_d_offered = any(
            ident_dict(x) == ident_dict(a1["accepted"][didx]) for x in ev_s["offered"])

        # AUD-80/81: legality/status and the complete strict conjunction.
        arms_admissible_status_commit = (a1["status"] == "COMMIT")
        if not arms_admissible_status_commit:
            raise AssertionError(("non-COMMIT actual status", rec, a1["status"]))
        actual_out = output_summary(a2, states[idx + 2])
        group_out = output_summary(ev_g, after_g)
        group_diff = output_diff(actual_out, group_out)
        strict_collective = (
            len(G) > 1 and value_changed and
            not any(member_rows_changed) and not any(member_p_changed) and
            group_rows_changed and group_p_changed and not group_roles and
            keep_one_all_rows and keep_one_all_roles and keep_one_all_events and
            bool(actual_roles) and arms_admissible_status_commit)

        # Classification of fixed-set combination behavior.
        if not value_changed:
            combo_class = "field_value_noop"
        elif len(G) == 1 and member_rows_changed[0] and not single_roles:
            combo_class = "singleton_writer_state_read_dependency"
        elif strict_collective:
            combo_class = "collective_writer_group_dependency"
        elif (len(G) > 1 and not any(member_rows_changed) and
              group_rows_changed and group_p_changed and not group_roles):
            combo_class = "collective_group_not_strict"
        else:
            combo_class = "other"
        stats["combination_class:" + combo_class] += 1
        stats["group_size:" + str(len(G))] += 1
        stats["strict_collective_records"] += strict_collective
        stats["strict_collective_vs_minimal_mismatch"] += (
            strict_collective != (
                len(G) > 1 and not any(member_rows_changed) and
                group_rows_changed and group_p_changed and not group_roles))
        if len(G) > 1:
            stats["multi_writer_group_records"] += 1
            stats["multi_writer_keep_one_all_rows_equal"] += keep_one_all_rows
            stats["multi_writer_keep_one_all_roles_equal"] += keep_one_all_roles
            stats["multi_writer_keep_one_all_events_equal"] += keep_one_all_events
            stats["multi_writer_all_members_write_only_p"] += all_group_members_write_only_p
            stats["multi_writer_any_member_single_removal_rows_changed"] += any(
                member_rows_changed)
            stats["multi_writer_group_removal_rows_changed"] += group_rows_changed
            stats["multi_writer_group_removal_p_changed"] += group_p_changed
            stats["multi_writer_group_removal_kills_pair"] += (not group_roles)
        if strict_collective:
            stats["strict_collective_state_output_diff_records"] += group_diff["state_output_diff"]
            stats["strict_collective_firstfill_diff_records"] += group_diff["firstfill_diff"]
            stats["strict_collective_accepted_count_diff_records"] += group_diff["accepted_count_diff"]
        stats["value_changed_records"] += value_changed
        stats["group_removal_rows_changed"] += group_rows_changed
        stats["group_removal_p_changed"] += group_p_changed
        stats["group_removal_kills_pair"] += (not group_roles)
        stats["single_d_rows_changed"] += member_rows_changed[d_pos]
        stats["single_d_kills_pair"] += (not single_roles)
        stats["actual_pair_reader_instances"] += len(actual_pair_readers)
        stats["actual_pair_reader_same_word_offered"] += same_word_count
        stats["actual_pair_reader_same_struct_offered"] += same_struct_count
        if combo_class == "singleton_writer_state_read_dependency":
            stats["singleton_actual_pair_reader_instances"] += len(actual_pair_readers)
            stats["singleton_pair_reader_same_word_offered"] += same_word_count
            stats["singleton_pair_reader_same_struct_offered"] += same_struct_count
            stats["singleton_same_word_d_offered"] += same_word_d_offered
        if combo_class == "collective_writer_group_dependency":
            stats["collective_actual_pair_reader_instances"] += len(actual_pair_readers)
            stats["collective_pair_reader_same_word_offered"] += same_word_count
            stats["collective_pair_reader_same_struct_offered"] += same_struct_count
            stats["collective_keep_one_all_rows_equal"] += keep_one_all_rows
            stats["collective_keep_one_all_events_equal"] += keep_one_all_events

        norm_window = normalize_window(window)
        norm_sig = (norm_window, rec["t"], rec["actor"], rec["address"],
                    rec["kind"], rec["word"], rec["write_field"], rec["write_value"])
        record = {
            "witness": rec,
            "normalized_window": norm_window,
            "normalized_signature": list(norm_sig),
            "field_class": field_class(k),
            "pre_value": X1[j][k],
            "post_value": post_rows[j][k],
            "value_changed": value_changed,
            "writer_group_identities": group_idents,
            "writer_group_size": len(G),
            "all_group_members_write_only_p": all_group_members_write_only_p,
            "member_single_removal_rows_changed": member_rows_changed,
            "member_single_removal_p_changed": member_p_changed,
            "member_single_removal_pair_roles": member_pair_roles,
            "any_member_single_removal_rows_changed": any(member_rows_changed),
            "single_d": {
                "is_witness_relation": True,
                "rows_changed": member_rows_changed[d_pos],
                "p_changed": member_p_changed[d_pos],
                "pair_roles": single_roles,
                "same_word_d_offered": same_word_d_offered,
                "event_equals_actual": enc(ev_s) == enc(a2),
                "actual_pair_reader_count": len(actual_pair_readers),
                "actual_pair_reader_same_word_offered": same_word_count,
                "actual_pair_reader_same_struct_offered": same_struct_count,
                "successor_reader_persistence": reader_persistence,
                "output": output_summary(ev_s, after_s),
            },
            "group_remove": {
                "rows_changed": group_rows_changed,
                "p_changed": group_p_changed,
                "changed_fields": row_diff(post_rows, rows_g),
                "accepted_count": len(acc_g),
                "conflict": conflict_g,
                "status": status_g,
                "pair_roles": group_roles,
                "pair_role_counts": role_counts(ev_g, pair),
                "event_equals_actual": enc(ev_g) == enc(a2),
                "output_diff_from_actual": group_diff,
                "output": output_summary(ev_g, after_g),
            },
            "keep_one_writer": keep_one,
            "keep_one_all_rows_equal_actual": keep_one_all_rows,
            "keep_one_all_pair_roles_equal_actual": keep_one_all_roles,
            "keep_one_all_events_equal_actual": keep_one_all_events,
            "arms_admissible_status_commit": arms_admissible_status_commit,
            "actual": {
                "pair_roles": actual_roles,
                "pair_role_counts": role_counts(a2, pair),
                "output": actual_out,
            },
            "strict_collective_group_dependency": strict_collective,
            "combination_class": combo_class,
        }
        records.append(record)

    collective = [r for r in records
                  if r["combination_class"] == "collective_writer_group_dependency"]
    singleton = [r for r in records
                 if r["combination_class"] == "singleton_writer_state_read_dependency"]
    stats["raw_witness_records"] = len(records)
    stats["normalized_witness_signatures"] = len({
        tuple(r["normalized_signature"]) for r in records})
    stats["collective_unique_normalized_signatures"] = len({
        tuple(r["normalized_signature"]) for r in collective})
    stats["collective_distinct_normalized_windows"] = len({
        r["normalized_window"] for r in collective})
    stats["singleton_unique_normalized_signatures"] = len({
        tuple(r["normalized_signature"]) for r in singleton})
    stats["singleton_distinct_normalized_windows"] = len({
        r["normalized_window"] for r in singleton})
    for r in collective:
        stats["collective_field_class:" + r["field_class"]] += 1
        stats["collective_kind:" + r["witness"]["kind"]] += 1
        stats["collective_label:" + r["witness"]["label"]] += 1
        stats["strict_collective_arms_admissible"] += r["arms_admissible_status_commit"]
        stats["strict_collective_actual_pair_roles_accepted"] += (
            "accepted" in r["actual"]["pair_roles"])
        stats["strict_collective_only_target_field_changed"] += (
            len(r["group_remove"]["changed_fields"]) == 1 and
            r["group_remove"]["changed_fields"][0].startswith(
                r["witness"]["write_field"] + ":"))
    for r in records:
        stats["keep_one_all_rows_equal:" + str(r["keep_one_all_rows_equal_actual"])] += 1
        stats["keep_one_all_roles_equal:" + str(r["keep_one_all_pair_roles_equal_actual"])] += 1
        stats["keep_one_all_events_equal:" + str(r["keep_one_all_events_equal_actual"])] += 1

    state_output_diff_records = []
    for r in collective:
        od = r["group_remove"]["output_diff_from_actual"]
        if od["state_output_diff"]:
            state_output_diff_records.append({
                "label": r["witness"]["label"],
                "window": r["witness"]["window"],
                "t": r["witness"]["t"],
                "next_tick": r["witness"]["next_tick"],
                "later_tick": r["witness"]["later_tick"],
                "write_field": r["witness"]["write_field"],
                "write_value": r["witness"]["write_value"],
                "writer_group_size": r["writer_group_size"],
                "state_output_fields_diff": od["state_output_fields_diff"],
                "actual_relation_changes": r["actual"]["output"]["relation_changes"],
                "group_remove_relation_changes": r["group_remove"]["output"]["relation_changes"],
                "actual_firstfill": r["actual"]["output"]["firstfill"],
                "group_remove_firstfill": r["group_remove"]["output"]["firstfill"],
            })

    result = {
        "schema": "gap13-5a-combination-sets-v2",
        "inputs": EXPECTED,
        "fixed_witness_set": {
            "raw_records": len(records),
            "normalized_signatures": stats["normalized_witness_signatures"],
            "normalization": "strip leading formation stratum screen|/holdout| from window; "
                             "signature includes window,t,actor,address,kind,word,write_field,write_value",
        },
        "definitions": {
            "G_p": "all accepted relations at t+1 writing witness field p=(j,k); all write the same v",
            "single_member_removal": "for each r in G_p remove only r from t+1 accepted composition",
            "group_removal": "remove all G_p from t+1 accepted composition; keep same X1/tick/tape/cursor/credit",
            "keep_one_writer": "for each r in G_p remove G_p\\{r}; keep all other accepted relations",
            "admissibility": "every constructed intervention state passes World legality and all arms "
                             "retain COMMIT status; general mathematics keeps legal-domain membership "
                             "separate from state/field contribution",
            "successor_reader_identity": "actual t+2 offered pair-reader (actor,address,kind,word) presence "
                                         "in single-d-removal t+2 offered set (AUD-77)",
        },
        "collective_state_output_diff_records": state_output_diff_records,
        "summary": dict(sorted(stats.items())),
        "records": records,
        "boundary": (
            "Fixed 64 Q-GAP13-5a witness records only; no archive rescan, no new machine or "
            "natural run. Group removal is a set-level fixed-archive composition intervention; "
            "field-p change is recorded separately from whole-row change. Legality/COMMIT is "
            "checked for every arm and remains a separate precondition in the general math "
            "(AUD-80). Individual non-necessity does not imply group non-necessity. The 18 "
            "keep-one arms show local replacement/alternative supply, not complementarity "
            "for new capability (AUD-78). Resource/credit/offered cost are held fixed, so no "
            "resource-efficiency or robustness claim (AUD-82). Group member identity persistence "
            "is distinct from successor reader identity persistence. Local t+2 read/output "
            "changes (including firstfill value differences) are not functional consumption, "
            "old-F preservation, new K/Y/D capability, organization formation, recursion, or "
            "natural evidence; independent D remains pending."
        ),
    }
    (out / "combination_check_result.json").write_text(
        json.dumps(result, sort_keys=True, indent=2) + "\n")

    def y(v):
        return "yes" if v else "no"

    with (out / "combination_check.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CSV_COLS, lineterminator="\n")
        w.writeheader()
        for r in records:
            wi = r["witness"]
            w.writerow({
                "label": wi["label"], "window": wi["window"],
                "normalized_window": r["normalized_window"],
                "t": wi["t"], "next_tick": wi["next_tick"],
                "later_tick": wi["later_tick"], "actor": wi["actor"],
                "address": wi["address"], "kind": wi["kind"], "word": wi["word"],
                "write_field": wi["write_field"], "write_value": wi["write_value"],
                "field_class": r["field_class"],
                "pre_value": r["pre_value"], "post_value": r["post_value"],
                "value_changed": y(r["value_changed"]),
                "writer_group_size": r["writer_group_size"],
                "all_group_members_write_only_p": y(
                    r["all_group_members_write_only_p"]),
                "any_member_single_removal_rows_changed": y(
                    r["any_member_single_removal_rows_changed"]),
                "group_remove_rows_changed": y(r["group_remove"]["rows_changed"]),
                "group_remove_p_changed": y(r["group_remove"]["p_changed"]),
                "group_remove_pair_roles": ",".join(r["group_remove"]["pair_roles"]),
                "keep_one_all_rows_equal_actual": y(
                    r["keep_one_all_rows_equal_actual"]),
                "keep_one_all_pair_roles_equal_actual": y(
                    r["keep_one_all_pair_roles_equal_actual"]),
                "single_d_rows_changed": y(r["single_d"]["rows_changed"]),
                "single_d_pair_roles": ",".join(r["single_d"]["pair_roles"]),
                "actual_pair_reader_count": r["single_d"]["actual_pair_reader_count"],
                "actual_pair_reader_same_word_offered": r["single_d"][
                    "actual_pair_reader_same_word_offered"],
                "actual_pair_reader_same_struct_offered": r["single_d"][
                    "actual_pair_reader_same_struct_offered"],
                "actual_relation_changes": len(r["actual"]["output"]["relation_changes"]),
                "group_remove_relation_changes": len(
                    r["group_remove"]["output"]["relation_changes"]),
                "group_remove_firstfill": len(
                    r["group_remove"]["output"]["firstfill"]),
                "group_remove_state_output_diff": y(
                    r["group_remove"]["output_diff_from_actual"]["state_output_diff"]),
                "group_remove_firstfill_diff": y(
                    r["group_remove"]["output_diff_from_actual"]["firstfill_diff"]),
                "group_remove_accepted_count_diff": y(
                    r["group_remove"]["output_diff_from_actual"]["accepted_count_diff"]),
                "strict_collective_group_dependency": y(
                    r["strict_collective_group_dependency"]),
                "all_arms_admissible_status_commit": y(
                    r["arms_admissible_status_commit"]),
                "combination_class": r["combination_class"],
            })
    print(json.dumps(result["summary"], sort_keys=True, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: verify_combination_sets.py OUTDIR")
    main(sys.argv[1])
