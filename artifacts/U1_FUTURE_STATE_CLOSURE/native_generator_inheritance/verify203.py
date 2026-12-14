"""Zero-step verification of §203: raw checks, exact checkpoints, matrix, and actual new-word use."""
import collections,csv,gzip,hashlib,json,sys
from pathlib import Path
from checkpoint import _decode,_canonical_bytes,capture_checkpoint,restore_checkpoint,verify_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix
from engineering.candidates.u1_coexisting_branch_condition import CoexistingBranchPool as C
from asm_core._bootstrap.isa import decode_code
R=Path(sys.argv[1]);T=Path(sys.argv[2]);F=R/'artifacts/U1_FUTURE_STATE_CLOSURE';A=F/'coexisting_branch_condition/run200';P=F/'native_recursive_rule_chain/run201';O=T/'run203';prot=json.loads((T/'protocol203.json').read_text());lo=prot['prefix_start'];cut=prot['cut'];end=prot['end_exclusive']
def load(p):return json.load(gzip.open(p,'rt'))
def check(p):
 n=0
 for line in (p/'SHA256SUMS').read_text().splitlines():
  h,s=line.split(None,1);q=p/s;d=q.read_bytes() if q.exists() else gzip.decompress((p/(s+'.gz')).read_bytes());assert hashlib.sha256(d).hexdigest()==h,s;n+=1
 return n
def row(p):return [[n.uid,n.parent,n.gen,list(n.mem),n.born,n.live,n.pc,n.ptr,n.reg,n.child,n.halt,n.fault] for _,n in sorted(p.nodes.items())]
def exact(cp):
 s=_decode(verify_checkpoint(cp)['pool_state']);p=C(s['initial_state'],capacity=s['capacity'],ttl=s['ttl'],budget=s['budget'],input_law=s['input_law'],reference=s['reference'],input_tape=s['_input_tape']);p.pair_only=dict(cp['payload']['pool_state']['items'])['pair_only'];restore_checkpoint(p,cp);assert _canonical_bytes(capture_checkpoint(p,run_id=cp['payload']['run_id']))==_canonical_bytes(cp)
 rr,_=capture_node_tables(p,run_id=cp['payload']['run_id'],tick=max(0,p._next_tick-1),phase='post_tick');assert [list(x) for x in memory_rows_to_matrix(rr)[1]]==[n.mem for _,n in sorted(p.nodes.items())];assert _canonical_bytes(capture_checkpoint(p,run_id=cp['payload']['run_id']))==_canonical_bytes(cp);return p
common=load(O/'common.json.gz');withdrawal=load(O/'withdrawal.json.gz');p=exact(common);q=exact(withdrawal);base=exact(load(P/'common.json.gz'));final=exact(load(O/'end.json.gz'));assert base._next_tick==lo and p._next_tick==q._next_tick==cut and final._next_tick==end
expected=row(p);next(r for r in expected if r[0]==9)[3][48]=2;assert row(q)==expected;assert {k:v for k,v in common['payload'].items() if k not in ('nodes','run_id')}=={k:v for k,v in withdrawal['payload'].items() if k not in ('nodes','run_id')}
E=load(A/'events.json.gz');W=load(O/'events.json.gz');prefix={k:json.loads(json.dumps(v)) for k,v in vars(p).items() if isinstance(v,list)};assert prefix.keys()==E.keys()==W.keys();assert all(v==E[k][:len(v)]==W[k][:len(v)] for k,v in prefix.items());assert all(json.loads(json.dumps(v))==W[k] for k,v in vars(final).items() if isinstance(v,list));
res=dict(input_hashes=check(A)+check(P),new_hashes=check(O),prefix_classes=len(prefix),prefix_records=sum(map(len,prefix.values())),prefix_steps=cut-lo,suffix_steps=end-cut,arms={}); matrices=[]; witness=[]; control={}
for label,src,e,start in [('natural',A,E,0),('withdrawal',O,W,lo)]:
 states={};count=0
 with gzip.open(src/'states.jsonl.gz','rt') as st,gzip.open(src/'attempts.jsonl.gz','rt') as log:
  for line in st:
   t,rr=json.loads(line);assert t==start+count;count+=1;assert json.loads(next(log))==['attempt',t] and json.loads(next(log))==['done',t]
   if lo<=t<cut:
    if label=='natural':control[t]=rr
    else:assert rr==control[t]
   if t==cut-1:assert rr==row(p)
   if cut-1<=t<end:states[t]={r[0]:r for r in rr}
  assert not log.read() and count==(68488 if label=='natural' else end-lo)
 terminal=list(states[end-1].values());assert label=='natural' or terminal==row(final)
 for phase,t,rr in [('start',cut,row(p if label=='natural' else q)),('end',end,terminal)]:
  for r in rr:
   for a,v in enumerate(r[3]):matrices.append([label,phase,t,r[0],a,v,int(r[5])])
 tr=sorted((z for z in e['trace']+e['flow_events'] if z['uid']==9 and cut<=z['tick']<end),key=lambda z:z['tick']); changes=collections.defaultdict(set)
 for z in e['generic_writes']:
  if z['uid']==9 and z['changed'] and z['address']>=48:changes[(z['address']-48)//4].add(z['tick'])
 for z in e['provenance']:
  if z['recipient']==9 and z['changed'] and z['ptr']>=48:changes[(z['ptr']-48)//4].add(z['tick'])
 def norm(w):
  op,a=decode_code(w);return op,a%2 if op==2 else (0,2,3)[a%3] if op==3 else a
 sw=[z for z in e['selfwrites_all'] if z['writer']==9 and z['band']=='program' and z['changed'] and cut<=z['tick']<end]; consumed=0; changed_sem=0; consumed_sem=0; generated_child_writes=0
 for z in sw:
  t=z['tick'];a=z['ptr'];pc=(a-48)//4;i=48+4*pc;old=states[t-1][9][3][i:i+4];new=states[t][9][3][i:i+4];assert old[a-i]==z['old'] and new[a-i]==z['new'];assert sum(x!=y for x,y in zip(old,new))==1
  stop=next((x for x in sorted(changes[pc]) if x>t),end);hits=[r for r in tr if r['pc']==pc and t<r['tick']<stop and r['tick'] not in changes[pc] and norm(new)==(r['op'],r['arg'])];consumed+=bool(hits);changed_sem+=norm(old)!=norm(new);consumed_sem+=bool(hits) and norm(old)!=norm(new)
  if norm(new)==(2,0):
   for h in hits:
    generated_child_writes+=sum(w['writer']==9 and w['recipient']==11 and w['instruction_pc']==pc and w['tick']==h['tick'] and not w['selfwrite'] and w['changed'] for w in e['provenance'])
  witness.append([label,t,pc,a,str(old),str(new),str(norm(old)),str(norm(new)),stop,hits[0]['tick'] if hits else None,len(hits)])
 c=next(r for r in terminal if r[0]==11);res['arms'][label]=dict(first_pc0=next(z for z in tr if z['pc']==0),changed_program_selfwrites=len(sw),semantic_changes=changed_sem,consumed_versions=consumed,consumed_semantic_versions=consumed_sem,generated_child_program_writes=generated_child_writes,child_program_writes=sum(z['writer']==9 and z['recipient']==11 and not z['selfwrite'] and z['changed'] and cut<=z['tick']<end for z in e['provenance']),births=[z[:5] for z in e['events'] if z[0]=='BIRTH' and cut<=z[1]<end],max_coverage=max(sum(v is not None for v in rr[11][3]) if 11 in rr else 0 for rr in states.values()),terminal_content=sum(v is not None for v in c[3][:48]),terminal_program=sum(v is not None for v in c[3][48:]),missing=[i for i,v in enumerate(c[3]) if v is None],terminal_checkpoint=label=='withdrawal')
res['matrix_rows']=len(matrices);res['witness_rows']=len(witness)
for name,head,rows in [('matrix203.csv',['arm','phase','next_tick','uid','address','value','live'],matrices),('consumption203.csv',['arm','origin','pc','address','old_word','new_word','old_norm','new_norm','stop','first_fetch','fetches'],witness)]:
 with (T/name).open('w',newline='') as f:w=csv.writer(f,lineterminator='\n');w.writerow(head);w.writerows(rows)
(T/'verified203.json').write_text(json.dumps(res,sort_keys=True,indent=2)+'\n');print(json.dumps(res,sort_keys=True))
