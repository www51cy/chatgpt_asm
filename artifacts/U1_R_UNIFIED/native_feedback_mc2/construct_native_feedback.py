#!/usr/bin/env python3
"""MC-2 · Native joint-state feedback construction on MC-1's two strong cells.

Same two 3-state strong cells as MC-1 canonical witness:
  c1: input0=id, input1=+1 mod3 (T1 count-ones-mod3)
  c2: input0=(1,2,0), input1=(0,2,1)
The joint condition D(h1,h2) = [(h1,h2)==(2,1)] is evaluated INSIDE the
transition.  Its result selects a fixed coupling K of the next joint state
(K swaps (0,0)<->(0,2), fixes all other states).  No extra state is added
and no external decoder drives the transition.

This is a finite mathematical construction, not a U1-R machine or natural run.
It tests whether joint state can be consumed by the component law itself while
preserving declared T1/T8 ports on the length-4 slice and allowing re-entry
through the D state.
"""
if not __debug__:
    raise RuntimeError("acceptance requires enabled assertions; do not use -O")
import collections
import csv
import json
import pathlib
import sys

# Same canonical pair as MC-1.
C1 = ((0, 1, 2), (1, 2, 0))
C2 = ((1, 2, 0), (0, 2, 1))
STATES = tuple((a, b) for a in range(3) for b in range(3))
WORDS = tuple("".join(x) for x in __import__("itertools").product("01", repeat=4))
D_STATE = (2, 1)
K_MAP = {(0, 0): (0, 2), (0, 2): (0, 0)}


def base_step(s, u):
    return (C1[u][s[0]], C2[u][s[1]])


def feedback_step(s, u):
    t = base_step(s, u)
    if s == D_STATE:
        t = K_MAP.get(t, t)
    return t


def run(step, word):
    s = (0, 0)
    trace = []
    for ch in word:
        ns = step(s, int(ch))
        trace.append({"u": int(ch), "from": list(s), "to": list(ns),
                      "D_consumed": (s == D_STATE)})
        s = ns
    return s, trace


def reachable(step):
    seen = {(0, 0)}
    q = collections.deque([(0, 0)])
    while q:
        s = q.popleft()
        for u in (0, 1):
            ns = step(s, u)
            if ns not in seen:
                seen.add(ns)
                q.append(ns)
    return sorted(seen)


def main(outdir):
    out = pathlib.Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    old_conflict = []
    new_map = {}
    for w in WORDS:
        b, _ = run(base_step, w)
        f, ftrace = run(feedback_step, w)
        old_answer = sum(int(ch) for ch in w) % 3
        new_answer = int(w == "1001")
        # Old port: h1 remains count ones mod3.
        if f[0] != old_answer:
            raise AssertionError(("old port lost", w, f, old_answer))
        # New port: T8 must be a function of the feedback final joint state.
        if f in new_map and new_map[f] != new_answer:
            raise AssertionError(("new port collision", w, f, new_map[f], new_answer))
        new_map[f] = new_answer
        rows.append({
            "word": w, "base_state": f"{b[0]},{b[1]}",
            "feedback_state": f"{f[0]},{f[1]}",
            "state_changed": b != f,
            "old_T1_answer": old_answer,
            "old_port_h1": f[0],
            "new_T8_answer": new_answer,
            "new_port_decoded": new_map[f],
            "feedback_trace": ftrace,
        })
    # Re-verify new decoder consistency after building full map.
    for r in rows:
        f = tuple(map(int, r["feedback_state"].split(",")))
        if f not in new_map or new_map[f] != r["new_T8_answer"]:
            raise AssertionError(("new decoder mismatch", r))

    reach_base = reachable(base_step)
    reach_fb = reachable(feedback_step)
    assert len(reach_base) == 9 and len(reach_fb) == 9
    changed_words = [r["word"] for r in rows if r["state_changed"]]
    assert set(changed_words) == {"0111", "1101"}

    # D feedback actions from D state.
    d_actions = []
    for u in (0, 1):
        b = base_step(D_STATE, u)
        f = feedback_step(D_STATE, u)
        d_actions.append({
            "input": u, "base_next": list(b), "feedback_next": list(f),
            "coupling_changed_next": b != f,
        })
    # Re-entry: D -> D loop with actual coupling effect: 1011.
    loop_word = "1011"
    s = D_STATE
    loop_trace = []
    d_hits = 0
    for ch in loop_word:
        if s == D_STATE:
            d_hits += 1
        ns = feedback_step(s, int(ch))
        loop_trace.append({"u": int(ch), "from": list(s), "to": list(ns),
                           "D_before": (s == D_STATE)})
        s = ns
    if s != D_STATE:
        raise AssertionError("loop did not return to D")
    # Repeat loop twice.
    s2 = D_STATE
    d_hits2 = 0
    for _ in range(2):
        for ch in loop_word:
            if s2 == D_STATE:
                d_hits2 += 1
            s2 = feedback_step(s2, int(ch))
    assert s2 == D_STATE

    # Re-entry trace from start for word 0111 (D triggered before final input).
    _, start_trace = run(feedback_step, "0111")
    # baseline divergence on 0111.
    base_0111, _ = run(base_step, "0111")
    fb_0111, _ = run(feedback_step, "0111")
    assert base_0111 == (0, 2) and fb_0111 == (0, 0)

    result = {
        "schema": "mc2-native-feedback-construction-v1",
        "scope": "finite mathematical construction; no U1-R source change, no machine/natural run",
        "inputs": {"canonical_c1": [list(x) for x in C1],
                   "canonical_c2": [list(x) for x in C2],
                   "joint_condition_D": list(D_STATE),
                   "coupling_K": {"0,0": "0,2", "0,2": "0,0"}},
        "law": (
            "for input u: t=(C1_u(h1),C2_u(h2)); if (h1,h2)==(2,1) then "
            "t=K(t) where K swaps (0,0)<->(0,2); next_state=t. "
            "D is evaluated inside transition; no external decoder feeds state."
        ),
        "state_space": {
            "base_reachable": len(reach_base),
            "feedback_reachable": len(reach_fb),
            "total_product_states": 9,
            "extra_state_added": 0,
            "states": [list(x) for x in reach_fb],
        },
        "length4_validation": {
            "words": len(WORDS),
            "old_T1_satisfied": sum(r["old_port_h1"] == r["old_T1_answer"] for r in rows),
            "new_T8_decoder_consistent": True,
            "state_changed_words": changed_words,
            "state_changed_count": len(changed_words),
            "rows": rows,
        },
        "feedback_actions_from_D": d_actions,
        "reentry": {
            "D_to_D_loop_word": loop_word,
            "loop_returns_to_D": s == D_STATE,
            "D_count_one_loop": d_hits,
            "D_count_two_loops": d_hits2,
            "loop_trace": loop_trace,
            "start_0111_feedback_state": list(fb_0111),
            "start_0111_base_state": list(base_0111),
            "start_0111_trace": start_trace,
        },
        "checks": {
            "old_port_T1_preserved_h1_exact": True,
            "new_port_T8_preserved_joint_decoder": True,
            "joint_state_consumed_by_transition": any(a["coupling_changed_next"] for a in d_actions),
            "no_extra_state_added": True,
            "D_feedback_affects_future_state": changed_words == ["0111", "1101"],
            "D_reentry_loop": True,
            "external_decoder_drives_transition": False,
        },
        "boundary": (
            "Finite 9-state mathematical model with fixed MC-1 canonical strong cells; "
            "only length-4 port preservation checked, no U1-R implementation, no "
            "resource/cost model, no claim of general native composition, recursive "
            "accumulation, natural selection, or open evolution. D feedback is a "
            "specific constructed law, not a universal mechanism imposed on U1-R."
        ),
    }
    (out / "native_feedback_result.json").write_text(
        json.dumps(result, sort_keys=True, indent=2) + "\n")
    with (out / "feedback_trace.csv").open("w", newline="") as f:
        cols = ["word", "base_state", "feedback_state", "state_changed",
                "old_T1_answer", "old_port_h1", "new_T8_answer", "new_port_decoded"]
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({c: r[c] for c in cols})
    print(json.dumps({k: result[k] for k in ("state_space", "reentry", "checks", "boundary")},
                     sort_keys=True, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: construct_native_feedback.py OUTDIR")
    main(sys.argv[1])
