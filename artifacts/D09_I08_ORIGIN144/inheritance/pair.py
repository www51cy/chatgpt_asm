"""Run from repository root, passing the pinned M5 CORE zip."""
import json,gzip,hashlib,sys,csv,zipfile,collections,tempfile,subprocess
from pathlib import Path
assertions=__debug__
if not assertions:raise RuntimeError('assertions required')
H=lambda b:hashlib.sha256(b).hexdigest()
out=Path(__file__).resolve().parent
u=Path('artifacts/U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200/')
raw={}
for l in (u/'SHA256SUMS').read_text().splitlines():
 h,k=l.split()
 b=(u/k).read_bytes() if k=='status.json' else gzip.decompress((u/(k+'.gz')).read_bytes())
 assert H(b)==h
 raw[k]=b
e=json.loads(raw['events.json']);s=json.loads(raw['status.json'])
for k,n in [('start',0),('end',68488)]:
 d=json.loads(raw[k+'.json']);p=d['payload']
 assert d['sha256']==s[k] and p['pool_mro']==s['mro'] and p['next_tick']==n
 if not n:root=dict(p['nodes'][0]['items'])['mem']['items']
assert root[48:]==[0]*44
assert raw['attempts.jsonl'].splitlines()==[f'["{a}",{t}]'.encode() for t in range(68488) for a in ('attempt','done')]
z=Path(sys.argv[1])
assert H(z.read_bytes())=='e8a13146289e9aabc1bd39d7e67314b17c4bea18a42c25827a540b5ddc42a766'
tmp=tempfile.TemporaryDirectory();work=Path(tmp.name)
segments=[]
with zipfile.ZipFile(z) as f:
 for name in sorted(f.namelist()):
  if name.startswith('design/'):f.extract(name,work)
  if name.startswith('run/integrated/writer/segments/') and name.endswith('.jsonl.gz'):segments.append(f.read(name))
for name in ['d04_origin_lineage.csv','d04_origin_fills.csv']:
 assert (work/'design'/name).read_bytes()==Path('design',name).read_bytes()
pack=gzip.decompress((out.parent/'suffix/live_integration/once_aa06b534/delta/integrated/packs/group-08.pack.gz').read_bytes())
assert H(pack)=='6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771'
off=16+int.from_bytes(pack[8:16],'big')
for name,i,n,h in sorted(json.loads(pack[16:off])['rows']):
 if name.endswith('.jsonl.gz'):
  b=pack[off+i:off+i+n];assert H(b)==h
  segments.append(b)
pairs=[];j=0
for b in segments:
 for l in gzip.decompress(b).splitlines(True):
  r=json.loads(l);j+=1
  assert r['index']==j and (j==1 or (r['prev'],r['before'])==(prev,after))
  prev=H(l);after=r['after']
  if j%17==13:pre=r['state']['state']
  if j%17==14:pairs.append([pre,r['state']['state'],r['receipt']['cost']])
assert j==2448 and len(pairs)==144
soft={(x['tick'],x['uid'],x['pc']) for x in e['soft_events']}
trace=collections.defaultdict(list)
for r in e['trace']:trace[r['tick']].append(r)
fills={(int(r['tick']),int(r['uid']),int(r['address'])):(int(r['parent']),int(r['value'])) for r in csv.DictReader(open('design/d04_origin_fills.csv'))}
birth={t:(a,b) for _,t,a,b,g in s['births']}
line=list(csv.DictReader(open('design/d04_origin_lineage.csv')))
assert [(int(r['birth']),int(r['parent']),int(r['uid'])) for r in line if r['birth']]==[(t,*v) for t,v in birth.items()]
C=collections.Counter();cases=[];old={};seen={};prefix=[];reserved={x['tick']:x for x in e['writer_handoff_events'] if x['kind']=='reserved_write' and x['pair']==[9,10]}
for t,l in enumerate(raw['states.jsonl'].splitlines()):
 i,nodes=json.loads(l);assert i==t
 now={x[0]:x for x in nodes}
 if t<144:prefix.append([t,now[0][6],now[0][11],len(trace[t]),now[1][3].count(None)])
 for uid,x in now.items():
  assert len(x[3])==92
  if uid and uid not in old:assert x[3]==[None]*92
  if uid and uid in old and not old[uid][5]:
   for k,(a,b) in enumerate(zip(old[uid][3],x[3])):
    if a is None and b is not None:seen[t,uid,k]=(x[1],b)
 for r in trace[t]:
  a,b,pc,op,arg,ptr,reg=[r[k] for k in ('uid','child','pc','op','arg','ptr','reg')]
  if op==2 and arg==0 and b==-1:
   C['no_child_write']+=1
   assert (t,a,pc) in soft
   C['matched_soft']+=1
   if a in now and sum(v['uid']==a for v in trace[t])==1:
    C['isolated_no_child']+=1
    C['continued_no_child']+=now[a][6]==pc+1 and not any(now[a][10:12])
  kind=None
  if op==0 and b in old and not old[b][5] and old[b][1]==a:kind='pending'
  if op==2 and (t,b,ptr) in fills and fills[t,b,ptr]==(a,reg):kind='fill'
  if op==4 and birth.get(t)==(a,b):kind='seal'
  if a==10 and 26182<t<=26245 and pc==3 and op==2:kind='reuse'
  if not kind:continue
  m=old[a][3].copy();word=[op//3,op%3,arg//3,arg%3];k=48+4*pc
  C[kind+'_prior_word_diff']+=m[k:k+4]!=word
  if kind=='fill':
   prior=m[k:k+4]
   C["even_write"]+=prior[:2]==[0,2] and (3*prior[2]+prior[3])%2==0
   C['raw_'+''.join(map(str,prior))]+=1
   C['prior_end_word_same']+=prior==now[a][3][k:k+4]
   if a==9 and b==10 and t in reserved:assert prior==word==[0,2,0,0]
   C['fill_same_tick_multi']+=sum(v['uid']==a for v in trace[t])>1
   C['fill_prior_child_port']+=m[k:k+2]==[0,2] and m[k+2:k+4]==[0,0]
   if m[k:k+4]!=word:cases.append(['prior',t,a,b,pc,ptr,reg,m.copy(),old[b][3]])
  m[k:k+4]=word
  child=None if b<0 else old[b][3]
  if kind=='seal':assert None not in child and child==now[b][3]
  if kind=='fill' and b==10 and t in reserved:
   assert (ptr,reg)==(reserved[t]['address'],reserved[t]['expected']);C['reserved']+=1
  if kind=='reuse':
   assert word==[0,2,0,0] and b==-1 and now[a][6]==4 and not any(now[a][10:12])
   assert old[a][3][60:64]==word and old[a][9]==-1
  if kind=='pending':
   C['pc10']+=pc==10
   if len([v for v in trace[t] if v['uid']==a])==1 and a in now:
    C['single']+=1;C['old_next']+=now[a][6]==pc+1;C['old_mod']+=now[a][6]==(pc+1)%11;C['old_hold']+=now[a][6]==pc
  cases.append([kind,t,a,b,pc,ptr,reg,m,child])
 if t==26182:assert now[10][3][60:64]==[0,2,0,0]
 old=now
assert t==68487 and seen==fills and len(fills)==1290
assert len({(t,b,p) for k,t,a,b,pc,p,*_ in cases if k=='fill'})==1290
assert sum(k=='seal' for k,*_ in cases)==14
C.update(states=t+1,units=j,trace=len(e['trace']),first144_fetch=sum(x[3] for x in prefix),first144_fault=sum(x[2] for x in prefix),first144_holes_min=min(x[4] for x in prefix))
(work/'inputs.json').write_text(json.dumps(dict(pairs=pairs,cases=cases,counts=C,root=root,prefix=prefix)))
subprocess.run(['node',out/'candidate.js',work],check=True)
