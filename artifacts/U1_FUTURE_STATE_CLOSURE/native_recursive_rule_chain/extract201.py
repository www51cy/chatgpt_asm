"""Zero-step, all changed native program selfwrites in §200. Conservative tick-boundary version witnesses, not full slot causality."""
import collections, csv, gzip, hashlib, json, sys, bisect
from pathlib import Path
ROOT=Path(sys.argv[1]); P=ROOT/'artifacts/U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200'; OUT=Path(sys.argv[2]);OUT.mkdir(exist_ok=True,parents=True)
for line in (P/'SHA256SUMS').read_text().splitlines():
 h,n=line.split(None,1);p=P/n;v=p.read_bytes() if p.exists() else gzip.decompress((P/(n+'.gz')).read_bytes());assert hashlib.sha256(v).hexdigest()==h,n
from asm_core._bootstrap.isa import decode_code
E=json.load(gzip.open(P/'events.json.gz')); S=[x for x in E['selfwrites_all'] if x['band']=='program' and x['changed']]; births={x[3]:x for x in E['events'] if x[0]=='BIRTH'}
# Observe only actual tick-boundary material versions; removals terminate intervals.
versions=collections.defaultdict(list);prev={};count=0
with gzip.open(P/'states.jsonl.gz','rt') as states,gzip.open(P/'attempts.jsonl.gz','rt') as log:
 for line in states:
  t,rows=json.loads(line);assert t==count;count+=1
  assert json.loads(next(log))==['attempt',t] and json.loads(next(log))==['done',t]
  d={z[0]:z for z in rows}
  for uid,row in d.items():
   old=prev.get(uid)
   for pc in range(11):
    a=48+4*pc;word=tuple(row[3][a:a+4]);prior=None if old is None else tuple(old[3][a:a+4]);
    if old is None or word!=prior:versions[uid,pc].append((t,word))
  for uid in prev.keys()-d.keys():
   for pc in range(11):versions[uid,pc].append((t,None))
  prev=d
 assert not log.read()
assert count==68488
# Execution trace uses normalized arguments. For op7/8 and raw op not matching, refuse witness.
def norm(w):
 if w is None or None in w:return None
 o,a=decode_code(w)
 if o==2:a%=2
 elif o==3:a=(0,2,3)[a%3]
 return o,a
V={k:[t for t,w in a] for k,a in versions.items()}
def word_at(uid,pc,t):
 a=versions[uid,pc];i=bisect.bisect_right(V[uid,pc],t)-1
 return a[i][1] if i>=0 else None
execs=collections.defaultdict(list);traces=collections.defaultdict(list)
for x in E['trace']+E['flow_events']:
 execs[x['uid'],x['pc']].append(x);traces[x['tick'],x['uid'],x['pc']].append(x)
for a in execs.values():a.sort(key=lambda x:x['tick'])
# Exclude same-tick material-write ambiguity for the fetched word, using all recorded provenance/generic writes.
changes=collections.defaultdict(set)
for x in E['generic_writes']:
 if x['changed'] and x['address']>=48:changes[x['uid'],(x['address']-48)//4].add(x['tick'])
for x in E['provenance']:
 if x['changed'] and x['ptr']>=48:changes[x['recipient'],(x['ptr']-48)//4].add(x['tick'])
# For a fetched writer which itself writes to its own fetched word, exclude conservatively too.
Pidx=collections.defaultdict(list)
for x in E['provenance']:
 if x['changed'] and x['ptr']>=48:Pidx[x['tick'],x['writer'],x['instruction_pc']].append(x)
def witness(x):
 t,u,a=x['tick'],x['writer'],x['ptr'];pc=(a-48)//4;off=a%4;key=(u,pc)
 old,new=word_at(u,pc,t-1),word_at(u,pc,t)
 assert old is not None and new is not None and old[off]==x['old'] and new[off]==x['new']
 matches=[r for r in traces[t,u,x['pc']] if (r['op'],r['arg'],r['ptr'],r['reg'])==(2,1,a,x['new'])];assert len(matches)==1
 assert any(z['recipient']==u and z['ptr']==a and z['selfwrite'] for z in Pidx[t,u,x['pc']])
 # A single-trit version change, observed continuously up to the next version change.
 single=sum(v!=w for v,w in zip(old,new))==1
 end=next((k for k,w in versions[key] if k>t),count)
 same_tick_writes=changes[key]
 hits=[r for r in execs[key] if t<r['tick']<end and r['tick'] not in same_tick_writes and (r['op'],r['arg'])==norm(new)] if single else []
 return dict(tick=t,uid=u,address=a,writer_pc=x['pc'],word_pc=pc,old_word=old,new_word=new,old_norm=norm(old),new_norm=norm(new),single=single,version_end=end,actual_executions=len(hits),first_execution=hits[0] if hits else None),hits
rows=[];links=[];carry=[]
for x in S:
 row,hits=witness(x);rows.append(row)
 if row['old_norm']==row['new_norm']:continue
 for hit in hits:
  if hit['op']!=2:continue
  for z in Pidx[hit['tick'],hit['uid'],hit['pc']]:
   uid=z['recipient'];pc=(z['ptr']-48)//4;off=z['ptr']%4;t=z['tick'];
   post=word_at(uid,pc,t);prior=word_at(uid,pc,t-1)
   if post is None or post[off]!=z['new'] or prior is not None and prior[off]!=z['old']:continue
   # Material-cell version survival (other word cells may fill independently).
   end=next((k for k,w in versions[uid,pc] if k>t and (w is None or w[off]!=z['new'])),count)
   candidates=[r for r in execs[uid,pc] if t<r['tick']<end and r['tick'] not in changes[uid,pc] and norm(word_at(uid,pc,r['tick']-1))==(r['op'],r['arg'])]
   b=births.get(uid)
   target=dict(origin_tick=row['tick'],origin_uid=row['uid'],origin_word_pc=row['word_pc'],execution_tick=hit['tick'],write=z,cell_version_end=end,first_target_execution=candidates[0] if candidates else None,child_birth=b[:5] if b else None,child_birth_value=b[5][z['ptr']-48] if b else None)
   links.append(target)
   if not z['selfwrite'] and b and t<=b[1] and end>b[1] and b[5][z['ptr']-48]==z['new'] and candidates and candidates[0]['tick']>=b[1]:carry.append(target)
# Follow actual descendant executions while the inherited material value is continuous.
# Require a later native write into a third node, survival through its BIRTH,
# and a matching actual fetch of the affected program word. Deduplicate links
# because several cells may jointly form the same fetched instruction.
third=[]
for link in carry:
 z=link['write'];uid=z['recipient'];pc=(z['ptr']-48)//4;t0=link['child_birth'][1]
 for r in execs[uid,pc]:
  t=r['tick']
  if not (t0<=t<link['cell_version_end'] and t>z['tick'] and t not in changes[uid,pc] and r['op']==2 and r['arg']==0 and norm(word_at(uid,pc,t-1))==(2,0)):continue
  for q in Pidx[t,uid,pc]:
   if q['selfwrite']:continue
   v=q['recipient'];pp=(q['ptr']-48)//4;off=q['ptr']%4;bb=births.get(v)
   if not bb or bb[2]!=uid or t>bb[1] or bb[5][q['ptr']-48]!=q['new']:continue
   prior=word_at(v,pp,t-1);post=word_at(v,pp,t)
   if post is None or post[off]!=q['new'] or prior is not None and prior[off]!=q['old']:continue
   end=next((k for k,w in versions[v,pp] if k>t and (w is None or w[off]!=q['new'])),count)
   if end<=bb[1]:continue
   hh=next((a for a in execs[v,pp] if bb[1]<=a['tick']<end and a['tick']>t and a['tick'] not in changes[v,pp] and norm(word_at(v,pp,a['tick']-1))==(a['op'],a['arg'])),None)
   if hh:third.append(dict(origin_tick=link['origin_tick'],origin_uid=link['origin_uid'],middle_write=z,middle_fetch=r,third_write=q,third_birth=bb[:5],third_fetch=hh,third_cell_version_end=end))
third_unique={(x['third_write']['tick'],x['third_write']['writer'],x['third_write']['recipient'],x['third_write']['ptr']) for x in third}
summary=dict(steps_observed=count,selfwrites=len(rows),semantic_changes=sum(r['old_norm']!=r['new_norm'] for r in rows),consumed_versions=sum(r['actual_executions']>0 for r in rows),consumed_changed_semantics=sum(r['actual_executions']>0 and r['old_norm']!=r['new_norm'] for r in rows),second_program_writes=len(links),unique_second_writes=len({(x['write']['tick'],x['write']['writer'],x['write']['recipient'],x['write']['ptr']) for x in links}),self_second_writes=sum(x['write']['selfwrite'] for x in links),child_second_writes=sum(not x['write']['selfwrite'] for x in links),target_executions=sum(x['first_target_execution'] is not None for x in links),child_birth_and_execution_links=len(carry),child_birth_and_execution_pairs=sorted({(x['origin_uid'],x['write']['recipient']) for x in carry}),third_generation_links=len(third),third_generation_unique_writes=len(third_unique),third_generation_paths=sorted({(x['origin_uid'],x['middle_write']['recipient'],x['third_write']['recipient']) for x in third}),rows=rows,links=links,carry=carry,third=third)
(OUT/'evidence201.json').write_text(json.dumps(summary,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')
with (OUT/'selfwrites201.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['tick','uid','address','writer_pc','word_pc','old_word','new_word','old_norm','new_norm','version_end','actual_executions','first_execution']);
 for r in rows:w.writerow([json.dumps(r[k],separators=(',',':')) if isinstance(r[k],(list,tuple,dict)) else r[k] for k in ['tick','uid','address','writer_pc','word_pc','old_word','new_word','old_norm','new_norm','version_end','actual_executions','first_execution']])
with (OUT/'chains201.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['origin_tick','origin_uid','origin_word_pc','execution_tick','write','cell_version_end','first_target_execution','child_birth','child_birth_value']);
 for x in links:w.writerow([json.dumps(x[k],separators=(',',':')) if isinstance(x[k],(list,dict)) else x[k] for k in ['origin_tick','origin_uid','origin_word_pc','execution_tick','write','cell_version_end','first_target_execution','child_birth','child_birth_value']])
print(json.dumps({k:v for k,v in summary.items() if k not in ('rows','links','carry','third')},ensure_ascii=False));print('carry examples',json.dumps(carry[:4],ensure_ascii=False));print('late',[x for x in links if x['origin_tick']>=57344])

print('third examples',json.dumps(third[:3],ensure_ascii=False))
