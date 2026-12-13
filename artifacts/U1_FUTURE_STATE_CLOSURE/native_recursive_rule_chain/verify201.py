"""Independent zero-step checks of §201 native-rule material intervention."""
import csv,gzip,json,sys
from pathlib import Path
T=Path(__file__).resolve().parent; ROOT=Path(sys.argv[1]).resolve(); F=ROOT/'artifacts/U1_FUTURE_STATE_CLOSURE'; P=F/'coexisting_branch_condition/run200'; O=T/'run201'
sys.path.insert(0,str(F/'recursive_product_feedback'));import run181 as r
from engineering.candidates.u1_coexisting_branch_condition import CoexistingBranchPool as Base
from asm_core._bootstrap.isa import decode_code

def check(p):
 n=0
 for line in (p/'SHA256SUMS').read_text().splitlines():
  h,name=line.split(None,1);f=p/name;assert r.H(f.read_bytes() if f.exists() else gzip.decompress((p/(name+'.gz')).read_bytes()))==h,name;n+=1
 return n

def main():
 spec=r.load(T/'protocol201.json');assert r.H((T/'extract201.py').read_bytes())==spec['extract_sha256'] and r.H((T/'evidence201.json').read_bytes())==spec['census_sha256'] and r.H((T/'run201.py').read_bytes())==spec['runner_sha256']
 hashes={'control':check(P),'withdrawal':check(O)};u,a,old,new,cut=spec['intervention'];end=spec['end_exclusive'];control,treated=[r.load(p/'events.json.gz') for p in (P,O)]
 cps=[r.load(O/(n+'.json.gz')) for n in ('common','withdrawal','end')];q=[r.exact(c,r._decode(r.verify_checkpoint(c)['pool_state']),Base) for c in cps];assert [p._next_tick for p in q]==[cut,cut,end]
 assert {k:v for k,v in cps[0]['payload'].items() if k not in ('nodes','run_id')}=={k:v for k,v in cps[1]['payload'].items() if k not in ('nodes','run_id')}
 ar,br=r.row(q[0]),r.row(q[1]);expected=json.loads(r.enc(ar));item=next(z for z in expected if z[0]==u);assert item[3][a]==new;item[3][a]=old;assert expected==br
 assert decode_code(q[0].nodes[u].mem[56:60])==(2,4) and decode_code(q[1].nodes[u].mem[56:60])==(0,4)
 # Both cut snapshots agree with all control ledger prefixes; end equals its ledger.
 status=r.load(O/'status.json');assert all(json.loads(r.enc(getattr(q[0],k)))==control[k][:n]==json.loads(r.enc(getattr(q[1],k)))==treated[k][:n] for k,n in status['prefix_lists'].items());assert status['prefix_lists'].keys()==control.keys()==treated.keys();assert all(json.loads(r.enc(getattr(q[2],k)))==v for k,v in treated.items())
 prefix_records=sum(status['prefix_lists'].values());matrix=[];diff=0;first=None;extra=None;count=0;prev=None;sample=(cut-1,cut,15369,20007,20555,21346,22131)
 with gzip.open(P/'states.jsonl.gz','rt') as f,gzip.open(O/'states.jsonl.gz','rt') as g,gzip.open(O/'attempts.jsonl.gz','rt') as log:
  for line in g:
   t,y=json.loads(line);tt,x=json.loads(next(f));assert t==tt==count;count+=1
   assert json.loads(next(log))==['attempt',t] and json.loads(next(log))==['done',t];assert len(y)<=3
   if t==cut-1:assert x==y==ar
   if x!=y:
    assert t>=cut;diff+=1
    if first is None:first=t
    if extra is None:
     n=json.loads(r.enc(y));rr=next((z for z in n if z[0]==u),None);aa=next((z for z in x if z[0]==u),None)
     if rr is not None and aa is not None:rr[3][a]=aa[3][a]
     if n!=x:extra=t
   if t in sample:
    aa={z[0]:z for z in x};bb={z[0]:z for z in y}
    for uid in sorted(aa.keys()|bb.keys()):
     for i in range(92):matrix.append([t,uid,i,aa[uid][3][i] if uid in aa else None,bb[uid][3][i] if uid in bb else None,uid in aa,uid in bb])
   prev=[x,y]
  assert not log.read()
 assert count==end and prev[1]==r.row(q[2]) and status['steps']==count and status['first_node_difference']==first and status['different_node_ticks']==diff
 births=lambda e:[z for z in e['events'] if z[0]=='BIRTH' and z[1]<end]
 alloc=lambda e:[z for z in e['events'] if z[0]=='ALLOC' and cut<=z[1]<end]
 prog=lambda e,uid:[z for z in e['provenance'] if z['writer']==uid and not z['selfwrite'] and z['changed'] and z['ptr']>=48 and cut<=z['tick']<end]
 fetch=lambda e:[z for z in e['trace'] if z['uid']==u and z['pc']==2 and cut<=z['tick']<end]
 a0,a1=map(births,(control,treated));assert a0[:2]==a1[:2];assert [z[1:4] for z in a0[2:]]==[[20007,2,3],[20555,3,4],[22131,4,5]] and [z[1:4] for z in a1[2:]]==[[21346,2,3]]
 x,y=map(fetch,(control,treated));assert x[0]['tick']==y[0]['tick']==15369 and (x[0]['op'],x[0]['arg'])==(2,0) and (y[0]['op'],y[0]['arg'])==(0,4);later=next(z for z in y if z['op']==2 and z['arg']==0);assert later['tick']==15408
 b0=[len(prog(control,uid)) for uid in (2,3,4)];b1=[len(prog(treated,uid)) for uid in (2,3,4)];assert b0==[62,44,44] and b1==[66,0,0]
 census=r.load(T/'evidence201.json');assert census['third_generation_unique_writes']==32 and census['third_generation_paths']==[[2,3,4]]
 # Recheck all 32 reported paths against exact original events, not reconstructed trace labels.
 for z in census['third']:
  assert z['middle_write'] in control['provenance'] and z['middle_fetch'] in control['trace'] and z['third_write'] in control['provenance'] and z['third_fetch'] in control['trace']+control['flow_events']
  assert any(b[:5]==z['third_birth'] for b in a0)
 with (T/'matrix201.csv').open('w',newline='') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['tick','uid','address','control','withdrawal','control_present','withdrawal_present']);w.writerows(matrix)
 result=dict(raw_hashes=hashes,steps=count,prefix_steps=cut,suffix_steps=end-cut,prefix_ledger_classes=len(status['prefix_lists']),prefix_ledger_records=prefix_records,first_node_difference=first,first_nonedit_difference=extra,different_node_ticks=diff,common=cps[0]['sha256'],withdrawal=cps[1]['sha256'],end=cps[2]['sha256'],births_control=[b[:5] for b in a0],births_withdrawal=[b[:5] for b in a1],allocations_control=alloc(control),allocations_withdrawal=alloc(treated),first_fetch_control=x[0],first_fetch_withdrawal=y[0],withdrawal_later_writer=later,program_child_writes_control=b0,program_child_writes_withdrawal=b1,matrix_rows=len(matrix),terminal_node_coverage=[[[z[0],z[5],sum(v is not None for v in z[3])] for z in arm] for arm in prev],peak=status['peak'])
 r.write(T/'verified201.json',result);print(r.enc(result))
if __name__=='__main__':main()
