"""Zero-step verification of the committed §206 matched candidate suffix."""
import collections as co,csv,gzip,hashlib,json
from pathlib import Path
from run206 import R,T,F,O,A,V,H,load,row,exact,C,Base
from checkpoint import _decode,_canonical_bytes
from segment205 import load_end
from engineering.candidates.u1_generated_supplier_coexistence import norm,destination
from state_matrix import capture_node_tables,memory_rows_to_matrix

def enc(x): return json.loads(json.dumps(x))
def write_csv(p,fields,rs):
 with p.open('w',newline='') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(fields);w.writerows(rs)
def archive_check(path):
 for l in (path/'SHA256SUMS').read_text().splitlines():
  h,n=l.split(None,1); q=path/n; assert H(q.read_bytes() if q.exists() else gzip.decompress((path/(n+'.gz')).read_bytes()))==h,n

def read_states(p):
 with gzip.open(p/'states.jsonl.gz','rt') as f,gzip.open(p/'attempts.jsonl.gz','rt') as a:
  for line in f:
   t,r=json.loads(line);assert json.loads(next(a))==['attempt',t] and json.loads(next(a))==['done',t];yield t,r
  assert not a.read()

def main():
 protocol=json.loads((T/'protocol206.json').read_text());bounds=protocol['bounds'];archive_check(A)
 assert H((R/'common203.json.gz').read_bytes())==protocol['input_archive_sha256']
 start=load(O/'start.json.gz');assert start['sha256']==protocol['start'];exact(start,C);prior=start; S={}
 for i,(a,b) in enumerate(zip(bounds,bounds[1:])):
  d=O/f'seg{i:02d}'; cp=load_end(d);assert _canonical_bytes(load(d/'start.json.gz'))==_canonical_bytes(prior);exact(cp,C); prior=cp
  rows=list(read_states(d));assert [x[0] for x in rows]==list(range(a,b));S.update(rows)
 assert len(S)==5203; s=_decode(prior['payload']['pool_state']); pre=_decode(start['payload']['pool_state'])
 E=load(A/'events.json.gz'); old={t:r for t,r in read_states(A) if bounds[0]-1<=t<bounds[-1]}; assert len(old)==5204
 first=None;diff=co.Counter();field_diff=co.Counter();other_node_diff=[];rows=[]
 for t,rr in S.items():
  a={r[0]:r for r in old[t]};b={r[0]:r for r in rr};assert a.keys()==b.keys()
  for u in a:
   if a[u]!=b[u]:
    if first is None:first=t
    diff[u]+=1
    field_diff.update(str(k) for k,(x,y) in enumerate(zip(a[u],b[u])) if x!=y)
    if u!=11:other_node_diff.append([t,u])
 # Native event and observed source joins; routes are not necessarily unique causal mechanisms.
 routes=s['generated_supplier_events']; assert len(routes)>0 and not pre['generated_supplier_events']
 for z in routes:
  t=z['tick'];u,c=z['pair'];addr=z['address'];v=z['value'];source=z['source'];origin=z['origin'];pc=z['source_pc'];word=z['word'];base=48+4*pc
  assert addr not in z['protected'] and word[addr-base]==v and norm(z['old_word'])!=norm(word)
  assert origin in s['selfwrites_all'] and origin['tick']<source['tick']<t
  reads=[(i,x) for i,x in enumerate(s['trace']) if (x['uid'],x['tick'],x['pc'],x['op'],x['ptr'])==(u,source['tick'],pc,source['op'],source['ptr'])]; assert len(reads)==1
  writes=[(i,x) for i,x in enumerate(s['trace']) if (x['uid'],x['tick'],x['op'],x['arg'],x['ptr'],x['reg'],x['child'])==(u,t,2,0,addr,v,c)];assert len(writes)==1
  prov=[(i,x) for i,x in enumerate(s['provenance']) if (x['writer'],x['recipient'],x['tick'],x['ptr'],x['old'],x['new'],x['changed'])==(u,c,t,addr,z['old'],v,1)];assert len(prov)==1
  d0={r[0]:r for r in S[t-1]};d1={r[0]:r for r in S[t]};assert d0[c][3][addr]==z['old'] and d1[c][3][addr]==v and None not in d0[c][3]
  assert all(d0[c][3][a]==d1[c][3][a] for a in z['protected'])
  # The trace register is pre-fetch; actual source receipt is matched separately.
  checks=[(i,x) for i,x in enumerate(s['copy_checks']) if (x['writer'],x['recipient'],x['tick'],x['ptr'])==(u,c,t,addr) and x['source']==source];assert len(checks)==1
  rows.append([t,u,c,origin['tick'],origin['ptr'],source['tick'],pc,source['op'],v,'trace:'+str(reads[0][0]),'trace:'+str(writes[0][0]),'provenance:'+str(prov[0][0]),'copy_checks:'+str(checks[0][0]),addr,z['old'],v,''.join(map(str,word)),z['prior_destination'],json.dumps(z['protected'],separators=(',',':'))])
 births=[enc(x) for x in s['events'] if x[0]=='BIRTH']; ctrl=[x for x in E['events'] if x[0]=='BIRTH' and x[1]<bounds[-1]]
 assert [x[:5] for x in births]==[x[:5] for x in ctrl] and births[:-1]==ctrl[:-1]
 t=births[-1][1];u,c=births[-1][2:4];a={r[0]:r for r in old[t]};b={r[0]:r for r in S[t]};mem=b[c][3];ref=a[c][3]; assert None not in mem and mem[48:]==births[-1][5] and ref[48:]==ctrl[-1][5]
 reserved=next(z for z in s['writer_handoff_events'] if z['kind']=='witness' and tuple(z['pair'])==(u,c));wbase=reserved['base'];assert mem[wbase:wbase+4]==ref[wbase:wbase+4]==list(reserved['word'])
 pc=routes[0]['source_pc'];base=48+4*pc;word=routes[0]['word'];assert mem[base:base+4]==word and norm(mem[base:base+4])!=norm(ref[base:base+4]);assert all(z['word']==word and z['source_pc']==pc for z in routes)
 changes=[i for i,(x,y) in enumerate(zip(ref,mem)) if x!=y];assert changes==[z['address'] for z in routes]
 # Candidate and baseline 92-cell matrices, actual endpoint; not slot preimage.
 write_csv(T/'matrix206.csv',['tick','uid','address','band','control','candidate','equal','old_reserved'],([t,c,i,'content' if i<48 else 'program',ref[i],mem[i],int(ref[i]==mem[i]),int(wbase<=i<wbase+4)] for i in range(92)))
 write_csv(T/'routes206.csv',['tick','parent','child','origin_tick','origin_address','source_tick','source_pc','source_op','source_value','source_ref','write_ref','provenance_ref','copy_check_ref','address','old','new','word','baseline_cursor_before','protected'],rows)
 result=dict(machine_steps=5203,segments=2,confirmed_attempt_done=10406,first_node_difference=first,different_node_rows=dict(diff),different_node_fields=dict(field_diff),other_node_differences=other_node_diff,birth_identities=len(births),earlier_full_births=len(births)-1,birth_tick=t,filled_control=sum(x is not None for x in ref),filled_candidate=sum(x is not None for x in mem),old_word=list(reserved['word']),old_word_effective=norm(reserved['word']),old_word_matching_cells=4,generated_word=word,control_word=ref[base:base+4],control_word_effective=norm(ref[base:base+4]),generated_word_effective=norm(word),new_word_matching_cells=4,changed_birth_addresses=changes,changed_content_addresses=[i for i in changes if i<48],actual_route_writes=len(rows),start=start['sha256'],end=prior['sha256'],end_tick=bounds[-1],native_event_classes=len([v for v in s.values() if isinstance(v,list)]),verdict='LIMITED_ENGINEERING_PASS',boundary='matched cut with changed candidate; no original-opening proof, recipient consumption or independent functional accumulation')
 (T/'verified206.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
