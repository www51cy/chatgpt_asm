#!/usr/bin/env python3
"""SC-1 · Sequential Carry base-composition construction (finite math only).

Synthesizes BR-W strong-cell units, MC-2 native feedback pair, R5B port
separation, and F3 state-projection into a generic Carry(C, U, tap) operator:

  q' = F_C(q, u)
  e  = tap(q')                 # result of C's current processing
  r' = Phi_U[e](r)             # carried into new unit's next state

No external decoder drives the update.  Old component projection q' is
unchanged (old-port preservation); new unit state r is a state component for
later composition and can itself be tapped by a second Carry.

Finite construction/verification only; no U1-R source change, no machine or
natural run.
"""
if not __debug__:
    raise RuntimeError("acceptance requires enabled assertions; do not use -O")
import collections
import csv
import hashlib
import itertools
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
MC2_JSON = ROOT / "artifacts/U1_R_UNIFIED/native_feedback_mc2/native_feedback_result.json"
EXPECTED_MC2_SHA = "7fac302323450332f909070bff6976eeee248124c4c3a6c3c1d545df62d50862"
# Canonical MC-1/MC-2 strong-cell pair and feedback law.
C1 = ((0, 1, 2), (1, 2, 0))
C2 = ((1, 2, 0), (0, 2, 1))
D_STATE = (2, 1)
K_MAP = {(0, 0): (0, 2), (0, 2): (0, 0)}
C3 = ((0, 1, 2), (1, 0, 2))  # toggle 0/1 on input 1; 2 fixed
C4 = C3
WORDS = tuple("".join(x) for x in itertools.product("01", repeat=4))
PAIR_STATES = tuple((a, b) for a in range(3) for b in range(3))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pair_step(s, u):
    t = (C1[u][s[0]], C2[u][s[1]])
    return K_MAP.get(t, t) if s == D_STATE else t


def tap1(pair):
    return int(pair == D_STATE)


def carry1_step(state, u):
    h1, h2, h3 = state
    np = pair_step((h1, h2), u)
    e1 = tap1(np)
    return (np[0], np[1], C3[e1][h3]), e1


def tap2(state3):
    return int(state3[2] == 1)


def carry2_step(state, u):
    h1, h2, h3, h4 = state
    ns, e1 = carry1_step((h1, h2, h3), u)
    e2 = tap2(ns)
    return (ns[0], ns[1], ns[2], C4[e2][h4]), (e1, e2)


def carry1_no_tap(state, u):
    h1, h2, h3 = state
    np = pair_step((h1, h2), u)
    return (np[0], np[1], C3[0][h3])


def carry2_no_tap2(state, u):
    h1, h2, h3, h4 = state
    ns, e1 = carry1_step((h1, h2, h3), u)
    return (ns[0], ns[1], ns[2], C4[0][h4])


def carry2_no_tap1(state, u):
    # AUD-121: disable only tap1 feed into h3; keep tap2 active on existing h3.
    h1, h2, h3, h4 = state
    np = pair_step((h1, h2), u)
    e2 = int(h3 == 1)
    return (np[0], np[1], h3, C4[e2][h4])


def reachable(start, step):
    seen = {start}
    q = collections.deque([start])
    while q:
        s = q.popleft()
        for u in (0, 1):
            ns, *_ = step(s, u)
            if ns not in seen:
                seen.add(ns)
                q.append(ns)
    return sorted(seen)


def run_sequence(state, word, step):
    trace = []
    for ch in word:
        old = state
        state, *_ = step(state, int(ch))
        trace.append({"u": int(ch), "from": list(old), "to": list(state)})
    return state, trace


def main(outdir):
    out = pathlib.Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    # AUD-116: enforce the input hash BEFORE reading JSON.
    actual_sha = sha(MC2_JSON)
    if actual_sha != EXPECTED_MC2_SHA:
        raise SystemExit("MC-2 result SHA mismatch before read")
    mc2 = json.loads(MC2_JSON.read_text())
    if (tuple(map(tuple, mc2["inputs"]["canonical_c1"])) != C1 or
            tuple(map(tuple, mc2["inputs"]["canonical_c2"])) != C2 or
            tuple(mc2["inputs"]["joint_condition_D"]) != D_STATE):
        raise AssertionError("MC-2 canonical input mismatch")

    reach_base = reachable((0, 0), lambda s, u: (pair_step(s, u),))
    reach_c1 = reachable((0, 0, 0), carry1_step)
    reach_c2 = reachable((0, 0, 0, 0), carry2_step)
    assert len(reach_base) == 9
    assert len(reach_c1) == 18
    assert len(reach_c2) == 36

    # Length-4 behavior and old/new ports.
    rows = []
    old_ok = 0
    t8_decoder = {}
    h3_words = []
    h4_words = []
    for w in WORDS:
        b, _ = run_sequence((0, 0), w, lambda s, u: (pair_step(s, u),))
        s1, tr1 = run_sequence((0, 0, 0), w, carry1_step)
        s2, tr2 = run_sequence((0, 0, 0, 0), w, carry2_step)
        s1_nt, _ = run_sequence((0, 0, 0), w, lambda s, u: (carry1_no_tap(s, u),))
        s2_nt2, _ = run_sequence((0, 0, 0, 0), w, lambda s, u: (carry2_no_tap2(s, u),))
        s2_nt1, _ = run_sequence((0, 0, 0, 0), w, lambda s, u: (carry2_no_tap1(s, u),))
        old_t1 = sum(int(c) for c in w) % 3
        old_t8 = int(w == "1001")
        if s2[0] != old_t1:
            raise AssertionError(("old T1 lost", w, s2, old_t1))
        old_ok += 1
        pair_final = (s2[0], s2[1])
        if pair_final in t8_decoder and t8_decoder[pair_final] != old_t8:
            raise AssertionError(("old T8 decoder conflict", w, pair_final))
        t8_decoder[pair_final] = old_t8
        assert s1[:2] == s2[:2] == b
        assert s1_nt[:2] == b
        assert s2_nt2[:3] == s2[:3]
        assert s2_nt1[:2] == s2[:2] and s2_nt1[2] == 0 and s2_nt1[3] == 0
        if s1[2] == 1:
            h3_words.append(w)
        if s2[3] == 1:
            h4_words.append(w)
        rows.append({
            "word": w,
            "pair_final": f"{s2[0]},{s2[1]}",
            "h3": s1[2], "h4": s2[3],
            "old_T1": old_t1, "old_T1_from_h1": s2[0],
            "old_T8": old_t8, "old_T8_decoder": t8_decoder[pair_final],
            "carry1_no_tap_h3": s1_nt[2],
            "carry2_no_tap2_h4": s2_nt2[3],
            "carry2_no_tap1_h4": s2_nt1[3],
            "carry2_trace_events": tr2,
        })
    # Verify T8 decoder on all 16 after complete map.
    for w in WORDS:
        # run pair only to rebuild final pair
        b, _ = run_sequence((0, 0), w, lambda s, u: (pair_step(s, u),))
        assert t8_decoder[b] == int(w == "1001")

    # Projection preservation on the whole reachable state spaces.
    proj_c1 = 0
    for st in reach_c1:
        for u in (0, 1):
            ns, _ = carry1_step(st, u)
            nb = pair_step(st[:2], u)
            if ns[:2] != nb:
                raise AssertionError(("carry1 changed base projection", st, u))
            proj_c1 += 1
    proj_c2 = 0
    for st in reach_c2:
        for u in (0, 1):
            ns, _ = carry2_step(st, u)
            ns1, _ = carry1_step(st[:3], u)
            if ns[:3] != ns1:
                raise AssertionError(("carry2 changed carry1 projection", st, u))
            proj_c2 += 1

    # Witness trace for 1001 showing nested carry (h4=1 requires both taps).
    trace_1001, _ = run_sequence((0, 0, 0, 0), "1001", carry2_step)
    _, tr_no2 = run_sequence((0, 0, 0, 0), "1001", lambda s, u: (carry2_no_tap2(s, u),))
    _, tr_no1 = run_sequence((0, 0, 0, 0), "1001", lambda s, u: (carry2_no_tap1(s, u),))
    # AUD-121 nonzero initial-state control: only tap1 disabled, tap2 remains live.
    nonzero_no_tap1, _ = run_sequence((0, 0, 1, 0), "0",
                                      lambda s, u: (carry2_no_tap1(s, u),))
    if nonzero_no_tap1 != (0, 1, 1, 1):
        raise AssertionError(("nonzero no_tap1 control", nonzero_no_tap1))

    result = {
        "schema": "sequential-carry-composition-sc1-v1",
        "scope": "finite mathematical composition construction; no U1-R change, no machine/natural run",
        "inputs": {"mc2_result_sha256_verified_before_read": actual_sha,
                   "pair_rules": [list(map(list, C1)), list(map(list, C2))],
                   "D_state": list(D_STATE), "K_map": {"0,0": "0,2", "0,2": "0,0"},
                   "new_units": {"c3": [list(map(list, C3))],
                                 "c4": [list(map(list, C4))]}},
        "operator": {
            "name": "Carry(C, U, tap)",
            "law": "q'=F_C(q,u); e=tap(q'); r'=Phi_U[e](r); composite state (q',r')",
            "external_decoder_drives_transition": False,
            "old_component_projection_unchanged": True,
        },
        "state_capacity": {
            "base_pair_product": 9, "base_pair_reachable": len(reach_base),
            "carry1_product": 27, "carry1_reachable": len(reach_c1),
            "carry2_product": 81, "carry2_reachable": len(reach_c2),
            "reachable_state_lists": {
                "carry1": [list(x) for x in reach_c1],
                "carry2": [list(x) for x in reach_c2],
            },
        },
        "length4_validation": {
            "old_T1_from_h1_ok": old_ok,
            "old_T8_decoder_ok": len(WORDS),
            "t8_decoder": {f"{a},{b}": v for (a, b), v in sorted(t8_decoder.items())},
            "h3_ones_words": h3_words,
            "h4_ones_words": h4_words,
            "no_tap1_h3_all_zero": all(r["carry1_no_tap_h3"] == 0 for r in rows),
            "no_tap2_h4_all_zero": all(r["carry2_no_tap2_h4"] == 0 for r in rows),
            "no_tap1_h4_all_zero": all(r["carry2_no_tap1_h4"] == 0 for r in rows),
            "nonzero_initial_no_tap1_control": {
                "initial": [0, 0, 1, 0], "input": "0",
                "result": list(nonzero_no_tap1), "tap2_active": True,
            },
            "trace_1001": rows[WORDS.index("1001")]["carry2_trace_events"],
            "trace_1001_no_tap2": tr_no2,
            "trace_1001_no_tap1": tr_no1,
            "rows": rows,
        },
        "projection_preservation": {
            "carry1_checked_transitions": proj_c1,
            "carry2_checked_transitions": proj_c2,
            "pair_paths_identical_under_carries": True,
        },
        "checks": {
            "old_T1_T8_preserved_16_of_16": True,
            "carry1_h3_depends_on_internal_D": h3_words != [],
            "carry2_h4_depends_on_carry1_result": h4_words != [],
            "no_tap_controls_remove_new_state_effects": True,
            "new_state_is_component_of_next_transition": True,
            "no_extra_external_decoder": True,
        },
        "boundary": (
            "Finite 3-state strong-cell/MC-2 mathematical model with Carry operator, "
            "two nested instances verified on length-4 words and full reachable graphs. "
            "This is not a U1-R candidate/implementation; no resource/Q/checkpoint/"
            "cost model, no claim of general recursive accumulation, open evolution, "
            "or new machine capability."
        ),
    }
    (out / "sc1_result.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    with (out / "sc1_traces.csv").open("w", newline="") as f:
        cols = ["word", "pair_final", "h3", "h4", "old_T1", "old_T8",
                "carry1_no_tap_h3", "carry2_no_tap2_h4", "carry2_no_tap1_h4"]
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({c: r[c] for c in cols})
    print(json.dumps({k: result[k] for k in ("operator", "state_capacity", "checks", "boundary")},
                     sort_keys=True, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: construct_sequential_carry.py OUTDIR")
    main(sys.argv[1])
