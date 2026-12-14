"""Matched birth-material total effect, not a new machine or natural run."""
import gzip,json,csv,sys,hashlib
from pathlib import Path
T=Path(__file__).resolve().parent; F=T.parent; A=F/'coexisting_branch_condition/run200'; Q=F/'productive_relation_reception/run210/keep/seg00'; O=T/'run213'
for d in ('generator_supplier_coexistence','production_opportunity_closure'):sys.path.insert(0,str(F/d))
from run206 import exact,row,step,load,H
from segment205 import segment,load_end
from checkpoint import capture_checkpoint,_decode,_canonical_bytes
from engineering.candidates.u1_generated_supplier_coexistence import GeneratedSupplierCoexistencePool as B
START,END=20556,22132

def inputs():
 c=load_end(Q);p=exact(c,B);assert c['sha256']=='fb4596fab2f742d3702abe02368b5d4c9163dee0d7bedb5ac001907251e049c4' and p._next_tick==START
 e=load(A/'events.json.gz');assert all(json.loads(json.dumps(v))==e[k][:len(v)] for k,v in vars(p).items() if isinstance(v,list) and k!='generated_supplier_events');assert p.generated_supplier_events==[]
 assert p.nodes[4].mem[56:60]==[2,2,1,1] and p.nodes[4].live and p.nodes[4].pc==0
 g=e['generic_writes'][774];assert (g['uid'],g['tick'],g['address'],g['old'],g['new'])==(3,20144,56,0,2)
 assert [(e['trace'][i]['uid'],e['trace'][i]['tick'],e['trace'][i]['op'],e['trace'][i]['ptr']) for i in (7486,7488)]==[(3,20292,1,56),(3,20294,2,56)]
 assert any(x['tick']==20294 and x['writer']==3 and x['recipient']==4 and x['ptr']==56 and x['actual_read'] and x['source']['tick']==20292 for x in e['copy_checks'])
 return c,e

def run():
 c,e=inputs();spec=json.loads((T/'PREREG213.json').read_text());assert spec['runner_sha256']==H(Path(__file__).read_bytes()) and spec['bounds']==[START,END]
 O.mkdir(exist_ok=False)
 for arm in ('keep','restore'):
  p=exact(c,B)
  if arm=='restore':p.nodes[4].mem[56]=0
  q=capture_checkpoint(p,run_id='213-'+arm);exact(q,B)
  segment(O/arm,q,END,lambda q:exact(q,B),row,step,limit=END-START)

def verify():
 c,e=inputs();start=_decode(c['payload']['pool_state']);out={};matrix=[];diff=[];rows={}
 for arm in ('keep','restore'):
  d=O/arm;q=load(d/'start.json.gz');p=exact(q,B);ref=exact(c,B)
  if arm=='restore':ref.nodes[4].mem[56]=0
  assert _canonical_bytes(capture_checkpoint(ref,run_id='213-'+arm))==_canonical_bytes(q)
  end=load_end(d);p=exact(end,B);s=_decode(end['payload']['pool_state']);rows[arm]=dict(json.loads(l) for l in gzip.open(d/'states.jsonl.gz','rt'))
  assert all(s[k][:len(v)]==v for k,v in start.items() if isinstance(v,list))
  if arm=='keep':assert all(json.loads(json.dumps(v))==e[k][:len(v)] for k,v in s.items() if isinstance(v,list) and k!='generated_supplier_events');assert s['generated_supplier_events']==[]
  suffix=lambda k:s[k][len(start[k]):]
  out[arm]=dict(start=q['sha256'],end=end['sha256'],births=[list(x[:5]) for x in suffix('events') if x[0]=='BIRTH'],allocations=[list(x) for x in suffix('events') if x[0]=='ALLOC'],uid4_first_slots=sorted([x for k in ('trace','flow_events') for x in suffix(k) if x['uid']==4],key=lambda x:x['tick'])[:12],uid4_program_child_writes=sum(x['writer']==4 and x['recipient']!=4 and x['changed'] for x in suffix('provenance')),nodes=[dict(uid=n.uid,parent=n.parent,live=n.live,filled=sum(v is not None for v in n.mem),pc=n.pc,ptr=n.ptr,fault=n.fault) for n in p.nodes.values()])
  for n in p.nodes.values():
   for a,v in enumerate(n.mem):matrix.append([arm,n.uid,n.parent,a,v])
 count=0
 for l in gzip.open(A/'states.jsonl.gz','rt'):
  t,r=json.loads(l)
  if START<=t<END:assert rows['keep'][t]==r;count+=1
  if t>=END:break
 assert count==END-START
 for t in range(START,END):
  a={r[0]:r for r in rows['keep'][t]};b={r[0]:r for r in rows['restore'][t]};diff.append([t,','.join(str(u) for u in sorted(a.keys()|b.keys()) if a.get(u)!=b.get(u))])
 for name,header,data in [('matrix213.csv',['arm','uid','parent','address','value'],matrix),('row_comparison213.csv',['tick','changed_uids'],diff)]:
  with (T/name).open('w',newline='') as f:w=csv.writer(f);w.writerow(header);w.writerows(data)
 out.update(control_rows=count,steps=2*(END-START),first_difference=next((t for t,u in diff if u),None),matrix_rows=len(matrix),source=c['sha256'])
 (T/'verified213.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,ensure_ascii=False))
if __name__=='__main__':
 if sys.argv[1]=='run':run()
 elif sys.argv[1]=='verify':verify()
 else:inputs();print('preflight PASS')
