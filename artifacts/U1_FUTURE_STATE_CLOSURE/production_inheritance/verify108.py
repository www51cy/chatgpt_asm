"""Offline verify eight arms, no new machine ticks."""
import copy,csv,gzip,json
from run108 import P,ROOT,H,split,enc,read_checkpoint
D=P/'run108';J=json.loads((P/'protocol108.json').read_text());S=json.loads((D/'summary.json').read_text());old={};donor={};events={};out={}
for l in (D/'SHA256SUMS').read_text().splitlines():
 h,f=l.split(maxsplit=1);assert H(D/f)==h
for bg,folder in [('105','mature_coverage'),('106','read_boundary_coverage')]:
 d=P.parent/folder/'original';cut=J['birth_cuts'][bg]
 for l in (d/'SHA256SUMS').read_text().splitlines():
  h,f=l.split(maxsplit=1);assert H(d/f)==h
 old[bg]={t:n for t,n in map(json.loads,gzip.open(d/'states.jsonl.gz','rt')) if t<=J['end']};events[bg]=json.load(gzip.open(d/'events.json.gz'));donor[bg]=next(n[3] for n in old[bg][cut] if n[0]==1)
assert read_checkpoint(D/'105-birth.json')==read_checkpoint(P/'run107/105-birth.json')
assert [i for i in range(92) if donor['105'][i]!=donor['106'][i]]==[2,4,7,8,46,74]
n=0;mat=[]
with (D/'attempts.jsonl').open() as f:
 for bg in ('105','106'):
  cut=J['birth_cuts'][bg];base=read_checkpoint(D/(bg+'-birth.json'))
  if bg=='106':
   for t in range(cut+1):
    n+=1;assert json.loads(next(f))==['attempt','106-prefix',t,n];assert json.loads(next(f))==['done','106-prefix',t,n]
  for c in ('105','106'):
   for g in ('105','106'):
    a=bg+'-'+c+'-'+g;d=D/a;rows=dict(map(json.loads,gzip.open(d/'states.jsonl.gz','rt')));ev=json.load(gzip.open(d/'events.json.gz'));start=read_checkpoint(d/'start.json');end=read_checkpoint(d/'end.json');expected=copy.deepcopy(base['payload']);nd=next(x for x in expected['nodes'] if dict(x['items'])['uid']==1);dict(nd['items'])['mem']['items'][:]=donor[c][:48]+donor[g][48:];assert start['payload']==expected
    assert list(rows)==list(range(cut+1,J['end']+1)) and end['payload']['next_tick']==J['end']+1
    for t in rows:
     n+=1;assert json.loads(next(f))==['attempt',a,t,n];assert json.loads(next(f))==['done',a,t,n]
    if bg==c==g:
     assert all(v==old[bg][t] for t,v in rows.items())
     assert all(v==split(k,events[bg][k],J['end'],events[bg])[len(split(k,events[bg][k],cut,events[bg])):] for k,v in ev.items())
    b=[x for x in ev['events'] if x[0]=='BIRTH'];z=[x for x in ev['copy_checks'] if x['actual_read'] and x['writer']==1 and x['recipient']!=1];terminal=rows[J['end']];child=next(x for x in terminal if x[1]==1);m=child[3];fills=[sum(v is not None for v in m[:48]),sum(v is not None for v in m[48:])];assert dict(next(x['items'] for x in end['payload']['nodes'] if dict(x['items'])['uid']==child[0]))['mem']['items']==m
    r=dict(births=[x[:5] for x in b],checks=len(z),addresses=len({x['ptr'] for x in z}),rule_carries=sum(x[1][0]==1 for x in ev['rule_carries']),address_consumes=sum(x['kind']=='consume' and x['pair'][0]==1 for x in ev['address_events']),coverage=sum(x['kind'] in ('advance','read_advance') and x['pair'][0]==1 for x in ev['coverage_events']),child_fills=[sum(fills)],control=bg==c==g);assert r==S['arms'][a]
    out[a]=dict(r,fills=fills,birth_programs=[x[5] for x in b]);mat.append([a,child[0],*fills,json.dumps([i for i,v in enumerate(m) if v is None])])
 assert json.loads(next(f))==['end',n,n] and not f.read()
assert n==S['issued']==S['done']==9545
assert out['105-105-105']['birth_programs']==out['105-105-106']['birth_programs']
with (P/'matrix108.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['arm','uid','content_filled','program_filled','missing']);w.writerows(mat)
print(enc(dict(steps=n,attempt_rows=2*n+1,arms=out,offline_steps=0,control_ledgers=23,raw_files=36)))
