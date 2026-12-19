import json
from pathlib import Path
D={k:json.load(open(k+'.json')) for k in ('ref11','W','C')};B=D['ref11']
assert all(D['C'][k]==v for k,v in B.items() if k!='gate')
assert len(D['C']['gate'])==len(B['gate'])
gd=[(a,b) for a,b in zip(B['gate'],D['C']['gate']) if a!=b]
assert [a['tick'] for a,b in gd]==[120374,120403,120419,120423]
for a,b in gd:
 assert a['uid']==b['uid']==10 and all(a[k]==b[k] for k in a if k not in ('program_before','program_after','old','changed'))
assert gd[-1][0]['address']==83 and gd[-1][0]['old']==2 and gd[-1][1]['old']==0 and gd[-1][0]['new']==gd[-1][1]['new']==2
assert gd[-1][0]['program_after']==gd[-1][1]['program_after']
assert D['W']['edit']==[120351,10,81,2,0,[0,2,2,2],[0,0,2,2]]
assert D['C']['edit']==[120351,10,83,2,0,[0,2,2,2],[0,2,2,0]]
count=0
for k,d in D.items():
 for e in d['events']:
  if e[0]!='BIRTH':continue
  _,t,p,u,*_=e;w={w['address']:w['write_value'] for w in d['copy_writes'] if w['writer']==p and w['recipient']==u and w['tick']<t};assert set(w)==set(range(92));assert [w[i] for i in range(92)]==d['birthmem'][str(u)],(k,u);count+=92
 for f in ('events','copy_writes','selfwrites','removed','gate','exposures'):
  ix=(lambda e:e[1]) if f=='events' else (lambda e:e[0]) if f=='removed' else (lambda e:e['tick']);assert [e for e in d[f] if ix(e)<=120351]==[e for e in B[f] if ix(e)<=120351]
R=json.load(open('recursive.json'))['summary'];assert [R[str(u)]['final_birth_writes'] for u in (10,11,12)]==[85,90,0];assert [R[str(u)]['self_material_retained'] for u in (10,11,12)]==[1,1,0]
assert [len(D[k]['birthmem']) for k in ('ref11','W','C')]==[12,11,12]
print('PASS 10 matched C ledger fields; four localized gate record differences; 35 births /',count,'cells; prefixes; 175 retained production writes; two recursive transfers')
