"""§204: natural product provenance and one fixed post-birth material-batch contrast.
No physical changes. `census` and `verify` execute zero machine steps.
"""
import collections as co,csv,gzip,hashlib,json,sys
from pathlib import Path
from checkpoint import _decode,_canonical_bytes,capture_checkpoint,restore_checkpoint,verify_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix
from engineering.candidates.u1_coexisting_branch_condition import CoexistingBranchPool as C
from asm_core._bootstrap.isa import decode_code
R=Path(sys.argv[1]); T=Path(__file__).parent; F=R/'artifacts/U1_FUTURE_STATE_CLOSURE'; A=F/'coexisting_branch_condition/run200'; P=F/'native_generator_inheritance/run203'; O=T/'run204'
def H(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.load(gzip.open(p,'rt'))
def enc(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def save(p,x):p.write_text(enc(x)+'\n')
def gz(p,x):p.write_bytes(gzip.compress(_canonical_bytes(x),mtime=0))
def hashes(p):
 for l in (p/'SHA256SUMS').read_text().splitlines():
  h,n=l.split(None,1); q=p/n;assert H(q.read_bytes() if q.exists() else gzip.decompress((p/(n+'.gz')).read_bytes()))==h,n
 return len((p/'SHA256SUMS').read_text().splitlines())
def row(p):return [[n.uid,n.parent,n.gen,list(n.mem),n.born,n.live,n.pc,n.ptr,n.reg,n.child,n.halt,n.fault] for _,n in sorted(p.nodes.items())]
def exact(cp):
 s=_decode(verify_checkpoint(cp)['pool_state']);p=C(s['initial_state'],capacity=s['capacity'],ttl=s['ttl'],budget=s['budget'],input_law=s['input_law'],reference=s['reference'],input_tape=s['_input_tape']);p.pair_only=dict(cp['payload']['pool_state']['items'])['pair_only'];restore_checkpoint(p,cp)
 assert _canonical_bytes(capture_checkpoint(p,run_id=cp['payload']['run_id']))==_canonical_bytes(cp)
 rr,_=capture_node_tables(p,run_id=cp['payload']['run_id'],tick=max(0,p._next_tick-1),phase='post_tick');assert [list(x) for x in memory_rows_to_matrix(rr)[1]]==[n.mem for _,n in sorted(p.nodes.items())];assert _canonical_bytes(capture_checkpoint(p,run_id=cp['payload']['run_id']))==_canonical_bytes(cp);return p
def states(src,start):
 with gzip.open(src/'states.jsonl.gz','rt') as f,gzip.open(src/'attempts.jsonl.gz','rt') as a:
  for i,l in enumerate(f,start):
   t,rr=json.loads(l);assert t==i and json.loads(next(a))==['attempt',t] and json.loads(next(a))==['done',t];yield t,rr
  assert not a.read()
def changes(e,u):
 d=co.defaultdict(list)
 for z in e['generic_writes']:
  if z['uid']==u and z['changed'] and z['address']>=48:d[z['address']].append((z['tick'],'gate',z['new']))
 for z in e['provenance']:
  if z['recipient']==u and z['changed'] and z['ptr']>=48:d[z['ptr']].append((z['tick'],'native',z['new']))
 return {a:sorted(v) for a,v in d.items()}
def norm(w):
 o,a=decode_code(w);return o,a%2 if o==2 else (0,2,3)[a%3] if o==3 else a
def ticks_of(d,pc):return sorted({t for a in range(48+4*pc,52+4*pc) for t,_,_ in d.get(a,[])})
def analyze(e,S,u,birth,end):
 tr=sorted([z for z in e['trace']+e['flow_events'] if z['uid']==u and birth<z['tick']<end],key=lambda z:z['tick']);d=changes(e,u)
 assert len({z['tick'] for z in tr})==len(tr)
 sw=[]
 for z in e['selfwrites_all']:
  if not(z['writer']==u and z['changed'] and z['band']=='program' and birth<z['tick']<end):continue
  t=z['tick'];p=z['pc'];a=z['ptr'];target=(a-48)//4;aa=48+4*p;i=48+4*target;pre=S[t-1][u][3];post=S[t][u][3];assert pre[a]==z['old'] and post[a]==z['new']
  assert len([x for x in tr if x['tick']==t and x['pc']==p and (x['op'],x['arg'])==(2,1)])==1
  origins=[max((q for q in d.get(k,[]) if q[0]<t),default=None) for k in range(aa,aa+4)]
  # Conservative: never infer a fetch from a word changed by a gate in that same tick.
  gate_same=any(q[0]==t and q[1]=='gate' for k in range(aa,aa+4) for q in d.get(k,[]));assert gate_same or norm(pre[aa:aa+4])==(2,1)
  stop=next((x for x in ticks_of(d,target) if x>t),end);old=pre[i:i+4];new=post[i:i+4]
  hits=[x for x in tr if x['pc']==target and t<x['tick']<stop and norm(new)==(x['op'],x['arg'])]
  soft=[x for x in hits if any((v['uid'],v['tick'],v['pc'])==(u,x['tick'],x['pc']) for v in e['soft_events'])]
  sw.append(dict(tick=t,pc=p,target=a,word=pre[aa:aa+4],origins=origins,gate_same=gate_same,old=old,new=new,semantic_change=norm(old)!=norm(new),stop=stop,fetches=len(hits),first_fetch=hits[0]['tick'] if hits else None,soft_fetches=len(soft)))
 alloc=[z for z in tr if z['op']==0];ref=[z for z in e['refusal_events'] if z['uid']==u and birth<z['tick']<end];ae=[z for z in e['events'] if z[0]=='ALLOC' and z[2]==u and birth<z[1]<end]
 # Actual refusal is slot-level evidence; free-window statistics use preceding tick-end only.
 af={(z['tick'],z['pc']) for z in alloc};rf={(z['tick'],z['pc']) for z in ref};assert rf<=af
 windows=[];start=None;previous=None
 for t in range(birth,end):
  free=u in S[t] and len(S[t])<3
  if free and start is None:start=t
  if not free and start is not None:windows.append([start,t-1]);start=None
 if start is not None:windows.append([start,end-1])
 out=[]
 for a,b in windows:
  hits=[z for z in tr if a<z['tick']<=b+1];out.append(dict(first=a,last=b,tick_end_rows=b-a+1,fetches=len(hits),allocs=sum(z['op']==0 for z in hits),halt_rows=sum(S[t][u][10] for t in range(a,b+1))))
 return dict(selfwrites=sw,alloc_fetches=len(alloc),refusals=len(ref),refusal_occupancy=dict(co.Counter(z['occupancy'] for z in ref)),alloc_events=ae,child_births=[z[:5] for z in e['events'] if z[0]=='BIRTH' and z[2]==u and birth<z[1]<end],child_program_writes=sum(z['writer']==u and z['recipient']!=u and z['changed'] for z in e['provenance']),free_windows=out,all_births=[z[:5] for z in e['events'] if z[0]=='BIRTH' and birth<z[1]<end])
def census():
 assert hashes(A)==6;E=load(A/'events.json.gz');S={}; count=0
 for t,rr in states(A,0):
  count+=1
  if t in (27670,27671,27792,27793) or t>=32624:S[t]={r[0]:r for r in rr}
 assert count==68488
 birth=next(z for z in E['events'] if z[0]=='BIRTH' and z[3]==11);assert birth[1:4]==[32624,9,11]
 old=S[27792][9][3][48:52];new=S[27793][9][3][48:52];assert norm(old)==(2,1) and norm(new)==(2,0)
 end=next(t for t in ticks_of(changes(E,9),0) if t>27793);assert end==28578
 batch=[z for z in E['provenance'] if z['writer']==9 and z['recipient']==11 and z['instruction_pc']==0 and z['changed'] and 27793<z['tick']<end];assert len(batch)==29 and len({z['ptr'] for z in batch})==29
 d=changes(E,11);cells=[]
 for z in batch:
  t,a=z['tick'],z['ptr'];assert z['old'] is None and z['new']==2 and birth[5][a-48]==S[32624][11][3][a]==2
  assert not [q for q in d[a] if t<q[0]<=32624]
  hit=[v for v in E['copy_checks'] if (v['tick'],v['writer'],v['recipient'],v['ptr'])==(t,9,11,a)];assert len(hit)==1 and not hit[0]['actual_read'] and hit[0]['source']==dict(op=6,pc=9,ptr=57,tick=27671,value=2)
  assert len([v for v in E['trace'] if (v['tick'],v['uid'],v['pc'],v['op'],v['arg'],v['child'],v['ptr'],v['reg'])==(t,9,0,2,0,11,a,2)])==1
  first=next((q for q in d[a] if q[0]>32624),None);pc=(a-48)//4;fetch=[v['tick'] for v in E['trace']+E['flow_events'] if v['uid']==11 and v['pc']==pc and 32624<v['tick']<(first[0] if first else 68488)];cells.append(dict(address=a,write=t,birth=2,first_change=first,first_fetch=min(fetch) if fetch else None))
 assert S[27670][9][8]==1 and S[27671][9][8]==2
 assert len([z for z in E['trace'] if z['uid']==9 and z['tick']==27671 and z['op']==6 and z['pc']==9])==1
 natural=analyze(E,S,11,32624,68488);assert natural['alloc_fetches']==natural['refusals']==633 and not natural['alloc_events'] and not natural['child_births']
 assert len(natural['selfwrites'])==2 and all(all(q[1]=='gate' and q[0]>32624 for q in z['origins']) and not z['gate_same'] for z in natural['selfwrites'])
 out=dict(donor_origin=27793,donor_old=old,donor_new=new,version_stop=end,source_load=27671,source_pre=1,source_post=2,batch=sorted(cells,key=lambda x:x['address']),natural=natural)
 return out,E,S

def run():
 pr=json.loads((T/'protocol204.json').read_text());assert H(Path(__file__).read_bytes())==pr['source_sha256'];out,E,S=census();assert H((enc(out)+'\n').encode())==pr['census_sha256'];assert hashes(P)==7
 cp=load(P/'common.json.gz');assert cp['sha256']==pr['base_checkpoint'];p=exact(cp);lo,cut,end=pr['prefix_start'],pr['cut'],pr['end_exclusive'];assert p._next_tick==lo;O.mkdir(exist_ok=False);peak=0
 with gzip.open(O/'attempts.jsonl.gz','wt') as a,gzip.open(O/'states.jsonl.gz','wt') as f:
  def step(t):
   nonlocal peak
   assert p._next_tick==t;before=len(p.trace)+len(p.flow_events);a.write(enc(['attempt',t])+'\n');p.step(t);a.write(enc(['done',t])+'\n');rr=row(p);f.write(enc([t,rr])+'\n');peak=max(peak,len(p.trace)+len(p.flow_events)-before);assert max(peak,len(p.nodes))<=p.capacity;return rr
  for t,rr in states(A,0):
   if t==lo-1:assert rr==row(p)
   if t<lo:continue
   if t==cut:break
   assert rr==step(t),t
  prefix={k:json.loads(json.dumps(v)) for k,v in vars(p).items() if isinstance(v,list)};assert prefix.keys()==E.keys() and all(v==E[k][:len(v)] for k,v in prefix.items());common=capture_checkpoint(p,run_id='204-common');p=exact(common);gz(O/'common.json.gz',common)
  assert p.nodes[11].live and p.nodes[11].born==32624;expect=row(p);addresses=[z['address'] for z in out['batch']];assert addresses==pr['addresses']
  for a0 in addresses:assert p.nodes[11].mem[a0]==2;p.nodes[11].mem[a0]=1;next(z for z in expect if z[0]==11)[3][a0]=1
  start=capture_checkpoint(p,run_id='204-batch');assert {k:v for k,v in common['payload'].items() if k not in ('nodes','run_id')}=={k:v for k,v in start['payload'].items() if k not in ('nodes','run_id')};p=exact(start);assert row(p)==expect;gz(O/'batch.json.gz',start)
  for t in range(cut,end):step(t)
 last=capture_checkpoint(p,run_id='204-end');assert exact(last)._next_tick==end;gz(O/'end.json.gz',last);gz(O/'events.json.gz',{k:v for k,v in vars(p).items() if isinstance(v,list)});save(O/'status.json',dict(prefix_steps=cut-lo,suffix_steps=end-cut,peak=peak,prefix_classes=len(prefix),prefix_records=sum(map(len,prefix.values())),common=common['sha256'],batch=start['sha256'],end=last['sha256']))
 (O/'SHA256SUMS').write_text(''.join(f'{H(gzip.decompress(q.read_bytes()) if q.suffix==".gz" else q.read_bytes())}  {q.name[:-3] if q.suffix==".gz" else q.name}\n' for q in sorted(O.iterdir())))
 print((O/'status.json').read_text(),flush=True)

def verify():
 out,E,S=census();assert hashes(O)==7;pr=json.loads((T/'protocol204.json').read_text());assert H(Path(__file__).read_bytes())==pr['source_sha256'];assert H((enc(out)+'\n').encode())==pr['census_sha256'];p=exact(load(O/'common.json.gz'));q=exact(load(O/'batch.json.gz'));last=exact(load(O/'end.json.gz'));natural_end=exact(load(A/'end.json.gz'));assert row(natural_end)==list(S[68487].values());expect=row(p);assert p._next_tick==q._next_tick==32625 and last._next_tick==68488
 for a in pr['addresses']:next(z for z in expect if z[0]==11)[3][a]=1
 assert row(q)==expect and {k:v for k,v in load(O/'common.json.gz')['payload'].items() if k not in ('nodes','run_id')}=={k:v for k,v in load(O/'batch.json.gz')['payload'].items() if k not in ('nodes','run_id')}
 W=load(O/'events.json.gz');prefix={k:json.loads(json.dumps(v)) for k,v in vars(p).items() if isinstance(v,list)};assert prefix.keys()==E.keys()==W.keys() and all(v==E[k][:len(v)]==W[k][:len(v)] for k,v in prefix.items());assert all(json.loads(json.dumps(v))==W[k] for k,v in vars(last).items() if isinstance(v,list));assert all(json.loads(json.dumps(v))==E[k] for k,v in vars(natural_end).items() if isinstance(v,list))
 D={32624:{z[0]:z for z in row(q)}};before={t:rr for t,rr in states(A,0) if pr['prefix_start']<=t<32625};n=0
 for t,rr in states(O,pr['prefix_start']):
  n+=1
  if t<32625:assert rr==before[t]
  else:D[t]={z[0]:z for z in rr}
 assert n==68488-pr['prefix_start'] and list(D[68487].values())==row(last)
 result=dict(natural=out['natural'],batch=analyze(W,D,11,32624,68488),steps=n,verified_raw=7,common_classes=len(prefix),common_records=sum(map(len,prefix.values())),terminal_checkpoint_both=True)
 save(T/'verified204.json',result)
 with (T/'matrix204.csv').open('w',newline='') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['arm','phase','uid','address','value','live'])
  for name,phase,p0 in [('natural','start',p),('batch','start',q),('natural','end',natural_end),('batch','end',last)]:
   for r in row(p0):w.writerows([[name,phase,r[0],a,v,int(r[5])] for a,v in enumerate(r[3])])
 print(enc(result))

mode=sys.argv[2]
if mode=='census':
 out,_,_=census();save(T/'census204.json',out);print(enc(out))
elif mode=='run':run()
elif mode=='verify':verify()
else:raise ValueError(mode)
