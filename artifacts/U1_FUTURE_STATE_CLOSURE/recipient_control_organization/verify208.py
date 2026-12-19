"""Zero-step replay audit of §208, exact complete segments and native records."""
import collections as co,csv,json,gzip,sys
from pathlib import Path
from run208 import T,R,F,O,A,V,H,load,C,exact,load_end,verify,_decode,_canonical_bytes,SRC,SEG
from engineering.candidates.u1_recipient_control_organization import norm,reachable

def canon(x):return json.loads(json.dumps(x))
def write(path,fields,rows):
 with path.open('w',newline='') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(fields);w.writerows(rows)
def main(out):
 out.mkdir(exist_ok=True,parents=True); spec=json.loads((T/'protocol208.json').read_text());bounds=spec['bounds'];assert verify(A)==spec['control']
 assert H(SRC.read_bytes())==spec['candidate_sha256'] and H(SEG.read_bytes())==spec['segment_sha256'] and H((T/'run208.py').read_bytes())==spec['runner_sha256'];assert all(H((V/k).read_bytes())==v for k,v in spec['projection'].items())
 previous=load(O/'start.json.gz');assert previous['sha256']==spec['start'];exact(previous,C); cp0=previous; committed=[]; S={}
 for i,(a,b) in enumerate(zip(bounds,bounds[1:])):
  d=O/f'seg{i:02d}';assert _canonical_bytes(load(d/'start.json.gz'))==_canonical_bytes(previous);previous=load_end(d);assert previous['payload']['next_tick']==b;committed.append(previous['sha256'])
  with gzip.open(d/'states.jsonl.gz','rt') as f:
   for t in range(a,b):
    tt,rr=json.loads(next(f));assert t==tt and len(rr)<=3;S[t]={n[0]:n for n in rr}
   assert not f.read()
 exact(previous,C);s=_decode(previous['payload']['pool_state']);E=load(A/'events.json.gz');old={}
 with gzip.open(A/'states.jsonl.gz','rt') as f:
  for l in f:
   t,rr=json.loads(l)
   if t>=bounds[-1]:break
   if t>=bounds[0]:old[t]={n[0]:n for n in rr}
 assert list(S)==list(old)==list(range(bounds[0],bounds[-1]))
 # Native event identity and actual source-backed transfer. Prior and final word are not installed directly.
 routes=s['generated_supplier_events'];assert len(routes)==3;rt=[]
 for z in routes:
  p,c=z['pair'];t=z['tick'];a=z['address'];v=z['value'];src=z['source'];origin=z['origin'];pc=z['target_pc'];spc=z['source_pc'];word=z['word']
  assert (p,c,spc,pc,word)==(9,11,7,1,[2,0,0,0]);assert a not in z['protected'] and word[a-(48+4*pc)]==v and origin in s['selfwrites_all'] and origin['tick']<src['tick']<t
  reads=[i for i,x in enumerate(s['trace']) if (x['uid'],x['tick'],x['pc'],x['op'],x['ptr'])==(p,src['tick'],spc,src['op'],src['ptr'])]
  writes=[i for i,x in enumerate(s['trace']) if (x['uid'],x['tick'],x['op'],x['arg'],x['ptr'],x['reg'],x['child'])==(p,t,2,0,a,v,c)]
  prov=[i for i,x in enumerate(s['provenance']) if (x['writer'],x['recipient'],x['tick'],x['ptr'],x['old'],x['new'],x['changed'])==(p,c,t,a,z['old'],v,1)]
  checks=[i for i,x in enumerate(s['copy_checks']) if (x['writer'],x['recipient'],x['tick'],x['ptr'])==(p,c,t,a) and x['source']==src];assert all(len(a)==1 for a in (reads,writes,prov,checks));assert S[t-1][c][3][a]==z['old'] and S[t][c][3][a]==v
  rt.append([t,p,c,origin['tick'],src['tick'],spc,pc,a,z['old'],v,' '.join(map(str,z['path'])),' '.join(map(str,z['trial_path'])),*(f'{k}:{a[0]}' for k,a in zip(('trace','trace','provenance','copy_checks'),(reads,writes,prov,checks)))])
 write(out/'routes208.csv',['tick','parent','child','origin_tick','source_tick','source_pc','target_pc','address','old','new','path','trial_path','source_ref','write_ref','provenance_ref','copy_check_ref'],rt)
 births=[canon(z) for z in s['events'] if z[0]=='BIRTH' and z[1]<bounds[-1]];ctrl=[z for z in E['events'] if z[0]=='BIRTH' and z[1]<bounds[-1]];assert [z[:5] for z in births]==[z[:5] for z in ctrl] and len(births)==11
 bt=32624;u=11; orig=[0,2,1,1];new=[2,0,0,0];assert S[bt][u][3][48:56]==orig+new and old[bt][u][3][48:56]==orig+[2,2,2,2] and None not in S[bt][u][3]
 bd=[a for a,(x,y) in enumerate(zip(old[bt][u][3],S[bt][u][3])) if x!=y];assert bd==[53,54,55]
 write(out/'birth_matrix208.csv',['tick','uid','address','band','control','candidate','equal'],([bt,u,a,'content' if a<48 else 'program',x,y,int(x==y)] for a,(x,y) in enumerate(zip(old[bt][u][3],S[bt][u][3]))))
 first=min(t for t in S if S[t]!=old[t]);last=max(t for t in S if S[t]!=old[t]);diff=co.Counter(u for t,r in S.items() for u in set(r)|set(old[t]) if r.get(u)!=old[t].get(u));assert first==29138 and last==37282 and diff=={11:8145} and all(S[t]==old[t] for t in range(37283,bounds[-1]))
 # Boundary word versions with explicit native change and fetch matching, not full slot preimage proof.
 tr=sorted([(f'{k}:{i}',z) for k in ('trace','flow_events') for i,z in enumerate(s[k]) if z['uid']==u and bt<z['tick']<bounds[-1]],key=lambda q:q[1]['tick']);assert len({z['tick'] for _,z in tr})==len(tr)
 t1=next(t for t in range(bt+1,bounds[-1]) if S[t][u][3][52:56]!=new);t0=next(t for t in range(bt+1,bounds[-1]) if S[t][u][3][48:52]!=orig);assert (t0,t1)==(33055,34982)
 change=lambda a,b: [(f'{k}:{i}',z) for k in ('generic_writes','provenance') for i,z in enumerate(s[k]) if z['changed'] and (z['uid'] if k=='generic_writes' else z['recipient'])==u and a<=(z['address'] if k=='generic_writes' else z['ptr'])<b and bt<z['tick']<bounds[-1]]
 c0,c1=change(48,52),change(52,56);assert min(z['tick'] for _,z in c0)==t0 and min(z['tick'] for _,z in c1)==t1
 soft={(z['tick'],z['uid'],z['pc']):f'soft_events:{i}' for i,z in enumerate(s['soft_events'])};ldrows=[];chains=[]
 for i,(ref,z) in enumerate(tr):
  t=z['tick'];
  if not (z['pc']==1 and z['op']==6 and z['arg']==0 and t<t1 and S[t-1][u][3][52:56]==new and S[t][u][3][52:56]==new):continue
  val=S[t][u][8];assert val==S[t][u][3][0] and not any(q['tick']==t for _,q in c1)
  ldrows.append([t,u,1,'2000',ref,z['reg'],val,S[t][u][3][0],int(z['reg']!=val)])
  if i+2>=len(tr):continue
  jr,j=tr[i+1];wr,w=tr[i+2];wt=w['tick']
  if j['op']==8 and w['pc']==0 and w['op']==2 and w['arg']==0 and w['reg']==val and wt<t0 and S[wt-1][u][3][48:52]==orig and S[wt][u][3][48:52]==orig and (wt,u,0) in soft:
   assert j['next_pc']==0 and not any(q['tick']==wt for _,q in c0) and all(S[q][u][8]==val for q in range(t,wt)) and w['child']==-1
   chains.append([t,j['tick'],wt,u,ref,jr,wr,soft[wt,u,0],z['reg'],val,int(z['reg']!=val),'2000','0211',w['child']])
 assert len(ldrows)==105 and len(chains)==87 and sum(x[10] for x in chains)==59
 write(out/'generator_consumption208.csv',['tick','uid','pc','word','fetch_ref','pre_reg','post_reg','read_content0','reg_changed'],ldrows)
 write(out/'joint_consumption208.csv',['load_tick','jump_tick','write_tick','uid','load_ref','jump_ref','write_ref','soft_ref','pre_load_reg','write_reg','load_changed_reg','load_word','write_word','child'],chains)
 fr=[];alloc=[(r,z) for r,z in tr if z['op']==0];reject=[z for z in s['refusal_events'] if z['uid']==u and bt<z['tick']<bounds[-1]];assert len(alloc)==len(reject)==26 and sorted(z['tick'] for _,z in alloc)==sorted(z['tick'] for z in reject) and all(z['occupancy']==3 for z in reject)
 for t in range(bt,bounds[-1]):
  if len(S[t])<3 and u in S[t]:
   n=S[t][u];nextfetch=[z for _,z in tr if z['tick']==t+1];fr.append([t,len(S[t]),n[6],int(n[10]),int(n[11]),len(nextfetch),sum(z['op']==0 for z in nextfetch)])
 assert len(fr)==97 and sum(x[-1] for x in fr)==0
 write(out/'opportunity208.csv',['tick','occupancy_post_tick','pc','halt','fault','next_fetch_records','next_alloc_records'],fr)
 child=[z for z in s['events'] if z[0] in ('ALLOC','BIRTH') and z[2]==u and bt<z[1]<bounds[-1]];sw=[z for z in s['selfwrites_all'] if z['writer']==u and z['changed'] and bt<z['tick']<bounds[-1]];assert not child and not any(z['band']=='program' for z in sw) and len(sw)==13
 result=dict(input=spec['input_head'],budget=spec['budget'],confirmed_steps=len(S),committed_checkpoints=committed,complete_births=len(births),identical_birth_records=sum(x==y for x,y in zip(births,ctrl)),birth_memory_differences=bd,first_diff=first,last_diff=last,diff_nodes=dict(diff),node_rows_equal_from=last+1,routes=len(rt),old_full_word_first_change=t0,new_full_word_first_change=t1,new_full_word_consumptions=len(ldrows),first_load=ldrows[0],last_load=ldrows[-1],joint_soft_chains=len(chains),joint_chains_reg_changed=sum(x[10] for x in chains),first_chain=chains[0],last_chain=chains[-1],free_rows=len(fr),free_next_fetches=sum(x[-2] for x in fr),free_next_allocs=sum(x[-1] for x in fr),actual_alloc_attempts=len(alloc),full_capacity_refusals=len(reject),child_birth_or_alloc=len(child),selfwrites_content=len(sw),selfwrites_program=0,terminal_node_equal=True,verdict='bounded engineering functional consumption positive; productive and recursive accumulation negative within window; old JUMP path replaced; full future-effective state equality not established')
 (out/'verified208.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main(Path(sys.argv[1]) if len(sys.argv)>1 else T)
