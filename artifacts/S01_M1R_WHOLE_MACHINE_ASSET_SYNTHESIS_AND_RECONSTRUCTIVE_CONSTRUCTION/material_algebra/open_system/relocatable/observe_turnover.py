"""From authenticated 136976 material-version seed, compare exact conditional return-path forms before/after complete original group turnover. No machine advance."""
import collections as C,gzip,json,hashlib,time
from pathlib import Path
import verify_natural_once as v
import organization_trace as o
HERE=Path(__file__).resolve().parent;OUT=HERE/'natural_continue_03'
def load(p):return json.loads(p.read_text())
s=load(OUT/'start.json')['payload']['state'];c=load(OUT/'start.json')['payload']['config']
seed=load(OUT/'inherited_version_seed.json');assert seed['tick']==s['tick']==136976
assert seed['checkpoint_sha256']==v.sha_file(OUT/'start.json')
versions={}
for i in seed['individuals'].values():
 h=tuple(i['handle'])
 for f,p in i['last_versions'].items():versions[(*h,int(f))]=p
old={o.hid(j,b) for j,b in enumerate(s['bodies']) if b['status']}
assert len(old)==3
released=set();cut=None
def shape(l,strict):
 aa=tuple(l['root']['actor']);bb=tuple(l['middle']['actor']);roles={aa:'A',bb:'B'}
 out=[]
 for k in ('root','middle','last'):
  p=l[k];tar=tuple(p['target']);m=[p['mode'],sorted({q['raw'][0]-235 if q['raw'][0]>=235 else q['raw'][0]%6 for q in p['accepted']}),roles.get(tar[:2],'other')]
  if strict:m.append(tar[2])
  out.append(m)
 return json.dumps(out,separators=(',',':'))
class Compare(o.Observer):
 def __init__(self):
  super().__init__();self.forms=C.defaultdict(C.Counter);self.strict_forms=C.defaultdict(C.Counter);self.ex=C.defaultdict(dict);self.metrics=C.defaultdict(C.Counter)
 def example(self,cycle,kind,l):
  if kind!='return_path':return
  a=tuple(l['root']['actor']);b=tuple(l['middle']['actor'])
  if {a,b}<=old:group='original_group'
  elif cut is not None and l['root']['tick']>cut and not {a,b}&old:group='replacement_group'
  else:return
  sh=shape(l,False);st=shape(l,True)
  self.forms[group][sh]+=1;self.strict_forms[group][st]+=1
  self.metrics[group]['paths']+=1
  self.metrics[group]['pending_paths']+=l['pending'];self.metrics[group]['firstfill_paths']+=l['firstfill']
  if sh not in self.ex[group]:self.ex[group][sh]=l
obs=Compare();seen=[]
def update(j,b,f,a,n,t,phase,ps=()):
 if a==n:return
 versions[o.key(j,b,f)]=dict(tick=t,phase=phase,before=a,value=n,id=[t,phase,j,b['epoch'],f],producers=list(ps))
def row(z):
 global s,cut
 t=s['tick'];assert z['tick']==t
 e=z['event'];pre=e['pre_rel'];post=z['after']['bodies'];assert e['status']=='COMMIT'
 i0=[v.fs(c,b) for b in s['bodies']];i1=[v.fs(c,b) for b in pre];i2=[v.fs(c,b) for b in post]
 changes=C.defaultdict(list);gates=C.defaultdict(set)
 for j,f,a,b in e['input_changes']:changes[j].append((f,a,b))
 for j,f,a,b in e['gate_changes']:
  if a!=b:gates[j].add(f//5)
 for j,b in enumerate(pre):
  if b['status'] not in (2,3):continue
  buf=s['bodies'][j]['trits'].copy();fs=set()
  for f,a,n in changes[j]:
   assert buf[f]==a;buf[f]=n
   if a!=n:fs.add(f//5)
  for f in fs|gates[j]:
   val=v.val(buf[f*5:f*5+5]);update(j,b,f,i0[j][f],val,t,'input')
   if f in gates[j]:update(j,b,f,val,i1[j][f],t,'gate')
   else:assert val==i1[j][f]
 for j,ep in e['releases']:
  if (j,ep) in old:
   released.add((j,ep))
   if released==old and cut is None:cut=t+1
 groups=C.defaultdict(list);updates=[]
 for q in e['accepted']:
  if q['kind']=='WRITE':groups[('WRITE',q['target'])].append(q)
 for (_,addr),qs in groups.items():
  j,f=divmod(addr,40);p=i1[j][f];zv=i2[j][f];assert all(q['value']==zv for q in qs)
  if p==zv:continue
  ps=[dict(actor=o.hid(q['actor'],pre[q['actor']]),window=q['window'],raw=q['raw'],reads=q['reads']) for q in qs]
  updates.append((j,pre[j],f,p,zv,t,'write',ps))
 obs.observe(t,pre,post,groups,versions,None,updates)
 for u in updates:update(*u)
 s=z['after']
while True:
 p=OUT/'progress.json'
 if not p.exists():time.sleep(1);continue
 for seg in load(p)['segments'][len(seen):]:
  fp=OUT/seg['file'];assert v.sha_file(fp)==seg['gzip_sha256'] and s['tick']==seg['first_tick']
  h=hashlib.sha256();n=0
  for line in gzip.open(fp,'rb'):h.update(line);row(json.loads(line));n+=1
  assert n==seg['count'] and h.hexdigest()==seg['logical_sha256'] and v.checkpoint_sha(c,s)==seg['end_checkpoint_sha256']
  seen.append(seg)
  if len(seen)%4==0:print('turnover observer',s['tick'],dict(obs.metrics),flush=True)
 if (OUT/'result.json').exists() and len(seen)==len(load(OUT/'result.json')['segments']):break
 time.sleep(1)
assert v.checkpoint_sha(c,s)==v.sha_file(OUT/'end.json')
common=set(obs.forms['original_group'])&set(obs.forms['replacement_group'])
strict=set(obs.strict_forms['original_group'])&set(obs.strict_forms['replacement_group'])
matches=[dict(shape=x,original_count=obs.forms['original_group'][x],replacement_count=obs.forms['replacement_group'][x],original_example=obs.ex['original_group'][x],replacement_example=obs.ex['replacement_group'][x]) for x in sorted(common)]
out=dict(status='ACTUAL_ORGANIZATION_FORMS_ACROSS_FULL_TURNOVER',original_group=sorted(old),full_turnover_tick=cut,verified_segments=len(seen),end_tick=s['tick'],metrics={k:dict(x) for k,x in obs.metrics.items()},distinct_forms={k:len(x) for k,x in obs.forms.items()},distinct_strict_forms={k:len(x) for k,x in obs.strict_forms.items()},common_forms=len(common),common_strict_forms=len(strict),matches=matches,
         native_calls=0,boundary='Same role/opcode/mode return-path form with entirely replaced writer identities and all three effective events after release; strict adds target field numbers. Not proof of historically inherited function or full trajectory dependence; observer uses actual versions and conditional arithmetic.')
(OUT/'turnover_organization.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:x for k,x in out.items() if k!='matches'},sort_keys=True))
