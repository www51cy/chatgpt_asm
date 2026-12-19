"""Cross two actual NEXT results between two §88 backgrounds, no physical change."""
import gzip,hashlib,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent; ROOT=P.parents[2]; D=P.parent/'material_causality/run88'
for x in (ROOT,ROOT/'bases/U1/G14J/source',ROOT/'engineering/interfaces'):sys.path.insert(0,str(x))
from engineering.candidates.u1_material_composition import MaterialCompositionPool as Pool
from asm_core._bootstrap.node import Node
from checkpoint import read_checkpoint,restore_checkpoint,capture_checkpoint,write_checkpoint
J=json.loads((P/'protocol89.json').read_text()); S=json.loads((P.parent/'material_composition/protocol87.json').read_text())
def enc(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def ns(p):return [[getattr(n,k) for k in Node.__slots__] for _,n in sorted(p.nodes.items())]
def logs(p):return {k:v for k,v in vars(p).items() if isinstance(v,list)}
def main():
 manifest=dict((f,h) for h,f in (l.split(maxsplit=1) for l in (D/'SHA256SUMS').read_text().splitlines()))
 used=['pre.json']+[a+'/'+f for a in J['backgrounds'] for f in ('states.jsonl.gz','events.json.gz','intervention.json')]
 for f in used:assert sha(D/f)==manifest[f],f
 for f,h in S['source_sha256'].items():assert sha(ROOT/f)==h,f
 mf=ROOT/'bases/U1/G14J_mirror.sha256';assert sha(mf)==S['frozen_manifest_sha256']
 for l in mf.read_text().splitlines():
  h,f=l.split(maxsplit=1);assert sha(ROOT/'bases/U1/G14J'/f.strip())==h
 spec=S['inputs']['original'];tape=(ROOT/spec['path']).read_text();assert hashlib.sha256(tape.encode()).hexdigest()==spec['sha256']
 def fresh(cp):return restore_checkpoint(Pool(S['shared']['seed'],capacity=3,ttl=40000,budget=68488,input_law='widened',reference=False,input_tape=tape),cp)
 pre=read_checkpoint(D/'pre.json');cut=J['pointer_cut'];end=J['end'];u=J['uid'];out=P/'run89';out.mkdir(exist_ok=False)
 (out/'identity.json').write_text(enc(dict(input_head=J['input_head'],protocol_sha256=sha(P/'protocol89.json'),runner_sha256=sha(Path(__file__)),dependencies={f:manifest[f] for f in used},profile=fresh(pre).profile_record(),mro=[c.__module__+':'+c.__qualname__ for c in Pool.mro()])))
 issued=done=0;results={}
 with (out/'attempts.jsonl').open('x') as ledger:
  def step(p,t,a):
   nonlocal issued,done
   assert issued<J['max_steps'];issued+=1;ledger.write(enc(dict(event='attempt',arm=a,tick=t,n=issued))+'\n');ledger.flush();p.step(t);done+=1;ledger.write(enc(dict(event='done',arm=a,tick=t,n=done))+'\n')
  for bg in J['backgrounds']:
   expected=dict(json.loads(l) for l in gzip.open(D/bg/'states.jsonl.gz','rt'));sealed=json.load(gzip.open(D/bg/'events.json.gz'));p=fresh(pre);assert capture_checkpoint(p,run_id='88-common-birth')==pre
   for x in json.loads((D/bg/'intervention.json').read_text()):assert p.nodes[x['uid']].mem[x['address']]==x['present'];p.nodes[x['uid']].mem[x['address']]=x['reverted']
   for t in range(J['birth_cut']+1,cut+1):step(p,t,bg+'-prefix');assert ns(p)==expected[t],t
   native=p.nodes[u].ptr;assert native=={'00':83,'11':30}[bg] and p.nodes[u].pc==3 and p.nodes[u].child==5
   assert p.flow_events[-1]['tick']==cut and p.flow_events[-1]['op']==3 and p.flow_events[-1]['arg']==2 and p.flow_events[-1]['next_ptr']==native
   cp=capture_checkpoint(p,run_id='89-'+bg+'-cut');write_checkpoint(out/(bg+'-cut.json'),cp);offset={k:len(v) for k,v in logs(p).items()};del p
   for ptr in J['addresses']:
    a=bg+'-'+str(ptr);p=fresh(cp);assert capture_checkpoint(p,run_id='89-'+bg+'-cut')==cp;p.nodes[u].ptr=ptr
    d=out/a;d.mkdir();samples=[]
    with gzip.open(d/'states.jsonl.gz','wt') as z:
     for t in range(cut+1,end+1):
      assert any(n.live for n in p.nodes.values());step(p,t,a);row=ns(p);z.write(enc([t,row])+'\n')
      if ptr==native:assert row==expected[t],(a,t)
      if t in (58204,58208,58319):samples.append(dict(tick=t,ptr=p.nodes[u].ptr,reg=p.nodes[u].reg,child_cell=p.nodes[5].mem[ptr],active=p.active_key(p.nodes[u]),lease=sorted(p.leases.get((u,5),()))))
    ev=json.loads(enc({k:v[offset[k]:] for k,v in logs(p).items()}))
    if ptr==native:
     for k,v in ev.items():assert v==[x for x in sealed[k] if cut<(x['tick'] if isinstance(x,dict) else x[1] if isinstance(x[0],str) else x[0])<=end],k
    with gzip.open(d/'events.json.gz','wt') as z:z.write(enc(ev))
    write_checkpoint(d/'end.json',capture_checkpoint(p,run_id='89-'+a+'-end'))
    reads=[x for x in ev['trace'] if x['uid']==u and x['op']==1];checks=[x for x in ev['copy_checks'] if x['writer']==u and x['recipient']==5 and x['actual_read']];blocks=[x for x in ev['blocks'] if x['uid']==u]
    results[a]=dict(native_ptr=native,assigned_ptr=ptr,read=reads[0],samples=samples,checks=checks,blocks=blocks,matched_sealed=ptr==native)
    del p
   del cp
  assert issued==done==J['max_steps'];ledger.write(enc(dict(event='end',issued=issued,done=done))+'\n')
 (out/'summary89.json').write_text(enc(dict(issued=issued,done=done,arms=results)));(out/'SHA256SUMS').write_text(''.join(sha(f)+'  '+str(f.relative_to(out))+'\n' for f in sorted(out.rglob('*')) if f.is_file()))
if __name__=='__main__':main()
