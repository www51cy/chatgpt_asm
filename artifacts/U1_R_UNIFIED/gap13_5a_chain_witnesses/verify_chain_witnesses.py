#!/usr/bin/env python3
"""Q-GAP13-5a preparatory fixed-archive chain witnesses.

At frozen event t, compare actual post-t state with a control that removes
t's accepted relation writes (same history=X, profile, tick, tape, cursor,
credit). Continue both arms through the same archived tokens t+1,t+2.
Find events where:
  (1) actual t+1 accepted relation structural key set differs from control;
  (2) an actual-only accepted relation r writes field/value p;
  (3) p is read by a t+2 actual offered relation and not by any control
      offered relation; also record whether p is read by actual-but-not-control
      activated/accepted relations.
Fixed archive only; no new machine/natural run; read != functional consumption.
"""
if not __debug__:
    raise RuntimeError("acceptance requires enabled assertions; do not use -O")
import collections
import csv
import gzip
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
sys.path.insert(0, str(ROOT / "bases/U1-R/tests"))
from u1r import state as st, transition as tr  # noqa: E402
from u1r.observe import observe_history  # noqa: E402
import verify_structural_trial as vst  # noqa: E402

G1 = ROOT / "artifacts/U1_R_G1/world.jsonl.gz"
FORMATION = ROOT / "artifacts/U1_R_UNIFIED/formation_integration_world.jsonl.gz"
EXPECTED = {
    "G1": "4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c",
    "formation": "8c4f34afa8188087a519b03521f256d0229e9aa2889fbd1e4c39eb4d4656e2db",
}


def sk(d):
    return (d["actor"], d["address"], d["kind"], tuple(d["word"]),
            tuple(tuple(k) for k, _ in d["reads"]),
            tuple(tuple(k) for k, _ in d["writes"]))


def role_reads(ev):
    return {role: {(tuple(k), v) for d in ev[role] for k, v in d["reads"]}
            for role in ("offered", "activated", "accepted")}


def scan(label, groups, trial):
    stats = collections.Counter()
    witnesses = []
    for key, rs in groups.items():
        w = vst.root(rs)
        events = []
        states = []
        for ref in rs:
            after, *tail = tr.evolve_history(w, formation_trial=trial)
            if after.digest() != ref["after"]:
                raise AssertionError(("replay after mismatch", label, ref["tick"]))
            ev = observe_history(w, after, tail)
            if st.enc(ev) != st.enc({k: ref[k] for k in ev}):
                raise AssertionError(("actual event mismatch", label, ref["tick"]))
            events.append(ev)
            states.append(after)
            w = after
        for i in range(len(rs) - 2):
            X = tuple(tuple(r) for r in events[i]["pre_rel"])
            b = states[i].base
            cfw = st.HistoryWorld(st.World(b.profile, X, b.tick, b.tape, b.cursor, b.credit), X)
            cfs = []
            try:
                for _ in range(2):
                    ca, *ct = tr.evolve_history(cfw, formation_trial=trial)
                    cfs.append(observe_history(cfw, ca, ct))
                    cfw = ca
            except Exception as exc:
                stats["control_error"] += 1
                continue
            stats["triples_checked"] += 1
            a1, c1 = events[i + 1], cfs[0]
            a2, c2 = events[i + 2], cfs[1]
            sa1, sc1 = {sk(d) for d in a1["accepted"]}, {sk(d) for d in c1["accepted"]}
            if sa1 == sc1:
                continue
            stats["accepted_struct_diff_events"] += 1
            ar2, cr2 = role_reads(a2), role_reads(c2)
            event_had = False
            for d in a1["accepted"]:
                if sk(d) in sc1:
                    continue
                for (j, k), v in d["writes"]:
                    pair = ((j, k), v)
                    if pair not in ar2["offered"] or pair in cr2["offered"]:
                        continue
                    roles = [r for r in ("activated", "accepted")
                             if pair in ar2[r] and pair not in cr2[r]]
                    rec = {
                        "label": label, "window": "|".join(map(str, key)),
                        "t": events[i]["tick"], "next_tick": a1["tick"], "later_tick": a2["tick"],
                        "actor": d["actor"], "address": d["address"], "kind": d["kind"],
                        "word": "".join(map(str, d["word"])),
                        "write_field": f"{j}:{k}", "write_value": v,
                        "later_roles": ",".join(["offered"] + roles),
                    }
                    witnesses.append(rec)
                    stats["offered_only_witnesses"] += 1
                    if "activated" in roles:
                        stats["activated_only_witnesses"] += 1
                    if "accepted" in roles:
                        stats["accepted_only_witnesses"] += 1
                    event_had = True
                    break
                if event_had:
                    break
    return dict(stats), witnesses


def main(outdir):
    out = pathlib.Path(outdir); out.mkdir(parents=True, exist_ok=True)
    for name, path in (("G1", G1), ("formation", FORMATION)):
        if hashlib.sha256(path.read_bytes()).hexdigest() != EXPECTED[name]:
            raise SystemExit(name + " input hash mismatch")
    g1, _, _ = vst.archive("G1")
    formation, _, _ = vst.formation_groups()
    sg, wg = scan("G1", g1, False)
    sf, wf = scan("formation", formation, True)
    total = collections.Counter(); total.update(sg); total.update(sf)
    if total.get("control_error", 0):
        raise SystemExit("control_error nonzero")
    result = {
        "schema": "gap13-5a-chain-witnesses-v1",
        "inputs": EXPECTED,
        "G1": sg,
        "formation": sf,
        "total": dict(total),
        "witnesses": wg + wf,
        "boundary": ("Fixed G1/formation archives; control removes all t relation writes with same history=X/profile/tick/tape/cursor/credit; "
                     "same archived tokens t+1,t+2 and native law. Chain shows prior composition changes accepted relation structure and later read of written value; "
                     "read is not functional consumption; no old-F preservation, new mechanism, recursion or natural evidence."),
    }
    (out / "chain_witness_result.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    cols = ["label","window","t","next_tick","later_tick","actor","address","kind","word","write_field","write_value","later_roles"]
    with (out / "chain_witnesses.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(wg + wf)
    print(json.dumps({k: v for k, v in result.items() if k != "witnesses"}, sort_keys=True, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: verify_chain_witnesses.py OUTDIR")
    main(sys.argv[1])
