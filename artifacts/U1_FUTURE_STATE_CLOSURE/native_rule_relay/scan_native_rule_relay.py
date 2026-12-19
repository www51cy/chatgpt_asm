"""§65 NATIVE-RULE-RELAY — pure state-law scan over sealed §60 widened base UID1.

No Pool, no machine step/fetch/restore, no input search, no new ticks. Uses the
sealed per-tick 48-trit cell states (mem[0:48]) of UID1 in the window beginning
just after UID1's birth (tick 2245) up to its first child UID2 birth (tick 3339,
inclusive), and the frozen widened state/law modules.

Recognition criterion (per HANDOFF §65), for t in [2246,3338], receiving zone i,
actual donor d != i, entering from the real previous-tick 48 and real input:
  A. (t) non-value-preserving rule copy: copy[i] (q_i[0]==0, d not None) with
     r_d != r_i, and the sealed end-of-tick state@t carries r_i^+ = r_d.
  B. (t) old processing role of d: d routes to a non-empty donor e and injects
     g_d != 0.
  C. (t+1) d persists: donor@t+1(d) == e and g_d != 0.
  D. (t+1) i forms a NEW active routing: donor@t+1(i) not None and != d, and
     g_i != 0; i's real entry rule (sealed state@t r_i) is t's copy output r_d.
Both ticks are cross-checked so candidate_step == reference_step == sealed end
of the real 48 (two independent orderings vs the sealed trace).

Two pure-algebra contrasts (not machine intervention) for the first witness:
  C1: at t, with local q/T/other r fixed, send r_d -> 2; the old nonzero
      injection of d collapses to 0 and the copied value r_i^+ becomes 2.
  C2: at t+1, with the real entry's other 47 cells and real input fixed, replace
      i's rule by t's non-copy native value (r_i + q_i[0] + q_i[7]) % 3; that
      value differs from the copied value and i's next injection changes.

Verdict: READY_FOR_A if a witness exists (first by (t,i,d)), else NOT_IDENTIFIABLE.
Writes JSON evidence; prints a short summary to stdout.
"""
from __future__ import annotations
import gzip
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "bases/U1/G14J/source"))
from asm_core import state as st  # widened base state law
from asm_core import law as lw    # widened local law

HERE = Path(__file__).resolve().parent
WIDE = ROOT / "artifacts/U1_FUTURE_STATE_CLOSURE/register_relative_jump"
STATES = WIDE / "runs/base_u1/base_u1_states.jsonl.gz"
EVENTS = WIDE / "runs/base_u1/base_u1_events.json.gz"
SUMMARY = WIDE / "runs/base_u1/base_u1.json"
PREFIX = WIDE / "input/u1_switch_shuffle51042_prefix68488.txt"
OUT = HERE / "evidence/native_rule_relay_scan.json"

T0, T1 = 2246, 3338          # inclusive scan ticks
LOAD_LO, LOAD_HI = 2244, 3339
PREFIX_SHA = "12d8a9194bc40351f4f2e504613622b84c18d55c6af76be77887d4de21b59b93"


def donor_of(i, T, r):
    t, ri = T[i], r[i]
    if not t or ri == 2:
        return None
    if ri == 0:
        return (i - 1) % 3 if t == 1 else (i + 1) % 3
    return (i + 1) % 3 if t == 1 else (i - 1) % 3


def analyse(x, ch):
    x = list(x)
    q = [tuple(lw.local(x[14 * i:14 * i + 7], x[14 * i + 7:14 * i + 14], ch, i))
         for i in range(3)]
    T, r = tuple(x[42:45]), tuple(x[45:48])
    donor = [donor_of(i, T, r) for i in range(3)]
    injection = [0 if d is None else q[d][q[d][0] % 7] for d in donor]
    copy = [d is not None and q[i][0] == 0 for i, d in enumerate(donor)]
    noncopy = [(r[i] + q[i][0] + q[i][7]) % 3 for i in range(3)]
    return dict(q=q, T=T, r=r, donor=donor, injection=injection, copy=copy,
                noncopy=noncopy)


def step_pair(x, ch):
    a = tuple(st.flat(st.candidate_step(st.unpack(tuple(x)), ch)))
    b = tuple(st.flat(st.reference_step(st.unpack(tuple(x)), ch)))
    return a, b


def load_states():
    states, dec_bytes, hasher = {}, 0, hashlib.sha256()
    with gzip.open(STATES, "rt", encoding="utf-8") as f:  # reading to EOF checks CRC/ISIZE
        for line in f:
            dec_bytes += len(line.encode("utf-8"))
            hasher.update(line.encode("utf-8"))
            t, ns = json.loads(line)
            if LOAD_LO <= t <= LOAD_HI:
                u1 = next((n for n in ns if n[0] == 1), None)
                if u1 is not None:
                    states[t] = list(u1[3][:48])
    return states, dec_bytes, hasher.hexdigest()


def stream_identity(dec_bytes, dec_sha):
    summ = json.loads(SUMMARY.read_text(encoding="utf-8"))
    pref = PREFIX.read_text(encoding="utf-8")
    return {
        "states_file": str(STATES.relative_to(ROOT)),
        "compressed_bytes": STATES.stat().st_size,
        "decoded_bytes": dec_bytes,
        "decoded_sha256": dec_sha,
        "gzip_crc_isize_ok": True,   # gzip.open read to EOF validated trailer
        "prefix_file": str(PREFIX.relative_to(ROOT)),
        "prefix_scalars": len(pref),
        "prefix_sha256": hashlib.sha256(pref.encode("utf-8")).hexdigest(),
        "prefix_sha_matches_a": hashlib.sha256(pref.encode("utf-8")).hexdigest() == PREFIX_SHA,
        "profile": summ["entry"]["profile"],
        "input_law": summ["entry"]["input_law"],
        "base_attempts": summ["attempts"],
        "base_states_hash": summ["states_hash"],
        "base_events_hash": summ["events_hash"],
        "note": "Original archive-package identity stays OPEN; not rebuilt here.",
    }


def event_slice(ev, ticks):
    """All recorded write channels touching UID1 at the witness ticks."""
    ticks = set(ticks)
    out = {"ticks": sorted(ticks)}
    sw = [e for e in ev["selfwrites_all"] if e["tick"] in ticks and e["writer"] == 1]
    gw = [e for e in ev["generic_writes"] if e["tick"] in ticks and e["uid"] == 1]
    pv = [e for e in ev["provenance"] if e["tick"] in ticks and (e["writer"] == 1 or e["recipient"] == 1)]
    cc = [e for e in ev["copy_checks"] if e["tick"] in ticks]
    se = [e for e in ev["soft_events"] if e["tick"] in ticks and e["uid"] == 1]
    out["selfwrites_content"] = [e for e in sw if e["ptr"] < 48]
    out["selfwrites_program"] = [e for e in sw if e["ptr"] >= 48]
    out["generic_writes_content"] = [e for e in gw if e["address"] < 48]
    out["generic_writes_program"] = [e for e in gw if e["address"] >= 48]
    out["provenance_to_or_from_uid1"] = [e for e in pv if e["ptr"] < 48]  # content-region only
    out["copy_checks"] = cc
    out["soft_events_uid1"] = se
    out["any_content_region_write_recorded"] = bool(
        out["selfwrites_content"] or out["generic_writes_content"] or out["provenance_to_or_from_uid1"])
    out["boundary"] = ("Endpoint 48 equality does not by itself certify absence of within-tick "
                       "instantaneous/same-value writes; this lists only what the sealed event "
                       "channels actually recorded on these ticks.")
    return out


def scan(states, tape):
    order_mismatch, sealed_mismatch = [], []
    funnel = dict(n_copies=0, fail_sealed_copy=0, fail_donor_old_role=0,
                  fail_donor_persist=0, fail_i_new_route=0, fail_tick_crosscheck=0,
                  passed=0)
    witnesses = []
    active_donor = []   # donor copy events whose source zone IS actively processing at t
    sealed_copy_failures = []  # copies whose sealed end did not carry r_i^+ = r_d
    for t in range(T0, T1 + 1):
        x, ch, end = states[t - 1], tape[t], states[t]
        a, b = step_pair(x, ch)
        if a != b:
            order_mismatch.append(t)
        pure_t = tuple(a) == tuple(end)
        if not pure_t:
            sealed_mismatch.append(t)
        A = analyse(x, ch)
        r_out = tuple(end[45:48])
        for i in range(3):
            d = A["donor"][i]
            if d is None or not A["copy"][i] or A["r"][d] == A["r"][i]:
                continue
            funnel["n_copies"] += 1
            # A. sealed end carries r_i^+ = r_d
            if r_out[i] != A["r"][d]:
                funnel["fail_sealed_copy"] += 1
                sealed_copy_failures.append(dict(t=t, i=i, d=d, r_d=A["r"][d],
                                                 sealed_r_i=r_out[i]))
                continue
            # B. donor old processing role at t
            e = A["donor"][d]
            if e is None or A["injection"][d] == 0:
                funnel["fail_donor_old_role"] += 1
                continue
            # t+1 analysis on the real next entry
            x2, ch2, end2 = states[t], tape[t + 1], states[t + 1]
            B = analyse(x2, ch2)
            active_donor.append(dict(
                t=t, i=i, d=d, e=e, g_d_t=A["injection"][d], copy_value=A["r"][d],
                t1_donor_d=B["donor"][d], t1_g_d=B["injection"][d],
                t1_donor_i=B["donor"][i], t1_g_i=B["injection"][i],
                t1_entry_r_i=B["r"][i],
                donor_persists=(B["donor"][d] == e and B["injection"][d] != 0),
                i_new_active_route=(B["donor"][i] is not None
                                    and B["donor"][i] != d and B["injection"][i] != 0)))
            # C. donor persists same e with nonzero injection
            if B["donor"][d] != e or B["injection"][d] == 0:
                funnel["fail_donor_persist"] += 1
                continue
            # D. i new active routing, different non-empty donor, nonzero injection
            if B["donor"][i] is None or B["donor"][i] == d or B["injection"][i] == 0:
                funnel["fail_i_new_route"] += 1
                continue
            # i real entry rule == copy output (sealed state@t r_i)
            if B["r"][i] != A["r"][d]:
                funnel["fail_sealed_copy"] += 1
                continue
            # two-tick cross-check vs sealed end, both independent orderings
            a2, b2 = step_pair(x2, ch2)
            if not (pure_t and tuple(a2) == tuple(end2) and tuple(b2) == tuple(end2)):
                funnel["fail_tick_crosscheck"] += 1
                continue
            funnel["passed"] += 1
            witnesses.append(dict(t=t, i=i, d=d, e=e,
                                  A=A, B=B, r_out=list(r_out),
                                  end_t=list(end), end_t1=list(end2)))
    witnesses.sort(key=lambda w: (w["t"], w["i"], w["d"]))
    return (funnel, witnesses, active_donor, sealed_copy_failures,
            order_mismatch, sealed_mismatch)


def contrasts(W):
    t, i, d, e = W["t"], W["i"], W["d"], W["e"]
    A, B = W["A"], W["B"]
    # C1: r_d -> 2 at t collapses d's old injection and changes the copied value.
    donor_d_alt = donor_of(d, A["T"], tuple(2 if k == d else A["r"][k] for k in range(3)))
    inj_d_alt = 0 if donor_d_alt is None else A["q"][donor_d_alt][A["q"][donor_d_alt][0] % 7]
    copy_val_real = A["r"][d]
    copy_val_alt = 2  # i copies r_d -> 2
    c1 = dict(r_d=copy_val_real, donor_d_after_rd2=donor_d_alt,
              g_d_real=A["injection"][d], g_d_after_rd2=inj_d_alt,
              copy_value_real=copy_val_real, copy_value_after_rd2=copy_val_alt,
              old_injection_collapses=(A["injection"][d] != 0 and inj_d_alt == 0),
              copy_value_changes=(copy_val_alt != copy_val_real),
              note="r_d is what carries d's old nonzero injection and determines the copied value.")
    # C2: at t+1 replace i's rule by the non-copy native value from t.
    alt_ri = A["noncopy"][i]
    x2alt = list(W["end_t"])
    x2alt[45 + i] = alt_ri
    B_alt = analyse(x2alt, W["ch2"])
    c2 = dict(noncopy_value=alt_ri, copy_value=copy_val_real,
              differs_from_copy=(alt_ri != copy_val_real),
              g_i_real=B["injection"][i], g_i_after_alt=B_alt["injection"][i],
              donor_i_real=B["donor"][i], donor_i_after_alt=B_alt["donor"][i],
              i_injection_changes=(B_alt["injection"][i] != B["injection"][i]),
              note="Only i's entry rule is replaced by t's native non-copy value; "
                   "differs from the copied value and changes i's next injection.")
    return c1, c2


def main():
    tape = PREFIX.read_text(encoding="utf-8")
    assert len(tape) == 68488
    states, dec_bytes, dec_sha = load_states()
    assert min(states) <= 2245 and max(states) >= 3339, "window not fully loaded"
    (funnel, witnesses, active_donor, sealed_copy_failures,
     order_mis, sealed_mis) = scan(states, tape)

    result = {
        "task": "§65 NATIVE-RULE-RELAY pure state-law scan (no Pool, no machine step)",
        "window": {"t0": T0, "t1": T1, "uid": 1,
                   "context": "UID1 birth tick 2245; first child UID2 birth 3339 (inclusive)"},
        "stream_identity": stream_identity(dec_bytes, dec_sha),
        "order_law": {"ticks_checked": T1 - T0 + 1,
                      "candidate_vs_reference_mismatches": len(order_mis),
                      "candidate_vs_sealed_content_mismatches": len(sealed_mis),
                      "sealed_content_mismatch_ticks": sealed_mis,
                      "note": "On mismatch ticks the machine wrote the content region beyond the "
                              "pure state law; a valid witness additionally requires BOTH its "
                              "ticks to be pure (state-law == sealed end)."},
        "funnel": funnel,
        "active_donor_near_misses": active_donor,
        "sealed_copy_failures": sealed_copy_failures,
        "verdict": "READY_FOR_A" if witnesses else "NOT_IDENTIFIABLE",
        "n_witnesses": len(witnesses),
        "boundary": ("Pure state-law recognition on mem[0:48] of sealed UID1. Endpoint 48 equality "
                     "does not certify absence of within-tick instantaneous/same-value writes; "
                     "43 content-mismatch ticks show the machine also wrote the content region. "
                     "Local formation/consumption algebra only; not whole-machine causality."),
    }

    if witnesses:
        W = witnesses[0]
        W["ch2"] = tape[W["t"] + 1]
        c1, c2 = contrasts(W)
        W2 = dict(W); W2.pop("A", None); W2.pop("B", None)
        W2["A_actual"] = {k: list(v) if isinstance(v, tuple) else v for k, v in W["A"].items()}
        W2["B_next"] = {k: list(v) if isinstance(v, tuple) else v for k, v in W["B"].items()}
        result["first_witness"] = W2
        result["contrast_donor_rule"] = c1
        result["contrast_receiver_consumption"] = c2
        with gzip.open(EVENTS, "rt", encoding="utf-8") as f:
            ev = json.load(f)
        result["event_slice"] = event_slice(ev, [W["t"], W["t"] + 1])
        result["other_witness_keys"] = [[w["t"], w["i"], w["d"]] for w in witnesses[:20]]

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: result[k] for k in
                      ("verdict", "n_witnesses", "funnel", "order_law") if k in result},
                     indent=1, ensure_ascii=False))
    print("EVIDENCE ->", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
