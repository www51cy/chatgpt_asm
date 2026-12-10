"""Read-only comparison of actual capture opportunities, before and after each tick."""
import collections,gzip,json
from run108 import P,H,enc
root=P.parent;out={}
for name,d,manifest in [('105-natural',root/'mature_coverage/original',root/'mature_coverage/original'),('106-natural',root/'read_boundary_coverage/original',root/'read_boundary_coverage/original'),('108-a',P/'run108/106-105-105',P/'run108'),('108-b',P/'run108/106-105-106',P/'run108')]:
    hs={f:h for h,f in (x.split(maxsplit=1) for x in (manifest/'SHA256SUMS').read_text().splitlines())}
    for f in ('events.json.gz','states.jsonl.gz'):assert H(d/f)==hs[str((d/f).relative_to(manifest))]
    ev=json.load(gzip.open(d/'events.json.gz'));cap=[e for e in ev['address_events'] if e['kind']=='capture'];ts={e['tick']+k for e in cap for k in (-1,0)}
    rows={t:{n[0]:n for n in ns} for t,ns in map(json.loads,gzip.open(d/'states.jsonl.gz','rt')) if t in ts};counts=collections.Counter();first={}
    checks={(e['tick'],e['writer'],e['recipient'],e['ptr']) for e in ev['copy_checks'] if e['actual_read']}
    for e in cap:
        t=e['tick'];u,c=e['pair'];p=e['token'][1];r=45+(p-48)%3;assert (t,u,c,p) in checks
        b=rows[t-1][c][3][r] is None;a=rows[t][c][3][r] is None;counts[f'{int(b)}{int(a)}']+=1
        if b and a:first.setdefault((u,c,r),[t,rows[t][u][3][r]])
    out[name]=dict(captures=len(cap),blank_pre_post_counts=dict(counts),first_blank=[list(k)+v for k,v in sorted(first.items())])
print(enc(out))
