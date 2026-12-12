"""Independent recomputation audit of §168 from raw only.

Does NOT import run168.py, verify168.py, verify165.py or material_at_birth.
Only the repo interface `checkpoint` is used to validate checkpoint sha and to
decode node tables. Control is the §166 raw arm itself.
"""
import gzip, json, hashlib, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SEC = ROOT / "artifacts/U1_FUTURE_STATE_CLOSURE/pending_slot_step"
RUN = SEC / "run168"
CTRL = ROOT / "artifacts/U1_FUTURE_STATE_CLOSURE/pending_slot_reuse/run166"

sys.path.insert(0, str(ROOT / "engineering/interfaces"))
from checkpoint import verify_checkpoint, _decode  # interface only

out = []
def ck(name, ok, detail=""):
    out.append((name, bool(ok), detail))
    print(("PASS" if ok else "FAIL"), name, detail)

def H(b): return hashlib.sha256(b).hexdigest()
def load(p):
    b = p.read_bytes()
    if p.suffix == ".gz": b = gzip.decompress(b)
    return json.loads(b)

def states(path):
    with gzip.open(path, "rt") as f:
        return {row[0]: row[1] for row in map(json.loads, f)}

# ---------- 1. manifest, storage-form hash rule ----------
man = [ln.split() for ln in (RUN / "SHA256SUMS").read_text().splitlines() if ln.strip()]
ok = True; details = []
for digest, name in man:
    disk_plain = RUN / name; disk_gz = RUN / (name + ".gz")
    if name.endswith(".gz"):
        data = disk_plain.read_bytes()
    elif disk_plain.exists():
        data = disk_plain.read_bytes()
    elif disk_gz.exists():
        data = gzip.decompress(disk_gz.read_bytes())
    else:
        ok = False; details.append(f"MISSING {name}"); continue
    if H(data) != digest:
        ok = False; details.append(f"MISMATCH {name}")
ck("R1 manifest 7/7", ok and len(man) == 7, f"entries={len(man)} "+";".join(details))

# ---------- 2. attempts journal ----------
at = [json.loads(l) for l in gzip.open(RUN / "attempts.jsonl.gz", "rt")]
ck("R2 attempts 2*68488=136976", len(at) == 136976, f"lines={len(at)}")
ck("R3 attempt/done interleave 0..68487",
   all(at[2*t] == ["attempt", t] and at[2*t+1] == ["done", t] for t in range(68488)))

# ---------- 3. states ----------
cand = states(RUN / "states.jsonl.gz")
ctrl = states(CTRL / "states.jsonl.gz")
ck("R4 states 68488 ticks 0..68487", len(cand) == 68488 and list(cand) == list(range(68488)))
ck("R4b control states 68488", len(ctrl) == 68488)
peak_nodes = max(len(v) for v in cand.values())
ck("R5 resident nodes <= capacity 3", peak_nodes <= 3, f"peak_nodes={peak_nodes}")

# ---------- 4. events ----------
ev = load(RUN / "events.json.gz")
cev = load(CTRL / "events.json.gz")
by_slot = Counter(r["tick"] for key in ("trace", "flow_events") for r in ev[key])
ck("R6 trace+flow slots <= 3 / tick", max(by_slot.values()) <= 3, f"peak={max(by_slot.values())}")

# ---------- 5. births and material ----------
birth = [e for e in ev["events"] if e[0] == "BIRTH"]
got = sorted((e[1], e[2], e[3], e[4]) for e in birth)
expect = [(2248,0,1,1),(3124,1,2,2),(20007,2,3,3),(20555,3,4,4),(22131,4,5,5),
          (22565,5,6,6),(23055,6,7,7),(24230,7,8,8),(25793,8,9,9),(26182,9,10,10),
          (32624,9,11,10),(54912,10,12,11)]
ck("R7 births == 11 baseline + UID12@54912", got == expect, f"n={len(got)}")

n12 = next(n for n in cand[54912] if n[0] == 12)
snap = next(s for s in ev["full_snapshots"] if s["uid"] == 12)
ck("R8 UID12 birth 92/92, program 44/44 == snapshot",
   n12[3].count(None) == 0 and n12[3][48:] == snap["program"] and sum(x is not None for x in n12[3][48:]) == 44,
   f"filled={n12[3].count(None)}")

def effective_address(check):
    src = check["source"]
    if src is None or src["op"] not in (1, 6):
        return None
    want = (check["writer"], src["tick"], src["pc"], src["op"], src["ptr"])
    for t in reversed(ev["trace"]):
        if t["tick"] < src["tick"]:
            break
        if (t["uid"], t["tick"], t["pc"], t["op"], t["ptr"]) == want:
            a = t["arg"] if t["op"] == 6 and t["arg"] != 8 else t["ptr"]
            return a if 0 <= a < 92 else None
    return None

final = {c["ptr"]: c for c in ev["copy_checks"]
         if c["writer"] == 10 and c["recipient"] == 12 and c["tick"] <= 54912}
sb = same = 0
for target, c in final.items():
    a = effective_address(c)
    if a is None or c["source"]["value"] != n12[3][target]:
        continue
    hit = [t for t in ev["trace"] if (t["tick"], t["uid"], t["child"], t["op"], t["ptr"], t["reg"])
           == (c["tick"], 10, 12, 2, target, c["source"]["value"])]
    assert hit, target
    sb += 1; same += a == target
ck("R9 UID12 program source-backed 44 / same-address 0", sb == 44 and same == 0, f"backed={sb} same={same}")

seal = [t for t in ev["trace"] if (t["tick"], t["uid"], t["child"], t["op"]) == (54912, 10, 12, 4)]
ck("R10 UID12 native SEAL@54912 by UID10 pc9", len(seal) == 1 and seal[0]["pc"] == 9, f"{seal[:1]}")

# ---------- 6. charge precedes any advance ----------
ps = ev["pending_slot_events"]
charges = [x for x in ps if x["kind"] == "charge"]
releases = [x for x in ps if x["kind"] == "release"]
ck("R11 charge(10,12)@33255 trigger=pending_child_step addr=89",
   len(charges) >= 1 and charges[0] == dict(address=89, kind="charge", pair=[10,12],
                                            tick=33255, trigger="pending_child_step"), f"{charges[:1]}")
ck("R12 release(10,12)@54912", releases == [dict(kind="release", pair=[10,12], tick=54912)], f"{releases}")
adv12 = [x for x in ev["delivery_events"] if x["kind"] == "advance" and x["pair"] == [10,12]]
ck("R13 first (10,12) advance == 33257, after charge 33255",
   adv12 and adv12[0]["tick"] == 33257 and not [x for x in adv12 if x["tick"] <= 33255],
   f"first={adv12[0]['tick'] if adv12 else None} n={len(adv12)}")
pre = next(n for n in cand[33255] if n[0] == 12)
ck("R14 charge tick child dead, parent 10", (not pre[5]) and pre[1] == 10, f"live={pre[5]} parent={pre[1]}")

# ---------- 7. second-slot accounting ----------
owner = Counter((r["tick"], r["uid"]) for key in ("trace", "flow_events") for r in ev[key])
def seconds(uid, lo, hi):
    return [t for t in range(lo, hi + 1) if owner[t, uid] > 1]
s10 = seconds(10, 33255, 54912)
ck("R15 UID10 second slots 2296, each exactly 2",
   len(s10) == 2296 and all(owner[t, 10] == 2 for t in s10),
   f"count={len(s10)} first={s10[0]} last={s10[-1]}")
ck("R16 second slots before 33259 == {33256,33257,33258}",
   [t for t in s10 if t < 33259] == [33256, 33257, 33258],
   f"{[t for t in s10 if t < 33259]}")
charge2 = [x for x in charges if x["pair"] == [12, 13]]
s12 = seconds(12, 64435, 68487)
ck("R17 charge(12,13)@64435 no release; second slots 3961",
   charge2 == [dict(address=6, kind="charge", pair=[12,13], tick=64435, trigger="pending_child_step")]
   and not [x for x in releases if x["pair"] == [12,13]] and len(s12) == 3961
   and all(owner[t, 12] == 2 for t in s12),
   f"charge2={charge2} count={len(s12)} first={s12[0] if s12 else None}")

# ---------- 8. divergence vs §166 ----------
first = next((t for t in range(68488) if cand[t] != ctrl[t]), None)
diff = [t for t in range(68488) if cand[t] != ctrl[t]]
win1 = [t for t in diff if t <= 33260]
win2_start = next((t for t in diff if t > 33260), None)
ck("R18 first difference == 33256", first == 33256, f"first={first}")
ck("R19 divergent set exactly 33256..33260 and 64436..68487; identical 33261..64435",
   diff == list(range(33256, 33261)) + list(range(64436, 68488)) and
   all(cand[t] == ctrl[t] for t in range(33261, 64436)) and win2_start == 64436,
   f"win1={win1} win2_start={win2_start}")
ck("R20 total divergent ticks 4057", len(diff) == 4057, f"diff={len(diff)}")

# ---------- 9. same production as §166 ----------
def production(evd, st, pair):
    parent, child = pair
    births = [e for e in evd["events"] if e[0] == "BIRTH" and tuple(e[2:4]) == tuple(pair)]
    limit = births[0][1] if births else max(st)
    writes = [x for x in evd["trace"] if (x["uid"], x["child"], x["op"], x["arg"]) == (parent, child, 2, 0)
              and x["tick"] <= limit]
    advances = [x for x in evd["delivery_events"] if x["kind"] == "advance" and tuple(x["pair"]) == tuple(pair)]
    halts = [x["tick"] for x in evd["trace"]
             if (x["uid"], x["child"], x["op"]) == (parent, child, 5) and x["tick"] <= limit]
    resident = [n[3] for t, row in st.items() for n in row if n[0] == child and t <= limit]
    return dict(births=births, writes=len(writes), advances=len(advances),
                cells=len({x["address"] for x in advances}),
                max_filled=max((sum(v is not None for v in m) for m in resident), default=0),
                max_program=max((sum(v is not None for v in m[48:]) for m in resident), default=0),
                first_write=writes[0]["tick"] if writes else None,
                last_write=writes[-1]["tick"] if writes else None,
                first_halt=halts[0] if halts else None, halts=len(halts),
                first_full=next((t for t, row in st.items() if t <= limit
                                 for n in row if n[0] == child and None not in n[3]), None))
p12 = production(ev, cand, (10, 12))
q12 = production(cev, ctrl, (10, 12))
ck("R21 (10,12): 925 writes / 101 advances / 91 cells / 92 filled / 44 program / birth 54912",
   (p12["writes"], p12["advances"], p12["cells"], p12["max_filled"], p12["max_program"],
    p12["births"][0][1], p12["first_full"], p12["first_halt"])
   == (925, 101, 91, 92, 44, 54912, 54885, 36548), f"{ {k:v for k,v in p12.items() if k!='births'} }")
ck("R22 §166 same: 925/101/91/92/44, birth 54912",
   (q12["writes"], q12["advances"], q12["cells"], q12["max_filled"], q12["max_program"],
    q12["births"][0][1]) == (925, 101, 91, 92, 44, 54912), f"{ {k:v for k,v in q12.items() if k!='births'} }")
ck("R23 §166 first advance 33259 (audit arm 33257)",
   [x for x in cev["delivery_events"] if x["kind"] == "advance" and x["pair"] == [10,12]][0]["tick"] == 33259)

grant = [x for x in ev["delivery_events"] if x["kind"] == "grant" and x["uid"] == 12]
grant_ctrl = [x for x in cev["delivery_events"] if x["kind"] == "grant" and x["uid"] == 12]
ck("R24 same grant 6->91 stride85 in both arms",
   len(grant) == 1 and grant[0]["source"] == 6 and grant[0]["destination"] == 91
   and grant[0]["stride"] == 85 and (91 - 6) % 92 == 85
   and [(x["source"], x["destination"], x["stride"]) for x in grant_ctrl] == [(6, 91, 85)], f"{grant}")

alloc = [e for e in ev["events"] if e[0] == "ALLOC"]
ck("R25 UID13 ALLOC@64435 in both arms",
   ["ALLOC", 64435, 12, 13] in alloc
   and ["ALLOC", 64435, 12, 13] in [e for e in cev["events"] if e[0] == "ALLOC"], f"{alloc[-1:]}")

# ---------- 10. next cycle still zero ----------
p13 = production(ev, cand, (12, 13))
ck("R26 UID13: 562 writes / 0 advances / 1 cell / 0 program / no birth",
   p13["writes"] == 562 and p13["advances"] == 0 and p13["max_filled"] == 1
   and p13["max_program"] == 0 and not p13["births"],
   f"{ {k:v for k,v in p13.items() if k!='births'} }")
ck("R27 UID12 second-charge window 64,435..68,487 extra opportunities 3961",
   s12 and s12[0] == 64436 and s12[-1] <= 68487 and len(s12) == 3961, f"{s12[:2]}..{s12[-1] if s12 else None}")

# ---------- 11. checkpoint integrity ----------
for name, tick in (("start.json.gz", None), ("end.json.gz", 68487)):
    cp = load(RUN / name)
    verify_checkpoint(cp)
    nodes = {_decode(n)["uid"]: _decode(n) for n in cp["payload"]["nodes"]}
    if tick is not None:
        row = {n[0]: n for n in cand[tick]}
        okn = set(nodes) == set(row)
        for uid, d in nodes.items():
            r = row[uid]
            okn &= (d["parent"] == r[1] and d["gen"] == r[2] and list(d["mem"]) == r[3]
                    and d["born"] == r[4] and d["live"] == r[5] and d["pc"] == r[6]
                    and d["ptr"] == r[7] and d["reg"] == r[8] and d["child"] == r[9]
                    and d["halt"] == r[10] and d["fault"] == r[11])
        ck(f"R28 {name} sha + node tables == states[{tick}]", okn)
    else:
        ck("R28 start.json sha valid, single opening node",
           list(nodes) == [0] and cp["payload"]["last_completed_tick"] == -1)
        preflight = load(RUN / "preflight.json")
        ck("R29 start sha == preflight.start", cp["sha256"] == preflight["start"], cp["sha256"][:16])

print()
fails = [n for n, ok, _ in out if not ok]
print(f"SUMMARY {len(out)-len(fails)}/{len(out)} checks PASS; FAIL={fails}")
sys.exit(1 if fails else 0)
