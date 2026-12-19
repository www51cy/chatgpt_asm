#!/usr/bin/env python3
"""RM-01: does input-perturbation damage collapse onto committed progress C?

Pure ``BootstrapPool`` (no subclass, no pointer advance, no protection), widened
input law, one legal content seed and its known deep transaction:
  prefix "丙"*2000 then the passing text "你好，世界！ABC😀".
The deepest verified transaction is uid3 -> uid4: alloc 20293, birth 56894.

For a chosen onset tick t0 we replace the tape window [t0, t0+L) with a short
sequence drawn from an alphabet that shares no character with the ambient text,
so every injection is a genuine change.  We sweep t0 across the whole
construction window and record:
  * C0 = verified committed program cells of the child at t0 (from the control);
  * survival = child uid4 born with 44/44 same-address verified transfer;
  * if it was born short, its coverage; the global verified depth.

Law test: survival should collapse onto C0 across alphabets and lengths if the
governing variable is committed progress and not character identity.

Run: cd urd_lab/asm && python3 -m asm_core.tests.run_input_phase_law
"""
from __future__ import annotations

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from asm_core import BootstrapPool

LATIN = "021200211200222202210201111101000121220222101102"
TEXT = "你好，世界！ABC😀"
FRESH = "山川异域，风月同天。λ7🌙"
PREFIX_CHAR = "丙"
PREFIX = 2000
BUDGET = 160000
CAPACITY = 3
TTL = 40000
REF_PARENT, REF_CHILD = 3, 4

ALPHABETS = {"AB": "甲乙", "CD": "山河"}

# onsets: long zero-commit stretch + the commit ramp (C: 0 -> 44)
ZERO_ONSETS = [20500, 24000, 28000, 32000, 36000, 40000, 44000, 48000, 51000, 52500]
RAMP_ONSETS = [53000, 53500, 54000, 54500, 55000, 55500, 56000, 56500, 56850]
SUB_ONSETS = [24000, 40000, 54000, 55500, 56500]  # for lengths 2-3


def repeat(text: str, count: int) -> str:
    return (text * ((count + len(text) - 1) // len(text)))[:count]


def base_tape(passing: str = TEXT) -> str:
    return PREFIX_CHAR * PREFIX + repeat(passing, BUDGET - PREFIX)


def committed_profile(pool, upto: int) -> dict:
    """Tick -> committed verified program cells of uid4 written by uid3."""
    writes = {}
    for w in pool.provenance:
        if w["recipient"] == REF_CHILD and w["writer"] == REF_PARENT:
            writes[w["ptr"]] = w
    checks = {(c["ptr"], c["tick"]): c for c in pool.copy_checks
              if c["recipient"] == REF_CHILD and c["writer"] == REF_PARENT}
    best = {}
    for p in range(48, 92):
        w = writes.get(p)
        if not w:
            continue
        c = checks.get((p, w["tick"]))
        if c and c["actual_read"] and w["new"] is not None:
            best[p] = w["tick"]
    profile = {}
    for t in range(0, upto + 1, 100):
        profile[t] = sum(1 for tick in best.values() if tick < t)
    return profile


def run_control() -> tuple:
    tape = base_tape()
    pool = BootstrapPool(LATIN, input_tape=tape, budget=len(tape),
                         capacity=CAPACITY, ttl=TTL, input_law="widened")
    last = -1
    for last in range(len(tape)):
        pool.step(last)
        if not any(n.live for n in pool.nodes.values()):
            break
    alloc = next(e[1] for e in pool.events if e[0] == "ALLOC" and e[3] == REF_CHILD)
    birth = next((e for e in pool.events if e[0] == "BIRTH" and e[3] == REF_CHILD), None)
    profile = committed_profile(pool, birth[1] if birth else last)
    return dict(alloc=alloc, birth=birth, last=last,
                profile=profile, events=pool.events)


def analyze(pool, t_birth):
    events = pool.events
    births = [e for e in events if e[0] == "BIRTH"]
    ref = next((e for e in births if e[3] == REF_CHILD), None)
    coverage = None
    if ref:
        _, t, parent, uid, gen, program = ref
        writes = {w["ptr"]: w for w in pool.provenance
                  if w["recipient"] == uid and w["tick"] < t}
        checks = {(c["ptr"], c["tick"]): c for c in pool.copy_checks
                  if c["recipient"] == uid and c["tick"] < t}
        coverage = sum(
            p in writes and (p, writes[p]["tick"]) in checks
            and checks[(p, writes[p]["tick"])]["writer"] == writes[p]["writer"] == parent
            and checks[(p, writes[p]["tick"])]["actual_read"]
            and writes[p]["new"] == program[p - 48]
            for p in range(48, 92))
    depths = {0: 0}
    rows = []
    for e in births:
        _, t, parent, uid, gen, program = e
        writes = {w["ptr"]: w for w in pool.provenance
                  if w["recipient"] == uid and w["tick"] < t}
        checks = {(c["ptr"], c["tick"]): c for c in pool.copy_checks
                  if c["recipient"] == uid and c["tick"] < t}
        cov = sum(
            p in writes and (p, writes[p]["tick"]) in checks
            and checks[(p, writes[p]["tick"])]["writer"] == writes[p]["writer"] == parent
            and checks[(p, writes[p]["tick"])]["actual_read"]
            and writes[p]["new"] == program[p - 48]
            for p in range(48, 92))
        if cov == 44 and parent in depths:
            depths[uid] = depths[parent] + 1
        rows.append(dict(tick=t, parent=parent, child=uid, coverage=cov,
                         verified_depth=depths.get(uid)))
    return dict(ref_birth=ref[1] if ref else None, ref_coverage=coverage,
                max_verified_depth=max(depths.values()),
                births=rows)


def run_arm(job: dict) -> dict:
    tape = job["tape"]
    pool = BootstrapPool(job["seed"], input_tape=tape, budget=len(tape),
                         capacity=CAPACITY, ttl=TTL, input_law="widened")
    last = -1
    for last in range(len(tape)):
        pool.step(last)
        if not any(n.live for n in pool.nodes.values()):
            break
    out = analyze(pool, job.get("t_birth"))
    out.update(name=job["name"], t0=job.get("t0"), length=job.get("length"),
               sequence=job.get("sequence"), alphabet=job.get("alphabet"),
               C0=job.get("C0"), last_tick=last)
    return out


def perturbed_tape(t0: int, seq: str, passing: str = TEXT, prefix: int = PREFIX) -> str:
    tape = PREFIX_CHAR * prefix + repeat(passing, BUDGET - prefix)
    return tape[:t0] + seq + tape[t0 + len(seq):]


def main() -> int:
    root = Path(__file__).resolve().parent
    control = run_control()
    t_alloc, t_birth = control["alloc"], control["birth"][1]
    profile = control["profile"]

    def c0_at(t):
        key = min(profile, key=lambda k: abs(k - t))
        return profile[key]

    jobs = []
    # length-1, both characters of both alphabets, all onsets
    for t0 in ZERO_ONSETS + RAMP_ONSETS:
        for aname, alpha in ALPHABETS.items():
            for ch in alpha:
                seq = ch
                jobs.append(dict(name=f"L1:{aname}:{seq}@{t0}", t0=t0, length=1,
                                 sequence=seq, alphabet=aname, C0=c0_at(t0),
                                 t_birth=t_birth, seed=LATIN,
                                 tape=perturbed_tape(t0, seq)))
    # lengths 2-3 at a subset, two sequences per alphabet
    for t0 in SUB_ONSETS:
        for aname, alpha in ALPHABETS.items():
            for seq in (alpha[0] + alpha[1], alpha[0] + alpha[0],
                        alpha[0] + alpha[1] + alpha[0], alpha[0] + alpha[0] + alpha[1]):
                length = len(seq)
                jobs.append(dict(name=f"L{length}:{aname}:{seq}@{t0}", t0=t0,
                                 length=length, sequence=seq, alphabet=aname,
                                 C0=c0_at(t0), t_birth=t_birth, seed=LATIN,
                                 tape=perturbed_tape(t0, seq)))
    # continuous-input readout arms (whole-session variants)
    readouts = [
        dict(name="readout:main", t0=PREFIX, length=1, sequence="<text>",
             alphabet="-", C0=None, t_birth=t_birth, seed=LATIN, tape=base_tape()),
        dict(name="readout:fresh", t0=PREFIX, length=1, sequence="<fresh>",
             alphabet="-", C0=None, t_birth=None, seed=LATIN,
             tape=PREFIX_CHAR * PREFIX + repeat(FRESH, BUDGET - PREFIX)),
        dict(name="readout:warm1500", t0=1500, length=1, sequence="<text>",
             alphabet="-", C0=None, t_birth=None, seed=LATIN,
             tape=PREFIX_CHAR * 1500 + repeat(TEXT, BUDGET - 1500)),
    ]

    with ProcessPoolExecutor(max_workers=10) as ex:
        sweep = list(ex.map(run_arm, jobs))
        cont = list(ex.map(run_arm, readouts))

    # summary: survival vs C0
    def bucket(c):
        return "C=0" if c == 0 else ("C<=10" if c <= 10 else
                                     ("C<=25" if c <= 25 else ("C<=40" if c <= 40 else "C=44")))

    table = {}
    for row in sweep:
        b = bucket(row["C0"])
        surv = row["ref_coverage"] == 44
        table.setdefault(b, dict(total=0, survived=0, covs=[]))
        table[b]["total"] += 1
        table[b]["survived"] += int(surv)
        table[b]["covs"].append(row["ref_coverage"])

    print(f"reference transaction uid{REF_PARENT}->uid{REF_CHILD}: alloc={t_alloc} birth={t_birth}")
    print(f"{'C0 bucket':10s} {'n':>3s} {'survived':>8s}")
    for b in ("C=0", "C<=10", "C<=25", "C<=40", "C=44"):
        if b in table:
            print(f"{b:10s} {table[b]['total']:>3d} {table[b]['survived']:>8d}")
    print("\nper-arm:")
    for row in sorted(sweep, key=lambda r: (r["C0"], r["name"])):
        print(f"{row['name']:22s} C0={row['C0']:>2} cov={row['ref_coverage']} "
              f"birth={row['ref_birth']} depth={row['max_verified_depth']}")
    print("\nreadouts:")
    for row in cont:
        print(f"{row['name']:16s} depth={row['max_verified_depth']} "
              f"ref_cov={row['ref_coverage']} last={row['last_tick']}")

    (root / "input_phase_law_result.json").write_text(
        json.dumps(dict(control=dict(alloc=t_alloc, birth=t_birth,
                                     last=control["last"],
                                     profile={str(k): v for k, v in profile.items()}),
                        rules=dict(seed=LATIN, prefix=PREFIX, prefix_char=PREFIX_CHAR,
                                   budget=BUDGET, capacity=CAPACITY, ttl=TTL,
                                   alphabets=ALPHABETS, ref=[REF_PARENT, REF_CHILD]),
                        arms=sweep, readouts=cont, summary=table),
                   ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
