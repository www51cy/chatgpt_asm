"""§66 A JSON secondary audit, no machine imports or steps."""
import json
from pathlib import Path
j=json.loads((Path(__file__).parent/'evidence/native_rule_relay_scan.json').read_text())
m=[[0,0],[0,0]]
for x in j['active_donor_near_misses']:
    a=x['t1_donor_d']==x['e'] and x['t1_g_d']!=0
    b=x['t1_donor_i'] is not None and x['t1_donor_i']!=x['d'] and x['t1_g_i']!=0
    m[int(a)][int(b)]+=1
assert m==[[12,3],[1,0]]
assert j['funnel']['n_copies']==sum(v for k,v in j['funnel'].items() if k!='n_copies')==290
n=0
for i in range(3):
    for d in range(3):
        if d==i: continue
        for e in range(3):
            if e in (i,d): continue
            for k in range(3):
                if k in (i,d): continue
                assert k==e
                n+=1
assert n==6
print(m,n)
