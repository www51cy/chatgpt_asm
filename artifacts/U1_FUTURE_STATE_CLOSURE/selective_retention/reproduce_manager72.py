import gzip,json,zlib
from pathlib import Path
raw=gzip.decompress(Path("artifacts/U1_FUTURE_STATE_CLOSURE/result_relay/runs68/base_u1/base_u1_events.json.gz").read_bytes())
assert len(raw)==5614597 and zlib.crc32(raw)==0x502c8cfb
e=json.loads(raw)
for uid,ch,start,stop in [(4,5,58189,61664),(5,6,61668,64702),(6,7,64706,68244)]:
    cs=[x for x in e["copy_checks"] if x["writer"]==uid and x["recipient"]==ch and start<=x["tick"]<=stop and x["actual_read"] and x["source"]["pc"]==4 and x["pc"]==1]
    tr=[x for x in e["trace"] if x["uid"]==uid]
    fl=[x for x in e["flow_events"] if x["uid"]==uid and x["op"]==7]
    soft={x["tick"] for x in e["soft_events"] if x["uid"]==uid}
    valid=joint=distinct=0
    for c in cs:
        t=c["source"]["tick"]
        if not any(x["tick"]==t and x["op"]==1 and x["pc"]==4 for x in tr) or t in soft or any(t<x["tick"]<c["tick"] and x["op"] in (1,6) for x in tr): continue
        valid+=1
        f=[x for x in fl if t<x["tick"]<c["tick"]]
        joint+=bool(f)
        distinct+=any(x["arg"]%11!=0 and not x["fault"] for x in f)
    print(uid,ch,len(cs),valid,joint,distinct)
