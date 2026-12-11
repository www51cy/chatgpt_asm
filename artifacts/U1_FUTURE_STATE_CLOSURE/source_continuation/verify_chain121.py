"""Zero-tick actual source-consumer chain verification from sealed ledgers."""
import csv,gzip,json
from run121 import P,OUT,f,enc
A=dict(map(json.loads,gzip.open(f.OUT/'states.jsonl.gz','rt')));B=dict(map(json.loads,gzip.open(OUT/'states.jsonl.gz','rt')))
E=json.load(gzip.open(f.OUT/'events.json.gz'));F=json.load(gzip.open(OUT/'events.json.gz'))
node=lambda s,t,u:next(n for n in s[t] if n[0]==u)
tr={(x['tick'],x['uid']):x for x in F['trace']};flow={(x['tick'],x['uid']):x for x in F['flow_events']}
assert all(A[t]==B[t] for t in range(3352,13424))
assert tr[13424,3]['op']==2 and tr[13424,3]['reg']==2 and tr[13425,3]['op']==1 and tr[13425,3]['ptr']==43
assert node(B,13425,3)[8]==1 and node(B,13425,3)[3][43]==1
assert flow[13426,3]['op']==8 and flow[13426,3]['next_pc']==1
assert tr[13427,3]['op']==2 and tr[13427,3]['arg']==0 and tr[13427,3]['ptr']==43 and tr[13427,3]['reg']==1
assert not any(x['uid']==3 and x['op'] in (1,6) and 13425<x['tick']<13427 for x in F['trace'])
assert node(B,13426,4)[3][43]==2 and node(B,13427,4)[3][43]==1
assert all(node(A,t,4)[3][43]==2 and node(B,t,4)[3][43]==1 for t in range(13427,26246))
# Complete matrix difference, all nodes/all cells; do not infer equality from fill counts.
memdiff=[]
for t in B:
    a,b={n[0]:n for n in A[t]},{n[0]:n for n in B[t]};assert a.keys()==b.keys()
    d=[(u,i,v,w) for u,n in a.items() for i,(v,w) in enumerate(zip(n[3],b[u][3])) if v!=w]
    assert d==([] if t<13427 else [(4,43,2,1)])
    if t in (13424,13425,13426,13427,26245):memdiff.append([t,d])
for u in (0,3):assert node(A,26245,u)==node(B,26245,u)
assert [x for x in E['events'] if x[0]=='BIRTH']==[x for x in F['events'] if x[0]=='BIRTH']
assert set(k for k in E if E[k]!=F[k])=={'trace','flow_events'}
assert not any(x['writer']==3 and x['recipient']==4 and x['actual_read'] for x in F['copy_checks'])
# A content WRITE is not covered by the native program copy_check ledger.
assert not any(x['tick']==13427 and x['writer']==3 for x in F['copy_checks'])
with (P/'chain121.csv').open('w',newline='') as z:
    w=csv.writer(z,lineterminator='\n');w.writerow(['tick','uid','pc','ptr','reg','child43_fact','child43_candidate'])
    for t in (13424,13425,13426,13427,26245):
        n=node(B,t,3);w.writerow([t,3,*n[6:9],node(A,t,4)[3][43],node(B,t,4)[3][43]])
print(enc(dict(content_read_tick=13425,content_read_value=1,jump_tick=13426,content_write_tick=13427,retained_address=[4,43],retained_value_fact=2,retained_value_candidate=1,retained_rows=26245-13427+1,memory_differences=memdiff,unchanged_common_ledgers=24,changed_common_ledgers=['trace','flow_events'],program_validated_checks=0,steps=0)))
