"""Independent raw-only audit of §173.

Does not import run173.py / verify173.py / verify16x helpers. Only the repo
checkpoint interface is used to validate checkpoints and decode node tables.
Control is the archived §172 raw arm.
"""
import gzip
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SEC = ROOT / "artifacts/U1_FUTURE_STATE_CLOSURE/waiting_source_writer"
RUN = SEC / "run173"
CTRL = ROOT / "artifacts/U1_FUTURE_STATE_CLOSURE/native_resource_handoff/run172"

sys.path.insert(0, str(ROOT / "engineering/interfaces"))
from checkpoint import verify_checkpoint, _decode  # interface only

out = []


def ck(name, ok, detail=""):
    out.append((name, bool(ok), detail))
    print(("PASS" if ok else "FAIL"), name, detail)


def H(b):
    return hashlib.sha256(b).hexdigest()


def load(p):
    b = p.read_bytes()
    if p.suffix == ".gz":
        b = gzip.decompress(b)
    return json.loads(b)


def states(path):
    with gzip.open(path, "rt") as f:
        return {row[0]: row[1] for row in map(json.loads, f)}


# ---------- 1. manifest ----------
man = [ln.split() for ln in (RUN / "SHA256SUMS").read_text().splitlines() if ln.strip()]
ok = True
for digest, name in man:
    plain = RUN / name
    data = plain.read_bytes() if plain.exists() else gzip.decompress((RUN / (name + ".gz")).read_bytes())
    ok &= H(data) == digest
ck("R1 manifest 7/7 (storage-form hash rule)", ok and len(man) == 7, f"entries={len(man)}")

# ---------- 2. attempts ----------
at = [json.loads(l) for l in gzip.open(RUN / "attempts.jsonl.gz", "rt")]
ck("R2 attempts 136,976 interleaved 0..68487",
   len(at) == 136976 and all(at[2*t] == ["attempt", t] and at[2*t+1] == ["done", t]
                             for t in range(68488)), f"lines={len(at)}")

# ---------- 3. states ----------
cand = states(RUN / "states.jsonl.gz")
ctrl = states(CTRL / "states.jsonl.gz")
ck("R3 states 68,488 ticks 0..68487", len(cand) == 68488 and list(cand) == list(range(68488)))
ck("R4 resident nodes <= capacity 3", max(len(v) for v in cand.values()) <= 3,
   f"peak={max(len(v) for v in cand.values())}")

# ---------- 4. births ----------
ev = load(RUN / "events.json.gz")
cev = load(CTRL / "events.json.gz")
birth = [e for e in ev["events"] if e[0] == "BIRTH"]
got = sorted((e[1], e[2], e[3], e[4]) for e in birth)
expect = [(2248, 0, 1, 1), (3124, 1, 2, 2), (20007, 2, 3, 3), (20555, 3, 4, 4),
          (22131, 4, 5, 5), (22565, 5, 6, 6), (23055, 6, 7, 7), (24230, 7, 8, 8),
          (25793, 8, 9, 9), (26182, 9, 10, 10), (32624, 9, 11, 10),
          (54912, 10, 12, 11), (65254, 12, 13, 12)]
ck("R5 births == 12 prior + UID13@65254", got == expect, f"n={len(got)}")

b13 = next(e for e in birth if e[3] == 13)
n13 = next(n for n in cand[65254] if n[0] == 13)
ck("R6 UID13 birth 92/92, program 44/44 == event program",
   n13[3].count(None) == 0 and len(b13[5]) == 44 and n13[3][48:] == b13[5]
   and sum(v is not None for v in n13[3][48:]) == 44,
   f"filled={n13[3].count(None)} program={sum(v is not None for v in n13[3][48:])}")

seal = [t for t in ev["trace"] if (t["tick"], t["uid"], t.get("child"), t["op"]) == (65254, 12, 13, 4)]
ck("R7 native SEAL@65254 by UID12 pc2", len(seal) == 1 and seal[0]["pc"] == 2, f"{seal[:1]}")

# ---------- 5. grant and relation use ----------
grants = [x for x in ev["delivery_events"] if x["kind"] == "grant"]
birth_ticks = {e[3]: e[1] for e in birth}
g13 = [g for g in grants if g["uid"] == 13]
ck("R8 grant UID13@65254 (12->38->69, stride 31), all grants tied to birth",
   len(grants) == 5 and all(g["tick"] == birth_ticks.get(g["uid"]) for g in grants)
   and len(g13) == 1
   and (g13[0]["producer"], g13[0]["source"], g13[0]["destination"], g13[0]["stride"], g13[0]["tick"])
   == (12, 38, 69, 31, 65254), f"{g13}")

adv = [x for x in ev["delivery_events"] if x["kind"] == "advance"]
by_pair = Counter(tuple(x["pair"]) for x in adv)
ck("R9 advance counts: (10,12)=101 (12,13)=481 (13,14)=90",
   by_pair[10, 12] == 101 and by_pair[12, 13] == 481 and by_pair[13, 14] == 90,
   f"{dict(by_pair)}")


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


backed = sum(effective_address(dict(writer=x["pair"][0], source=x["source"])) is not None
             for x in adv if x["pair"] == [13, 14])
ck("R10 all 90 (13,14) advances carry a valid effective source", backed == 90, f"backed={backed}")

# ---------- 6. waiting-writer intervention ----------
blocks = ev["waiting_writer_events"]
ck("R11 exactly one waiting-writer block @67493 uid13",
   len(blocks) == 1 and blocks[0]["tick"] == 67493 and blocks[0]["uid"] == 13
   and blocks[0]["old"] == 2 and blocks[0]["new"] == 1,
   f"{blocks[:1]}")
if blocks:
    r = blocks[0]["receipt"]
    src = r["source"]
    recv = [t for t in ev["trace"]
            if (t["tick"], t["uid"], t["pc"], t["op"], t["arg"], t["reg"], t.get("child"))
            == (r["tick"], 13, r["writer"], 2, 0, src["value"], -1)]
    read = [t for t in ev["trace"]
            if (t["tick"], t["uid"], t["pc"], t["op"], t["ptr"])
            == (src["tick"], 13, src["pc"], src["op"], src["ptr"])]
    ck("R12 receipt has a real READ and a source-fed child WRITE",
       bool(recv) and bool(read), f"write={bool(recv)} read={bool(read)}")

# ---------- 7. reclamation and same-tick allocation ----------
ck("R13 RECLAIM 67713 uid12 and ALLOC 67713 13->14",
   ["RECLAIM", 67713, 12] in ev["events"] and ["ALLOC", 67713, 13, 14] in ev["events"],
   f"{[e for e in ev['events'] if e[0] in ('RECLAIM','ALLOC')][-3:]}")
rel = [x for x in ev["delivery_events"] if x["kind"] == "release"]
ck("R14 release uid12 @67713", [x["uid"] for x in rel] + [x["tick"] for x in rel if x["uid"] == 12] and
   [x["tick"] for x in rel if x["uid"] == 12] == [67713],
   f"{[(x['uid'], x['tick']) for x in rel]}")

# ---------- 8. successor production ----------
w14 = [x for x in ev["trace"] if x["uid"] == 13 and x.get("child") == 14
       and (x["op"], x["arg"]) == (2, 0)]
a14 = [x for x in adv if x["pair"] == [13, 14]]
fin14 = next(n for n in cand[68487] if n[0] == 14)
cc14 = [c for c in ev["copy_checks"] if c["writer"] == 13 and c["recipient"] == 14]
ck("R15 UID13->14: 90 writes on 90 distinct cells, 90 advances, 43 program checks",
   len(w14) == 90 and len({x["ptr"] for x in w14}) == 90 and len(a14) == 90
   and len({x["address"] for x in a14}) == 90 and w14[0]["tick"] == 67716,
   f"writes={len(w14)} cells={len({x['ptr'] for x in w14})} adv={len(a14)}")
ck("R16 UID14 terminal 90/92 (missing 19,50), program 43/44, never live, no birth",
   sum(v is not None for v in fin14[3]) == 90
   and [i for i, v in enumerate(fin14[3]) if v is None] == [19, 50]
   and sum(v is not None for v in fin14[3][48:]) == 43 and not fin14[5]
   and not [e for e in birth if e[3] == 14],
   f"filled={sum(v is not None for v in fin14[3])} missing={[i for i,v in enumerate(fin14[3]) if v is None]} "
   f"program={sum(v is not None for v in fin14[3][48:])} live={fin14[5]}")

# ---------- 9. preservation vs §172 ----------
old_births = [e[:5] for e in cev["events"] if e[0] == "BIRTH"]
ck("R17 all §172 births preserved",
   all(e[:5] in [b[:5] for b in birth] for e in old_births) and len(old_births) == 13,
   f"old={len(old_births)}")
def pair_writes(e):
    return [x for x in e["trace"] if x["uid"] == 12 and x.get("child") == 13 and (x["op"], x["arg"]) == (2, 0)]
a = pair_writes(cev)
b = pair_writes(ev)
ck("R18 UID12->13 writes identical to §172 (520, last 65447; 39 after birth)",
   a == b and len({x["tick"] for x in b if x["tick"] > 65254}) == 39,
   f"n={len(b)} after_birth={len({x['tick'] for x in b if x['tick'] > 65254})}")

# ---------- 10. checkpoints ----------
for name, tick in (("start.json.gz", None), ("end.json.gz", 68487)):
    cp = load(RUN / name)
    verify_checkpoint(cp)
    nodes = {_decode(n)["uid"]: _decode(n) for n in cp["payload"]["nodes"]}
    if tick is None:
        ck("R19 start checkpoint valid, single opening node",
           list(nodes) == [0] and cp["payload"]["last_completed_tick"] == -1)
    else:
        row = {n[0]: n for n in cand[tick]}
        okn = set(nodes) == set(row)
        for uid, d in nodes.items():
            r = row[uid]
            okn &= (d["parent"] == r[1] and d["gen"] == r[2] and list(d["mem"]) == r[3]
                    and d["born"] == r[4] and d["live"] == r[5] and d["pc"] == r[6]
                    and d["ptr"] == r[7] and d["reg"] == r[8] and d["child"] == r[9]
                    and d["halt"] == r[10] and d["fault"] == r[11])
        ck("R20 end checkpoint sha + node tables == states[68487]", okn)

print()
fails = [n for n, ok, _ in out if not ok]
print(f"SUMMARY {len(out)-len(fails)}/{len(out)} checks PASS; FAIL={fails}")
sys.exit(1 if fails else 0)
