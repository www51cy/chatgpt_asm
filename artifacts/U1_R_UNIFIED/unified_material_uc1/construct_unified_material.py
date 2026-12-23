#!/usr/bin/env python3
"""UC-1 · Unified material/relation construction without a dedicated relation bit.

State is (h1,h2,h3) with h1,h2 the canonical MC-2 pair and h3 a ternary
material value.  Relation status is not a separate field: it is a pattern of
the same h3 material:
    h3=0: no relation material yet
    h3=1: relation formed/ready (first D)
    h3=2: relation consumed/advanced (second D; next D returns to 1)
Lossless encoded update (AUD-130/131):
    pair'=F_MC2(pair,u), d=[pair'=(2,1)]
    h3'=h3 if d=0 else {0->1, 1->2, 2->1}[h3].
This is the bijective-on-reachable-domain encoding E(h3,r)=h3+r of CF-1,
not saturation; it preserves repeated flip/carry behavior.
No extra unit/bit beyond the existing third material cell; no external decoder.
Finite mathematics only; not U1-R implementation/machine/natural run.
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
CF1_JSON = ROOT / "artifacts/U1_R_UNIFIED/composition_forming_cf1/cf1_result.json"
EXPECTED_CF1_SHA = "abeb36e5704f664908ef6da8b900fd594ee428146d96bfc712cf7146ba1f26af"
D1_MAP = {0: 1, 1: 2, 2: 1}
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


def uc_step(state, u):
    h1, h2, h3 = state
    np = pair_step((h1, h2), u)
    d = int(np == D_STATE)
    nh3 = D1_MAP[h3] if d else h3
    return (np[0], np[1], nh3), d, (h3 == 0 and nh3 == 1), (h3 == 1 and nh3 == 2), (h3 == 2 and nh3 == 1)


def cf1_step(state, u):
    """CF-1 reference transition (h1,h2,h3,r) with r'=r|d, route=r_old&d."""
    h1, h2, h3, r = state
    np = pair_step((h1, h2), u)
    d = int(np == D_STATE)
    route = int(bool(r) and d)
    nh3 = C3[route][h3]
    nr = int(bool(r) or bool(d))
    return (np[0], np[1], nh3, nr)


def encode_cf1(state):
    h1, h2, h3, r = state
    if type(h3) is not int or type(r) is not int or (h3, r) not in ((0, 0), (0, 1), (1, 1)):
        raise AssertionError(("not CF1 reachable-domain encoding", state))
    code = h3 + r
    return (h1, h2, code)


def no_update_step(state, u):
    """Control: relation/material update disabled; pair and h3 unchanged."""
    h1, h2, h3 = state
    np = pair_step((h1, h2), u)
    return (np[0], np[1], h3), int(np == D_STATE), False, False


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


def run(state, word, step):
    trace = []
    for ch in word:
        old = state
        res = step(state, int(ch))
        state = res[0]
        d = res[1] if len(res) > 1 else 0
        formed = res[2] if len(res) > 2 else False
        consumed = res[3] if len(res) > 3 else False
        flipped_back = res[4] if len(res) > 4 else False
        trace.append({"u": int(ch), "from": list(old), "to": list(state),
                      "D": d, "formed_0_to_1": formed,
                      "consumed_1_to_2": consumed,
                      "flip_back_2_to_1": flipped_back})
    return state, trace


def main(outdir):
    out = pathlib.Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    if sha(MC2_JSON) != EXPECTED_MC2_SHA:
        raise SystemExit("MC-2 SHA mismatch before read")
    mc2 = json.loads(MC2_JSON.read_text())
    if sha(CF1_JSON) != EXPECTED_CF1_SHA:
        raise SystemExit("CF-1 SHA mismatch before read")
    cf1 = json.loads(CF1_JSON.read_text())
    if (tuple(map(tuple, mc2["inputs"]["canonical_c1"])) != C1 or
            tuple(map(tuple, mc2["inputs"]["canonical_c2"])) != C2 or
            tuple(mc2["inputs"]["joint_condition_D"]) != D_STATE):
        raise AssertionError("MC-2 canonical input mismatch")

    reach_nat = reachable((0, 0, 0), uc_step)
    reach_no = reachable((0, 0, 0), no_update_step)
    reach_pre1 = reachable((0, 0, 1), uc_step)
    reach_pre2 = reachable((0, 0, 2), uc_step)
    if (len(reach_nat), len(reach_no), len(reach_pre1), len(reach_pre2)) != (26, 9, 18, 18):
        raise AssertionError("reach counts")
    # Verify E conjugacy on the committed CF-1 reachable state set.
    cf1_states = {tuple(x) for x in cf1["states"]["natural_state_list"]}
    if len(cf1_states) != 26:
        raise AssertionError("CF-1 natural state count")
    conjugacy_checked = 0
    encoded_cf1_states = set()
    for cs in cf1_states:
        us = encode_cf1(cs)
        encoded_cf1_states.add(us)
        if us not in reach_nat:
            raise AssertionError(("encoded CF1 state not reachable in UC", cs, us))
        for u in (0, 1):
            cnext = cf1_step(cs, u)
            unext, *_ = uc_step(us, u)
            if encode_cf1(cnext) != unext:
                raise AssertionError(("encoding conjugacy failed", cs, u, cnext, unext))
            conjugacy_checked += 1
    if encoded_cf1_states != set(reach_nat):
        raise AssertionError("encoding reachable set bijection mismatch")
    try:
        encode_cf1((0, 0, 1, 0))
        raise AssertionError("nonreachable (h3=1,r=0) was accepted")
    except AssertionError as exc:
        if str(exc) == "nonreachable (h3=1,r=0) was accepted":
            raise

    # 16-word L4 validation and old ports.
    rows = []
    t8_decoder = {}
    old_ok = 0
    for w in WORDS:
        s, tr = run((0, 0, 0), w, uc_step)
        sn, _ = run((0, 0, 0), w, no_update_step)
        old_t1 = sum(int(c) for c in w) % 3
        old_t8 = int(w == "1001")
        if s[0] != old_t1 or sn[0] != old_t1:
            raise AssertionError(("old T1 lost", w))
        old_ok += 1
        pair = (s[0], s[1])
        if pair in t8_decoder and t8_decoder[pair] != old_t8:
            raise AssertionError(("old T8 decoder conflict", w, pair))
        t8_decoder[pair] = old_t8
        if s[:2] != sn[:2]:
            raise AssertionError(("pair projection changed", w))
        rows.append({
            "word": w, "pair": f"{s[0]},{s[1]}", "h3": s[2],
            "old_T1": old_t1, "old_T8": old_t8,
            "no_update_h3": sn[2],
        })
    for w in WORDS:
        s, _ = run((0, 0, 0), w, uc_step)
        assert t8_decoder[(s[0], s[1])] == int(w == "1001")

    # Pair projection invariance over natural reachable state space.
    projection_checks = 0
    for st in reach_nat:
        for u in (0, 1):
            ns, *_ = uc_step(st, u)
            if ns[:2] != pair_step(st[:2], u):
                raise AssertionError(("projection", st, u))
            projection_checks += 1

    # Length counts up to 8 for formation/consumption.
    form_counts = {}
    consume_counts = {}
    shortest_consume = []
    for L in range(1, 9):
        fc = cc = 0
        cwords = []
        for w in map("".join, itertools.product("01", repeat=L)):
            s = (0, 0, 0)
            formed_any = consumed_any = False
            for ch in w:
                s, d, f, c, _ = uc_step(s, int(ch))
                formed_any |= f
                consumed_any |= c
            if formed_any:
                fc += 1
            if consumed_any:
                cc += 1
                cwords.append(w)
        form_counts[str(L)] = fc
        consume_counts[str(L)] = cc
        if not shortest_consume and cwords:
            shortest_consume = cwords
    if shortest_consume != ["011000", "110000"]:
        raise AssertionError(("shortest consume", shortest_consume))

    # Witnesses and nonzero-initial controls.
    nat_011, tr_011 = run((0, 0, 0), "011", uc_step)
    nat_011000, tr_011000 = run((0, 0, 0), "011000", uc_step)
    no_011000, tr_no = run((0, 0, 0), "011000", no_update_step)
    nat_011000000, tr_long = run((0, 0, 0), "011000000", uc_step)
    pre1_011, tr_pre1 = run((0, 0, 1), "011", uc_step)
    pre2_011, _ = run((0, 0, 2), "011", uc_step)
    assert nat_011 == (2, 1, 1)
    assert nat_011000 == (2, 1, 2)
    assert nat_011000000 == (2, 1, 1)  # third D maps 2->1: preserves CF1 flip
    assert no_011000 == (2, 1, 0)
    assert pre1_011 == (2, 1, 2)
    assert pre2_011 == (2, 1, 1)

    result = {
        "schema": "unified-material-uc1-v2-lossless",
        "scope": "finite mathematical construction; no U1-R source change, no machine/natural run",
        "inputs": {"mc2_json_sha256_verified_before_read": EXPECTED_MC2_SHA,
                   "units": {"c1": [list(x) for x in C1], "c2": [list(x) for x in C2]},
                   "D_state": list(D_STATE)},
        "law": {
            "state": "(h1,h2,h3), h3 in {0,1,2} is a material trit",
            "transition": "pair'=MC2(pair,u); d=[pair'==(2,1)]; h3'=h3 if d=0 else D1[h3] with D1={0:1,1:2,2:1}",
            "material_relation_unification": "0=no relation material; 1=formed/ready; 2=consumed/advanced; same h3 cell and same lossless map for both material and relation status",
            "equivalence_to_CF1": "E(h3,r)=h3+r on CF1 reachable domain; E(F_CF1(s,u)) = F_UC(E(s),u) verified for all CF1 reachable states x inputs",
            "extra_relation_state_bit": False,
            "external_decoder_writes_state": False,
        },
        "states": {
            "product_states": 27,
            "natural_reachable": len(reach_nat),
            "no_update_reachable": len(reach_no),
            "prearmed_h3_1_reachable": len(reach_pre1),
            "preconsumed_h3_2_reachable": len(reach_pre2),
            "cf1_natural_reachable": len(cf1_states),
            "cf1_conjugacy_checks": conjugacy_checked,
            "encoded_cf1_state_set_equals_uc_reach": True,
            "natural_state_list": [list(x) for x in reach_nat],
        },
        "length4_validation": {
            "old_T1_ok": old_ok,
            "old_T8_decoder_ok": len(WORDS),
            "t8_decoder": {f"{a},{b}": v for (a, b), v in sorted(t8_decoder.items())},
            "h3_1_words": [r["word"] for r in rows if r["h3"] == 1],
            "h3_2_words": [r["word"] for r in rows if r["h3"] == 2],
            "no_update_h3_nonzero": [r["word"] for r in rows if r["no_update_h3"] != 0],
            "rows": rows,
        },
        "length_formation_consumption_counts_1_to_8": {
            "formed_words": form_counts, "consumed_words": consume_counts,
            "shortest_consumption_length": 6,
            "shortest_consumption_words": shortest_consume,
        },
        "witnesses": {
            "natural_011": {"state": list(nat_011), "trace": tr_011},
            "natural_011000": {"state": list(nat_011000), "trace": tr_011000},
            "no_update_011000": {"state": list(no_011000), "trace": tr_no},
            "prearmed_h3_1_011": {"state": list(pre1_011), "trace": tr_pre1},
            "preconsumed_h3_2_011": list(pre2_011),
            "natural_011000000": {"state": list(nat_011000000), "trace": tr_long},
        },
        "checks": {
            "old_T1_T8_preserved_16_of_16": True,
            "pair_projection_transitions_checked": projection_checks,
            "pair_projection_independent_of_h3": True,
            "no_separate_relation_bit": True,
            "unified_lossless_law": True,
            "no_update_control_zero_effect": (no_011000[2] == 0),
            "prearmed_vs_natural_order_difference": (nat_011[2] == 1 and pre1_011[2] == 2),
            "material_consumed_on_second_D": (nat_011000[2] == 2),
            "third_D_flips_back_like_CF1": (nat_011000000[2] == 1),
            "lossless_CF1_conjugacy": (conjugacy_checked == len(cf1_states) * 2),
            "no_external_decoder": True,
            "encoding_rejects_nonreachable_h3_r": True,
        },
        "boundary": (
            "Finite 27-state (26 reachable) unified material/relation model with the "
            "lossless CF-1 encoding D1={0:1,1:2,2:1}, exact on the 26-state reachable domain; "
            "no extra relation bit, no new unit layers, fixed pair/c3 rules. Relation source/"
            "target/condition remain designer-specified; this is not autonomous structure "
            "formation, U1-R mapping, resource/Q/checkpoint implementation, natural mechanism, "
            "or recursive accumulation."
        ),
    }
    (out / "uc1_result.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    with (out / "uc1_l4.csv").open("w", newline="") as f:
        cols = ["word", "pair", "h3", "old_T1", "old_T8", "no_update_h3"]
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader(); w.writerows(rows)
    print(json.dumps({k: result[k] for k in ("law", "states", "length_formation_consumption_counts_1_to_8", "checks", "boundary")}, sort_keys=True, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: construct_unified_material.py OUTDIR")
    main(sys.argv[1])
