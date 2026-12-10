"""Matched birth-content crossing on two sealed physical backgrounds."""
import gzip,hashlib,json,sys,copy
from pathlib import Path
P=Path(__file__).resolve().parent; ROOT=P.parents[2]
for x in (ROOT,ROOT/'bases/U1/G14J/source',ROOT/'engineering/interfaces'):sys.path.insert(0,str(x))
from engineering.candidates.u1_address_composition import AddressCompositionPool
from engineering.candidates.u1_dual_consumer import DualConsumerPool
from asm_core._bootstrap.node import Node
from checkpoint import capture_checkpoint,restore_checkpoint,write_checkpoint,read_checkpoint
from state_matrix import capture_node_tables,write_table,read_memory_csv,MEMORY_FIELDS,EXECUTION_FIELDS
J=json.loads((P/'protocol94.json').read_text()); S=json.loads((P.parent/'dual_consumer/protocol93.json').read_text())
H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def enc(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def nodes(p):return [[getattr(n,k) for k in Node.__slots__] for _,n in sorted(p.nodes.items())]
def logs(p):return {k:v for k,v in vars(p).items() if isinstance(v,list)}
D={'90':P.parent/'address_composition/original','93':P.parent/'dual_consumer/original'}; C={'90':AddressCompositionPool,'93':DualConsumerPool}
for f,h in S['source_sha256'].items():assert H(ROOT/f)==h
mf=ROOT/'bases/U1/G14J_mirror.sha256';assert H(mf)==S['frozen_manifest_sha256']
for line in mf.read_text().splitlines():
 h,f=line.split(maxsplit=1);assert H(ROOT/'bases/U1/G14J'/f.strip())==h
spec=S['inputs']['original'];tape=(ROOT/spec['path']).read_text();assert hashlib.sha256(tape.encode()).hexdigest()==spec['sha256']
E={};R={}
for bg,d in D.items():
 for line in (d/'SHA256SUMS').read_text().splitlines():
  h,f=line.split();assert H(d/f)==h
 E[bg]=json.load(gzip.open(d/'events.json.gz'));R[bg]=dict(json.loads(l) for l in gzip.open(d/'states.jsonl.gz','rt'))
def fresh(bg):return C[bg](S['shared']['seed'],capacity=3,ttl=40000,budget=68488,input_law='widened',reference=False,input_tape=tape)
cut,end=J['cut'],J['end'];out=P/'run94';out.mkdir(exist_ok=False)
(out/'identity.json').write_text(enc(dict(protocol=H(P/'protocol94.json'),runner=H(Path(__file__)),profiles={b:fresh(b).profile_record() for b in D},mro={b:[c.__module__+':'+c.__qualname__ for c in C[b].mro()] for b in D})))
issued=done=0;cp={};content={};results={}
with (out/'attempts.jsonl').open('x') as ledger:
 def step(p,t,arm):
  global issued,done
  assert issued<J['max_steps'];issued+=1;ledger.write(enc(dict(event='attempt',arm=arm,tick=t,n=issued))+'\n');ledger.flush();p.step(t);done+=1;ledger.write(enc(dict(event='done',arm=arm,tick=t,n=done))+'\n')
 for bg in D:
  initial=read_checkpoint(D[bg]/'initial.json');p=restore_checkpoint(fresh(bg),initial);assert capture_checkpoint(p,run_id=initial['payload']['run_id'])==initial
  for t in range(cut+1):step(p,t,bg+'-prefix');assert nodes(p)==R[bg][t],(bg,t)
  assert p.nodes[1].live and p.nodes[1].born==cut
  cp[bg]=capture_checkpoint(p,run_id='94-'+bg+'-birth');write_checkpoint(out/(bg+'-birth.json'),cp[bg]);content[bg]=p.nodes[1].mem[:48]
  m,e=capture_node_tables(p,run_id=bg,tick=cut);write_table(out/(bg+'-memory.csv'),m,MEMORY_FIELDS);write_table(out/(bg+'-execution.csv'),e,EXECUTION_FIELDS)
  uids,mat=read_memory_csv(out/(bg+'-memory.csv'));assert mat==tuple(tuple(n[3]) for n in R[bg][cut]);assert capture_checkpoint(p,run_id='94-'+bg+'-birth')==cp[bg]
  del p
 assert [i for i,(a,b) in enumerate(zip(content['90'],content['93'])) if a!=b]==[13,17,23,25,27,29,30,33,36,40]
 for bg in D:
  for donor in D:
   arm=bg+'-'+donor;d=out/arm;d.mkdir();p=restore_checkpoint(fresh(bg),read_checkpoint(out/(bg+'-birth.json')));assert capture_checkpoint(p,run_id='94-'+bg+'-birth')==cp[bg]
   before=nodes(p);p.nodes[1].mem[:48]=content[donor];after=nodes(p);expected=copy.deepcopy(before);next(n for n in expected if n[0]==1)[3][:48]=content[donor];assert after==expected
   start=capture_checkpoint(p,run_id='94-'+arm+'-start');orig=copy.deepcopy(cp[bg]['payload']);orig['run_id']=start['payload']['run_id'];orig['nodes']=copy.deepcopy(start['payload']['nodes']);assert orig==start['payload'];write_checkpoint(d/'start.json',start)
   off={k:len(v) for k,v in logs(p).items()};nsteps=0
   with gzip.open(d/'states.jsonl.gz','wt',compresslevel=1) as f:
    for t in range(cut+1,end+1):
     if not any(n.live for n in p.nodes.values()):break
     step(p,t,arm);nsteps+=1;row=nodes(p);f.write(enc([t,row])+'\n')
     if bg==donor:
      assert row==R[bg][t],(arm,t)
      if t==16384:
       sealed=read_checkpoint(D[bg]/'cp_16384.json');assert capture_checkpoint(p,run_id=sealed['payload']['run_id'])==sealed
   ev={k:v[off[k]:] for k,v in logs(p).items()}
   if bg==donor:
    for k,v in ev.items():assert json.loads(enc(v))==E[bg][k][off[k]:off[k]+len(v)],(arm,k)
   with gzip.open(d/'events.json.gz','wt',compresslevel=1) as f:f.write(enc(ev))
   write_checkpoint(d/'end.json',capture_checkpoint(p,run_id='94-'+arm+'-end'))
   births=[x for x in ev['events'] if x[0]=='BIRTH'];actual=[x for x in ev['copy_checks'] if x['writer']==1 and x['actual_read'] and x['recipient']!=1];allread=[x for x in ev['trace'] if x['uid']==1 and x['op']==1]
   results[arm]=dict(steps=nsteps,endpoint=cut+nsteps,births=[x[:5] for x in births],uid1_actual=len(actual),uid1_addresses=len({x['ptr'] for x in actual}),uid1_reads=len(allread),uid1_blocks=sum(x['uid']==1 for x in ev['blocks']),uid1_token_consumes=sum(x['kind']=='consume' and x['pair'][0]==1 for x in ev['address_events']),dual_events=len(ev.get('dual_events',[])),terminal=[[n[0],n[5],sum(v is not None for v in n[3]),n[10]] for n in nodes(p)],native_match=bg==donor,ledger_count=len(ev))
   del p,start
 assert issued==done<=J['max_steps'];ledger.write(enc(dict(event='end',issued=issued,done=done))+'\n')
(out/'summary.json').write_text(enc(dict(issued=issued,done=done,arms=results))+'\n');(out/'SHA256SUMS').write_text(''.join(H(f)+'  '+str(f.relative_to(out))+'\n' for f in sorted(out.rglob('*')) if f.is_file()))
print((out/'summary.json').read_text())
