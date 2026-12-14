"""Zero-new-step verification of §209. Reuses §205 projection and segment validators."""
import collections,csv,gzip,json,sys
from pathlib import Path
from run209 import A,V,O,T,B,ARMS,C,exact,row,load,load_end,verify_inputs,H
from checkpoint import _decode,_canonical_bytes

def csv_out(path, fields, records):
 with path.open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(records)

def main(out):
 out=Path(out);out.mkdir(exist_ok=True,parents=True)
 source=verify_inputs(); common=load_end(O/'common'); p0=exact(common,C); s0=_decode(common['payload']['pool_state']); assert common['payload']['next_tick']==B[0]
 assert _canonical_bytes(source)==_canonical_bytes(load(O/'common/start.json.gz'))
 e=load(A/'events.json.gz'); m=json.loads((V/'manifest.json').read_text());
 assert all(json.loads(json.dumps(v))==e[k][:len(v)] for k,v in vars(p0).items() if isinstance(v,list) and k!='generated_supplier_events')
 by_tick={}; needed={t for t in range(16384,B[-1])}
 with gzip.open(A/'states.jsonl.gz','rt') as f:
  for line in f:
   t,r=json.loads(line)
   if t in needed:by_tick[t]=r
   if t==B[-1]-1:break
 assert len(by_tick)==len(needed)
 with gzip.open(O/'common/states.jsonl.gz','rt') as f:
  for line in f:
   t,r=json.loads(line);assert by_tick[t]==r
 mat=[]; chains=[]; results={}; counts=collections.Counter(); descendant=None;
 for addr,v in enumerate(p0.nodes[3].mem):mat.append(dict(arm='common',uid=3,address=addr,band='content' if addr<48 else 'program',value=v,filled=int(v is not None)))
 for name,edits in ARMS.items():
  d=O/name; start=load(d/'start.json.gz'); p=exact(start,C); base=exact(common,C)
  for a,v in edits:base.nodes[2].mem[a]=v
  from checkpoint import capture_checkpoint
  assert _canonical_bytes(capture_checkpoint(base,run_id=start['payload']['run_id']))==_canonical_bytes(start)
  prev=start; state_rows={}
  for i in range(len(B)-1):
   q=d/f'seg{i:02d}'; assert _canonical_bytes(load(q/'start.json.gz'))==_canonical_bytes(prev)
   prev=load_end(q);assert prev['payload']['next_tick']==B[i+1]
   with gzip.open(q/'states.jsonl.gz','rt') as f:
    for line in f:
     t,r=json.loads(line); assert len(r)<=p.capacity;state_rows[t]=r;counts[name]+=1
     if name=='both':assert r==by_tick[t]
  end=prev; p=exact(end,C); assert row(p)==state_rows[B[-1]-1]
  for k,v in vars(p).items():
   if name=='both' and isinstance(v,list) and k!='generated_supplier_events':assert json.loads(json.dumps(v))==e[k][:len(v)]
  assert not p.generated_supplier_events
  if name=='both':
   b=next(x for x in e['events'] if x[0]=='BIRTH' and x[3]==3); words=[''.join(map(str,b[5][4*k:4*k+4])) for k in range(11)]
   assert p.nodes[3].live and tuple(p.nodes[3].mem[48:])==tuple(b[5])
   descendant=dict(uid=3,birth_tick=b[1],program_pc8=words[8],program_pc9=words[9],exact_supplier_word_in_birth_program='2021' in words)
   for pc in (8,9):
    a=48+4*pc; changes=[z['tick'] for z in e['provenance'] if z['recipient']==3 and z['changed'] and a<=z['ptr']<a+4 and z['tick']>b[1]]+[z['tick'] for z in e['generic_writes'] if z['uid']==3 and z['changed'] and a<=z['address']<a+4 and z['tick']>b[1]]
    stop=min(changes,default=68488); hits=[z for z in e['trace']+e['flow_events'] if z['uid']==3 and z['pc']==pc and b[1]<z['tick']<stop]
    descendant[f'pc{pc}_birth_version_fetch_records']=len(hits); descendant[f'pc{pc}_first_change_tick']=min(changes,default=None)
  ev=p.events[len(s0['events']):]; prov=p.provenance[len(s0['provenance']):];checks=p.copy_checks[len(s0['copy_checks']):];trace=p.trace[len(s0['trace']):]
  assert len(prov)==len(checks)
  tr={(z['tick'],z['uid'],z['pc']):z for z in trace}; n=p.nodes[3]; births=[x for x in ev if x[0]=='BIRTH'];writes=[z for z in prov if z['writer']==2 and z['recipient']==3 and not z['selfwrite']]
  for addr,v in enumerate(n.mem):mat.append(dict(arm=name,uid=3,address=addr,band='content' if addr<48 else 'program',value=v,filled=int(v is not None)))
  for i,(z,c) in enumerate(zip(prov,checks)):
   if not(z['writer']==2 and z['recipient']==3 and z['instruction_pc']==9 and c['source'] and c['source']['pc']==8):continue
   s=c['source'];a=tr[s['tick'],2,8];b=tr[z['tick'],2,9];assert a['op']==6 and b['op']==2 and b['arg']==0 and b['reg']==s['value']==z['new'];assert c['tick']==z['tick'] and c['writer']==z['writer'] and c['recipient']==z['recipient']
   sourceword=next(r[3][80:84] for r in state_rows[s['tick']-1] if r[0]==2);writerword=next(r[3][84:88] for r in state_rows[z['tick']-1] if r[0]==2)
   last=not any(q['recipient']==3 and q['ptr']==z['ptr'] and q['changed'] for q in prov[i+1:]);match=n.mem[z['ptr']]==z['new'];
   chains.append(dict(arm=name,source_tick=s['tick'],write_tick=z['tick'],source_arg=a['arg'],source_word=''.join(map(str,sourceword)),writer_word=''.join(map(str,writerword)),source_value=s['value'],destination=z['ptr'],changed=z['changed'],final_value=n.mem[z['ptr']],final_match=int(match),last_changed_provenance=int(last),provenance_ordinal=len(s0['provenance'])+i))
  rs=[z for z in chains if z['arm']==name and z['source_word']=='2021' and z['writer_word']=='0220' and z['source_arg']==7 and 17289<=z['source_tick']<18632]
  results[name]=dict(steps=counts[name],end_checkpoint=end['sha256'],births=len(births),birth_events=[list(x[:5]) for x in births],coverage=sum(v is not None for v in n.mem),content=sum(v is not None for v in n.mem[:48]),program=sum(v is not None for v in n.mem[48:]),writes=len(writes),changed_writes=sum(z['changed'] for z in writes),joint_exact=len(rs),joint_changed=sum(z['changed'] for z in rs),joint_changed_final_matches=sum(z['changed'] and z['final_match'] for z in rs),joint_changed_final_last_provenance=sum(z['changed'] and z['final_match'] and z['last_changed_provenance'] for z in rs))
 assert [results[a]['coverage'] for a in ARMS]==[92,31,21,22] and [results[a]['births'] for a in ARMS]==[1,0,0,0]
 assert counts=={a:B[-1]-B[0] for a in ARMS}
 outjson=dict(input_head='292df60b17feb2570033dbaddd9164ffc6e420b2',prereg='656ae206aa008cf6ec7d335be8506972fc0d76b2',source_checkpoint=source['sha256'],common_checkpoint=common['sha256'],common_steps=905,arm_steps=sum(counts.values()),total_steps=905+sum(counts.values()),attempt_done_rows=2*(905+sum(counts.values())),verified_segments=9,control_rows_matched=905+counts['both'],original_source_logical_sha256=m['source_logical_sha256'],projection_sha256=m['output_sha256'],matrix_rows=len(mat),chains=len(chains),results=results,coverage_interaction=92-31-21+22,birth_interaction=1,descendant_pair_material=descendant,scope='matched material intervention in fixed §206 class; no new physical candidate, no new original opening, no full slot preimage or mediator necessity; no persistent loss proof, no 9b; independent D audit pending')
 csv_out(out/'matrix209.csv',list(mat[0]),mat);csv_out(out/'chains209.csv',list(chains[0]),chains);(out/'verified209.json').write_text(json.dumps(outjson,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(json.dumps(outjson,ensure_ascii=False,sort_keys=True))
if __name__=='__main__':main(sys.argv[1])
