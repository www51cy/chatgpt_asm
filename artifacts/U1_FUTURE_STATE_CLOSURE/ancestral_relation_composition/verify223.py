"""Audit sealed prefix only. Never execute a machine step or resume an interrupted segment."""
import collections,csv,gzip,hashlib,json,sys,zlib
from pathlib import Path
T=Path(__file__).resolve().parent;F=T.parent;A=F/'coexisting_branch_condition/run200';O=T/'run223'
sys.path.insert(0,str(T));from run223 import exact, load, row, Base, C, H, check_inputs
from segment205 import load_end
from checkpoint import _decode,_canonical_bytes

def write_csv(name,keys,rows):
 with (T/name).open('w',newline='') as f:w=csv.writer(f,lineterminator='\n');w.writerow(keys);w.writerows(rows)

def audit():
 protocol=json.loads((T/'PREREG223.json').read_text());bounds=protocol['bounds'];prev=load(O/'start.json.gz');assert prev['sha256']==protocol['start_checkpoint']
 segments=[];diff=[];nrows=0;native=collections.Counter();lastrow=None
 with gzip.open(A/'states.jsonl.gz','rt') as control:
  for i in range(len(bounds)-1):
   d=O/f'seg{i:02d}';
   if not (d/'status.json').exists():break
   b=load(d/'start.json.gz');assert _canonical_bytes(prev)==_canonical_bytes(b)
   cp=load_end(d);p=exact(cp,C);# exact() verifies recapture and matrix noninterference
   st=json.loads((d/'status.json').read_text());assert (st['start'],st['end'])==tuple(bounds[i:i+2]);assert st['state']=='COMMITTED'
   with gzip.open(d/'states.jsonl.gz','rt') as f:
    for t,line in enumerate(f,st['start']):
     x,r=json.loads(line);q,ref=json.loads(next(control));assert x==q==t
     if r!=ref:diff.append(t)
     nrows+=len(r);lastrow=r
   assert t+1==st['end'] and lastrow==row(p)
   segments.append([i,st['start'],st['end'],st['steps'],st['start_checkpoint'],st['end_checkpoint'],st['manifest_sha256']]);prev=cp
 end=segments[-1][2];s=_decode(prev['payload']['pool_state']);e=load(A/'events.json.gz');new=s['ancestral_relation_events'];assert len(new)==1
 assert new[0]['birth_tick']==20555
 # Only two extra delivery events are allowed; all remaining ordered native ledgers compared without set dedup.
 extra=[x for x in s['delivery_events'] if x.get('uid')==4 and x['kind'] in ('grant','release')];assert len(extra)==2
 mismatches={};event_rows=[]
 for k,v in s.items():
  if not isinstance(v,list) or k=='ancestral_relation_events':continue
  # Archived event lists are chronological for matching prefix or have exact equality after removing known extras.
  a=json.loads(json.dumps(v));a=[x for x in a if not (k=='delivery_events' and x in extra)];b=e[k][:len(a)]
  ok=a==b;event_rows.append([k,len(a),int(ok)]);
  if not ok:mismatches[k]=[len(a),len(e[k])]
 # Compare old full birth records and actual changed program writes.
 births=[x for x in s['events'] if x[0]=='BIRTH'];basebirth=[x for x in e['events'] if x[0]=='BIRTH' and x[1]<end]
 changed=lambda x:x['changed'] and not x['selfwrite'] and x['ptr']>=48
 candidate_changes=[x for x in s['provenance'] if changed(x)];base_changes=[x for x in e['provenance'] if x['tick']<end and changed(x)]
 assert json.loads(json.dumps(births))==basebirth and json.loads(json.dumps(candidate_changes))==base_changes
 # Source register history on actual native slots: all UID4 child writes in its pending-child window.
 rs=None;writes=[];src_counts=collections.Counter();a_tick=next(x[1] for x in s['events'] if x[0]=='ALLOC' and tuple(x[2:4])==(4,5));b_tick=next(x[1] for x in births if tuple(x[2:4])==(4,5));
 for x in s['trace']:
  if x['uid']!=4:continue
  if x['op'] in (1,6):rs=x
  if x['op']==2 and x['arg']==0 and x['child']==5 and a_tick<=x['tick']<=b_tick:
   assert rs is not None
   src_counts[rs['op']]+=1;writes.append([x['tick'],x['pc'],x['ptr'],x['reg'],rs['tick'],rs['pc'],rs['op'],rs['ptr']])
 # Native program copy checks independently corroborate actual READ sources.
 copy=[x for x in s['copy_checks'] if x['writer']==4 and x['recipient']==5 and a_tick<=x['tick']<=b_tick];assert all(x['source']['op']==1 for x in copy)
 grants=[x for x in s['delivery_events'] if x['kind']=='grant'];adv=[x for x in s['delivery_events'] if x['kind']=='advance' and x['pair'][0]==4]
 assert not adv and len(writes)==93 and src_counts=={1:93}
 assert not any(x['pair'][0]==4 for x in s['pending_slot_events'] if x['kind']=='charge')
 # Record interrupted bytes literally; no incomplete gzip is a committed observation.
 interrupted=O/f'seg{len(segments):02d}';partial=[]
 if interrupted.exists():
  assert not (interrupted/'status.json').exists();assert not (interrupted/'end.json.gz').exists()
  for p in sorted(interrupted.iterdir()):
   b=p.read_bytes();partial.append([p.name,len(b),H(b)])
  assert load(interrupted/'start.json.gz')==prev
 write_csv('segments223.csv',['segment','start','end_exclusive','steps','start_checkpoint','end_checkpoint','manifest_sha256'],segments)
 write_csv('event_parity223.csv',['ledger','candidate_records_after_extra_grant_release','ordered_prefix_equal'],event_rows)
 write_csv('births223.csv',['tick','producer','child','generation','full_record_equal'],[[x[1],x[2],x[3],x[4],1] for x in births])
 write_csv('consumer223.csv',['write_tick','pc','destination','value','preceding_source_tick','source_pc','source_op','source_ptr'],writes)
 write_csv('interrupted223.csv',['file','bytes','sha256_stored_bytes'],partial)
 # 92-cell comparison of actual sealed endpoint with same-tick archive.
 ref=lastrow; # prior loop verified each candidate row against archive; explicitly read reference for terminal comparison
 with gzip.open(A/'states.jsonl.gz','rt') as f:
  for line in f:
   t,rr=json.loads(line)
   if t==end-1:ref=rr;break
 m=[];by={r[0]:r for r in ref}
 for r in lastrow:
  for j,v in enumerate(r[3]):m.append([r[0],j,by[r[0]][3][j],v,int(by[r[0]][3][j]==v)])
 write_csv('matrix223.csv',['uid','address','archive','candidate','equal'],m)
 result=dict(status='INTERRUPTED',input_head=protocol['input_head'],budget=protocol['budget'],sealed_ticks=end,complete_segments=len(segments),uncommitted_segment=len(segments),confirmed_attempt_done=2*end,remaining_unconfirmed_budget=protocol['budget']-end,uncommitted_segment_upper_bound=bounds[len(segments)+1]-end,never_started_budget=protocol['budget']-bounds[len(segments)+1],node_rows=nrows,number_of_differing_ticks=len(diff),first_node_difference=diff[0] if diff else None,full_birth_records_equal=len(births),changed_child_program_writes_equal=len(candidate_changes),event_prefix_equal=sum(x[2] for x in event_rows),event_classes_compared=len(event_rows),mismatches=mismatches,extra_delivery_events=extra,new_grants=new,uid4_pending_write_count=len(writes),uid4_write_preceding_native_source_counts=dict(src_counts),uid4_program_copy_checks=len(copy),uid4_relation_advances=len(adv),uid4_grant_birth=20555,uid4_release=22333,uid4_child_allocation=a_tick,uid4_child_birth=b_tick,terminal_matrix_cells=len(m),terminal_matrix_equal=sum(x[-1] for x in m),end_checkpoint=prev['sha256'],partial_files=partial,scope='sealed prefix only, no full-tape result; preceding READ trace source classification supplemented by program copy_checks; no full slot preimage or independent D audit')
 (T/'verified223.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps(result,ensure_ascii=False,sort_keys=True),flush=True)
if __name__=='__main__':audit()
