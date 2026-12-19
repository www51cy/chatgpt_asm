"""Zero-step verification of §210; compare actual provenance and birth successor events."""
import collections,csv,gzip,json,sys
from pathlib import Path
from run210 import *
from checkpoint import _decode, _canonical_bytes

def write_csv(path, rows):
 with path.open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main(out):
 out=Path(out);out.mkdir(parents=True,exist_ok=True)
 cp=inputs(); base=exact(cp,C); e=load(A/'events.json.gz'); expected={}
 with gzip.open(A/'states.jsonl.gz','rt') as f:
  for line in f:
   t,r=json.loads(line)
   if CUT<=t<END:expected[t]=r
   if t==END-1:break
 assert len(expected)==END-CUT
 products=[]
 for addr,t in ((54,17730),(61,18378)):
  z=next(x for x in base.provenance if x['tick']==t and x['recipient']==3 and x['ptr']==addr and x['changed']); idx=base.provenance.index(z); c=base.copy_checks[idx]; assert (c['tick'],c['writer'],c['recipient'])==(t,2,3) and c['source']['pc']==8 and c['source']['value']==0
  pc=(addr-48)//4; a=48+4*pc; word=base.nodes[3].mem[a:a+4]; alt=word.copy();alt[addr-a]=z['old'];
  hits=[x for x in e['trace'] if x['uid']==3 and x['pc']==pc and CUT<=x['tick']<END]; assert hits
  first=hits[0]; assert tuple(decode_code(word))==(first['op'],first['arg'])
  assert not any(x['uid']==3 and x['changed'] and a<=x['address']<a+4 and t<=x['tick']<=first['tick'] for x in e['generic_writes'] if x['address']==addr or x['tick']>=CUT)
  assert not any(x['recipient']==3 and x['changed'] and a<=x['ptr']<a+4 and CUT<=x['tick']<=first['tick'] for x in e['provenance'])
  products.append(dict(address=addr,source_tick=c['source']['tick'],write_tick=t,old=z['old'],new=z['new'],birth_word=''.join(map(str,word)),restored_word=''.join(map(str,alt)),birth_decode=str(decode_code(word)),restored_decode=str(decode_code(alt)),recipient_first_tick=first['tick'],recipient_first_op=first['op'],recipient_first_arg=first['arg'],provenance_index=idx))
 results={};matrix=[];events=[]; firsts=[]
 for name,edits in ARMS.items():
  d=O/name; q=load(d/'start.json.gz');p=exact(cp,C)
  for a,v in edits:p.nodes[3].mem[a]=v
  assert _canonical_bytes(capture_checkpoint(p,run_id=q['payload']['run_id']))==_canonical_bytes(q)
  seg=d/'seg00';assert _canonical_bytes(q)==_canonical_bytes(load(seg/'start.json.gz'));end=load_end(seg);p1=exact(end,C); assert p1._next_tick==END
  for phase,pool in [('start',p),('end',p1)]:
   for uid,n in sorted(pool.nodes.items()):
    for a,v in enumerate(n.mem):matrix.append(dict(arm=name,phase=phase,uid=uid,parent=n.parent,address=a,band='content' if a<48 else 'program',value=v,filled=int(v is not None)))
  with gzip.open(seg/'states.jsonl.gz','rt') as f:
   for line in f:
    t,r=json.loads(line);assert len(r)<=p1.capacity
    if name=='keep':assert r==expected[t]
   assert r==row(p1)
  if name=='keep':assert all(json.loads(json.dumps(v))==e[k][:len(v)] for k,v in vars(p1).items() if isinstance(v,list) and k!='generated_supplier_events');assert not p1.generated_supplier_events
  ev=load(seg/'events.json.gz');tx=[x for x in ev['events']['records'] if x[0] in ('ALLOC','BIRTH')];tr=[x for x in ev['trace']['records'] if x['uid']==3];wr=[x for x in ev['provenance']['records'] if x['writer']==3 and not x['selfwrite']];a=[x for x in tx if x[0]=='ALLOC' and x[2]==3];b=[x for x in tx if x[0]=='BIRTH' and x[2]==3];other=[x for x in tx if x[2]!=3];
  for x in tx:events.append(dict(arm=name,event=x[0],tick=x[1],parent=x[2],child=x[3]))
  for pc in (1,3):
   z=next(x for x in tr if x['pc']==pc);firsts.append(dict(arm=name,**z))
  n=p1.nodes.get(4);results[name]=dict(steps=END-CUT,actual_alloc_fetches=sum(x['op']==0 for x in tr),actual_child_write_fetches=sum(x['op']==2 and x['arg']==0 for x in tr),allocations=len(a),births=len(b),child_writes=len(wr),changed_child_writes=sum(x['changed'] for x in wr),uid4_parent=n.parent if n else None,uid4_coverage=sum(x is not None for x in n.mem) if n else None,uid3_child_coverage=sum(x is not None for x in n.mem) if n and n.parent==3 else None,birth_events=[x[:5] for x in b],other_events=[x[:5] for x in other],end_sha256=end['sha256'])
 b=[results[a]['births'] for a in ARMS];assert len(results)==4
 obj=dict(input_checkpoint=cp['sha256'],steps=4*(END-CUT),attempt_done_rows=8*(END-CUT),segments=4,control_state_rows=len(expected),matrix_rows=len(matrix),products=products,results=results,birth_interaction=b[0]-b[1]-b[2]+b[3],scope='birth-cut material total effects, not mediated natural intervention or full hereditary mechanism; no new physics, independent D pending')
 # Equal birth time does not imply equal inherited material. Compare complete tuples.
 e0=load(O/'keep/seg00/events.json.gz');e1=load(O/'restore54/seg00/events.json.gz')
 b0=next(x for x in e0['events']['records'] if x[0]=='BIRTH');b1=next(x for x in e1['events']['records'] if x[0]=='BIRTH')
 delta=[(48+i,a,b) for i,(a,b) in enumerate(zip(b0[5],b1[5])) if a!=b];assert b0[:5]==b1[:5] and delta==[(54,0,1)]
 writes=[]
 for name,ev in [('keep',e0),('restore54',e1)]:
  z=next(x for x in ev['provenance']['records'] if x['writer']==3 and x['recipient']==4 and x['ptr']==54);assert z['tick']==20198
  ci=ev['provenance']['records'].index(z);c=ev['copy_checks']['records'][ci];assert c['tick']==z['tick'] and c['source']['value']==z['new']; assert c['source']['ptr']==54
  writes.append(dict(arm=name,tick=z['tick'],writer=z['writer'],recipient=z['recipient'],address=z['ptr'],value=z['new'],source_tick=c['source']['tick'],source_ptr=c['source']['ptr']))
 obj['same_birth_time_not_same_material']={'program_birth_diff':delta,'actual_carry':writes}
 write_csv(out/'carry210.csv',writes)
 write_csv(out/'products210.csv',products);write_csv(out/'matrix210.csv',matrix);write_csv(out/'production210.csv',events);write_csv(out/'consumption210.csv',firsts);(out/'verified210.json').write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n');print(json.dumps(obj,indent=2))
if __name__=='__main__':main(sys.argv[1])
