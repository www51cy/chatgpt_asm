"""Offline successor screen, zero machine steps. Run from snapshot root."""
import gzip,json,hashlib,collections
from pathlib import Path
p=Path("artifacts/U1_FUTURE_STATE_CLOSURE")
a=p/"u1_evo/runs75_A_replication"; b=p/"result_relay/runs68/base_u1"
P=json.loads((p/"u1_evo/natural75.json").read_text())
for line in (a/"SHA256SUMS").read_text().splitlines():
    h,f=line.split(); assert hashlib.sha256((a/f).read_bytes()).hexdigest()==h
for f,k in [("base_u1_events.json.gz","events_hash"),("base_u1_states.jsonl.gz","states_hash")]:
    assert hashlib.sha256(gzip.open(b/f).read()).hexdigest()==P["baseline"][k]
births=[]
for d,f,s in [(a,"events.json.gz","states.jsonl.gz"),(b,"base_u1_events.json.gz","base_u1_states.jsonl.gz")]:
    e=json.load(gzip.open(d/f)); t=next(x[1] for x in e["events"] if x[0]=="BIRTH"); end=t+1094
    tr=[x for x in e["trace"] if x["uid"]==1 and x["tick"]>t]
    checks=[x for x in e["copy_checks"] if x["writer"]==1 and t<x["tick"]<=end]
    soft={x["tick"] for x in e["soft_events"] if x["uid"]==1}
    r=dict(birth=t,ops=dict(collections.Counter(x["op"] for x in tr if x["tick"]<=end)),checks=len(checks),actual_read_checks=sum(x["actual_read"] for x in checks),revivals=sum(x["uid"]==1 and t<x["tick"]<=end for x in e["revivals"]),first_halt_trace=next(x["tick"] for x in tr if x["op"]==5),first_seal_trace=next(x["tick"] for x in tr if x["op"]==4),soft_seal_trace_matches=sum(x["op"]==4 and x["tick"] in soft for x in tr),halt_end_rows=0,max_pending_fill=0,child2_full=None,child2_birth=next((x[1] for x in e["events"] if x[0]=="BIRTH" and x[3]==2),None))
    for line in gzip.open(d/s,"rt"):
        k,ns=json.loads(line); n=next((n for n in ns if n[0]==1),None); m=next((n for n in ns if n[0]==2),None)
        if k==t: births.append(n[3])
        if k==t+1:r["first_read_reg"]=n[8]
        if t<k<=end and n:r["halt_end_rows"]+=int(n[10])
        if m:
            fill=sum(v is not None for v in m[3])
            if not m[5]:
                r["max_pending_fill"]=max(r["max_pending_fill"],fill)
                if fill==92 and r["child2_full"] is None:r["child2_full"]=k
            if k==end:r["age_window_fill"]=fill
            if k==r["first_seal_trace"]:r["fill_at_first_seal_end"]=fill
    print(d.name,json.dumps(r,sort_keys=True))
print("birth content/program Hamming",sum(x!=y for x,y in zip(births[0][:48],births[1][:48])),sum(x!=y for x,y in zip(births[0][48:],births[1][48:])))
