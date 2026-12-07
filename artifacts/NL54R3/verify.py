"""Independent ledger verification (no physical edits or additional simulations)."""
import csv,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent
def load(n):return json.loads((R/n).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for line in (R/'dependency/SOURCE_SUBSET.sha256').read_text().splitlines():
 h,n=line.split('  ',1);assert sha(R/'dependency'/n)==h,n
assert sha(R/'dependency/results/P59_checkpoint.json')=='d2145bacda4ab64a55c2b5e1a64cbbea6784488be5f047e5aa7674c1e3aec270'
r=load('recovery_ledger.json');a,b=r['natural'],r['reversal'];assert len(a)==len(b)==881
ph=('law','gate_native','gate','isa');assert all(u['phases'][p]['content']==v['phases'][p]['content'] for u,v in zip(a,b) for p in ph)
checks=[]
for t,addr,val in ((591598,71,1),(591811,57,0)):
 for label,rows in r.items():
  z=rows[t-591020];d=hashlib.sha256(bytes(z['phases']['law']['content'])).digest();g=[x for x in z['gate'] if x['uid']==39];assert len(g)==1
  assert (int.from_bytes(d[:8],'big')%27,int.from_bytes(d[8:16],'big')%92,int.from_bytes(d[16:24],'big')%3)==(0,addr,val)
  assert (g[0]['address'],g[0]['new'],g[0]['state_sha256'])==(addr,val,d.hex())
  checks.append(dict(tick=t,arm=label,address=addr,value=val,digest=d.hex()))
assert a[591598-591020]['phases']['law']['program'][23]==0 and b[591598-591020]['phases']['law']['program'][23]==2
assert a[591598-591020]['phases']['gate_native']['program']==b[591598-591020]['phases']['gate_native']['program']
assert a[591749-591020]['phases']['isa']['exec']==[11,0,0,-1,True,False,True]
assert b[591749-591020]['phases']['isa']['exec']==[11,0,0,-1,True,False,False]
for rows in (a,b):
 assert rows[591750-591020]['phases']['isa']['exec']==[11,0,0,-1,True,False,True]
 assert rows[591811-591020]['phases']['isa']['exec']==[9,0,0,-1,True,False,False]
 assert rows[591811-591020]['phases']['gate_native']['exec'][0]==0
 assert rows[591811-591020]['phases']['gate_native']['exec'][-1] is False
s=load('p11_suffix_ledger.json');p,q,c=s;assert p['births']==q['births'] and p['final_snapshot']==q['final_snapshot']
assert p['births'][0][0]==608680 and p['births'][1][0]==620112 and c['births'][0][0]==605956
rows=[]
for label in ('natural','reversal','birth_edit'):
 with (R/(label+'_suffix.csv')).open() as f:rows.append(list(csv.DictReader(f)))
assert all(len(x)==29093 for x in rows)
a,b,c=rows;d=[int(u['tick']) for u,v in zip(a,b) if u['snapshot_sha']!=v['snapshot_sha']];assert len(d)==684 and d[-1]==591749
assert all(u['snapshot_sha']!=v['snapshot_sha'] for u,v in zip(a,c))
assert any(u['active_steps_39']!=v['active_steps_39'] for u,v in zip(a,b) if int(u['tick'])>=591750)
x={a['label']:a for a in load('nl71_ledger.json')};n=x['natural'];data=x['data_1'];fetch=x['fetch_1']
assert [len(x[k]['births']) for k in ('natural','whole_cell_1','data_sham','data_1','fetch_sham','fetch_1')]==[3,0,3,3,3,1]
for key in ('data_sham','fetch_sham'):
 for f in ('births','reads','fetches','gates','final_snapshot','events'):assert x[key][f]==n[f]
assert len(n['reads'])==len(data['reads'])==36 and all(u[:5]==v[:5] and v[5]==1 for u,v in zip(n['reads'],data['reads']))
assert n['final_snapshot']==data['final_snapshot'];assert n['fetches']==data['fetches'] and n['gates']==data['gates']
birth_diffs=[]
for u,v in zip(n['births'],data['births']):
 assert u[:3]==v[:3]
 diffs=[[i,a,b] for i,(a,b) in enumerate(zip(u[4],v[4])) if a!=b];birth_diffs.append([u[0],diffs]);assert diffs==([[90,0,1]] if u[0]<859532 else [])
assert fetch['births'][0][0]==829261
fc=[r for r in fetch['fetches'] if r[2]!=r[3]];assert len(fc)==10923 and len(set(r[0] for r in fc))==2771 and fc[0][0]==816382
res=dict(recovery_ticks=1762,p11_suffix_ticks=87279,nl71_ticks=260904,total_primary_ticks=349945,gate_checks=checks,paired_snapshot_diff_ticks=len(d),last_paired_difference=d[-1],birth_edit_diff_ticks=29093,nl71_birth_diffs=birth_diffs,fetch_changed_calls=len(fc),fetch_changed_ticks=2771,scope='NL15 projection and observed channels only; no universal sufficiency or functional accumulation claim')
(R/'verification.json').write_text(json.dumps(res,indent=2));print('PASS dependency, phase, trajectory and channel ledgers',res['total_primary_ticks'])
