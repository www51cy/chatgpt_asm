"""Zero-tick verification of §118 reconvergence and actual material sources."""
import collections, csv, gzip, json
from run118 import P,RAW,OUT,T,END,H,enc,r,inspect,preflight
x=inspect();assert x==json.loads((P/'evidence118.json').read_text())
A=dict(map(json.loads,gzip.open(RAW/'fact/states.jsonl.gz','rt')));B=dict(map(json.loads,gzip.open(OUT/'00/states.jsonl.gz','rt')))
assert list(B)==list(range(T,END+1)); assert [t for t in B if A[t]!=B[t]]==[3352,3353]
node=lambda s,t,u:next(n for n in s[t] if n[0]==u)
changes=[]
for t in (3352,3353,3354):
    assert [n[:3]+n[4:] for n in A[t]]==[n[:3]+n[4:] for n in B[t]]
    changes.append([t,[(n[0],i,v,w) for n,m in zip(A[t],B[t]) for i,(v,w) in enumerate(zip(n[3],m[3])) if v!=w]])
assert changes==[[3352,[(2,6,0,1),(2,42,1,2)]],[3353,[(2,6,2,1)]],[3354,[]]]
a,b=[r.read_checkpoint(d/'end.json')['payload'] for d in (RAW/'fact',OUT/'00')];assert [k for k in a if a[k]!=b[k]]==['run_id']
E=json.load(gzip.open(RAW/'fact/events.json.gz'));F=json.load(gzip.open(OUT/'00/events.json.gz'));assert [e for e in E['events'] if e[0]=='BIRTH']==[e for e in F['events'] if e[0]=='BIRTH']
assert next(t for t,s in B.items() if any(n[0]==3 and all(v is not None for v in n[3]) for n in s))==6090
# Same-address READ source has an actual dispatch and receipt; check exact values of
# source and target using tick-end rows, while noting this is not a full slot-preimage certificate.
rows=list(csv.DictReader((P/'successor118.csv').open()));last={int(q['address']):q for q in rows};assert len(rows)==129 and len(last)==44
classify=lambda q:'READ_same' if q['source_op']=='1' and q['actual_read']=='True' else 'READ_other' if q['source_op']=='1' else 'LOAD_immediate5'
all_counts=collections.Counter(map(classify,rows));last_counts=collections.Counter(map(classify,last.values()));assert dict(all_counts)=={'READ_same':26,'READ_other':23,'LOAD_immediate5':80};assert dict(last_counts)=={'READ_same':17,'READ_other':11,'LOAD_immediate5':16}
assert all(q['source_addr']=='5' for q in rows if q['source_op']=='6');assert all(last[i]['source_addr']=='5' for i in range(72,76))
# Direct compare actual value at source tick end, not just label in provenance.
source_matches=0
for q in rows:
    s=node(A,int(q['source_tick']),2);v=s[3][int(q['source_addr'])];source_matches+=v==int(q['new'])
print(enc(dict(equal_node_rows=2740,reconverge_tick=3354,changes=changes,endpoint_payload_difference=['run_id'],birth_exact=True,all_source_counts=all_counts,last_source_counts=last_counts,source_tick_end_matches=source_matches,source_tick_end_total=len(rows),whole_machine_steps=0)))
