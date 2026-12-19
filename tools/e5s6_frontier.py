"""Completed-tick consumed-prefix projection, exact G14-J T3 profile only."""
import csv,json,hashlib,os,sys,time
from pathlib import Path
from prior import DriftProbe
from run import tape
from checkpoint import capture_checkpoint,restore_checkpoint,_encode,_decode,verify_checkpoint
FIELDS=('copy_checks','provenance')
def dump(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),allow_nan=False)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def atomic(p,s):
 tmp=p.with_suffix(p.suffix+'.tmp')
 with tmp.open('x',encoding='utf-8') as f:f.write(s);f.flush();os.fsync(f.fileno())
 os.replace(tmp,p);fd=os.open(p.parent,os.O_RDONLY);os.fsync(fd);os.close(fd)
def drain(p,d,lo,hi):
 assert not p._stepping and p._next_tick==hi and not p.pair_only and p.pair_checked==0
 assert p.checked==len(p.copy_checks)
 file=d/f'prefix_{lo}_{hi}.json'; data={k:_encode(getattr(p,k)) for k in FIELDS};atomic(file,dump(data));entry=dict(start=lo,end=hi,file=file.name,sha256=sha(file),counts={k:len(getattr(p,k)) for k in FIELDS})
 for k in FIELDS:getattr(p,k).clear()
 p.checked=0
 return entry
def read_prefix(d,entries,end):
 logs={k:[] for k in FIELDS};cursor=0
 for e in entries:
  if e['start']!=cursor or e['end']<=cursor or sha(d/e['file'])!=e['sha256']:raise ValueError('prefix integrity')
  data=json.loads((d/e['file']).read_text())
  for k in FIELDS:
   vals=_decode(data[k]);assert len(vals)==e['counts'][k];logs[k].extend(vals)
  cursor=e['end']
 if cursor!=end:raise ValueError('boundary mismatch')
 return logs
def commit(d,p,entries):
 end=p._next_tick;cp=d/f'checkpoint_{end}.json';atomic(cp,dump(capture_checkpoint(p,run_id='E5S6')))
 m=dict(end=end,checkpoint=cp.name,sha256=sha(cp),entries=entries.copy());atomic(d/'committed.json',dump(m));return m
def recover(d,s):
 m=json.loads((d/'committed.json').read_text());cp=d/m['checkpoint']
 if sha(cp)!=m['sha256']:raise ValueError('checkpoint integrity')
 logs=read_prefix(d,m['entries'],m['end']);env=json.loads(cp.read_text());payload=verify_checkpoint(env)
 if payload['next_tick']!=m['end']:raise ValueError('checkpoint boundary')
 p=DriftProbe(s);restore_checkpoint(p,env);assert not p.pair_only and p.checked==0 and p.pair_checked==0 and all(not getattr(p,k) for k in FIELDS)
 return p,logs
def nodes(p):return [(u,tuple(getattr(n,k) for k in n.__slots__)) for u,n in p.nodes.items()]
def main(d):
 d.mkdir();s=tape('T3');a=DriftProbe(s);b=DriftProbe(s);a.profile_record();b.profile_record();entries=[];offset=0;start=time.monotonic();peak={k:0 for k in FIELDS};test={};rows=[]
 for t in range(65000):
  a.step(t);b.step(t);assert nodes(a)==nodes(b),t
  assert a.checked==offset+b.checked and a.pair_checked==b.pair_checked==0 and not a.pair_only and not b.pair_only
  for k in ('validated','leases','reg_source','parent_map','events','removed','nextid'):assert getattr(a,k)==getattr(b,k),(t,k)
  for k in FIELDS:peak[k]=max(peak[k],len(getattr(b,k)))
  if (t+1)%1000==0:
   e=drain(b,d,t-999,t+1);entries.append(e);offset+=e['counts']['copy_checks'];rows.append(e)
   if t+1==60000:
    m=commit(d,b,entries);orphan=d/'uncommitted.tmp';orphan.write_text('uncommitted');b,logs=recover(d,s);assert len(logs['copy_checks'])==offset;test['orphan_ignored']=True
    cp=d/m['checkpoint'];raw=cp.read_bytes();cp.write_bytes(raw+b' ')
    try:
     try:recover(d,s)
     except ValueError:test['checkpoint_tamper_rejected']=True
     else:raise AssertionError('accepted tamper')
    finally:cp.write_bytes(raw)
    f=d/entries[0]['file'];raw=f.read_bytes();f.write_bytes(raw+b' ')
    try:
     try:recover(d,s)
     except ValueError:test['archive_tamper_rejected']=True
     else:raise AssertionError('accepted tamper')
    finally:f.write_bytes(raw)
    orphan.unlink()
 logs=read_prefix(d,entries,65000)
 for k in FIELDS:assert logs[k]==getattr(a,k);setattr(b,k,logs[k])
 b.checked=offset
 
 print('KEYS',set(vars(b))-set(vars(a)),set(vars(a))-set(vars(b)),flush=True)
 for k in vars(a):
  if k not in ('nodes','rng','step_fn') and dump(_encode(getattr(a,k)))!=dump(_encode(getattr(b,k))):print('DIFF',k,repr(getattr(a,k))[:300],repr(getattr(b,k))[:300],flush=True)
 ca=capture_checkpoint(a,run_id='E5S6');cb=capture_checkpoint(b,run_id='E5S6');print('PAYLOAD_DIFF',[(k,len(dump(ca['payload'][k])),len(dump(cb['payload'][k]))) for k in ca['payload'] if dump(ca['payload'][k])!=dump(cb['payload'][k])],flush=True);assert ca['sha256']==cb['sha256']
 result=dict(ticks=65000,restore_cut=60000,segments=len(entries),counts={k:len(logs[k]) for k in FIELDS},peak=peak,active_pairs=len(a.validated),leases=len(a.leases),births=[e[1] for e in a.events if e[0]=='BIRTH'],removed=a.removed,final_sha=ca['sha256'],tests=test,seconds=round(time.monotonic()-start,3),archive_bytes=sum((d/e['file']).stat().st_size for e in entries),pair_only=a.pair_only)
 atomic(d/'summary.json',dump(result));atomic(d/'manifest.json',dump(entries));print(dump(result))
if __name__=='__main__':main(Path(sys.argv[1]))
