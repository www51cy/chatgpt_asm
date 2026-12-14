"""Recover only mutually corroborated rows from the interrupted §204 execution.
No machine step; the exact interrupted bytes are never rewritten.
"""
import collections as co,csv,gzip,hashlib,json,runpy,sys
from pathlib import Path
R=Path(sys.argv[1]);T=Path(__file__).parent;O=T/'run204';A=T.parent/'coexisting_branch_condition/run200';P=T.parent/'native_generator_inheritance/run203';pr=json.loads((T/'protocol204.json').read_text());lo,cut,end=pr['prefix_start'],pr['cut'],pr['end_exclusive'];addresses=pr['addresses']
def H(b):return hashlib.sha256(b).hexdigest()
assert H((T/'study204.py').read_bytes())==pr['source_sha256']
# Reuse the preregistered census and complete-state recovery without stepping.
sys.argv=[str(T/'study204.py'),str(R),'census']; m=runpy.run_path(str(T/'study204.py'));assert H((T/'census204.json').read_bytes())==pr['census_sha256'];assert m['hashes'](P)==7
p=m['exact'](m['load'](O/'common.json.gz'));q=m['exact'](m['load'](O/'batch.json.gz'));assert p._next_tick==q._next_tick==cut;expect=m['row'](p)
for a in addresses:assert next(r for r in expect if r[0]==11)[3][a]==2;next(r for r in expect if r[0]==11)[3][a]=1
assert m['row'](q)==expect and {k:v for k,v in m['load'](O/'common.json.gz')['payload'].items() if k not in ('nodes','run_id')}=={k:v for k,v in m['load'](O/'batch.json.gz')['payload'].items() if k not in ('nodes','run_id')}
E=m['load'](A/'events.json.gz');prefix={k:json.loads(json.dumps(v)) for k,v in vars(p).items() if isinstance(v,list)};assert prefix.keys()==E.keys() and all(v==E[k][:len(v)] for k,v in prefix.items())
I=O/'interrupted';C=O/'confirmed';I.mkdir(exist_ok=True);C.mkdir(exist_ok=True)
for n in ('states.jsonl.gz','attempts.jsonl.gz'):
 src=O/n;dst=I/(n+'.partial')
 if src.exists():assert not dst.exists();src.rename(dst)
 assert dst.exists()
def recover(path):
 lines=[];error=None
 try:
  with gzip.open(path,'rb') as f:
   for l in f:
    if not l.endswith(b'\n'):error='incomplete_line';break
    try:json.loads(l)
    except json.JSONDecodeError:error='invalid_JSON';break
    lines.append(l)
 except (EOFError,gzip.BadGzipFile) as e:error=type(e).__name__
 return lines,error
sl,se=recover(I/'states.jsonl.gz.partial');al,ae=recover(I/'attempts.jsonl.gz.partial');n=min(len(sl),len(al)//2);S={}
for i in range(n):
 t,r=json.loads(sl[i]);assert t==lo+i and json.loads(al[2*i])==['attempt',t] and json.loads(al[2*i+1])==['done',t];S[t]=r
hi=lo+n;assert cut<hi<end
(C/'states.jsonl.gz').write_bytes(gzip.compress(b''.join(sl[:n]),mtime=0));(C/'attempts.jsonl.gz').write_bytes(gzip.compress(b''.join(al[:2*n]),mtime=0))
N={}
for t,rr in m['states'](A,0):
 if lo<=t<hi:N[t]=rr
 if t==hi-1:break
assert all(S[t]==N[t] for t in range(lo,cut)) and N[cut-1]==m['row'](p)
def node(rr,u=11):return next(r for r in rr if r[0]==u)
first_outside=None;first_register=None;first_external=None;different_rows=0;first_other_difference=None
for t in range(cut,hi):
 a=node(N[t]);b=node(S[t]);assert a[5] and b[5]
 if a!=b:different_rows+=1
 if first_outside is None and (a[:3],a[4:], [v for i,v in enumerate(a[3]) if i not in addresses])!=(b[:3],b[4:],[v for i,v in enumerate(b[3]) if i not in addresses]):first_outside=t
 if first_register is None and a[6:]!=b[6:]:first_register=dict(tick=t,natural=a[6:],batch=b[6:])
 if first_other_difference is None and {r[0]:r for r in N[t] if r[0]!=11}!={r[0]:r for r in S[t] if r[0]!=11}:first_other_difference=t
arms={};departures={};changes_rows=[]
for label,rows,start in [('natural',N,node(m['row'](p))),('batch',S,node(m['row'](q)))]:
 dep={i:None for i in addresses};prev=start;counts=co.Counter();children={};newbirths={};first_seen={r[0] for r in rows[cut-1]};
 for t in range(cut,hi):
  rr=rows[t];r=node(rr)
  for i in addresses:
   if dep[i] is None and r[3][i]!=start[3][i]:dep[i]=t
  counts['halt_rows']+=int(r[10]);counts['nonhalt_rows']+=int(not r[10]);counts['fault_rows']+=int(r[11]);ds=[i for i in range(48,92) if r[3][i]!=prev[3][i]];counts['program_changing_rows']+=bool(ds);counts['program_cell_differences']+=len(ds)
  if ds:changes_rows.append([label,t,' '.join(map(str,ds))])
  for other in rr:
   if other[1]==11:children.setdefault(other[0],t)
   if other[0] not in first_seen and other[5]:newbirths.setdefault(other[0],t)
  prev=r
 arms[label]=dict(counts,children=children,new_live_nodes=newbirths,terminal=node(rows[hi-1]));departures[label]=dep
both_departed=max(x for d in departures.values() for x in d.values()) if all(x is not None for d in departures.values() for x in d.values()) else None
out=dict(status='INTERRUPTED',input_commit=pr['input_commit'],protocol_commit='4fc32a4ceaa978df6a03df80db273b0f0db9ebce',logical_raw_prior=13,prefix_classes=len(prefix),prefix_records=sum(map(len,prefix.values())),prefix_confirmed=cut-lo,confirmed_steps=n,confirmed_suffix=hi-cut,confirmed_next_tick=hi,state_rows_recovered=len(sl),attempt_rows_recovered=len(al),state_gzip_error=se,attempt_gzip_error=ae,unpaired_state_rows=len(sl)-n,remaining_authorized_unconfirmed=end-hi,terminal_checkpoint=False,postcut_native_events=False,first_outside_edited_cells=first_outside,first_register_difference=first_register,first_other_uid_difference=first_other_difference,different_uid11_rows=different_rows,departures=departures,both_arms_all_cells_departed_at=both_departed,arms=arms,terminal_uid11_different_cells=[i for i,(a,b) in enumerate(zip(arms['natural']['terminal'][3],arms['batch']['terminal'][3])) if a!=b]);
(O/'status.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');(T/'verified204_partial.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
with (T/'matrix204_partial.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['arm','phase','uid','address','value','live']);
 for label,phase,rr in [('natural','start',m['row'](p)),('batch','start',m['row'](q)),('natural','confirmed_end',N[hi-1]),('batch','confirmed_end',S[hi-1])]:
  for r in rr:w.writerows([[label,phase,r[0],a,v,int(r[5])] for a,v in enumerate(r[3])])
with (T/'program_changes204_partial.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['arm','tick','changed_addresses']);w.writerows(changes_rows)
(O/'SHA256SUMS').write_text(''.join(f'{H(gzip.decompress((O/n).read_bytes()) if n.endswith(".gz") else (O/n).read_bytes())}  {n[:-3] if n.endswith(".gz") else n}\n' for n in ('common.json.gz','batch.json.gz','confirmed/states.jsonl.gz','confirmed/attempts.jsonl.gz','status.json')))
(I/'SHA256SUMS').write_text(''.join(f'{H(q.read_bytes())}  {q.name}\n' for q in sorted(I.glob('*.partial'))))
print(json.dumps({k:v for k,v in out.items() if k not in ('departures','arms')},ensure_ascii=False,indent=2));print({k:{a:b for a,b in v.items() if a!='terminal'} for k,v in arms.items()})
