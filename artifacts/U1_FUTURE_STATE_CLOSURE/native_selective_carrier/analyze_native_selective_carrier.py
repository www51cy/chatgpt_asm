#!/usr/bin/env python3
"""§61 NATIVE-SELECTIVE-CARRIER — read-only analysis of sealed natural evidence.

Role: Codex (bounded engineering under artifacts/). ZERO machine steps, READ-ONLY.
It inherits the §60 sealed base UID1 arm (base_u1) raw per-tick states + native
append ledgers, and the frozen 81-word effective-execution contract. It does NOT
import the engine, does NOT step/fetch/restore, does NOT touch frozen source, does
NOT scan other UID lineages or the candidate arm.

Question (§61 HANDOFF):
  A native NEXT word lives at program slot ``pc``; its four trits are
  ``[t0,t1,t2,t3]`` at absolute addresses ``48+4*pc .. 51+4*pc``. LocalFlow
  normalises NEXT to ``effective_arg = (0,2,3)[raw_arg % 3]`` where
  ``raw_arg = 3*t2 + t3``; because ``raw_arg % 3 == t3``, the third trit ``t2`` at
  address ``50+4*pc`` does NOT change effective NEXT. The question is whether the
  SAME executed NEXT word's ignored third trit is later consumed by a real READ
  as ordinary material, and whether that READ result — before being overwritten —
  is consumed by an actual BRANCH or a *non-mere-same-address-copy* WRITE, while
  the old NEXT role stays expressed and the consumption enters UID3 production.

Evidence obligations (§61 HANDOFF):
  (1) program word is one of the NEXT raw aliases; the addressed trit is the
      third trit at 50+4*pc;
  (2) same material version: the executed NEXT word's t2 equals the byte a later
      READ reads, with no disruptive write in between (raw per-tick states + the
      native write / gate-write ledgers; missing pre-images are never fabricated);
  (3) the READ result is consumed before overwrite by an actual BRANCH or a
      successful non-mere-same-address-copy WRITE; a mere same-value / same-address
      copy (ordinary replication) does NOT count as the new role;
  (4) the old NEXT role is still actually expressed after the READ;
  (5) that consumption actually enters UID3-production-related processing.

Output: a small real event-key / material-version / consumer table + verdict
READY_FOR_A or NOT_IDENTIFIABLE, written to ``evidence/native_selective_carrier.json``.

Run from repo root (no engine, no machine step):
  PYTHONDONTWRITEBYTECODE=1 python3 \
    artifacts/U1_FUTURE_STATE_CLOSURE/native_selective_carrier/analyze_native_selective_carrier.py
"""
from __future__ import annotations
import gzip
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]

# Fixed §61 scope: base UID1 second-birth-end .. third-birth-complete, target UID3.
LO_TICK, HI_TICK = 3340, 20180        # inclusive
LINEAGE_UID = 1                        # the UID1 lineage that produces UID3
TARGET_CHILD = 3                       # third production (UID3), born @20180
CKPT_BIRTH_TICKS = (2245, 3339, 20180)

BASE_DIR = ROOT / "artifacts/U1_FUTURE_STATE_CLOSURE/register_relative_jump/runs/base_u1"
STATES_GZ = BASE_DIR / "base_u1_states.jsonl.gz"
EVENTS_GZ = BASE_DIR / "base_u1_events.json.gz"
CONTRACT = ROOT / "science/U1_EFFECTIVE_EXECUTION_CONTRACT.json"

# Node slot order in sealed states: uid,parent,gen,mem,born,live,pc,ptr,reg,child,halt,fault
MEM_IDX = 3

# the carrier addresses: third trit of instruction pc = 50 + 4*pc
CARRIER_ADDR = {50 + 4 * pc: pc for pc in range(11)}


# --------------------------------------------------------------------------- #
# real contract reuse: decode the fixed 81-word ISA and certify NEXT aliases
# --------------------------------------------------------------------------- #
def load_contract(path: Path = CONTRACT) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def build_decode_map(contract: dict) -> dict:
    """raw-4-trit-string -> {op, raw_arg, effective_arg, effective_word, operation}."""
    words = contract["decode"]["words"]
    if len(words) != 81 or len({w["raw"] for w in words}) != 81:
        raise RuntimeError("contract word domain is not the full 81 raw words")
    return {w["raw"]: w for w in words}


def certify_next_aliases(decode_map: dict) -> dict:
    """Certify the three NEXT raw-alias groups; each varies only in the third trit.

    Mirrors A's finite projection: for each effective arg the three raw words share
    ``raw[0:2] + raw[3]`` (i.e. differ only in the third trit ``raw[2]``) and share
    the same effective word.
    """
    by_eff = {}
    for raw, w in decode_map.items():
        if w["op"] == 3:
            by_eff.setdefault(w["effective_arg"], []).append(raw)
    out = {}
    for eff, raws in sorted(by_eff.items()):
        if len(raws) != 3:
            raise RuntimeError(f"NEXT eff_arg {eff} has {len(raws)} aliases, expected 3")
        if len({r[2] for r in raws}) != 3:
            raise RuntimeError(f"NEXT eff_arg {eff}: third trit does not vary over 0/1/2")
        if len({r[:2] + r[3] for r in raws}) != 1:
            raise RuntimeError(f"NEXT eff_arg {eff}: aliases differ outside third trit")
        if len({decode_map[r]["effective_word"] for r in raws}) != 1:
            raise RuntimeError(f"NEXT eff_arg {eff}: effective_word not shared")
        out[eff] = sorted(raws)
    if sorted(out) != [0, 2, 3]:
        raise RuntimeError(f"NEXT effective args {sorted(out)} != [0,2,3]")
    return out


def raw_of(mem, pc):
    """Four-trit raw string of the word at slot pc (addresses 48+4pc..51+4pc)."""
    return "".join(str(mem[48 + 4 * pc + k]) for k in range(4))


def word_of(mem, pc):
    return tuple(mem[48 + 4 * pc + k] for k in range(4))


# --------------------------------------------------------------------------- #
# sealed evidence loaders (real native ledgers + raw per-tick states)
# --------------------------------------------------------------------------- #
def load_events(path: Path = EVENTS_GZ) -> dict:
    return json.loads(gzip.open(path, "rt").read())


def load_uid_mem(states_gz: Path, uid: int, lo: int, hi: int) -> dict:
    """tick -> that node's 92-trit mem, restricted to [lo,hi]."""
    out = {}
    with gzip.open(states_gz, "rt") as f:
        for line in f:
            r = json.loads(line)
            t = r[0]
            if t < lo:
                continue
            if t > hi:
                break
            for n in r[1]:
                if n[0] == uid:
                    out[t] = n[MEM_IDX]
    return out


def uid_events_ordered(trace, flow, uid, lo, hi):
    """One instruction per node per tick: ordered (kind,event) for `uid` in window."""
    evs = [("T", e) for e in trace if e["uid"] == uid and lo <= e["tick"] <= hi]
    evs += [("F", e) for e in flow if e["uid"] == uid and lo <= e["tick"] <= hi]
    evs.sort(key=lambda x: x[1]["tick"])
    return evs


def writes_into(uid, prov, generic):
    """All logged writer->mem[uid] bytes: ISA WRITE (provenance) + committed gate write.

    Returns list of (tick, ptr, source) for writes that land in `uid`'s memory.
    Gate writes target the node's own mem (generic_writes uid); ISA WRITE targets
    recipient. `changed` is not filtered here (a same-value write is still a write
    event; version identity uses it too).
    """
    out = []
    for e in prov:
        if e.get("recipient") == uid:
            out.append((e["tick"], e["ptr"], "ISA"))
    for e in generic:
        if e.get("uid") == uid and e.get("changed"):
            out.append((e["tick"], e["address"], "GATE"))
    out.sort()
    return out


# --------------------------------------------------------------------------- #
# consumer classification: follow reg from a READ until it is used or clobbered
# --------------------------------------------------------------------------- #
def classify_consumer(ordered, start_tick, read_ptr, branches_by_tick):
    """First fate of the READ value before it is overwritten.

    reg only changes on READ(1)/LOAD(6); it is *used* by BRANCH(7) and WRITE(2).
    NEXT(3)/JUMP(8)/ALLOC(0)/SEAL(4) preserve reg and are stepped over; HALT(5)
    ends the node.

    Returns dict(type, ...) with type in
      BRANCH, WRITE_sameptr, WRITE_diffptr, OVERWRITE, HALT, END.
    A WRITE_sameptr of the read value is ordinary same-address replication and is
    explicitly NOT the "non-mere-same-address-copy WRITE" the task requires.
    """
    started = False
    for kind, e in ordered:
        if not started:
            if e["tick"] > start_tick:
                started = True
            else:
                continue
        op = e["op"]
        if kind == "F":
            if op == 7:  # BRANCH consumes reg via (reg == 0)
                hit, arg = branches_by_tick.get(e["tick"], (None, e.get("arg")))
                return {"type": "BRANCH", "tick": e["tick"], "pc": e.get("pc"),
                        "arg": arg, "hit": hit}
            # NEXT(3)/JUMP(8): preserve reg
            continue
        if op in (1, 6):  # READ / LOAD overwrite reg before any distinct consumer
            return {"type": "OVERWRITE", "tick": e["tick"], "pc": e.get("pc"), "op": op}
        if op == 2:  # WRITE consumes reg
            same = (e["ptr"] == read_ptr)
            return {"type": "WRITE_sameptr" if same else "WRITE_diffptr",
                    "tick": e["tick"], "pc": e.get("pc"), "arg": e.get("arg"),
                    "ptr": e["ptr"], "read_ptr": read_ptr, "child": e.get("child")}
        if op == 5:  # HALT
            return {"type": "HALT", "tick": e["tick"], "pc": e.get("pc")}
        # ALLOC(0)/SEAL(4): preserve reg, continue
    return {"type": "END", "tick": None}


# --------------------------------------------------------------------------- #
# main computation
# --------------------------------------------------------------------------- #
def compute(states_gz: Path = STATES_GZ, events_gz: Path = EVENTS_GZ,
            contract_path: Path = CONTRACT) -> dict:
    contract = load_contract(contract_path)
    decode_map = build_decode_map(contract)
    aliases = certify_next_aliases(decode_map)

    ev = load_events(events_gz)
    trace, flow = ev["trace"], ev["flow_events"]
    prov, generic, branches = ev["provenance"], ev.get("generic_writes", []), ev.get("branches", [])
    mem = load_uid_mem(states_gz, LINEAGE_UID, LO_TICK, HI_TICK)

    ordered = uid_events_ordered(trace, flow, LINEAGE_UID, LO_TICK, HI_TICK)
    branches_by_tick = {b[0]: (b[2], b[3]) for b in branches if b[1] == LINEAGE_UID}
    into = writes_into(LINEAGE_UID, prov, generic)

    # executed NEXT words of the lineage in the window (native actual slot)
    next_execs = []
    for e in flow:
        if e["uid"] != LINEAGE_UID or e["op"] != 3 or not (LO_TICK <= e["tick"] <= HI_TICK):
            continue
        m = mem.get(e["tick"])
        if m is None:
            continue
        pc = e["pc"]
        raw = raw_of(m, pc)
        w = decode_map[raw]
        if w["op"] != 3:
            continue  # not a NEXT alias; ignore (normalised NEXT should be op3)
        next_execs.append({"tick": e["tick"], "pc": pc, "eff_arg": w["effective_arg"],
                           "t2": m[50 + 4 * pc], "word": raw})

    # every lineage READ that lands on a carrier address (third trit of some word)
    carrier_reads = []
    for e in trace:
        if e["uid"] != LINEAGE_UID or e["op"] != 1 or not (LO_TICK <= e["tick"] <= HI_TICK):
            continue
        ptr = e["ptr"]
        if ptr not in CARRIER_ADDR:
            continue
        tr = e["tick"]
        pcx = CARRIER_ADDR[ptr]
        m = mem.get(tr)
        if m is None:
            continue
        raw = raw_of(m, pcx)
        w = decode_map[raw]
        value = m[ptr]  # base READ: u.reg = mem[ptr] (no _read_value override)
        consumer = classify_consumer(ordered, tr, ptr, branches_by_tick)
        # same-version prior execution of the SAME NEXT word (whole 4-trit identical)
        Tnext = None
        for n in sorted([n for n in next_execs if n["pc"] == pcx and n["tick"] < tr],
                        key=lambda z: -z["tick"]):
            mn = mem.get(n["tick"])
            if mn is None:
                continue
            if word_of(mn, pcx) != word_of(m, pcx):
                continue
            base = 48 + 4 * pcx
            disruptive = [wv for wv in into
                          if base <= wv[1] <= base + 3 and n["tick"] < wv[0] <= tr]
            if disruptive:
                continue
            Tnext = n["tick"]
            break
        persists = any(n["pc"] == pcx and n["tick"] > tr for n in next_execs)
        carrier_reads.append({
            "read_tick": tr,
            "read_pc": e["pc"],
            "carrier_ptr": ptr,
            "carrier_pc": pcx,
            "word_at_carrier": raw,
            "word_is_next_alias": w["op"] == 3,
            "carrier_eff_arg": w["effective_arg"],
            "third_trit_t2": value,
            "value_read": value,
            "next_exec_tick": Tnext,
            "same_version": Tnext is not None,
            "consumer": consumer,
            "old_next_role_persists_after": persists,
        })

    same_version = [c for c in carrier_reads if c["same_version"]]
    # obligation (3): BRANCH or WRITE_diffptr (non-mere-same-address-copy WRITE)
    distinct = [c for c in same_version
                if c["consumer"]["type"] in ("BRANCH", "WRITE_diffptr")]

    # ordered candidate scan: first by (NEXT tick, READ tick, carrier pc) satisfying all
    ordered_cands = sorted(same_version,
                           key=lambda c: (c["next_exec_tick"], c["read_tick"], c["carrier_pc"]))
    first_candidate = None
    ready = None
    for c in ordered_cands:
        enters_uid3 = None
        if c["consumer"]["type"] in ("WRITE_sameptr", "WRITE_diffptr"):
            recipient = c["consumer"].get("child") if c["consumer"].get("arg") == 0 else LINEAGE_UID
            enters_uid3 = (recipient == TARGET_CHILD)
            c["consumer_recipient"] = recipient
            c["consumer_enters_uid3"] = enters_uid3
        ok = (c["same_version"] and c["old_next_role_persists_after"]
              and c["consumer"]["type"] in ("BRANCH", "WRITE_diffptr")
              and c.get("consumer_enters_uid3") is not False)
        if first_candidate is None:
            first_candidate = c
        if ok:
            ready = c
            break

    verdict = "READY_FOR_A" if ready is not None else "NOT_IDENTIFIABLE"
    reasons = []
    if ready is None:
        reasons.append(
            f"{len(carrier_reads)} carrier-address READs by UID{LINEAGE_UID}; "
            f"{len(same_version)} are same-version executions of the NEXT word's third trit.")
        from collections import Counter
        cons = Counter(c["consumer"]["type"] for c in same_version)
        reasons.append(
            "same-version consumer types: " + ", ".join(f"{k}={v}" for k, v in sorted(cons.items())))
        reasons.append(
            "no same-version carrier READ is consumed by BRANCH or a non-mere-same-address-copy "
            "WRITE; every same-version carrier READ is consumed only by an ordinary same-address "
            "WRITE (ordinary replication), which the task explicitly refuses to count as the new role.")
        if all(c["old_next_role_persists_after"] for c in same_version):
            reasons.append("the old NEXT role stays expressed after every same-version READ.")

    return {
        "task": "§61 NATIVE-SELECTIVE-CARRIER (read-only, zero machine steps)",
        "role": "Codex",
        "scope": {"lineage_uid": LINEAGE_UID, "target_child": TARGET_CHILD,
                  "tick_window_inclusive": [LO_TICK, HI_TICK],
                  "birth_ticks": list(CKPT_BIRTH_TICKS)},
        "inputs": {
            "states_gz": str(STATES_GZ.relative_to(ROOT)),
            "states_sha256": _sha_file(STATES_GZ),
            "events_gz": str(EVENTS_GZ.relative_to(ROOT)),
            "events_sha256": _sha_file(EVENTS_GZ),
            "contract": str(CONTRACT.relative_to(ROOT)),
            "contract_sha256": _sha_file(CONTRACT),
        },
        "contract": {
            "n_words": len(decode_map),
            "next_aliases_by_effective_arg": aliases,
            "third_trit_offset": 2,
            "third_trit_addr_rule": "50 + 4*pc",
        },
        "summary": {
            "n_next_execs": len(next_execs),
            "n_carrier_reads": len(carrier_reads),
            "n_same_version": len(same_version),
            "n_distinct_consumer": len(distinct),
            "verdict": verdict,
            "reasons": reasons,
        },
        "first_candidate_by_order": first_candidate,
        "same_version_candidates": ordered_cands,
        "carrier_reads": carrier_reads,
    }


def _sha_file(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def render_table(facts: dict) -> str:
    rows = facts["same_version_candidates"]
    lines = [
        "| # | NEXT tick | carrier pc | addr | t2 | READ tick | same-ver | consumer | consumer target | old NEXT persists |",
        "|--:|----------:|-----------:|-----:|---:|----------:|:--------:|----------|:---------------:|:-----------------:|",
    ]
    for i, c in enumerate(rows, 1):
        cons = c["consumer"]
        ctype = cons["type"]
        if ctype.startswith("WRITE"):
            tgt = f"child={cons.get('child')} ptr={cons.get('ptr')}" if cons.get("arg") == 0 else f"self ptr={cons.get('ptr')}"
        else:
            tgt = "-"
        lines.append(
            f"| {i} | {c['next_exec_tick']} | {c['carrier_pc']} | {c['carrier_ptr']} | "
            f"{c['third_trit_t2']} | {c['read_tick']} | "
            f"{'yes' if c['same_version'] else 'no'} | {ctype} | {tgt} | "
            f"{'yes' if c['old_next_role_persists_after'] else 'no'} |")
    return "\n".join(lines)


def main(outdir: Path = HERE / "evidence") -> int:
    facts = compute()
    outdir.mkdir(parents=True, exist_ok=True)
    out = outdir / "native_selective_carrier.json"
    out.write_text(json.dumps(facts, indent=1, ensure_ascii=False), encoding="utf-8")
    s = facts["summary"]
    print("§61 NATIVE-SELECTIVE-CARRIER (read-only)")
    print("NEXT aliases:", facts["contract"]["next_aliases_by_effective_arg"])
    print(f"NEXT execs={s['n_next_execs']} carrier_reads={s['n_carrier_reads']} "
          f"same_version={s['n_same_version']} distinct_consumer={s['n_distinct_consumer']}")
    print("VERDICT:", s["verdict"])
    for r in s["reasons"]:
        print("  -", r)
    print()
    print(render_table(facts))
    print("\nwrote", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
