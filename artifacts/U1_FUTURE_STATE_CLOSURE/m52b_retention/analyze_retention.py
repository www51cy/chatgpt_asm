#!/usr/bin/env python3
"""M52B-RETENTION read-only ledger analysis (no engine import, no machine run).

Scope: the existing natural *none* arm of the archived M52B package,
`shuffle51042_none_0`, ticks 64288..68487. We only READ the archived ledgers
(`*_states.jsonl.gz`, `*_events.json.gz`, the `_0.json` summary). We never
instantiate BootstrapPool, never `step()`, never restore or re-run the engine.

Question (HANDOFF §59): does UID6 actually consume the inherited effective OLD
role from UID5, while a distinguishable NEW role formed inside UID6 also
participates in UID7 production -- and is the OLD role still independently
consumed then? (CEG2 same-address-replacement counterexample turned into a test.)

Outputs:
  * stdout: a DIRECT-evidence table + verdict JSON
  * evidence/retention_facts.json: the computed extract (rerunnable, compact)

Usage:
  python3 analyze_retention.py --newruns /tmp/asm_sync/x/ASM_RC16_.../newruns
  python3 analyze_retention.py --evidence evidence/none0_summary.json   # summary only
"""
from __future__ import annotations
import argparse, gzip, hashlib, json, sys
from collections import Counter, defaultdict
from pathlib import Path

LABEL = "shuffle51042_none_0"
HEREDIR = Path(__file__).resolve().parent

# Solver facts (read from asm_core/_bootstrap/*.py; NOT executed here):
#   mem[0:48]  : evolved state (3 x 14-trit sections, T=mem[42:45], rule=mem[45:48])
#   mem[48:92] : 44-trit program = 11 instructions x 4 trits
#   decode_code(c) = (3*c0+c1, 3*c2+c3) = (op, arg)
def decode_instr(t):  # t: 4 trits
    return (3 * t[0] + t[1], 3 * t[2] + t[3])

def program(trits92):  # returns list of 11 (op,arg)
    return [decode_instr(trits92[48 + 4 * pc: 52 + 4 * pc]) for pc in range(11)]

# Executed instruction set is derived from the ledgers (trace = non-control ops,
# flow_events = NEXT(3)/JUMP(8)); see `executed_pcs` below. For this package the
# observable control flow visits pc {0,1,2,3,4,5,10}; pc {6,7,8,9} are dead slots.
DEAD_PC_FALLBACK = {6, 7, 8, 9}


def sha_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def decompress_sha(path: Path) -> str:
    return hashlib.sha256(gzip.open(path, "rb").read()).hexdigest()


def load_summary(newruns: Path) -> dict:
    return json.loads((newruns / f"{LABEL}.json").read_text())


def load_events(newruns: Path) -> dict:
    return json.load(gzip.open(newruns / f"{LABEL}_events.json.gz", "rt"))


def load_states_at(newruns: Path, ticks) -> dict:
    want = set(ticks)
    out = {}
    with gzip.open(newruns / f"{LABEL}_states.jsonl.gz", "rt") as f:
        for line in f:
            s = json.loads(line)
            if s[0] in want:
                out[s[0]] = {n[0]: n for n in s[1]}
                if len(out) == len(want):
                    break
    return out


def analyze(newruns: Path) -> dict:
    summ = load_summary(newruns)
    events = load_events(newruns)
    births = summ["births"]
    assert len(births) == 2, "expected two births (UID5->6, UID6->7)"
    b_uid6, b_uid7 = births[0], births[1]
    assert b_uid6[0] == "BIRTH" and b_uid6[2] == 5 and b_uid6[3] == 6, b_uid6
    assert b_uid7[0] == "BIRTH" and b_uid7[2] == 6 and b_uid7[3] == 7, b_uid7
    p5_ckpt = summ["prefix_nodes"][0][3]           # UID5 full 92-mem @ cut 64288
    p6_birth = tuple(b_uid6[5])                     # UID6 program at seal
    p7_birth = tuple(b_uid7[5])                     # UID7 program at seal

    # --- executed instruction set (authoritative: trace + flow_events) ---
    trace, flow = events["trace"], events["flow_events"]
    exec_pcs_uid6 = sorted({e["pc"] for e in trace if e["uid"] == 6} |
                           {e["pc"] for e in flow if e["uid"] == 6})
    dead_pcs = sorted(set(range(11)) - set(exec_pcs_uid6))
    dead_addrs = {48 + 4 * pc + k for pc in dead_pcs for k in range(4)}

    # --- per-address program table across the two birth boundaries ---
    table = []
    for i in range(44):
        a = 48 + i
        v5, v6, v7 = p5_ckpt[a], p6_birth[i], p7_birth[i]
        pc = i // 4
        table.append(dict(addr=a, pc=pc, executed=(pc in exec_pcs_uid6),
                          uid5_ckpt=v5, uid6_birth=v6, uid7_birth=v7,
                          diff_5_6=(v5 != v6), diff_6_7=(v6 != v7),
                          conserved=(v5 == v6 == v7)))
    executed_conserved = all(r["conserved"] for r in table if r["executed"])
    all_diffs = [r["addr"] for r in table if r["diff_5_6"] or r["diff_6_7"]]
    diffs_in_dead = all(a in dead_addrs for a in all_diffs)

    # --- program-region material flow (DIRECT: provenance / copy_checks) ---
    prov = events["provenance"]
    cc = events["copy_checks"]
    rec6 = [e for e in prov if e["recipient"] == 6]
    rec7 = [e for e in prov if e["recipient"] == 7]
    cc7 = [e for e in cc if e["recipient"] == 7]
    rec7_ptrs = sorted({e["ptr"] for e in rec7})
    rec7_all_prog = rec7_ptrs == list(range(48, 92))
    rec7_actual_read_all = all(e["actual_read"] for e in cc7) and len(cc7) == len(rec7)
    # NOTE: 'changed' in provenance = (target slot before != written value); for a
    # fresh child the before is None, so 'changed' counts first-fills, NOT mutations.
    rec6_changed = [(e["tick"], e["ptr"], e["old"], e["new"]) for e in rec6 if e["changed"]]
    rec7_changed_n = sum(1 for e in rec7 if e["changed"])

    # --- gate self-writes (DIRECT: generic_writes, target = own mem) ---
    gw = events["generic_writes"]
    exec_slot_addrs = {48 + 4 * pc + k for pc in exec_pcs_uid6 for k in range(4)}
    uid6_exec_gate = [e for e in gw if e["uid"] == 6 and e["address"] in exec_slot_addrs]
    uid6_exec_gate_changed = sum(e["changed"] for e in uid6_exec_gate)
    uid6_prog_gate_changed_addrs = sorted({e["address"] for e in gw
                                           if e["uid"] == 6 and e["address"] >= 48 and e["changed"]})

    # --- ground-truth state boundary (DIRECT: archived per-tick states) ---
    # State-region child writes are NOT in provenance/copy_checks (ptr>=48 only),
    # so we can only compare endpoint genomes via the archived states file.
    st = load_states_at(newruns, [64701, 64702, 68243, 68244])
    b_uid6_state = st[64702][6][3][:48]
    b_uid7_state = st[68244][7][3][:48]
    uid6_pre_seal = st[68243][6][3]
    state_write_logged = any(e["ptr"] < 48 for e in prov) or any(e["ptr"] < 48 for e in cc)
    state_gap = not state_write_logged  # True => state transfer is a black box

    # --- verdict ---
    old_role_consumed_direct = executed_conserved and rec7_actual_read_all and rec7_all_prog
    # A functional NEW role would require either (a) an executed-slot birth diff, or
    # (b) UID6 changing an executed-slot instruction via the gate during its life.
    new_role = (not executed_conserved) or (uid6_exec_gate_changed > 0)
    if not new_role and diffs_in_dead and state_gap:
        verdict = "NOT_IDENTIFIABLE"
        reason = ("executed copy-machine perfectly conserved; all program variation in "
                  "non-executed slots (dead code); no executed-slot change; state/selector "
                  "child-transfer not logged -> no separable functional old/new role")
    elif new_role:
        verdict = "CANDIDATE"
        reason = "executed-slot program change observed"
    else:
        verdict = "NOT_IDENTIFIABLE"
        reason = "no functional new role"

    four_arm = "NONE" if verdict == "NOT_IDENTIFIABLE" else "PROPOSE"

    return dict(
        label=LABEL,
        identity=dict(
            states_hash=summ["states_hash"], events_hash=summ["events_hash"],
            states_hash_file=decompress_sha(newruns / f"{LABEL}_states.jsonl.gz"),
            events_hash_file=decompress_sha(newruns / f"{LABEL}_events.json.gz"),
            gz_states_sha=sha_file(newruns / f"{LABEL}_states.jsonl.gz"),
            gz_events_sha=sha_file(newruns / f"{LABEL}_events.json.gz"),
            cut=64288, H=4200, capacity=3, ttl=40000, input_law="widened",
            profile="historical-bootstrap-path-b", source_pin="510d1520f"),
        births=[dict(tick=b[1], parent=b[2], child=b[3], gen=b[4]) for b in births],
        executed_pcs_uid6=exec_pcs_uid6, dead_pcs=dead_pcs,
        program_table=table,
        executed_conserved=executed_conserved,
        all_diffs=all_diffs, diffs_all_in_dead=diffs_in_dead,
        program_flow=dict(
            rec6_writes=len(rec6), rec6_distinct_ptrs=len({e["ptr"] for e in rec6}),
            rec6_changed=rec6_changed,
            rec7_writes=len(rec7), rec7_distinct_ptrs=rec7_ptrs,
            rec7_covers_all_program_addrs=rec7_all_prog,
            rec7_actual_read_all=rec7_actual_read_all,
            rec7_changed_first_fill=rec7_changed_n,
            changed_semantics="first-fill into empty/!= slot; not a mutation"),
        gate_selfwrites=dict(
            uid6_exec_slot_writes=len(uid6_exec_gate),
            uid6_exec_slot_changed=uid6_exec_gate_changed,
            uid6_prog_changed_addrs=uid6_prog_gate_changed_addrs,
            uid6_prog_changed_all_dead=all(a in dead_addrs for a in uid6_prog_gate_changed_addrs)),
        state_boundary=dict(
            state_write_logged=state_write_logged,
            state_transfer_is_black_box=state_gap,
            uid7_birth_state=b_uid7_state,
            uid6_state_68243=uid6_pre_seal[:48],
            _note="child state-region writes are NOT recorded (provenance/copy_checks log ptr>=48 only);"
                  " birth events record program only; endpoint states show UID7 state != UID6 state"),
        verdict=dict(old_role_consumed_direct=old_role_consumed_direct,
                     new_functional_role=new_role,
                     result=verdict, reason=reason, four_arm=four_arm),
    )


def print_table(f):
    print("\n## DIRECT evidence table (original key reference | actual consumer | formation timing)\n")
    print("| program trit | pc | executed | UID5@64288 | UID6 birth | UID7 birth | role |")
    print("|---|---|---|---|---|---|---|")
    for r in f["program_table"]:
        role = "OLD (conserved)" if r["conserved"] else ("dead-slot drift" if not r["executed"] else "CHANGED-EXECUTED")
        print(f"| {r['addr']} | {r['pc']} | {'Y' if r['executed'] else '.'} | "
              f"{r['uid5_ckpt']} | {r['uid6_birth']} | {r['uid7_birth']} | {role} |")
    print("\n### material flow (DIRECT)")
    pf = f["program_flow"]
    print(f"- UID5->UID6 program writes: {pf['rec6_writes']} (distinct ptrs {pf['rec6_distinct_ptrs']}); "
          f"'changed'={pf['rec6_changed']} = {pf['changed_semantics']}")
    print(f"- UID6->UID7 program writes: {pf['rec7_writes']} over all 44 program addrs="
          f"{pf['rec7_covers_all_program_addrs']}; copy_checks actual_read_all={pf['rec7_actual_read_all']}")
    g = f["gate_selfwrites"]
    print(f"- UID6 gate self-writes on EXECUTED slots: {g['uid6_exec_slot_writes']} (changed={g['uid6_exec_slot_changed']})")
    print(f"- UID6 changed gate writes land at {g['uid6_prog_changed_addrs']} (all dead slots={g['uid6_prog_changed_all_dead']})")
    sb = f["state_boundary"]
    print(f"- state-region child transfer logged? {sb['state_write_logged']} (black box={sb['state_transfer_is_black_box']})")
    print("\n### verdict")
    print(json.dumps(f["verdict"], indent=2))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--newruns", help="path to the M52B `newruns/` dir (full ledgers)")
    ap.add_argument("--evidence", help="fallback: a copied _0.json summary (identity only)")
    ap.add_argument("--out", default=str(HEREDIR / "evidence" / "retention_facts.json"))
    a = ap.parse_args(argv)
    if not a.newruns:
        if a.evidence:
            s = json.loads(Path(a.evidence).read_text())
            print(json.dumps(dict(label=LABEL, states_hash=s["states_hash"],
                                  events_hash=s["events_hash"],
                                  births=[dict(tick=b[1], parent=b[2], child=b[3], gen=b[4])
                                          for b in s["births"]]), indent=2))
            print("\n(full verdict needs --newruns <dir> with the archived ledgers)")
            return
        sys.exit("need --newruns <dir> with the archived ledgers to recompute facts")
    nr = Path(a.newruns)
    facts = analyze(nr)
    # identity self-check
    assert facts["identity"]["states_hash"] == facts["identity"]["states_hash_file"], "states_hash mismatch"
    assert facts["identity"]["events_hash"] == facts["identity"]["events_hash_file"], "events_hash mismatch"
    Path(a.out).write_text(json.dumps(facts, indent=1, ensure_ascii=False))
    print_table(facts)
    print(f"\nwrote {a.out}")


if __name__ == "__main__":
    main()
