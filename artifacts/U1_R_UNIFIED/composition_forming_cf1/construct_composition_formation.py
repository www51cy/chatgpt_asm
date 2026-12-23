#!/usr/bin/env python3
"""CF-1 · Machine-formed composition relation, not fixed external Carry tap.

Starts from the MC-2 canonical pair and a third strong unit c3 (same as SC-1).
Instead of a permanently wired tap D -> c3, a state bit r stores whether the
composition relation D -> c3 has been formed by earlier processing:

  pair' = F_MC2(pair, u)
  d     = [pair' == (2,1)]
  route = r_old AND d          # edge must already exist: cross-tick use
  h3'   = Phi_c3[route](h3)
  r'    = r_old OR d           # relation is written by processing, then retained

No external decoder or observer writes r. No new unit layer (still pair + c3)
but one machine-state bit r for the composition relation. Finite math only;
not U1-R implementation and no machine/natural run.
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
C1 = ((0, 1, 2), (1, 2, 0))
C2 = ((1, 2, 0), (0, 2, 1))
D_STATE = (2, 1)
K_MAP = {(0, 0): (0, 2), (0, 2): (0, 0)}
C3 = ((0, 1, 2), (1, 0, 2))
WORDS = tuple("".join(x) for x in itertools.product("01", repeat=4))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pair_step(s, u):
    t = (C1[u][s[0]], C2[u][s[1]])
    return K_MAP.get(t, t) if s == D_STATE else t


def cf1_step(state, u):
    h1, h2, h3, r = state
    np = pair_step((h1, h2), u)
    d = int(np == D_STATE)
    route = int(bool(r) and d)
    nh3 = C3[route][h3]
    nr = int(bool(r) or bool(d))
    return (np[0], np[1], nh3, nr), d, route


def no_form_step(state, u):
    """Control (AUD-126): keep original route law; only disable r formation."""
    h1, h2, h3, r = state
    np = pair_step((h1, h2), u)
    d = int(np == D_STATE)
    route = int(bool(r) and d)
    return (np[0], np[1], C3[route][h3], r), d, route


def run(state, word, step):
    trace = []
    for ch in word:
        old = state
        state, d, route = step(state, int(ch))
        trace.append({"u": int(ch), "from": list(old), "to": list(state),
                      "D_after": d, "route": route})
    return state, trace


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


def main(outdir):
    out = pathlib.Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    if sha(MC2_JSON) != EXPECTED_MC2_SHA:
        raise SystemExit("MC-2 SHA mismatch before read")
    mc2 = json.loads(MC2_JSON.read_text())
    if (tuple(map(tuple, mc2["inputs"]["canonical_c1"])) != C1 or
            tuple(map(tuple, mc2["inputs"]["canonical_c2"])) != C2 or
            tuple(mc2["inputs"]["joint_condition_D"]) != D_STATE):
        raise AssertionError("MC-2 canonical input mismatch")

    reach_nat = reachable((0, 0, 0, 0), cf1_step)
    reach_noform = reachable((0, 0, 0, 0), no_form_step)
    reach_preformed = reachable((0, 0, 0, 1), cf1_step)
    if len(reach_nat) != 26 or len(reach_noform) != 9 or len(reach_preformed) != 18:
        raise AssertionError(("reach count", len(reach_nat), len(reach_noform), len(reach_preformed)))

    # L4 old ports and relation formation status.
    l4_rows = []
    old_t1_ok = old_t8_ok = 0
    t8_decoder = {}
    for w in WORDS:
        s_nat, _ = run((0, 0, 0, 0), w, cf1_step)
        s_nf, _ = run((0, 0, 0, 0), w, no_form_step)
        old_t1 = sum(int(c) for c in w) % 3
        old_t8 = int(w == "1001")
        if s_nat[0] != old_t1 or s_nf[0] != old_t1:
            raise AssertionError(("old T1 lost", w))
        old_t1_ok += 1
        pair = (s_nat[0], s_nat[1])
        if pair in t8_decoder and t8_decoder[pair] != old_t8:
            raise AssertionError(("T8 decoder conflict", w, pair))
        t8_decoder[pair] = old_t8
        old_t8_ok += 1
        if s_nat[:2] != s_nf[:2]:
            raise AssertionError(("pair projection changed", w))
        l4_rows.append({
            "word": w, "pair": f"{s_nat[0]},{s_nat[1]}",
            "h3": s_nat[2], "r": s_nat[3],
            "old_T1": old_t1, "old_T8": old_t8,
            "no_form_h3": s_nf[2], "no_form_r": s_nf[3],
        })
    # verify all 16 after map complete
    for w in WORDS:
        s, _ = run((0, 0, 0, 0), w, cf1_step)
        if t8_decoder[(s[0], s[1])] != int(w == "1001"):
            raise AssertionError(("T8 decoder", w))

    # Pair projection invariance across natural state space (pair next independent of h3,r).
    proj_checks = 0
    for st in reach_nat:
        for u in (0, 1):
            ns, *_ = cf1_step(st, u)
            if ns[:2] != pair_step(st[:2], u):
                raise AssertionError(("projection changed", st, u))
            proj_checks += 1

    # Witness: 011000 (first D at tick3 forms edge; second D at tick6 routes to h3).
    nat_011000, nat_trace = run((0, 0, 0, 0), "011000", cf1_step)
    nf_011000, nf_trace = run((0, 0, 0, 0), "011000", no_form_step)
    pre_011, pre_trace = run((0, 0, 0, 1), "011", cf1_step)
    nat_011, nat_011_tr = run((0, 0, 0, 0), "011", cf1_step)
    assert nat_011000 == (2, 1, 1, 1)
    assert nf_011000 == (2, 1, 0, 0)
    assert nat_011 == (2, 1, 0, 1)       # edge formed at final tick, no same-tick route
    assert pre_011 == (2, 1, 1, 1)       # pre-existing edge routes on first D
    # route counts over all words length<=8 (AUD-127: report all, not stop at first length)
    route_counts = {}
    first_route = []
    for L in range(1, 9):
        hits = []
        for w in map("".join, itertools.product("01", repeat=L)):
            s = (0, 0, 0, 0)
            routed = 0
            for ch in w:
                s, d, route = cf1_step(s, int(ch))
                routed += route
            if routed:
                hits.append(w)
        route_counts[str(L)] = len(hits)
        if first_route == [] and hits:
            first_route = hits
    assert set(first_route) == {"011000", "110000"}

    result = {
        "schema": "composition-forming-cf1-v1",
        "scope": "finite mathematical construction; no U1-R source change, no machine/natural run",
        "inputs": {"mc2_json_sha256_verified_before_read": EXPECTED_MC2_SHA,
                   "units": {"c1": [list(x) for x in C1], "c2": [list(x) for x in C2],
                             "c3": [list(x) for x in C3]},
                   "D_state": list(D_STATE)},
        "transition_law": (
            "pair'=MC2(pair,u); d=[pair'==D]; route=r_old & d; "
            "h3'=C3[route](h3); r'=r_old | d"
        ),
        "states": {
            "product_states": 54,
            "natural_reachable": len(reach_nat),
            "no_form_reachable": len(reach_noform),
            "control_is_no_write_keep_route_law": True,
            "preformed_edge_reachable": len(reach_preformed),
            "natural_state_list": [list(x) for x in reach_nat],
        },
        "length4_validation": {
            "old_T1_from_h1_ok": old_t1_ok,
            "old_T8_decoder_ok": old_t8_ok,
            "t8_decoder": {f"{a},{b}": v for (a, b), v in sorted(t8_decoder.items())},
            "relation_formed_words": [r["word"] for r in l4_rows if r["r"] == 1],
            "h3_ones_words": [r["word"] for r in l4_rows if r["h3"] == 1],
            "no_form_h3_ones": [r["word"] for r in l4_rows if r["no_form_h3"] == 1],
            "rows": l4_rows,
        },
        "witnesses": {
            "natural_011": {"state": list(nat_011), "trace": nat_011_tr},
            "natural_011000": {"state": list(nat_011000), "trace": nat_trace},
            "no_form_011000": {"state": list(nf_011000), "trace": nf_trace},
            "preformed_edge_011": {"state": list(pre_011), "trace": pre_trace},
            "first_route_length": 6,
            "shortest_route_words": first_route,
            "route_word_counts_by_length_1_to_8": route_counts,
        },
        "checks": {
            "old_T1_T8_preserved_16_of_16": True,
            "pair_projection_transitions_checked": proj_checks,
            "pair_projection_independent_of_edge": True,
            "edge_formed_by_processing_not_external": True,
            "edge_absent_no_carry_control": (
                all(r["no_form_h3"] == 0 for r in l4_rows) and nf_011000[2] == 0),
            "same_tick_cascade_avoided": (nat_011[2] == 0 and nat_011[3] == 1),
            "preformed_edge_changes_timing": (pre_011[2] == 1 and nat_011[2] == 0),
            "edge_consumed_on_later_D": (nat_011000[2] == 1),
            "no_external_decoder_writes_edge_or_h3": True,
        },
        "boundary": (
            "Finite 54-state model (26 reachable) with fixed MC-2 pair, c3, and one "
            "state bit r representing a machine-written composition relation D->c3. "
            "r is written by processed pair state and read only on a later tick; no "
            "same-tick cascade, no new unit layer beyond c3, no U1-R mapping/implementation, "
            "no resource/Q/checkpoint/natural claim, no general self-organization claim."
        ),
    }
    (out / "cf1_result.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    with (out / "cf1_l4.csv").open("w", newline="") as f:
        cols = ["word", "pair", "h3", "r", "old_T1", "old_T8", "no_form_h3", "no_form_r"]
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader(); w.writerows(l4_rows)
    print(json.dumps({k: result[k] for k in ("states", "witnesses", "checks", "boundary")},
                     sort_keys=True, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: construct_composition_formation.py OUTDIR")
    main(sys.argv[1])
