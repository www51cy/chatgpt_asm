"""Cross content and program at two actual birth boundaries; no new physics."""
import copy,csv,gzip,hashlib,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[2]
for x in (ROOT,ROOT/'bases/U1/G14J/source',ROOT/'engineering/interfaces'):sys.path.insert(0,str(x))
from engineering.candidates.u1_mature_coverage import MatureCoveragePool
from engineering.candidates.u1_read_boundary_coverage import ReadBoundaryCoveragePool
from asm_core._bootstrap.node import Node
from checkpoint import read_checkpoint,restore_checkpoint,capture_checkpoint,write_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix
J=json.loads((P/'protocol107.json').read_text());end=J['end'];out=P/'run107'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
enc=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def ns(p):return [[getattr(n,k) for k in Node.__slots__] for _,n in sorted(p.nodes.items())]
def logs(p):return {k:v for k,v in vars(p).items() if isinstance(v,list)}
def tick(x):return x['tick'] if isinstance(x,dict) else x[1] if isinstance(x[0],str) else x[0]
def main():
 old=P.parent/'read_boundary_coverage/protocol106.json';S=json.loads(old.read_text());spec=S['inputs']['original'];tape=(ROOT/spec['path']).read_text();assert hashlib.sha256(tape.encode()).hexdigest()==spec['sha256']
 mf=ROOT/'bases/U1/G14J_mirror.sha256';assert H(mf)==S['frozen_manifest_sha256']
 for l in mf.read_text().splitlines():
  h,f=l.split(maxsplit=1);assert H(ROOT/'bases/U1/G14J'/f.strip())==h
 for f,h in S['source_sha256'].items():assert H(ROOT/f)==h,f
 backgrounds={'105':(MatureCoveragePool,'mature_coverage',2248),'106':(ReadBoundaryCoveragePool,'read_boundary_coverage',2240)}
 rows={};events={};donor={};initial={}
 for k,(cls,d,cut) in backgrounds.items():
  d=P.parent/d/'original'
  for l in (d/'SHA256SUMS').read_text().splitlines():
   h,f=l.split();assert H(d/f)==h
  with gzip.open(d/'states.jsonl.gz','rt') as f:rows[k]={t:n for t,n in map(json.loads,f) if t<=end}
  events[k]=json.load(gzip.open(d/'events.json.gz'));initial[k]=read_checkpoint(d/'initial.json');donor[k]=next(n[3] for n in rows[k][cut] if n[0]==1)
 assert [i for i in range(92) if donor['105'][i]!=donor['106'][i]]==[2,4,7,8,46,74]
 out.mkdir(exist_ok=False);issued=done=0;results={}
 with (out/'attempts.jsonl').open('x') as ledger:
  def step(p,t,a):
   nonlocal issued,done
   assert issued<J['max_steps'];issued+=1;ledger.write(enc(['attempt',a,t,issued])+'\n');ledger.flush();p.step(t);done+=1;ledger.write(enc(['done',a,t,done])+'\n')
  for bg,(cls,d,cut) in backgrounds.items():
   def fresh(cp):return restore_checkpoint(cls(S['shared']['seed'],capacity=3,ttl=40000,budget=len(tape),input_law='widened',reference=False,input_tape=tape),cp)
   p=fresh(initial[bg]);assert capture_checkpoint(p,run_id=initial[bg]['payload']['run_id'])==initial[bg]
   for t in range(cut+1):step(p,t,bg+'-prefix');assert ns(p)==rows[bg][t]
   cp=capture_checkpoint(p,run_id='107-'+bg);write_checkpoint(out/(bg+'-birth.json'),cp);offset={k:len(v) for k,v in logs(p).items()}
   for c in backgrounds:
    for g in backgrounds:
     a=bg+'-'+c+'-'+g;d=out/a;d.mkdir();p=fresh(cp);assert capture_checkpoint(p,run_id='107-'+bg)==cp
     mem=donor[c][:48]+donor[g][48:];p.nodes[1].mem[:]=mem
     start=capture_checkpoint(p,run_id='107-'+bg);expected=copy.deepcopy(cp['payload']);nd=next(n for n in expected['nodes'] if dict(n['items'])['uid']==1);dict(nd['items'])['mem']['items'][:]=mem;assert start['payload']==expected
     write_checkpoint(d/'start.json',start);m,_=capture_node_tables(p,run_id=a,tick=cut);uids,mat=memory_rows_to_matrix(m);assert list(mat[uids.index(1)])==mem and capture_checkpoint(p,run_id='107-'+bg)==start
     with gzip.open(d/'states.jsonl.gz','wt') as f:
      for t in range(cut+1,end+1):
       assert any(n.live for n in p.nodes.values());step(p,t,a);row=ns(p);f.write(enc([t,row])+'\n')
       if c==g==bg:assert row==rows[bg][t]
     ev=json.loads(enc({k:v[offset[k]:] for k,v in logs(p).items()}))
     if c==g==bg:
      for k,v in ev.items():assert v==[x for x in events[bg][k] if cut<tick(x)<=end],k
     with gzip.open(d/'events.json.gz','wt') as f:f.write(enc(ev))
     write_checkpoint(d/'end.json',capture_checkpoint(p,run_id=a+'-end'))
     z=[x for x in ev['copy_checks'] if x['actual_read'] and x['writer']==1 and x['recipient']!=1];b=[x[:5] for x in ev['events'] if x[0]=='BIRTH'];f=[sum(v is not None for v in n.mem) for n in p.nodes.values() if n.parent==1]
     results[a]=dict(births=b,checks=len(z),addresses=len({x['ptr'] for x in z}),rule_carries=sum(x[1][0]==1 for x in ev['rule_carries']),address_consumes=sum(x['kind']=='consume' and x['pair'][0]==1 for x in ev['address_events']),coverage=sum(x['kind'] in ('advance','read_advance') and x['pair'][0]==1 for x in ev['coverage_events']),child_fills=f,control=c==g==bg)
   del p
  assert issued==done==J['max_steps'];ledger.write(enc(['end',issued,done])+'\n')
 (out/'summary.json').write_text(enc(dict(issued=issued,done=done,arms=results))+'\n')
 (out/'SHA256SUMS').write_text(''.join(H(f)+'  '+str(f.relative_to(out))+'\n' for f in sorted(out.rglob('*')) if f.is_file()))
if __name__=='__main__':main()
