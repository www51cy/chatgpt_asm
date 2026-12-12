"""Independent recomputation audit of §166 from raw only.

Does NOT import run166.py, verify166.py, verify165.py or material_at_birth.
Only repo interface `checkpoint` is used to validate the checkpoint's own
sha256 and to decode its node tables.
"""
import gzip, json, hashlib, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SEC = ROOT / "artifacts/U1_FUTURE_STATE_CLOSURE/pending_slot_reuse"
RUN = SEC / "run166"
CTRL_A = ROOT / "artifacts/U1_FUTURE_STATE_CLOSURE/production_relation_causality/run163/fact"
CTRL_B = ROOT / "artifacts/U1_FUTURE_STATE_CLOSURE/full_tape_turnover/run165"

sys.path.insert(0, str(ROOT / "engineering/interfaces"))
from checkpoint import verify_checkpoint, _decode  # interface only

out = []
def ck(name, ok, detail=""):
    out.append((name, bool(ok), detail))
    print(("PASS" if ok else "FAIL"), name, detail)

def H(b): return hashlib.sha256(b).hexdigest()
def gzread(p): return gzip.decompress(p.read_bytes())
def load(p):
    b = p.read_bytes()
    if p.suffix == ".gz": b = gzip.decompress(b)
    return json.loads(b)

def states(path):
    with gzip.open(path, "rt") as f:
        return {row[0]: row[1] for row in map(json.loads, f)}

# ---------- 1. manifest, storage-form hash rule ----------
man = [ln.split() for ln in (RUN / "SHA256SUMS").read_text().splitlines() if ln.strip()]
ok = True
details = []
for digest, name in man:
    disk_plain = RUN / name
    disk_gz = RUN / (name + ".gz")
    if name.endswith(".gz"):
        data = disk_plain.read_bytes()         # stored bytes are the artifact
    elif disk_plain.exists():
        data = disk_plain.read_bytes()
    elif disk_gz.exists():
        data = gzip.decompress(disk_gz.read_bytes())  # plain content behind .gz storage
    else:
        ok = False; details.append(f"MISSING {name}"); continue
    if H(data) != digest:
        ok = False; details.append(f"MISMATCH {name}")
ck("R1 manifest 7/7", ok and len(man) == 7, f"entries={len(man)} "+";".join(details))

# ---------- 2. attempts journal ----------
at = [json.loads(l) for l in gzip.open(RUN / "attempts.jsonl.gz", "rt")]
ck("R2 attempts 2*68488=136976", len(at) == 136976, f"lines={len(at)}")
good = all(at[2 * t] == ["attempt", t] and at[2 * t + 1] == ["done", t] for t in range(68488))
ck("R3 attempt/done interleave 0..68487", good)

# ---------- 3. states ----------
cand = states(RUN / "states.jsonl.gz")
ctrl = states(CTRL_A / "states.jsonl.gz")
ctrl.update(states(CTRL_B / "states.jsonl.gz"))
ck("R4 states 68488 ticks 0..68487", len(cand) == 68488 and list(cand) == list(range(68488)))
peak_nodes = max(len(v) for v in cand.values())
peak_events = None  # filled after events load
ck("R5 resident nodes <= capacity 3", peak_nodes <= 3, f"peak_nodes={peak_nodes}")

# ---------- 4. events ----------
ev = load(RUN / "events.json.gz")
by_tick = Counter(r["tick"] for key in ("trace", "flow_events") for r in ev[key])
peak_events = max(by_tick.values())
ck("R6 trace+flow slots <= 3 / tick", peak_events <= 3, f"peak={peak_events} ticks={len(by_tick)}")

# ---------- 5. births ----------
birth_events = [e for e in ev["events"] if e[0] == "BIRTH"]
got_births = sorted((e[1], e[2], e[3], e[4]) for e in birth_events)  # tick,parent,uid,gen
expect = [(2248,0,1,1),(3124,1,2,2),(20007,2,3,3),(20555,3,4,4),(22131,4,5,5),
          (22565,5,6,6),(23055,6,7,7),(24230,7,8,8),(25793,8,9,9),(26182,9,10,10),
          (32624,9,11,10),(54912,10,12,11)]
ck("R7 births == 11 baseline + UID12@54912", got_births == expect, f"n={len(got_births)}")

# every birth fully materialized at birth (92 content cells)
full = []
for tick, parent, uid, gen in got_births:
    node = next(n for n in cand[tick] if n[0] == uid)
    full.append((uid, node[1] == parent and node[2] == gen and node[3].count(None) == 0))
ck("R8 every birth 92/92 materialized at birth", all(x[1] for x in full),
   " ".join(f"uid{u}:{int(f)}" for u, f in full))

# UID12 program 44/44 and equals archived full snapshot
snap = next(s for s in ev["full_snapshots"] if s["uid"] == 12)
n12 = next(n for n in cand[54912] if n[0] == 12)
prog = n12[3][48:]
ck("R9 UID12 program 44/44 == snapshot", prog == snap["program"] and len([x for x in prog if x is not None]) == 44,
   f"filled={len([x for x in prog if x is not None])}")

# source-backed program cells (mirror semantics independently)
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

final = {}
for c in ev["copy_checks"]:
    if c["writer"] == 10 and c["recipient"] == 12 and c["tick"] <= 54912:
        final[c["ptr"]] = c
sb = same = 0
for target, c in final.items():
    a = effective_address(c)
    if a is None or c["source"]["value"] != n12[3][target]:
        continue
    hit = [t for t in ev["trace"] if (t["tick"], t["uid"], t["child"], t["op"], t["ptr"], t["reg"])
           == (c["tick"], 10, 12, 2, target, c["source"]["value"])]
    assert hit, target
    sb += 1; same += (a == target)
ck("R10 UID12 program source-backed 44 / same-address 0", sb == 44 and same == 0, f"backed={sb} same={same}")

# native SEAL at birth via PC9
seal = [t for t in ev["trace"] if (t["tick"], t["uid"], t["child"], t["op"]) == (54912, 10, 12, 4)]
ck("R11 UID12 native SEAL at 54912 by UID10", len(seal) == 1 and seal[0]["pc"] == 9, f"{seal[:1]}")

# ---------- 6. charge / release / second slots ----------
ps = ev["pending_slot_events"]
ck("R12 pending events == charge(10,12)@33259 / release@54912",
   ps == [dict(address=90, kind="charge", pair=[10,12], tick=33259),
          dict(kind="release", pair=[10,12], tick=54912)], f"{ps}")
pre = next(n for n in cand[33258] if n[0] == 12)
adv = [x for x in ev["delivery_events"] if x["kind"] == "advance" and x["pair"] == [10,12] and x["tick"] == 33259]
ck("R13 pending child at charge tick: dead, parent 10, real advance addr 90",
   (not pre[5]) and pre[1] == 10 and len(adv) == 1 and adv[0]["address"] == 90,
   f"child_live={pre[5]} parent={pre[1]} advance={adv[:1]}")
owner = Counter((r["tick"], r["uid"]) for key in ("trace", "flow_events") for r in ev[key])
extra = [t for t in range(33259, 54912 + 1) if owner[t, 10] > 1]
ck("R14 second slots 2295, each exactly 2 slots",
   len(extra) == 2295 and all(owner[t, 10] == 2 for t in extra),
   f"count={len(extra)} first={extra[0] if extra else None} last={extra[-1] if extra else None}")

# ---------- 7. new relation 6 -> 91 stride 85 ----------
grant = [x for x in ev["delivery_events"] if x["kind"] == "grant" and x["uid"] == 12]
ck("R15 new grant 6->91 stride85 (85=(91-6)%92)",
   len(grant) == 1 and grant[0]["source"] == 6 and grant[0]["destination"] == 91
   and grant[0]["stride"] == 85 and (91 - 6) % 92 == 85,
   f"{grant}")

# ---------- 8. UID13 successor allocation and production ----------
alloc = [e for e in ev["events"] if e[0] == "ALLOC"]
ck("R16 UID13 ALLOC @64435", ["ALLOC", 64435, 12, 13] in alloc, f"{alloc}")

def production(pair):
    parent, child = pair
    births = [e for e in ev["events"] if e[0] == "BIRTH" and tuple(e[2:4]) == tuple(pair)]
    limit = births[0][1] if births else max(cand)
    writes = [x for x in ev["trace"] if (x["uid"], x["child"], x["op"], x["arg"]) == (parent, child, 2, 0)
              and x["tick"] <= limit]
    advances = [x for x in ev["delivery_events"] if x["kind"] == "advance" and tuple(x["pair"]) == tuple(pair)]
    halts = [x["tick"] for x in ev["trace"] if (x["uid"], x["child"], x["op"]) == (parent, child, 5) and x["tick"] <= limit]
    resident = [n[3] for t, row in cand.items() for n in row if n[0] == child and t <= limit]
    return dict(writes=len(writes), advances=len(advances),
                distinct_advance_cells=len({x["address"] for x in advances}),
                max_filled=max((sum(v is not None for v in m) for m in resident), default=0),
                max_program=max((sum(v is not None for v in m[48:]) for m in resident), default=0),
                first_write=writes[0]["tick"] if writes else None,
                first_halt=halts[0] if halts else None, halts=len(halts))

p13 = production((12, 13))
ck("R17 UID13: 278 writes / 0 advances / 1 cell / 0 program",
   p13["writes"] == 278 and p13["advances"] == 0 and p13["max_filled"] == 1 and p13["max_program"] == 0,
   f"{p13}")
ck("R18 UID13 first_write 64448 / first_halt 65164 / halts 1",
   p13["first_write"] == 64448 and p13["first_halt"] == 65164 and p13["halts"] == 1, f"{p13}")

# candidate pair (10,12) production at its own native birth
p12 = production((10, 12))
ck("R25 candidate (10,12): 925 writes / 101 advances / 91 cells / 92 filled / 44 program",
   (p12["writes"], p12["advances"], p12["distinct_advance_cells"], p12["max_filled"], p12["max_program"],
    p12["first_write"], p12["first_halt"])
   == (925, 101, 91, 92, 44, 33259, 36548), f"{p12}")

# independent control production for the same pair
ctrl_ev_a = load(CTRL_A / "events.json.gz")
ctrl_ev_b = load(CTRL_B / "events.json.gz")
ctrl_ev = {k: ctrl_ev_a[k] + ctrl_ev_b[k] for k in ctrl_ev_a}

def production_on(pair, evd, st):
    parent, child = pair
    births = [e for e in evd["events"] if e[0] == "BIRTH" and tuple(e[2:4]) == tuple(pair)]
    limit = births[0][1] if births else max(st)
    writes = [x for x in evd["trace"] if (x["uid"], x["child"], x["op"], x["arg"]) == (parent, child, 2, 0)
              and x["tick"] <= limit]
    advances = [x for x in evd["delivery_events"] if x["kind"] == "advance" and tuple(x["pair"]) == tuple(pair)]
    resident = [n[3] for t, row in st.items() for n in row if n[0] == child and t <= limit]
    return dict(writes=len(writes), advances=len(advances),
                distinct_advance_cells=len({x["address"] for x in advances}),
                max_filled=max((sum(v is not None for v in m) for m in resident), default=0),
                max_program=max((sum(v is not None for v in m[48:]) for m in resident), default=0),
                first_full=next((t for t, row in st.items() if t <= limit
                                 for n in row if n[0] == child and None not in n[3]), None),
                first_write=writes[0]["tick"] if writes else None,
                last_write=writes[-1]["tick"] if writes else None)

pc = production_on((10, 12), ctrl_ev, ctrl)
ck("R26 control (10,12): 25 writes / 21 advances / 24 filled / 11 program / no birth",
   (pc["writes"], pc["advances"], pc["max_filled"], pc["max_program"], pc["first_full"], pc["first_write"], pc["last_write"])
   == (25, 21, 24, 11, None, 33259, 62717), f"{pc}")
ck("R27 control UID13 ALLOC @67568 (candidate 64435)",
   ["ALLOC", 67568, 11, 13] in ctrl_ev["events"], "timeline differs, documented")

# ---------- 9. first divergence vs independent control ----------
ck("R19 control reconstruction 0..68487", len(ctrl) == 68488 and list(ctrl) == list(range(68488)))
first = next((t for t in range(68488) if cand[t] != ctrl[t]), None)
ck("R20 first state difference == 33259; 33259 identical rows before", first == 33259, f"first={first}")

# ---------- 10. checkpoint integrity (sha + node tables) ----------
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
        ck(f"R21 {name} sha+node tables == states[{tick}]", okn)
    else:
        ck("R21 start.json sha valid, single opening node",
           list(nodes) == [0] and cp["payload"]["last_completed_tick"] == -1)
        pre = load(RUN / "preflight.json")
        ck("R22 start sha == preflight.start", cp["sha256"] == pre["start"], cp["sha256"][:16])

# ---------- 11. documentation claims ----------
ck("R23 N1: attempt lines actual 136,976 (RESULT says 137,976)",
   len(at) == 136976, "doc/actual mismatch = 1000 lines (non-blocking, doc error)")
ctl_status = load(CTRL_B / "status.json")
ctl_ttl = ctl_status.get("ttl_removals", [])
cand_reclaim10 = [e for e in ev["events"] if e[0] == "RECLAIM" and e[2] == 10]
ck("R24 N2: UID10 lifetime differs (cand RECLAIM/HALT@59555 vs ctl TTL@66182)",
   cand_reclaim10 == [["RECLAIM", 59555, 10]] and ctl_ttl and ctl_ttl[0][0] == 66182,
   f"cand={cand_reclaim10} ctl_ttl={ctl_ttl}")

print()
fails = [n for n, ok, _ in out if not ok]
print(f"SUMMARY {len(out)-len(fails)}/{len(out)} checks PASS; FAIL={fails}")
sys.exit(1 if fails else 0)
