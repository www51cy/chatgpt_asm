"""Zero-tick diagnosis of the UID12->UID13 gap from the sealed §168 raw.

Reads only artifacts/U1_FUTURE_STATE_CLOSURE/pending_slot_step/run168.
Does not import run168/verify168/audit168, does not execute the engine.

Question: why does the second cycle (UID12 -> UID13) score 0 relation
advances even with 3,961 extra second slots?
"""
import gzip
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RUN = ROOT / "artifacts/U1_FUTURE_STATE_CLOSURE/pending_slot_step/run168"

checks = []


def ck(name, ok, detail=""):
    checks.append((name, bool(ok), detail))
    print(("PASS" if ok else "FAIL"), name, detail)


events = json.load(gzip.open(RUN / "events.json.gz", "rt"))
states = {}
with gzip.open(RUN / "states.jsonl.gz", "rt") as stream:
    for line in stream:
        row = json.loads(line)
        states[row[0]] = row[1]

alloc = [e for e in events["events"] if e[0] == "ALLOC"]
birth = [e for e in events["events"] if e[0] == "BIRTH"]
grants = [x for x in events["delivery_events"] if x["kind"] == "grant"]
advances = [x for x in events["delivery_events"] if x["kind"] == "advance"]

# D1 - UID13 is allocated but never born.
ck("D1 UID13 ALLOC@64435, no BIRTH with child 13",
   ["ALLOC", 64435, 12, 13] in alloc
   and not [e for e in birth if e[2] == 12 and e[3] == 13],
   f"alloc={alloc[-1:]} births_to_13={len([e for e in birth if e[3] == 13])}")

# D2 - UID13 never runs and never fills.
rows13 = [(t, next(n for n in states[t] if n[0] == 13))
          for t in sorted(states) if any(n[0] == 13 for n in states[t])]
fills = [(t, sum(v is not None for v in n[3])) for t, n in rows13]
max_fill = max(f for _, f in fills)
filled = [i for i, v in enumerate(rows13[-1][1][3]) if v is not None]
program_cells = sum(v is not None for v in rows13[-1][1][3][48:])
ck("D2 UID13 max fill 1 (cell 27), program 0/44, never live",
   max_fill == 1 and filled == [27] and program_cells == 0
   and not any(n[5] for _, n in rows13),
   f"max_fill={max_fill} filled={filled} program={program_cells} live_ticks={sum(n[5] for _, n in rows13)}")

# D3 - delivery relations are instantiated only at a birth; UID13 has none.
birth_ticks = {e[3]: e[1] for e in birth}
tied = all(g["tick"] == birth_ticks.get(g["uid"]) for g in grants)
ck("D3 all 4 grants tied to their uid's birth tick; no grant for UID13",
   tied and not [g for g in grants if g["uid"] == 13]
   and [g["uid"] for g in grants] == [9, 10, 11, 12],
   f"grants={[(g['uid'], g['tick']) for g in grants]}")

# D4 - no advance for (12,13).
by_pair = Counter(tuple(x["pair"]) for x in advances)
ck("D4 (12,13) advances == 0", by_pair[12, 13] == 0, f"{dict(by_pair)}")

# D5 - no program-band copy_checks for UID12; content writes are not recorded here.
def checks_between(writer, recipient):
    return [c for c in events["copy_checks"]
            if c["writer"] == writer and c["recipient"] == recipient]

cc_1 = checks_between(10, 12)
cc_2 = checks_between(12, 13)
ptrs_1 = sorted({c["ptr"] for c in cc_1})
ck("D5 copy_checks 10->12 = 106 over 44 program cells 48..91, 12->13 = 0",
   len(cc_1) == 106 and ptrs_1 == list(range(48, 92))
   and Counter(c["source"]["op"] for c in cc_1) == {1: 55, 6: 51}
   and len(cc_2) == 0,
   f"first={len(cc_1)}/{len(ptrs_1)} cells second={len(cc_2)}")

# D6 - count native READ and LOAD separately before interpreting write provenance.
tr2 = [t for t in events["trace"] if t["uid"] == 12 and t.get("child") == 13]
wr = [t for t in tr2 if t["op"] == 2 and t["arg"] == 0]
seals = [t for t in tr2 if t["op"] == 4]
reads = [t for t in tr2 if t["op"] == 1]
loads = [t for t in tr2 if t["op"] == 6]
ck("D6 UID12->13: 562 writes all ptr 27/reg 1, 557 SEAL attempts, first READ before first LOAD",
   len(wr) == 562 and {t["ptr"] for t in wr} == {27} and {t["reg"] for t in wr} == {1}
   and len(seals) == 557 and len(reads) == 1 and loads and reads[0]["tick"] < wr[0]["tick"] < loads[0]["tick"],
   f"writes={len(wr)} ptr={sorted({t['ptr'] for t in wr})} reg={sorted({t['reg'] for t in wr})} "
   f"seals={len(seals)} reads={len(reads)} loads={len(loads)}")

# D7 - the second cycle did receive its extra slots.
owner = Counter((r["tick"], r["uid"])
                for key in ("trace", "flow_events") for r in events[key])
second = [t for t in range(64435, 68488) if owner[t, 12] > 1]
ck("D7 UID12 second slots in 64436..68487 == 3961, each exactly 2",
   len(second) == 3961 and all(owner[t, 12] == 2 for t in second)
   and second[0] == 64436,
   f"count={len(second)} first={second[0]} last={second[-1]}")

# D8 - the tape ends with UID13 still unformed.
ck("D8 at final tick 68487 UID13 exists, fill 1, program 0/44",
   rows13[-1][0] == 68487 and max_fill == 1 and program_cells == 0,
   f"last_tick={rows13[-1][0]}")

print()
fails = [n for n, ok, _ in checks if not ok]
print(f"SUMMARY {len(checks)-len(fails)}/{len(checks)} checks PASS; FAIL={fails}")
sys.exit(1 if fails else 0)
