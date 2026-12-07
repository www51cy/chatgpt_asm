"""G14-J observation ledger externalization, clean completed-tick boundaries."""
import ast,csv,hashlib,inspect,json,os,sys,textwrap,time,resource
from pathlib import Path
from prior import DriftProbe
from run import tape
from checkpoint import capture_checkpoint,restore_checkpoint,_encode,_decode
FIELDS=('trace','uid_before','uid_after','copy_writes')
KINDS=dict(zip(FIELDS,(list,dict,dict,list)))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),allow_nan=False)
def audit(pool):
 rows=[]
 for cls in type(pool).mro():
  if cls is object:continue
  lines,start=inspect.getsourcelines(cls)
  for m in ast.parse(textwrap.dedent(''.join(lines))).body[0].body:
   if not isinstance(m,ast.FunctionDef):continue
   for n in ast.walk(m):
    if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and n.value.id=='self' and n.attr in FIELDS:rows.append(dict(cls=cls.__name__,method=m.name,field=n.attr,line=start+n.lineno-1,expression=lines[n.lineno-1].strip()))
 return rows
def drain(p,d,start,end):
 assert p._next_tick==end and not p._stepping
 path=d/f'ledger_{start:06d}_{end:06d}.csv';tmp=path.with_suffix('.tmp');counts={}
 with tmp.open('x',encoding='utf-8',newline='') as f:
  w=csv.writer(f);w.writerow(('field','ordinal','key_json','value_json'))
  for k in FIELDS:
   obj=getattr(p,k);assert type(obj) is KINDS[k];counts[k]=len(obj)
   for i,(key,v) in enumerate(obj.items() if type(obj) is dict else enumerate(obj)):
    assert start<=(key[0] if type(obj) is dict else v['tick'])<end
    w.writerow((k,i,dump(_encode(key)),dump(_encode(v))))
  f.flush();os.fsync(f.fileno())
 os.replace(tmp,path);item=dict(start=start,end=end,file=path.name,sha256=sha(path),bytes=path.stat().st_size,counts=counts)
 for k in FIELDS:getattr(p,k).clear()
 return item
def reconstruct(d,manifest):
 result={k:t() for k,t in KINDS.items()};cursor=0
 for item in manifest:
  assert item['start']==cursor and item['end']>cursor
  path=d/item['file'];assert sha(path)==item['sha256'];counts=dict.fromkeys(FIELDS,0)
  with path.open(encoding='utf-8',newline='') as f:
   for r in csv.DictReader(f):
    name=r['field'];assert int(r['ordinal'])==counts[name];counts[name]+=1
    k,v=(_decode(json.loads(r[x])) for x in ('key_json','value_json'));dest=result[name]
    if type(dest) is dict:
     assert k not in dest and cursor<=k[0]<item['end'];dest[k]=v
    else:
     assert k==counts[name]-1 and cursor<=v['tick']<item['end'];dest.append(v)
  assert counts==item['counts'];cursor=item['end']
 return result
def nodes(p):return [(uid,tuple(getattr(n,k) for k in n.__slots__)) for uid,n in p.nodes.items()]
def main(out):
 out.mkdir();archive=out/'archive';archive.mkdir();s=tape('T3');a=DriftProbe(s);b=DriftProbe(s);rows=audit(a);(out/'source_access.json').write_text(json.dumps(rows,indent=2)+'\n')
 chunks=[];metrics=[];start=time.monotonic();peak=dict.fromkeys(FIELDS,0);cut=60000;end=65000;interval=1000
 for t in range(end):
  a.step(t);b.step(t);assert nodes(a)==nodes(b),t
  for k in ('parent_map','leases','validated','reg_source','checked','pair_checked','nextid','_next_tick','events','removed'):assert getattr(a,k)==getattr(b,k),(t,k)
  for k in FIELDS:peak[k]=max(peak[k],len(getattr(b,k)))
  if (t+1)%interval==0:
   chunks.append(drain(b,archive,t+1-interval,t+1))
   if t+1 in (20000,40000,60000,65000):
    reduced=capture_checkpoint(b,run_id='E5S5');full=capture_checkpoint(a,run_id='E5S5');metrics.append(dict(tick=t+1,reduced_bytes=len(dump(reduced).encode()),full_bytes=len(dump(full).encode()),archive_bytes=sum(c['bytes'] for c in chunks)));print(metrics[-1],flush=True)
    if t+1==cut:
     path=out/'reduced_checkpoint_60000.json';path.write_text(dump(reduced));q=DriftProbe(s);restore_checkpoint(q,json.loads(path.read_text()));assert capture_checkpoint(q,run_id='E5S5')['sha256']==reduced['sha256'];b=q
    del reduced,full
 (out/'manifest.json').write_text(json.dumps(chunks,indent=2)+'\n');logs=reconstruct(archive,json.loads((out/'manifest.json').read_text()))
 for k in FIELDS:
  assert logs[k]==getattr(a,k),k
  if type(logs[k]) is dict:assert list(logs[k])==list(getattr(a,k)),k
  assert not getattr(b,k);setattr(b,k,logs[k])
 full_a=capture_checkpoint(a,run_id='E5S5');full_b=capture_checkpoint(b,run_id='E5S5');assert full_a['sha256']==full_b['sha256']
 path=archive/chunks[0]['file'];raw=path.read_bytes();path.write_bytes(raw+b'\n')
 try:
  try:reconstruct(archive,chunks)
  except AssertionError:pass
  else:raise RuntimeError('tamper accepted')
 finally:path.write_bytes(raw)
 result=dict(ticks=end,interval=interval,restore_cut=cut,continuation=end-cut,chunks=len(chunks),source_access=rows,peak_candidate_records=peak,full_candidate_records={k:len(logs[k]) for k in FIELDS},metrics=metrics,final_sha256=full_a['sha256'],births=[e[1] for e in a.events if e[0]=='BIRTH'],removed=a.removed,tamper_rejected=True,seconds=round(time.monotonic()-start,3),peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 (out/'summary.json').write_text(json.dumps(result,indent=2)+'\n');print('PASS',flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
