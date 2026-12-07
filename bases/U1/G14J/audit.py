import json,collections as C,bisect
from pathlib import Path
D=json.loads(Path('ref11.json').read_text());T=json.loads(Path('trace.json').read_text());trace={(e['uid'],e['tick']):e for e in T};assert len(trace)==len(T)
birth={e[3]:e for e in D['events'] if e[0]=='BIRTH'};bm={int(k):v for k,v in D['birthmem'].items()}
last={}; writes=C.defaultdict(list)
for e in birth.values():
 _,t,p,u,*_=e;ws={w['address']:w for w in D['copy_writes'] if w['writer']==p and w['recipient']==u and w['tick']<t};assert set(ws)==set(range(92));assert [ws[i]['write_value'] for i in range(92)]==bm[u];last[u]=ws
for g in D['gate']:
 if g['address']>=48 and g['changed']:writes[g['uid'],g['address']].append((g['tick'],'gate',g['new']))
for w in D['selfwrites']:
 if w['ptr']>=48 and w['changed']:writes[w['writer'],w['ptr']].append((w['tick'],'self',w['new']))
exp={(w['recipient'],w['tick'],w['address']) for w in D['exposures']}
for w in D['copy_writes']:
 if w['address']>=48 and w['old_value']!=w['write_value']:
  writes[w['recipient'],w['address']].append((w['tick'],'exposure' if (w['recipient'],w['tick'],w['address']) in exp else 'copy',w['write_value']))
for v in writes.values():v.sort()
def origin(u,a,t,value):
 # Strictly after birth; prebirth writes represented by birth snapshot. Same-tick writes excluded.
 b=birth[u][1];v=[r for r in writes[u,a] if b<r[0]<=t]
 if v and (v[-1][0]==t or (len(v)>1 and v[-2][0]==v[-1][0])):return ('ambiguous',u,t,a)
 if v:
  s,k,x=v[-1];assert x==value,(u,a,t,x,value);return (k,u,s,a)
 assert bm[u][a]==value
 if u==9:return ('birth9',u,b,a)
 w=last[u][a];assert w['actual_read'] and w['source_address']==a and w['source_value']==value
 return origin(w['writer'],a,w['source_tick'],value)
def sem(c):
 o=3*c[0]+c[1];a=3*c[2]+c[3];return (o,0 if o in (0,1,4,5) else a%2 if o==2 else (0,2,3)[a%3] if o==3 else a)
def trsem(e):return (e['op'],0 if e['op'] in (0,1,4,5) else e['arg'])
rows=[]; summary={}
for u in (10,11,12):
 p=birth[u][2];b=birth[u][1];cells=[]
 for a in range(48,92):
  w=last[u][a];assert w['actual_read'] and w['source_op']==1 and w['source_address']==a and w['source_value']==w['write_value'];r=trace[p,w['source_tick']];z=trace[p,w['tick']];assert r['op']==1 and r['ptr']==a and z['op']==2 and z['arg']==0 and z['ptr']==a and z['reg']==w['write_value']
  orig=origin(p,a,w['source_tick'],w['write_value']);cells.append(dict(a=a,read=w['source_tick'],write=w['tick'],value=w['write_value'],origin=orig))
 inst=[];ps={sem(bm[p][a:a+4]) for a in range(48,92,4)}
 for pc,a in enumerate(range(48,92,4)):
  s=sem(bm[u][a:a+4]);q=sem(bm[p][a:a+4]);first_change=min((z[0] for i in range(a,a+4) for z in writes[u,i] if z[0]>b),default=160000)
  fetched=[e for e in T if e['uid']==u and e['pc']==pc and b<e['tick']<first_change];assert all(trsem(e)==s for e in fetched),(u,pc,s,fetched[:1]);inst.append(dict(pc=pc,birth_code=bm[u][a:a+4],parent_code=bm[p][a:a+4],semantic=list(s),changed=s!=q,new_vs_parent_birth_set=s not in ps,first_change=first_change,fetches_before_change=len(fetched),first_fetch=fetched[0] if fetched else None,origins=[c['origin'] for c in cells if a<=c['a']<a+4]))
 rows.append(dict(parent=p,child=u,birth=b,cells=cells,instructions=inst));summary[str(u)]=dict(origins=dict(C.Counter(c['origin'][0] for c in cells)),raw_changed=sum(i['birth_code']!=i['parent_code'] for i in inst),semantic_changed=sum(i['changed'] for i in inst),changed_fetched=sum(i['changed'] and i['fetches_before_change']>0 for i in inst),novel_fetched=sum(i['new_vs_parent_birth_set'] and i['fetches_before_change']>0 for i in inst))
print(json.dumps(summary,indent=2));Path('results.json').write_text(json.dumps(dict(summary=summary,rows=rows),indent=2))
