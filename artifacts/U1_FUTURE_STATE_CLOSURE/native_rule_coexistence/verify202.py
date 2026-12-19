"""Zero-step four-arm raw, checkpoint and matrix audit. No machine step."""
import collections,csv,gzip,hashlib,json,sys
from pathlib import Path
from checkpoint import verify_checkpoint,_decode,_canonical_bytes,capture_checkpoint,restore_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix
from engineering.candidates.u1_coexisting_branch_condition import CoexistingBranchPool as C
R=Path(sys.argv[1]); T=Path(sys.argv[2]); F=R/'artifacts/U1_FUTURE_STATE_CLOSURE'; P=F/'native_recursive_rule_chain/run201'; A=F/'coexisting_branch_condition/run200'; O=T/'run202';cut=15359;end=22132
def load(p):return json.load(gzip.open(p,'rt'))
def check(p):
 n=0
 for line in (p/'SHA256SUMS').read_text().splitlines():
  h,s=line.split(None,1); q=p/s; data=q.read_bytes() if q.exists() else gzip.decompress((p/(s+'.gz')).read_bytes());assert hashlib.sha256(data).hexdigest()==h,s;n+=1
 return n
def row(p):return [[n.uid,n.parent,n.gen,list(n.mem),n.born,n.live,n.pc,n.ptr,n.reg,n.child,n.halt,n.fault] for _,n in sorted(p.nodes.items())]
def exact(cp):
 s=_decode(verify_checkpoint(cp)['pool_state']);p=C(s['initial_state'],capacity=s['capacity'],ttl=s['ttl'],budget=s['budget'],input_law=s['input_law'],reference=s['reference'],input_tape=s['_input_tape']);p.pair_only=dict(cp['payload']['pool_state']['items'])['pair_only'];restore_checkpoint(p,cp);assert _canonical_bytes(capture_checkpoint(p,run_id=cp['payload']['run_id']))==_canonical_bytes(cp)
 rows,_=capture_node_tables(p,run_id=cp['payload']['run_id'],tick=max(0,p._next_tick-1),phase='post_tick');assert [list(x) for x in memory_rows_to_matrix(rows)[1]]==[n.mem for _,n in sorted(p.nodes.items())];assert _canonical_bytes(capture_checkpoint(p,run_id=cp['payload']['run_id']))==_canonical_bytes(cp);return p
cp=load(P/'common.json.gz');base=exact(cp);prefix={k:v for k,v in vars(base).items() if isinstance(v,list)};assert base._next_tick==cut
arms={'both_present':A,'new_removed':P,'old_removed':O/'old_removed','both_removed':O/'both_removed'}
res={'input_hashes':check(A)+check(P),'new_hashes':check(O),'prefix_classes':len(prefix),'prefix_records':sum(map(len,prefix.values())),'arms':{}};matrix=[];allwrites=[]
for name,p in arms.items():
 e=load(p/'events.json.gz');assert e.keys()==prefix.keys();assert all(json.loads(json.dumps(v))==e[k][:len(v)] for k,v in prefix.items());new=name in ('old_removed','both_removed');first=cut if new else 0;last=22132 if name!='both_present' else 68488
 edits={'both_present':{},'new_removed':{57:0},'old_removed':{68:2},'both_removed':{57:0,68:2}}[name];start=cp if name=='both_present' else load(p/('start.json.gz' if new else 'withdrawal.json.gz'));q=exact(start);expected=row(base)
 for a,v in edits.items():next(z for z in expected if z[0]==2)[3][a]=v
 assert row(q)==expected and q._next_tick==cut;assert {k:v for k,v in cp['payload'].items() if k not in ('nodes','run_id')}=={k:v for k,v in start['payload'].items() if k not in ('nodes','run_id')}
 for r in expected:
  for i,v in enumerate(r[3]):matrix.append([name,cut,'pre',r[0],i,v,int(r[5])])
 count=0;lastrow=None;max_coverage=0;max_program=0
 with gzip.open(p/'states.jsonl.gz','rt') as st,gzip.open(p/'attempts.jsonl.gz','rt') as log:
  for line in st:
   t,rr=json.loads(line);assert t==first+count;count+=1;assert json.loads(next(log))==['attempt',t] and json.loads(next(log))==['done',t]
   if t==cut-1:assert rr==row(base)
   if cut<=t<end:
    lastrow=rr;c=next((z for z in rr if z[0]==3),None)
    if c is not None:max_coverage=max(max_coverage,sum(v is not None for v in c[3]));max_program=max(max_program,sum(v is not None for v in c[3][48:]))
  assert count==last-first and not log.read()
 if name!='both_present':
  final=exact(load(p/'end.json.gz'));assert final._next_tick==end and row(final)==lastrow;assert all(json.loads(json.dumps(v))==e[k] for k,v in vars(final).items() if isinstance(v,list))
 for r in lastrow:
  for i,v in enumerate(r[3]):matrix.append([name,end,'post',r[0],i,v,int(r[5])])
 hits=sorted((z for z in e['trace']+e['flow_events'] if z['uid']==2 and cut<=z['tick']<end),key=lambda z:z['tick']);w=[z for z in e['provenance'] if z['changed'] and not z['selfwrite'] and cut<=z['tick']<end];b=[z[:5] for z in e['events'] if z[0]=='BIRTH' and cut<=z[1]<end]
 for z in w:allwrites.append([name,z['tick'],z['writer'],z['recipient'],z['instruction_pc'],z['ptr'],z['old'],z['new']])
 child=next((r for r in lastrow if r[0]==3),None)
 res['arms'][name]=dict(births=b,program_writes=[sum(z['writer']==u for z in w) for u in (2,3,4)],old_pc5_first=next(z for z in hits if z['pc']==5),new_pc2_first=next(z for z in hits if z['pc']==2),max_uid3_coverage=max_coverage,max_uid3_program=max_program,uid3_missing=[i for i,v in enumerate(child[3]) if v is None] if child else None,terminal=[[r[0],r[5],sum(v is not None for v in r[3])] for r in lastrow],terminal_checkpoint=name!='both_present')
assert [len(res['arms'][a]['births']) for a in arms]==[3,1,0,0]
res['birth_interaction']=3-1-0+0;res['matrix_rows']=len(matrix);res['write_rows']=len(allwrites)
for name,head,rows in [('matrix202.csv',['arm','cut','phase','uid','address','value','live'],matrix),('writes202.csv',['arm','tick','writer','recipient','pc','address','old','new'],allwrites)]:
 with (T/name).open('w',newline='') as f:w=csv.writer(f,lineterminator='\n');w.writerow(head);w.writerows(rows)
(T/'verified202.json').write_text(json.dumps(res,sort_keys=True,indent=2)+'\n');print(json.dumps(res,sort_keys=True))
