"""Offline data joins and scheduling lower bounds only. No engine is imported."""
import csv,gzip,json,hashlib,math,collections as C,io
from pathlib import Path
if not __debug__:raise RuntimeError
base=Path(__file__).resolve().parent.parent
hist=base.parent/'U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200'
H=lambda x:hashlib.sha256(x).hexdigest()
def checked(path,digest):
 b=path.read_bytes();assert H(b)==digest,path;return b
for line in (base/'unified/SHA256SUMS').read_text().splitlines():
 h,name=line.split();checked(base/'unified'/name,h)
m=json.loads((base/'unified/manifest.json').read_bytes())['candidate_files_sha256']
assert len(m)==217 and H(''.join(f'{m[k]}  {k}\n' for k in sorted(m)).rstrip().encode())=='122462a95759516f208f7cd3a699d9c71fcaf0613d822f92a0eda01cbc02cda4'
for k,h in m.items():checked(base/'unified/candidate'/k,h)

for line in (hist/'SHA256SUMS').read_text().splitlines():
 h,k=line.split()
 b=(hist/k).read_bytes() if k=='status.json' else gzip.decompress((hist/(k+'.gz')).read_bytes())
 assert H(b)==h
 if k=='events.json':ev=json.loads(b)
 if k=='status.json':status=json.loads(b)
 if k=='states.jsonl':stream=io.BytesIO(b)
assert status['steps']==68488
def csvrows(name):return csv.DictReader(gzip.open(base/name,'rt'))
raw=list(csvrows('unified/paired.csv.gz'))
assert len(raw)==53660
def key(r):return tuple(int(r[k]) for k in ('tick','uid','pc','op','arg','ptr'))
assert C.Counter((r['src'],key(r)) for r in raw)==C.Counter((typ,key(x)) for typ,k in [('flow','flow_events'),('trace','trace')] for x in ev[k])
spend={(e['tick'],e['uid']):e['executed'] for e in ev['work_events'] if e['kind']=='spend'}
assert len(spend)==3550
birth={(e[1],e[2],e[3]):e for e in ev['events'] if e[0]=='BIRTH'}
grants={(e['tick'],e['producer'],e['uid']):e for e in ev['delivery_events'] if e['kind']=='grant'}
assert [[*k,e['relation_tick'],e['destination'],e['source'],e['stride']] for k,e in grants.items()]==json.loads((base/'resident_history/replay.json').read_text())['grants']
targets={(e['relation_tick'],u,v,e['destination']):(t,e) for (t,u,v),e in grants.items()}
prov=C.defaultdict(list)
for x in ev['provenance']:prov[x['tick'],x['writer'],x['recipient'],x['ptr']].append(x)
prev={};selected={};count=C.Counter();allAt=C.Counter();late=C.Counter();double=C.Counter();marks=[];bnds=[];source=[];wseen={};totals=C.Counter()
for i,r in enumerate(raw):
 t,u,pc,op,arg,k=key(r);v=int(r['child'] or -1);act=r['action'];fill='fill' in r['tags'].split(';')
 assert int(r['row'])==i
 count[t,u]+=1;allAt[t]+=1
 n=count[t,u];assert n<=2
 e=max(t,prev.get(u,-1)+1);prev[u]=e
 late[u]=max(late[u],e-t)
 prod=act in ('alloc_new','birth') or (act=='write' and arg==0)
 f=None
 if prod:
  f=max(t,selected.get(u,-1)+1);selected[u]=f
  totals['production']+=1;totals['production_delayed']+=int(f>t)
 if e>t:totals['delayed']+=1
 if n==2:
  double[u]+=1;totals['second_'+act]+=1
  assert (t,u) in spend
 if fill:
  assert prod;totals['fills']+=1;totals['late_fill']+=int(e>t);totals['second_fill']+=int(n==2)
 if act=='birth':
  assert (t,u,v) in birth
  bnds.append([u,v,t,e,e-t,f,late[u]])
 if prod and act=='write':
  if (t,u,v,k) in targets:
   bt,g=targets[t,u,v,k];p,=prov[t,u,v,k]
   assert (k-g['source'])%92==g['stride'] and math.gcd(92,g['stride'])==1
   assert fill==(p['old'] is None) and p['instruction_pc']==pc
   assert birth[bt,u,v][5][k-48]==p['new']
   source.append([u,v,t,i,k,p['old'],p['new'],g['source'],g['stride'],bt,n,e,f])
  wseen[u,v,k]=t
 if n==2 or e>t or prod:marks.append([i,t,u,n,act,int(fill),e,f,spend.get((t,u))])
assert len(source)==6 and len(bnds)==14 and totals['fills']==1290
post_writes=[]
second={(t,u):r for i,t,u,n,*r in marks if n==2}
assert set(second)=={k for k in count if count[k]==2}
rows=C.defaultdict(list)
for r in raw:rows[int(r['tick']),int(r['uid'])].append(r['src'])
cross=C.Counter((bool(x),len(rows[k]),rows[k][-1] if rows[k] else '-') for k,x in spend.items())
life={};seen=set();matrices=[]
for i,line in enumerate(stream):
 t,nodes=json.loads(line);assert t==i
 for row in nodes:
  uid=row[0];life[uid]=t
  for u,v,rt,index,k,old,new,src,d,bt,*_ in source:
   if v==uid and t in (rt-1,rt,bt):
    assert len(row[3])==92
    matrices.append([t,v,k,row[3][k],''.join('.' if x is None else str(x) for x in row[3])])
    seen.add((v,t))
    if t in (rt,bt):assert row[3][k]==new
    else:assert row[3][k]==old
assert i==68487 and len(seen)==18
def table(name,head,lines,z=False):
 buf=io.StringIO();w=csv.writer(buf,lineterminator='\n');w.writerow(head.split());w.writerows(lines);b=buf.getvalue().encode()
 if z:
  Path(name+'.gz').write_bytes(gzip.compress(b,mtime=0));Path('SHA256SUMS').write_text(H(b)+'  '+name+'\n')
 else:Path(name).write_bytes(b)
table('timing.csv','row tick uid occurrence action fill earliest production_only spend_trace',marks,True)
table('birth.csv','parent child tick earliest lag production_only max_lag_to_date',bnds)
table('grants.csv','parent child source_tick row target old value source stride birth ordinal earliest production_only',source)
table('matrix.csv','tick uid cell value material',matrices)
# Treat the withdrawal row as a valid last instruction. End-of-tick occupancy excludes it.
end={u:life[u] for u in life}
for r in raw:
 if r['action']=='release_clear':
  u=int(r['uid']);end[u]=max(end[u],int(r['tick']))
for x in ev['exchange_events']:end[x['retired']]=max(end[x['retired']],x['tick'])
table('life.csv','uid double peak_lag last_posttick last_allowed last_earliest',[[u,double[u],late[u],life[u],end[u],prev[u]] for u in sorted(prev)])
for u,v,rt,index,k,old,new,src,d,bt,*_ in source:
 matched=[p for p in ev['provenance'] if p['writer']==u and p['recipient']==v and p['ptr']==k]
 assert max(p['tick'] for p in matched if p['tick']<=bt)==rt
 assert max(p['tick'] for p in matched)==wseen[u,v,k]
 for p in matched:
  if p['tick']>bt:post_writes.append([u,v,k,p['tick'],p['old'],p['new']])
table('post_birth.csv','parent child k tick old new',post_writes)
assert all(any(':'+k in x for x in status['mro']) for k in ['PendingSlotStepPool','PendingSlotReusePool','RecursiveDeliveryPool'])
alloc={(e[2],e[3]):e[1] for e in ev['events'] if e[0]=='ALLOC'}
born={(u,v):t for t,u,v in birth}
adv=C.Counter()
for x in ev['delivery_events']:
 if x['kind']=='advance':
  pair=tuple(x['pair']);assert alloc[pair]<=x['tick']<born.get(pair,68488)
  adv[pair]+=1
# Build the eligibility map without consulting work, pending_slot_events or second rows.
eligible={v for t,u,v in grants if adv[u,v]>0}
retired={x['child']:x['tick'] for x in ev['exchange_events']}
def windows():
 for (u,v),a in alloc.items():
  stop=born.get((u,v),68488)
  if u in retired and not any(retired[u]<t<=a and p==u for t,p,_ in birth):
   yield u,v,max(a,retired[u]+1),stop,'retired'
  elif u in eligible:yield u,v,a+1,stop,'pending'
windows=list(windows())
assert sorted((u,v,start-1) for u,v,start,_,typ in windows if typ=='pending')==sorted((*x['pair'],x['tick']) for x in ev['pending_slot_events'] if x['kind']=='charge')
bytick=C.defaultdict(list)
for i,r in enumerate(raw):bytick[int(r['tick'])].append((i,int(r['uid']),r))
owners={};byedge=C.defaultdict(C.Counter);supply=[]
for u,v,start,stop,typ in windows:
 for t in range(start,stop):
  assert (t,u) not in owners
  owners[t,u]=v
assert spend.keys()<=owners.keys()
first={}
for r in raw:first.setdefault((int(r["tick"]),int(r["uid"])),r["action"])
predicted={key for key in owners if key in first and first[key]!="halt"}
assert predicted==set(spend)
for t,grp in bytick.items():
 used=set();seen_u=set()
 for i,u,r in grp:
  if u in seen_u:
   v=owners[t,u];assert (t,u) in spend and count[t,v]==0
   byedge[u,v]['extra']+=1;byedge[u,v]['fill']+=int('fill' in r['tags'].split(';'))
   assert (r['src']=='trace')==spend[t,u]
   supply.append([i,t,u,v,r['src'],r['action'],int(spend[t,u])])
  else:v=u
  assert v not in used;used.add(v);seen_u.add(u)
 assert len(used)<=3
for (t,u),flag in spend.items():byedge[u,owners[t,u]]['spend']+=1
for t,nodes in map(json.loads,io.BytesIO(stream.getvalue())):
 for node in nodes:
  u=node[0]
  if (t,u) not in spend:continue
  v=owners[t,u];pending,=[x for x in nodes if x[0]==v]
  assert node[5] and node[9]==v and pending[1]==u and not pending[5]
  byedge[u,v]['checked']+=1
assert sum(z['checked'] for z in byedge.values())==3550
table('ownership.csv','parent pending start exclusive_end origin spend second second_fill',[[u,v,a,z,kind,byedge[u,v]['spend'],byedge[u,v]['extra'],byedge[u,v]['fill']] for u,v,a,z,kind in windows])
table('routing.csv','row tick producer pending src action trace_flag',supply)
readers=[]
for u,v,rt,index,k,old,new,src,d,bt,*_ in source:
 pc=(k-48)//4
 seq=[r for r in raw if int(r['uid'])==v and int(r['pc'])==pc and int(r['tick'])>bt]
 initial=birth[bt,u,v][5][4*pc:4*pc+4];w=sum(a*3**(3-i) for i,a in enumerate(initial))
 until=min([p[3] for p in post_writes if p[1]==v]+[68488])
 hits=[r for r in seq if int(r['raw_word'])==w and int(r['tick'])<until]
 readers.append([v,k,pc,w,until,len(seq),len(hits),sum(r['result']=='soft_fault' for r in hits),hits[0]['tick'] if hits else '',sum(n for (p,c),n in adv.items() if p==v)])
table('readers.csv','child cell pc birth_word cutoff all_pc_visits matching_before_cut soft first_match outgoing_advances',readers)
print(json.dumps(dict(totals=totals,double=sum(double.values()),groups=len(count),max_rows_per_tick=max(allAt.values()),ticks_over3=sum(v>3 for v in allAt.values()),work_cross=[[*k,v] for k,v in sorted(cross.items())],births_delayed=sum(x[4]>0 for x in bnds),after_lifetime=[u for u in prev if prev[u]>end[u]],after_tape=[u for u in prev if prev[u]>=68488],eligible=sorted(eligible),predicted_spend=len(predicted),matched=len(supply)),indent=2))
