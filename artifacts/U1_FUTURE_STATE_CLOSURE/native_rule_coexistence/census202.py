"""Zero-step coexistence and descendant regeneration audit, §200/201 archives."""
import collections, gzip, hashlib, json, sys, bisect
from pathlib import Path
from asm_core._bootstrap.isa import decode_code
root=Path(sys.argv[1]); f=root/'artifacts/U1_FUTURE_STATE_CLOSURE'
def audit(name,n):
 p=f/name; hashes=0
 for line in (p/'SHA256SUMS').read_text().splitlines():
  h,s=line.split(None,1); q=p/s; data=q.read_bytes() if q.exists() else gzip.decompress((p/(s+'.gz')).read_bytes()); assert hashlib.sha256(data).hexdigest()==h;hashes+=1
 e=json.load(gzip.open(p/'events.json.gz')); versions=collections.defaultdict(list); prev={}; k=0
 with gzip.open(p/'states.jsonl.gz','rt') as st,gzip.open(p/'attempts.jsonl.gz','rt') as log:
  for line in st:
   t,rows=json.loads(line);assert t==k;k+=1
   assert json.loads(next(log))==['attempt',t] and json.loads(next(log))==['done',t]
   cur={r[0]:r[3] for r in rows}
   for u in prev.keys()|cur.keys():
    for pc in range(11):
     a=48+4*pc; old=tuple(prev[u][a:a+4]) if u in prev else None; new=tuple(cur[u][a:a+4]) if u in cur else None
     if old!=new:versions[u,pc].append((t,new))
   prev=cur
  assert k==n and not log.read()
 times={key:[t for t,w in seq] for key,seq in versions.items()}
 def interval(u,pc,t):
  key=u,pc; i=bisect.bisect_right(times[key],t)-1
  if i<0:return None,None,None
  return versions[key][i][0],versions[key][i][1],times[key][i+1] if i+1<len(times[key]) else n
 def norm(w):
  if w is None or None in w:return None
  o,a=decode_code(w);return (o,a%2 if o==2 else (0,2,3)[a%3] if o==3 else a)
 changes=collections.defaultdict(set)
 for z in e['generic_writes']:
  if z['changed'] and z['address']>=48:changes[z['uid'],(z['address']-48)//4].add(z['tick'])
 for z in e['provenance']:
  if z['changed'] and z['ptr']>=48:changes[z['recipient'],(z['ptr']-48)//4].add(z['tick'])
 trace={(z['tick'],z['uid'],z['pc']):z for z in e['trace']+e['flow_events']}
 def certified(z):
  t,u,pc=z['tick'],z['writer'],z['instruction_pc']; tr=trace.get((t,u,pc)); s,w,end=interval(u,pc,t-1)
  return tr is not None and t not in changes[u,pc] and norm(w)==(tr['op'],tr['arg'])==(2,int(z['selfwrite']))
 birth={z[3]:z for z in e['events'] if z[0]=='BIRTH'}
 by=collections.Counter(z['writer'] for z in e['provenance'] if z['changed'] and z['selfwrite'] and z['ptr']>=48)
 post=collections.Counter(z['writer'] for z in e['provenance'] if z['changed'] and z['selfwrite'] and z['ptr']>=48 and z['writer'] in birth and birth[z['writer']][1]<z['tick'])
 origin=15358; u=2; a=57; _,w,end=interval(u,2,origin)
 old={pc:interval(u,pc,origin-1) for pc in (5,9)}
 writes=[]
 for z in e['provenance']:
  t=z['tick'];pc=z['instruction_pc']
  if z['writer']!=u or not z['changed'] or not origin<t<end or pc not in (2,5,9):continue
  s,word,stop=interval(u,pc,t-1)
  if pc!=2 and (s,word,stop)!=old[pc]:continue
  if not certified(z):continue
  writes.append([t,pc,z['recipient'],z['ptr'],z['new'],z['selfwrite']])
 # A direct inherited generator must itself execute a native self-write on a still-continuous inherited word.
 # No claim about indirect control-flow effects; a gate or any word change ends the strict witness.
 census=json.load(open(f/'native_recursive_rule_chain/evidence201.json'))
 direct=[]; candidates=[]
 if n==68488:
  for link in census['carry']:
   z=link['write'];v=z['recipient'];pc=(z['ptr']-48)//4;bt=birth[v][1];start,word,stop=interval(v,pc,bt)
   for q in e['provenance']:
    if q['writer']!=v or not q['selfwrite'] or not q['changed'] or q['ptr']<48 or q['instruction_pc']!=pc or q['tick']<=bt:continue
    candidates.append([v,pc,q['tick'],stop,link['cell_version_end']])
    if q['tick']<min(stop,link['cell_version_end']) and certified(q):direct.append([v,pc,q['tick']])
 return dict(ticks=k,hashes=hashes,changed_program_selfwrites=dict(by),postbirth_selfwrites=dict(post),old_versions={pc:[s,w,end] for pc,(s,w,end) in old.items()},origin_word=w,origin_end=end,coexistence_counts=dict(collections.Counter(r[1] for r in writes)),coexistence_writes=writes,direct_inherited_generator=sorted(set(map(tuple,direct))),later_same_pc_selfwrites=sorted(set(map(tuple,candidates))))
result={'control':audit('coexisting_branch_condition/run200',68488),'withdrawal':audit('native_recursive_rule_chain/run201',22132)}
print(json.dumps(result,sort_keys=True,indent=2))
