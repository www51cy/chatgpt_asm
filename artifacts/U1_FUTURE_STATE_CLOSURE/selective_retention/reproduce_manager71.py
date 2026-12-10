#!/usr/bin/env python3
"""§71 offline raw-event aggregation; run from repository root; zero machine calls."""
import gzip,json,zlib
from pathlib import Path
p=Path("artifacts/U1_FUTURE_STATE_CLOSURE/result_relay/runs68/base_u1/base_u1_events.json.gz")
raw=gzip.decompress(p.read_bytes())
assert len(raw)==5614597 and zlib.crc32(raw)==0x502c8cfb
e=json.loads(raw)
out=[]
for _,t,pa,ch,gen,prog in (x for x in e["events"] if x[0]=="BIRTH"):
    al=next(x[1] for x in e["events"] if x[0]=="ALLOC" and x[3]==ch)
    cs=[x for x in e["copy_checks"] if x["writer"]==pa and x["recipient"]==ch and al<=x["tick"]<=t and x["actual_read"]]
    bs=[x for x in e["blocks"] if x["uid"]==pa and cs and cs[0]["tick"]<x["tick"]<=t]
    tr=[x for x in e["trace"] if x["uid"]==ch and x["tick"]>t]
    ns=[x for x in e["copy_checks"] if x["writer"]==ch and x["recipient"]!=ch and x["tick"]>t and x["actual_read"]]
    out.append(dict(parent=pa,child=ch,generation=gen,birth=t,alloc=al,actual_read_checks=len(cs),first_check=cs[0]["tick"] if cs else None,first_block=bs[0]["tick"] if bs else None,blocks_after_first_check_through_birth=len(bs),child_trace_after_birth=len(tr),child_READ_after_birth=sum(x["op"]==1 for x in tr),child_first_next_check=ns[0]["tick"] if ns else None,child_next_checks=len(ns),child_blocks_after_birth=sum(x["uid"]==ch and x["tick"]>t for x in e["blocks"])))
print(json.dumps(out,indent=2))
