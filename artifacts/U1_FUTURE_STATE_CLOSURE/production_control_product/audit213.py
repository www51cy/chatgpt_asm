"""Read-only origin/transfer/first-consumption audit of the actual control path."""
import csv,gzip,json,collections
from pathlib import Path
from run213 import T,F,A,inputs,START,END
from production_projection import verify
from asm_core._bootstrap.isa import decode_code
from run206 import H

def audit():
 c,e=inputs();v=F/'production_opportunity_closure/interface_v1/projection';m=json.loads((v/'manifest.json').read_text());assert verify(A)==m['source_logical_sha256'];assert all(H((v/k).read_bytes())==sha for k,sha in m['output_sha256'].items())
 with (v/'production_matrix.csv').open(encoding='utf-8-sig') as f:prod=list(csv.DictReader(f));assert any(z['parent_uid']=='3' and z['child_uid']=='4' and z['birth_tick']=='20555' and z['filled_92']=='92' for z in prod)
 states={}
 for l in gzip.open(A/'states.jsonl.gz','rt'):
  t,rr=json.loads(l)
  if 20143<=t<=20558:states[t]={r[0]:r for r in rr}
  if t>20558:break
 assert states[20143][3][3][56:60]==[0,2,1,1]
 assert all(states[t][3][3][56:60]==[2,2,1,1] for t in range(20144,20299))
 assert decode_code([0,2,1,1])[0]==2 and decode_code([2,2,1,1])==(8,4)
 def changes(uid,a,b,lo,hi):
  return [(k,i,x) for k in ('generic_writes','provenance') for i,x in enumerate(e[k]) if x['changed'] and x.get('uid',x.get('recipient'))==uid and a<=x.get('address',x.get('ptr'))<b and lo<=x['tick']<=hi]
 assert [(k,i) for k,i,x in changes(3,56,60,20144,20298)]==[('generic_writes',774)]
 assert not any(x['writer']==3 and x['changed'] and x['band']=='program' and 20008<=x['tick']<=20555 for x in e['selfwrites_all'])
 out=[]
 for addr,val in enumerate([2,2,1,1],56):
  i,p=next((i,x) for i,x in reversed(list(enumerate(e['provenance']))) if x['recipient']==4 and x['writer']==3 and x['ptr']==addr and x['changed'] and x['tick']<=20555)
  t=p['tick'];assert p['old'] is None and p['new']==val and not p['selfwrite']
  j,q=next((j,x) for j,x in enumerate(e['copy_checks']) if (x['writer'],x['recipient'],x['ptr'],x['tick'])==(3,4,addr,t))
  s=q['source'];assert q['actual_read'] and s['op']==1 and s['ptr']==addr and s['value']==val
  rt=s['tick'];assert any(x['uid']==3 and x['tick']==rt and x['op']==1 and x['ptr']==addr for x in e['trace'])
  assert any(x['uid']==3 and x['tick']==t and x['op']==2 and x['arg']==0 and x['ptr']==addr and x['reg']==val and x['child']==4 for x in e['trace'])
  assert states[rt][3][3][addr]==val and states[t-1][4][3][addr] is None
  assert all(states[k][4][3][addr]==val for k in range(t,20559))
  assert not changes(4,addr,addr+1,t+1,20558)
  advance=[x for x in e['coverage_events'] if x['tick']==t and x['pair']==[3,4] and x['kind']=='advance' and x['address']==addr];assert len(advance)==1
  out.append([addr,val,rt,t,i,j,advance[0]['target'],20555,20558,1])
 assert any(x['uid']==4 and x['tick']==20558 and x['pc']==2 and x['op']==8 and x['arg']==4 and x['next_pc']==7 for x in e['flow_events'])
 with (T/'control_product213.csv').open('w',newline='') as f:w=csv.writer(f);w.writerow(['address','value','read_tick','write_tick','provenance_index','copy_check_index','coverage_target','birth_tick','first_fetch_tick','continuous_to_fetch']);w.writerows(out)
 print('PASS 4/4 real same-address READ/WRITE receipts, coverage advances and continuous birth-word material; §200 six original logical files and §205 six projections verified')
if __name__=='__main__':audit()
