#!/usr/bin/env python3
"""Zero-transition finite mathematical model: observation-relative future
behavioral equivalence and congruence under admissible inputs.

Abstract local model derived from UH2/UB1 rules (NOT the machine runtime):
state=(base b in {0,1,2}^3, history h in {0,1,2}^3); delta={i:h[i]!=b[i]}.
An admissible action a=(p,t,R) selects a binary-conflict table index p in
{0,1,2}, target cell t, and nonempty read mask R subset of {0,1,2}.
If R intersects delta: COMMIT result v=b[p] (ordinary table = current base cell),
write b[t]=v, read-clear keys=R cap delta from history; clear h[i]=b[i] for
cleared keys, retain h[i] for uncleared delta keys, set h[i]=b[i] elsewhere.
If R misses delta: INACTIVE, state unchanged (latent differences retained).
No machine step, import, candidate, or budget is used.
"""
import itertools
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent / "behavioral_equivalence_history_model.json"
VAL = (0, 1, 2)
N = 3
ALL_MASKS = tuple(m for m in range(1, 1 << N))
RESTRICTED_MASKS = tuple(m for m in ALL_MASKS if (m & ~0b011) == 0)  # never reads coord 2

def states():
    for b in itertools.product(VAL, repeat=N):
        for h in itertools.product(VAL, repeat=N):
            yield (b, h)

def actions(masks):
    return tuple((p, t, m) for p in range(3) for t in range(N) for m in masks)

def delta(s):
    b, h = s
    return {i for i in range(N) if h[i] != b[i]}

def step(s, a):
    b, h = s
    p, t, mask = a
    d = delta(s)
    r = {i for i in range(N) if mask & (1 << i)}
    keys = d & r
    if not keys:
        return s, ("INACTIVE", -1, False)
    v = b[p]
    b2 = list(b)
    changed = b2[t] != v
    b2[t] = v
    h2 = []
    for i in range(N):
        if i in d and i not in keys:
            h2.append(h[i])
        else:
            h2.append(b[i])
    return (tuple(b2), tuple(h2)), ("COMMIT", v, changed)

def output(s, a, scheme):
    _, out = step(s, a)
    status, v, changed = out
    if scheme == "status_only":
        return (status,)
    if scheme == "status_value":
        return (status, v)
    if scheme == "status_value_change":
        return out
    raise ValueError(scheme)

def refine(st_all, acts, scheme):
    """Coarsest congruence refining the per-action output function."""
    cls = {s: output(s, acts[0], scheme) for s in st_all}
    # initial: full output vector tuple (coarsest output-equivalence)
    init_keys = {s: tuple(output(s, a, scheme) for a in acts) for s in st_all}
    uniq = {k: i for i, k in enumerate(sorted(set(init_keys.values())))}
    cls = {s: uniq[init_keys[s]] for s in st_all}
    nclass = len(uniq)
    rounds = 0
    while True:
        rounds += 1
        sig = {s: (cls[s], tuple(cls[step(s, a)[0]] for a in acts)) for s in st_all}
        keys = sorted(set(sig.values()))
        kmap = {k: i for i, k in enumerate(keys)}
        newcls = {s: kmap[sig[s]] for s in st_all}
        if len(set(newcls.values())) == len(set(cls.values())):
            # stable if same number classes (refinement only splits)
            cls = newcls
            break
        cls = newcls
    return cls, rounds

def is_congruence(st_all, acts, cls, scheme):
    for s in st_all:
        for s2 in st_all:
            if cls[s] == cls[s2]:
                for a in acts:
                    ns, ns2 = step(s, a)[0], step(s2, a)[0]
                    if output(s, a, scheme) != output(s2, a, scheme):
                        return False
                    if cls[ns] != cls[ns2]:
                        return False
    return True

def initial_output_partition(st_all, acts, scheme):
    keys = {s: tuple(output(s, a, scheme) for a in acts) for s in st_all}
    uniq = {k: i for i, k in enumerate(sorted(set(keys.values())))}
    return {s: uniq[keys[s]] for s in st_all}

def main():
    st_all = list(states())
    A_full = actions(ALL_MASKS)
    A_restricted = actions(RESTRICTED_MASKS)
    schemes = ["status_only", "status_value", "status_value_change"]
    partitions = {}
    for aname, acts in [("A_full", A_full), ("A_restricted_no_coord2_read", A_restricted)]:
        partitions[aname] = {}
        for sch in schemes:
            cls, rounds = refine(st_all, acts, sch)
            partitions[aname][sch] = {
                "state_count": len(st_all),
                "class_count": len(set(cls.values())),
                "refinement_rounds": rounds,
                "congruence_under_admissible_actions": is_congruence(st_all, acts, cls, sch),
            }

    # Concrete counterexamples/witnesses
    # 1) Same base, different history at coord2; restricted inputs never read coord2 ->
    #    observationally equivalent under restricted actions, distinct under full actions.
    b = (1, 2, 0)
    h_lo = (1, 2, 0)      # no delta
    h_hi = (1, 2, 1)      # delta at coord2
    s0 = (b, h_lo)
    s2 = (b, h_hi)
    cls_r, _ = refine(st_all, A_restricted, "status_value")
    cls_f, _ = refine(st_all, A_full, "status_value")
    # witness action reading coord2 with target t=0? b[p] should differ from b[t]
    # p=1 gives v=2; t=0 b[0]=1 -> write changes base
    witness_a = (1, 0, 0b100)
    # 2) Local base projection equal is not a congruence under full admissible actions.
    s0_r, _out0 = step(s0, witness_a)
    s2_r, _out2 = step(s2, witness_a)
    # choose a second state pair under same base and same immediate action set I
    # I = actions whose read masks never touch coord2
    same_immediate_outputs = all(output(s0, a, "status_value_change") ==
                                 output(s2, a, "status_value_change") for a in A_restricted)
    # 3) Same one-step projection under I but next bases differ after witness action.
    local_projection_equal_I = same_immediate_outputs
    next_base_equal = s0_r[0] == s2_r[0]
    local_projection_congruence = local_projection_equal_I and next_base_equal
    # 4) Different old history values with same delta can collapse:
    #    b=(1,2,0), h=(0,2,0) vs h'=(2,2,0), delta={0} in both.
    s_a = ((1, 2, 0), (0, 2, 0))
    s_b = ((1, 2, 0), (2, 2, 0))
    # They have identical status/value outputs for every full action? check
    same_full_immediate = all(output(s_a, a, "status_value_change") ==
                              output(s_b, a, "status_value_change") for a in A_full)
    same_full_class = cls_f[s_a] == cls_f[s_b]
    # 5) All-atomic states h=b with no delta are unreadable/inactive forever under
    #    any action (state unchanged), yet different base contents: observational
    #    equivalence under output-only observation vs distinction if base observed.
    dead_a = ((0, 0, 0), (0, 0, 0))
    dead_b = ((1, 2, 0), (1, 2, 0))
    dead_same_class = cls_f[dead_a] == cls_f[dead_b]
    dead_outputs_equal = all(output(dead_a, a, "status_value_change") ==
                             output(dead_b, a, "status_value_change") for a in A_full)

    # Causal expressivity: restricted 27 commutative idempotent pair laws and
    # 81 independent pair+triple tables; distinct observed behavior on pair actions.
    causal = {
        "restricted_pair_laws": 27,
        "associative_pair_laws": 9,
        "associative_novel_pair_laws": 3,
        "fixed_scalar_law_observed_archive_compatible": False,
        "independent_pair_plus_triple_tables": 81,
        "note": "If pair conflict actions observe b[p] for p=0,1,2 after activation, all 27 pair tables give distinguishable pair-response functions; associativity restricts to 9 behaviors; fixed scalar to 1. Triple action adds independent fourth entry making 81.",
    }

    result = {
        "schema": "u1r-uh2-behavioral-equivalence-history-model-v1",
        "zero_machine_transitions": True,
        "model": {
            "state": "(b,h) in {0,1,2}^3 x {0,1,2}^3; 729 states abstractly derived from UH2 local rules, not machine runtime",
            "input_alphabet": "actions (p,t,R): p in {0,1,2} conflict table index, t in {0,1,2} target, R nonempty subset read mask",
            "admissible_full_action_count": len(A_full),
            "admissible_restricted_action_count": len(A_restricted),
            "transition": "delta={i:h[i]!=b[i]}; if R cap delta nonempty: COMMIT value b[p] write b[t], clear read keys from delta, retain other delta keys; else INACTIVE with latent delta retained",
            "equivalence_definition": "s ~_{o,A} s' iff for every finite word w in A*, the o-observed response trace from s equals that from s' (largest right-congruence refining action-output function; computed by finite partition refinement)",
        },
        "partitions": partitions,
        "witnesses": {
            "restricted_vs_full_history_equivalence": {
                "base": list(b), "histories": [list(h_lo), list(h_hi)],
                "difference_coord": 2,
                "same_class_under_restricted_A": cls_r[s0] == cls_r[s2],
                "same_class_under_full_A": cls_f[s0] == cls_f[s2],
                "distinguishing_full_action_p_t_Rmask": [witness_a[0], witness_a[1], bin(witness_a[2])],
                "distinguishing_outputs": [list(output(s0, witness_a, "status_value_change")),
                                           list(output(s2, witness_a, "status_value_change"))],
                "lesson": "Whether a historical state difference is behaviorally observable depends on the admissible observation/input vocabulary (read masks), not merely on state difference.",
            },
            "local_projection_not_congruence": {
                "states": [{"base": list(b), "history": list(h_lo)},
                           {"base": list(b), "history": list(h_hi)}],
                "immediate_projection_equal_on_restricted_actions": local_projection_equal_I,
                "next_bases_after_witness_action": [list(s0_r[0]), list(s2_r[0])],
                "next_bases_equal": next_base_equal,
                "projection_equivalence_is_congruence": local_projection_congruence,
                "lesson": "Equality of local base/immediate processing projection is not preserved by all admissible actions: a future action with a new read mask changes one state to a different base and not the other.",
            },
            "history_value_collapse_same_delta": {
                "states": [{"base": [1, 2, 0], "history": [0, 2, 0]},
                           {"base": [1, 2, 0], "history": [2, 2, 0]}],
                "same_delta_coord_set": [0],
                "immediate_outputs_equal_for_all_full_actions": same_full_immediate,
                "same_behavioral_class_under_full_A": same_full_class,
                "lesson": "Distinct raw history values can be behaviorally equivalent when every action either ignores their coord or read-clears it before any dependence; raw historical state equality is stronger than observation-relative future equivalence.",
            },
            "dead_no_delta_states": {
                "states": [{"base": [0, 0, 0], "history": [0, 0, 0]},
                           {"base": [1, 2, 0], "history": [1, 2, 0]}],
                "immediate_outputs_equal_for_all_full_actions": dead_outputs_equal,
                "same_behavioral_class_under_full_A": dead_same_class,
                "lesson": "Under output-only observation, distinct base contents with h=b are behaviorally indistinguishable because no admissible action can trigger; an observer that reads current base would distinguish them. Observation-relative equivalence must specify what is observed, not just internal state.",
            },
        },
        "causal_expressivity": causal,
        "construction_implications": [
            "Define observation-relative future behavioral equivalence relative to declared admissible inputs and observation function; do not infer total-state equivalence from one local projection.",
            "Require congruence under every admissible input: if two states are claimed equivalent, each next state pair under every admissible action must remain equivalent.",
            "History compression/erasure is allowed only in the computed behavioral quotient for declared A and obs; raw history coordinate differences can be unobservable under one vocabulary and observable under another.",
            "Compare combination alternatives by causal expressivity (27 restricted pair laws vs 9 associative vs 1 fixed; 81 with independent triple entry), ordinary content modification (can ordinary writes change table behavior), and history/resource legality, not table cell count alone.",
        ],
        "boundaries": [
            "Finite abstract local model for mathematical clarification; not UH2 runtime execution and not evidence for the real 3x102 machine step.",
            "Does not prove common Phi, natural formation, recursive accumulation, stages 9b/10, or a privileged cell count.",
            "Zero machine transitions; no candidate, budget, replay, or frozen change.",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({
        "out": str(OUT),
        "partitions": {a: {s: {"classes": v[s]["class_count"], "congruence": v[s]["congruence_under_admissible_actions"], "rounds": v[s]["refinement_rounds"]} for s in schemes} for a, v in partitions.items()},
        "witnesses": {k: {kk: vv for kk, vv in v.items() if kk != "lesson"} for k, v in result["witnesses"].items()},
    }, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
