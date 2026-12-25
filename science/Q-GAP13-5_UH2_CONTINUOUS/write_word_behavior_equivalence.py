#!/usr/bin/env python3
"""Zero-transition bounded behavior-equivalence analysis of 9 native WRITE
word variants. Uses frozen derive/state legal/observe relation image; no step."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "write_word_behavior_equivalence.json"
M, BORN, C, GRANT = 9, 101, 3, 53248

def as_list(x):
    return [] if x is None else (x if isinstance(x, list) else [x])

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def main():
    sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
    from u1r import state as st, relations as relmod, observe

    def build_state(word_at_48):
        rows = [list(st.free(0)) for _ in range(C)]
        r0 = rows[0]
        r0[st.E] = 1; r0[st.S] = 2; r0[st.P0] = 9; r0[st.R0] = 1; r0[st.BORN] = 0
        r0[st.CHILD] = st.handle(1, 1)
        for k in range(M, BORN):
            r0[k] = 0
        for i, v in enumerate(word_at_48):
            r0[M + 48 + i] = v
        r1 = rows[1]
        r1[st.E] = 1; r1[st.S] = 2; r1[st.P0] = 9; r1[st.R0] = 2; r1[st.BORN] = 0
        r1[st.PARENT] = st.handle(0, 1)
        for k in range(M, BORN):
            r1[k] = 0
        return tuple(tuple(r) for r in rows)

    variants = []
    for w2 in (0, 1, 2):
        for w3 in (0, 1, 2):
            word = (0, 2, w2, w3)
            arg = 3 * w2 + w3
            X = build_state(word)
            assert st.legal(X, 0)
            active = (0, 1); occ = (0, 1)
            rel = relmod.derive(X, 0, 48, 0, occ, active)
            assert rel is not None
            parity = "self" if arg % 2 == 1 else "child"
            read_keys = sorted({(int(k[0]), int(k[1])) for k, _ in rel.reads})
            read_values = sorted((int(k[0]), int(k[1]), int(v)) for k, v in rel.reads)
            writes = sorted(((int(k[0]), int(k[1])), int(v)) for k, v in rel.writes)
            # effective reads local (relation reads + actor E + target window for material writes)
            eff = set(read_keys) | {(rel.actor, 0)}
            for k, _ in rel.writes:
                if M <= k[1] < BORN:
                    bo = ((k[1] - M) // 4) * 4
                    eff |= {(k[0], M + bo + i) for i in range(4)}
            # successor rows via patch of rel writes (local, no step)
            rows_out = st.patch(X, {k: v for k, v in rel.writes})
            rel_obs = observe._relation_image(rel)
            variants.append({
                "word": list(word), "op": 2, "arg": arg, "parity_class": parity,
                "rel_kind": rel.kind,
                "read_keys": [list(k) for k in read_keys],
                "read_values": [list(k) for k in read_values],
                "writes": [{"field": list(k), "value": v} for k, v in writes],
                "effective_read_keys": [list(k) for k in sorted(eff)],
                "effective_read_count": len(eff),
                "compare_width_1_plus_eff": 1 + len(eff),
                "rows_out": [list(r) for r in rows_out],
                "relation_image": rel_obs,
            })
    # Baseline class facts
    self_variants = [v for v in variants if v["parity_class"] == "self"]
    child_variants = [v for v in variants if v["parity_class"] == "child"]
    assert len(self_variants) == 4 and len(child_variants) == 5
    self_words = [v["word"] for v in self_variants]
    assert self_words == [[0, 2, 0, 1], [0, 2, 1, 0], [0, 2, 1, 2], [0, 2, 2, 1]]

    def class_summary(group, name):
        first = group[0]
        return {
            "parity_class": name, "count": len(group),
            "words": [v["word"] for v in group],
            "same_read_coordinate_keys": all(v["read_keys"] == first["read_keys"] for v in group),
            "same_writes": all(v["writes"] == first["writes"] for v in group),
            "same_rel_kind": all(v["rel_kind"] == first["rel_kind"] for v in group),
            "same_effective_read_count": all(v["effective_read_count"] == first["effective_read_count"] for v in group),
            "same_compare_width": all(v["compare_width_1_plus_eff"] == first["compare_width_1_plus_eff"] for v in group),
            "read_values_differ": len({tuple(map(tuple, v["read_values"])) for v in group}) > 1,
            "relation_images_differ": len({json.dumps(v["relation_image"], sort_keys=True) for v in group}) > 1,
            "successor_rows_differ": len({json.dumps(v["rows_out"]) for v in group}) > 1,
            "full_relation_identity_equal": all(v["relation_image"] == first["relation_image"] for v in group),
        }

    classes = {
        "self_odd_args": class_summary(self_variants, "self"),
        "child_even_args": class_summary(child_variants, "child"),
    }
    assert classes["self_odd_args"]["same_read_coordinate_keys"]
    assert classes["self_odd_args"]["same_writes"]
    assert classes["self_odd_args"]["same_effective_read_count"]
    assert classes["self_odd_args"]["read_values_differ"]
    assert classes["self_odd_args"]["successor_rows_differ"]
    assert not classes["self_odd_args"]["full_relation_identity_equal"]
    assert classes["child_even_args"]["same_read_coordinate_keys"]
    assert classes["child_even_args"]["same_writes"]
    assert classes["child_even_args"]["same_effective_read_count"]
    assert classes["child_even_args"]["read_values_differ"]
    assert classes["child_even_args"]["successor_rows_differ"]
    assert not classes["child_even_args"]["full_relation_identity_equal"]

    # Explicit discriminating contexts/counterexamples.
    self_a = next(v for v in self_variants if v["word"] == [0, 2, 0, 1])
    self_b = next(v for v in self_variants if v["word"] == [0, 2, 1, 0])
    child_a = child_variants[0]
    # Activation uses effective reads (not raw read keys).
    eff_a = {tuple(k) for k in self_a["effective_read_keys"]}
    eff_b = {tuple(k) for k in self_b["effective_read_keys"]}
    delta_keys = {(0, 57)}
    act_self_a = bool(self_a["writes"] and (eff_a & delta_keys))
    act_self_b = bool(self_b["writes"] and (eff_b & delta_keys))
    assert act_self_a == act_self_b
    # AUD-611 counterexample: delta solely (0,17) in self target window; effective true, raw false.
    delta_17 = {(0, 17)}
    raw_a = {tuple(k) for k in self_a["read_keys"]}
    act_eff_17 = bool(self_a["writes"] and (eff_a & delta_17))
    act_raw_17 = bool(self_a["writes"] and (raw_a & delta_17))
    assert act_eff_17 and not act_raw_17
    # Common-history delta example: baseline word [0,2,0,1], variant [0,2,1,0] differ at 59,60.
    diff_cells_common = []
    ra = self_a["rows_out"]; rb = self_b["rows_out"]
    # compare original X via building states? rows_out already includes writes same; find word differences via read values
    base_rows = build_state(self_a["word"]) if False else None
    # use read_values differences on word cells 57..60
    def word_field_values(v):
        return {tuple(item[:2]): item[2] for item in v["read_values"]}
    common_history_delta = {"baseline": [], "variant": []}
    va = {tuple(x[:2]): x[2] for x in self_a["read_values"]}
    vb = {tuple(x[:2]): x[2] for x in self_b["read_values"]}
    common_history_delta["baseline"] = [list(k) for k, v in sorted(va.items()) if v != vb.get(k)]
    common_history_delta["variant"] = [list(k) for k, v in sorted(vb.items()) if v != va.get(k)]
    # With common history equal baseline rows, baseline delta empty; variant delta fields where variant differs (59,60).
    # Derive relation reads include 57..60; variant activates, baseline does not.
    assert {tuple(k) for k in common_history_delta["baseline"]} == {(0, 59), (0, 60)}
    assert {tuple(k) for k in common_history_delta["variant"]} == {(0, 59), (0, 60)}
    base_delta_vs_common = set()
    variant_delta_vs_common = {(0, 59), (0, 60)}
    act_common_baseline = bool(self_a["writes"] and (eff_a & base_delta_vs_common))
    act_common_variant = bool(self_b["writes"] and (eff_b & variant_delta_vs_common))
    assert not act_common_baseline and act_common_variant
    # Observation reading word/read values distinguishes; successor rows differ at word cells.
    diff_cells = []
    for j in range(C):
        for k in range(BORN + 1):
            if self_a["rows_out"][j][k] != self_b["rows_out"][j][k]:
                diff_cells.append([j, k])
    assert diff_cells and all(57 <= k <= 60 for j, k in diff_cells)
    cross_writes = self_a["writes"] != child_a["writes"]
    assert cross_writes

    # AUD-612 native reader discrimination at another aligned window (READ supplies R0).
    def build_state_with_reader(word_at_48):
        X = [list(r) for r in build_state(word_at_48)]
        r0 = X[0]
        r0[st.P0] = 50
        r0[st.R0] = 1
        for i, v in enumerate([0, 1, 0, 0]):
            r0[M + i] = v  # READ word at address0
        for i, v in enumerate(word_at_48):
            r0[M + 48 + i] = v
        return tuple(tuple(r) for r in X)
    Xb = build_state_with_reader([0, 2, 0, 1])
    Xv = build_state_with_reader([0, 2, 1, 0])
    assert st.legal(Xb, 0) and st.legal(Xv, 0)
    active = (0, 1); occ = (0, 1)
    read_b = relmod.derive(Xb, 0, 0, 0, occ, active)
    read_v = relmod.derive(Xv, 0, 0, 0, occ, active)
    write_b = relmod.derive(Xb, 0, 48, 0, occ, active)
    write_v = relmod.derive(Xv, 0, 48, 0, occ, active)
    # common history equal baseline Xb
    delta_b = {}
    delta_v = {(j, k): (int(Xb[j][k]), int(Xv[j][k]))
               for j in range(C) for k in range(BORN + 1) if Xb[j][k] != Xv[j][k]}
    assert set(delta_v) == {(0, 59), (0, 60)}
    def eff_rel(r):
        reads = {k for k, _ in r.reads}
        for k, _ in r.writes:
            if M <= k[1] < BORN:
                bo = ((k[1] - M) // 4) * 4
                reads |= {(k[0], M + bo + i) for i in range(4)}
        reads.add((r.actor, 0))
        return reads
    def activation(r, delta):
        return bool(r.writes and (eff_rel(r) & set(delta)))
    read_reads_b = {k: v for k, v in read_b.reads}
    read_reads_v = {k: v for k, v in read_v.reads}
    reader_witness = {
        "baseline_word_at_48": [0, 2, 0, 1], "variant_word_at_48": [0, 2, 1, 0],
        "read_relation_actor0_addr0": {"word": list(read_b.word), "kind": read_b.kind,
                                       "writes": [[list(k), int(v)] for k, v in read_b.writes]},
        "read_supplies_R0_field59_baseline": int(read_reads_b.get((0, 59), -1)),
        "read_supplies_R0_field59_variant": int(read_reads_v.get((0, 59), -1)),
        "common_history_delta_baseline": [],
        "common_history_delta_variant": [list(k) for k in sorted(delta_v)],
        "read_activation_baseline": activation(read_b, delta_b),
        "read_activation_variant": activation(read_v, delta_v),
        "write_activation_baseline": activation(write_b, delta_b),
        "write_activation_variant": activation(write_v, delta_v),
        "write_map_same_within_class": sorted(write_b.writes) == sorted(write_v.writes),
        "native_reader_discriminates": (not activation(read_b, delta_b)) and activation(read_v, delta_v),
        "note": "With common history equal baseline rows, ordinary machine READ at another aligned window reads field59 and activates only the variant word; not merely external observer. Variant initial R0=1 so its READ would be same-value (R0 1->1); activation/offer distinction is not proof of productive change; no full competition/credit calculation here. Conditional relation witness, not full commit/transition; same local WRITE map holds.",
    }
    assert reader_witness["read_supplies_R0_field59_baseline"] == 0
    assert reader_witness["read_supplies_R0_field59_variant"] == 1
    assert reader_witness["native_reader_discriminates"]

    # AUD-613 archived starting snapshot variant context (fixed call1 pre_rel).
    fixed_res = json.loads((ROOT / "artifacts/U1_R_UNIFIED/unified_history_v2/validation_8_result.json").read_text(encoding="utf-8"))
    arch_c1 = fixed_res["events"]["S_uh2_rule_chain"]["candidate"][1]
    Xarch_base = tuple(tuple(int(x) for x in r) for r in arch_c1["pre_rel"])
    hist_arch = tuple(tuple(int(x) for x in r) for r in arch_c1["history_before"])
    Xarch_var = [list(r) for r in Xarch_base]
    Xarch_var[0][M + 0:M + 4] = [0, 2, 1, 0]
    Xarch_var = tuple(tuple(r) for r in Xarch_var)
    assert st.legal(Xarch_base, int(arch_c1["tick"])) and st.legal(Xarch_var, int(arch_c1["tick"]))
    def offered_of(X, tick):
        active_arch = tuple(j for j in range(C) if X[j][st.S] in (2, 3))
        occ_arch = tuple(j for j in range(C) if X[j][st.S])
        out = []
        for j in active_arch:
            for k in range(48 if arch_c1["image"]["world"]["base"]["profile"] == "compat" else 0, 92, 4):
                r = relmod.derive(X, j, k, tick, occ_arch, active_arch)
                if r is not None:
                    out.append(r)
        return tuple(out)
    tick_arch = int(arch_c1["tick"])
    rels_base = offered_of(Xarch_base, tick_arch)
    rels_var = offered_of(Xarch_var, tick_arch)
    # AUD-616: derive delta independently for baseline and variant.
    delta_base_arch = {(j, k): (int(hist_arch[j][k]), int(Xarch_base[j][k]))
                       for j in range(C) for k in range(BORN + 1) if hist_arch[j][k] != Xarch_base[j][k]}
    delta_var_arch = {(j, k): (int(hist_arch[j][k]), int(Xarch_var[j][k]))
                      for j in range(C) for k in range(BORN + 1) if hist_arch[j][k] != Xarch_var[j][k]}
    def rel_summary(rels, delta):
        return [{"actor": r.actor, "address": r.address, "kind": r.kind, "word": list(r.word),
                 "writes": [[list(k), int(v)] for k, v in r.writes],
                 "activation": activation(r, delta)} for r in rels]
    sum_base = rel_summary(rels_base, delta_base_arch)
    sum_var = rel_summary(rels_var, delta_var_arch)
    # AUD-619 full bounded relation-stage commit/history/cost comparison with independent deltas.
    sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
    from u1r import unified_basis_v1 as ub, combination_v1 as clr, resources
    tick_arch = int(arch_c1["tick"])
    profile_arch = arch_c1["image"]["world"]["base"]["profile"]
    active_arch = tuple(j for j in range(C) if Xarch_base[j][st.S] in (2, 3))
    occ_arch = tuple(j for j in range(C) if Xarch_base[j][st.S])
    # Pre-step token from archived call event (not successor cursor).
    token_arch = int(arch_c1["token"])
    windows_arch = range(48 if profile_arch == "compat" else 0, 92, 4)
    def full_relation_stage(X, rels, delta):
        support = []
        eligible = []
        for r in rels:
            keys = eff_rel(r) & set(delta)
            dec = bool(r.writes and keys)
            support.append((r.actor, r.address, tuple((k, *delta[k]) for k in sorted(keys)), dec))
            if dec:
                eligible.append(r)
        compare = sum(1 + len(eff_rel(r)) for r in rels)
        base_cost = resources.work_cost(active_arch, occ_arch, token_arch, windows_arch)
        raw = base_cost + 612 + compare + 276
        if base_cost + 612 + 276 > GRANT:
            raise ValueError("envelope")
        committed = []
        composed_c = []
        cwrites = []
        nonmat, nontern, invalid = (), (), ()
        if raw > GRANT:
            status = "CREDIT_REJECT"
            requested = raw
            charged = base_cost + 612 + 276
            rows_out = X
            compcost = 0
            cleared = set()
        else:
            (_, nonmat, nontern, invalid, rejected, participating, pvalues, mconf,
             lookups, compcost) = ub._prepare_composition(X, eligible)
            requested = raw + compcost
            if requested > GRANT:
                status = "CREDIT_REJECT"
                charged = base_cost + 612 + 276
                rows_out = X
                cleared = set()
                compcost = 0
            else:
                charged = requested
                (rows_out, attempted, committed, composed_a, composed_c, lookups2,
                 cwrites, realization, status) = ub._compose_ub1(
                    X, participating, pvalues, mconf, tuple(lookups), tick_arch)
                cleared = set()
                if status == "COMMIT":
                    for r in committed:
                        cleared |= eff_rel(r) & set(delta)
        h_new, retained = clr._latent_history(
            tuple(tuple(r) for r in hist_arch), X, delta, frozenset(cleared))
        return {
            "status": status, "support": [[int(a), int(b), [[list(k), int(h), int(x)] for k, h, x in keys], bool(d)] for a, b, keys, d in support],
            "eligible_count": len(eligible), "compare_cost": int(compare), "composition_cost": int(compcost),
            "base_cost": int(base_cost), "charged_cost": int(charged), "cleared": [list(k) for k in sorted(cleared)],
            "retained": [list(k) for k in sorted(retained)], "rows_out": [list(r) for r in rows_out],
            "history_out": [list(r) for r in h_new],
            "committed_writes": [{"field": list(k), "value": int(v)} for k, v in cwrites],
            "composed_conflicts": list(composed_c), "blocked_keys": [list(k) for k in sorted(set(nonmat) | set(nontern) | set(invalid))],
            "requested_cost": int(requested), "raw_cost": int(raw),
            "compare_charged": raw <= GRANT and requested <= GRANT if raw > GRANT else True,
            "credit_reject_branch": ("raw_reject" if raw > GRANT else ("composition_reject" if requested > GRANT else None)),
        }
    full_base = full_relation_stage(Xarch_base, rels_base, delta_base_arch)
    full_var = full_relation_stage(Xarch_var, rels_var, delta_var_arch)
    # Baseline must match archived call1 actual result.
    assert full_base["status"] == arch_c1["status"]
    assert full_base["rows_out"] == [list(r) for r in arch_c1["image"]["world"]["base"]["rows"]]
    assert full_base["history_out"] == [list(r) for r in arch_c1["history_after"]]
    assert full_base["charged_cost"] == int(arch_c1["charged_cost"])
    assert full_base["cleared"] == [[int(k[0]), int(k[1])] for k in as_list(arch_c1["latent_cleared"])]
    # Next-context class test: apply same current writes (disjoint targets) to both patched rows.
    next_words = {}
    for name, X, full in (("baseline", Xarch_base, full_base), ("variant", Xarch_var, full_var)):
        union = {tuple(w["field"]): int(w["value"]) for w in full["committed_writes"]}
        rows_after_patch = st.patch(X, union)
        word0 = [int(v) for v in rows_after_patch[0][M:M + 4]]
        active_n = tuple(j for j in range(C) if rows_after_patch[j][st.S] in (2, 3))
        occ_n = tuple(j for j in range(C) if rows_after_patch[j][st.S])
        next_rel = relmod.derive(rows_after_patch, 0, 0, tick_arch + 1, occ_n, active_n)
        next_words[name] = {
            "committed_union": {str(list(k)): v for k, v in sorted(union.items())},
            "word0_after_patch": word0,
            "next_derive_offered": next_rel is not None,
            "next_derive_kind": None if next_rel is None else next_rel.kind,
            "next_derive_arg": (3 * word0[2] + word0[3]) if len(word0) == 4 else None,
            "note": "Mathematical patch based on current offered/eligible writes; baseline actual archived commit; variant patch conditional mathematical only.",
        }
    assert next_words["baseline"]["next_derive_offered"] is True
    assert next_words["variant"]["word0_after_patch"] == [0, 2, 1, 1]
    assert next_words["variant"]["next_derive_offered"] is False
    archived_variant = {
        "archived_snapshot": "uh2_fixed8 S_uh2_rule_chain call1 pre_rel/history_before",
        "baseline_word0": [0, 2, 0, 1], "variant_word0": [0, 2, 1, 0],
        "delta_base_independent": {str(list(k)): list(v) for k, v in sorted(delta_base_arch.items())},
        "delta_variant_independent": {str(list(k)): list(v) for k, v in sorted(delta_var_arch.items())},
        "same_delta_count_not_keys": len(delta_base_arch) == len(delta_var_arch) == 2,
        "offered_count_base": len(rels_base), "offered_count_var": len(rels_var),
        "activation_decisions_equal": [x["activation"] for x in sum_base] == [x["activation"] for x in sum_var],
        "write_maps_equal": [x["writes"] for x in sum_base if x["actor"] == 0 and x["address"] == 0]
                            == [x["writes"] for x in sum_var if x["actor"] == 0 and x["address"] == 0],
        "projection_excluding_word_read_values_equal": (
            [(x["actor"], x["address"], x["kind"], x["writes"], x["activation"]) for x in sum_base]
            == [(x["actor"], x["address"], x["kind"], x["writes"], x["activation"]) for x in sum_var]
        ),
        "exact_state_equal": Xarch_base == Xarch_var,
        "functional_projection_differences": [
            {"base": a, "variant": b} for a, b in zip(sum_base, sum_var) if a != b
        ][:4],
        "full_relation_stage_comparison": {
            "baseline": {k: full_base[k] for k in ["status", "eligible_count", "compare_cost", "composition_cost", "charged_cost", "requested_cost", "raw_cost", "credit_reject_branch", "cleared", "retained", "committed_writes", "composed_conflicts", "blocked_keys"]},
            "variant": {k: full_var[k] for k in ["status", "eligible_count", "compare_cost", "composition_cost", "charged_cost", "requested_cost", "raw_cost", "credit_reject_branch", "cleared", "retained", "committed_writes", "composed_conflicts", "blocked_keys"]},
            "rows_out_equal": full_base["rows_out"] == full_var["rows_out"],
            "history_out_equal": full_base["history_out"] == full_var["history_out"],
            "same_cost_status": (full_base["status"] == full_var["status"] == "COMMIT"
                                 and full_base["compare_cost"] == full_var["compare_cost"]
                                 and full_base["composition_cost"] == full_var["composition_cost"]
                                 and full_base["charged_cost"] == full_var["charged_cost"]),
            "next_context_class": next_words,
            "note": "Baseline matches actual archive commit; variant is mathematical patch only; projected equality now does not imply forward congruence: variant next word [0,2,1,1] even arg4 selects child and with no valid child no offered WRITE, conditional on other fields/no physical change.",
        },
        "note": "Archived snapshot variant context: independent deltas (two keys each, different keys); current offered/activation/write projection equal; exact state differs; next-context class differs. Not new natural run.",
    }

    result = {
        "schema": "u1r-uh2-write-word-behavior-equivalence-v3-aud621-625",
        "zero_machine_transitions": True,
        "sources": {"physics.py": sha(ROOT / "bases/U1-R/src/u1r/physics.py"),
                    "relations.py": sha(ROOT / "bases/U1-R/src/u1r/relations.py"),
                    "state.py": sha(ROOT / "bases/U1-R/src/u1r/state.py"),
                    "observe.py": sha(ROOT / "bases/U1-R/src/u1r/observe.py"),
                    "unified_basis_v1.py": sha(ROOT / "bases/U1-R/src/u1r/unified_basis_v1.py"),
                    "combination_v1.py": sha(ROOT / "bases/U1-R/src/u1r/combination_v1.py"),
                    "resources.py": sha(ROOT / "bases/U1-R/src/u1r/resources.py"),
                    "fixed8_result": sha(ROOT / "artifacts/U1_R_UNIFIED/unified_history_v2/validation_8_result.json")},
        "conditional_local_theorem": {
            "scope": "Fixed actor/address and other snapshot fields; same legal state; native derive op2 WRITE.",
            "partition": "All odd args {1,3,5,7} select self; all even args {0,2,4,6,8} select child. 9 WRITE words partition 4/5.",
            "same_within_parity": "Rel.kind, read coordinate keys, write map, effective read count and compare width are same within each parity class (assuming child/self guards satisfied); read values/word differ.",
            "not_claimed": "Not full relation identity or future equivalence; word/read values differ, successor rows differ at word cells, and INPUT/GATE/other windows/observers may distinguish; not natural reachability/new machine run.",
        },
        "variants": variants,
        "classes": classes,
        "reader_competitor_witness": reader_witness,
        "archived_snapshot_variant_context": archived_variant,
        "discriminating_contexts": {
            "same_activation_same_delta_keys_within_self_class": {
                "words": [[0, 2, 0, 1], [0, 2, 1, 0]], "delta_keys": [list(k) for k in delta_keys],
                "activation_a": act_self_a, "activation_b": act_self_b,
                "note": "Activation uses effective reads; same delta key set gives same decision within class, not same history.",
            },
            "effective_vs_raw_read_counterexample": {
                "delta": [[0, 17]], "raw_intersection": act_raw_17,
                "effective_intersection": act_eff_17,
                "note": "Delta solely in self target window activates via effective reads although raw read keys do not intersect.",
            },
            "common_history_delta_difference": {
                "baseline_word": [0, 2, 0, 1], "variant_word": [0, 2, 1, 0],
                "common_history_equal_baseline": True,
                "baseline_delta": [], "variant_delta": [list(k) for k in sorted(variant_delta_vs_common)],
                "activation_baseline": act_common_baseline, "activation_variant": act_common_variant,
                "note": "Conditional pre_rel witness: same read keys/write map but common baseline history gives different local delta/activation; no reachability claimed.",
            },
            "different_successor_rows_within_self_class": {
                "words": [[0, 2, 0, 1], [0, 2, 1, 0]], "differing_cells": diff_cells,
                "note": "Same local write map but successor rows differ in word cells 57..60; full state successor not equal.",
            },
            "different_observation_within_self_class": {
                "words": [[0, 2, 0, 1], [0, 2, 1, 0]],
                "relation_images_differ": self_a["relation_image"] != self_b["relation_image"],
                "note": "Observer reading relation image word/read values distinguishes words.",
            },
            "cross_parity_different_local_function": {
                "self_word": self_a["word"], "child_word": child_a["word"],
                "self_writes": self_a["writes"], "child_writes": child_a["writes"],
                "writes_differ": cross_writes,
                "note": "Odd selects self slot0 target; even selects child slot1 target; local write function differs.",
            },
        },
        "predicate_separation": {
            "same_local_action_or_kind_write_map_read_keys": True,
            "same_relation_identity": False,
            "same_activation_for_same_delta_keys": True,
            "same_compare_cost_width": True,
            "same_successor_rows": False,
            "same_relation_observation": False,
            "same_full_behavior_under_defined_observation": False,
            "projected_equality_now_vs_forward_congruence": "Projected equality at current offered/activation/write stage does not imply forward congruence: variant next word class changes and next offered WRITE disappears (conditional patch); exact material equality is not required as functional identity.",
            "note": "Local function equivalence is not full successor/behavior equivalence; exact-state observation distinguishes immediately while projected functional observation may not; parity theorem requires fixed external fields/target guards; self WRITE can overlap its own word so old target value may differ; rows_out is a patch not full successor; compare width is not total cost; observation-relative equivalence must declare observer and admissible inputs.",
        },
        "boundaries": [
            "Zero machine transitions; pure derive/state/observe calls on constructed legal snapshot.",
            "Constructed state not claimed reachable from archived seeds; no new machine run/budget/grid/target function.",
            "Not proof of common Phi, natural formation, recursive accumulation or functional identity.",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({"out": str(OUT), "sha256": sha(OUT),
                      "self_words": self_words,
                      "child_words": [v["word"] for v in child_variants],
                      "classes": classes,
                      "differing_cells": diff_cells}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
