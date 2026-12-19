"""§64 A: reproduce source-address census from sealed native events, zero engine steps."""
import gzip
import json
from collections import Counter, defaultdict
from pathlib import Path
import sys
ROOT = Path("artifacts/U1_FUTURE_STATE_CLOSURE")
path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "register_relative_jump/runs/base_u1/base_u1_events.json.gz"
with gzip.open(path, "rt", encoding="utf-8") as f:
    ev = json.load(f)
soft = {(e["tick"], e["uid"]) for e in ev["soft_events"]}
trace = {(e["tick"], e["uid"]): e for e in ev["trace"]}
latest, sources = {}, {}
for e in sorted(ev["trace"], key=lambda e: (e["tick"], e["uid"])):
    key = (e["tick"], e["uid"])
    if e["op"] == 2:
        sources[key] = latest.get(e["uid"])
    if e["op"] in (1, 6):
        latest[e["uid"]] = e
counts, changed = Counter(), Counter()
byband, byuid = defaultdict(Counter), defaultdict(Counter)
mismatch = 0
for w in ev["selfwrites_all"]:
    key = (w["tick"], w["writer"])
    t, s = trace.get(key), sources.get(key)
    cat = "UNKNOWN"
    if not t or t["op"] != 2 or t["arg"] != 1 or key in soft or t["reg"] != w["reg"] or w["new"] != w["reg"]:
        mismatch += 1
    elif s and (s["tick"], s["uid"]) not in soft:
        addr = s["ptr"] if s["op"] == 1 or s["arg"] > 7 else s["arg"]
        cat = ("READ" if s["op"] == 1 else "LOAD") + ("_same" if addr == w["ptr"] else "_diff")
    counts[cat] += 1
    changed[cat] += w["changed"]
    byband["program" if w["ptr"] >= 48 else "content"][cat] += 1
    byuid[w["writer"]][cat] += 1
print(json.dumps(dict(trace_count=len(ev["trace"]), flow_count=len(ev["flow_events"]),
    selfwrites=len(ev["selfwrites_all"]), write_trace_mismatch=mismatch,
    counts=counts, changed=changed, byband=byband, byuid=byuid), indent=2))
