import itertools,random,json,hashlib
from collections import Counter
from asm_core.state import candidate_step,reference_step,flat,unpack
from paired_port import paired_step
rng=random.Random(76); counts=Counter(); witness={}
for tr in itertools.product(range(3),repeat=6):
 for ch in ('中','A','😀'):
  z=unpack([rng.randrange(3) for _ in range(42)]+list(tr)); n=flat(candidate_step(z,ch)); o=flat(paired_step(z,ch))
  for i in range(3):
   if (tr[i],tr[i+3])!=(1,2):continue
   p,q=14*i+5,14*i+6; a,b=(o[p]-n[p])%3,(o[q]-n[q])%3
   if not a or not b:continue
   counts['ports']+=1
   # Remove one actual nonzero injection while keeping every other output fixed.
   xs=[list(o) for _ in range(4)]
   xs[1][p]=n[p];xs[2][q]=n[q];xs[3][p]=n[p];xs[3][q]=n[q]
   for ch2 in ('中','A','😀'):
    ys=[flat(candidate_step(unpack(x),ch2)) for x in xs]
    assert all(y==flat(reference_step(unpack(x),ch2)) for x,y in zip(xs,ys))
    A=tuple((u-v)%3 for u,v in zip(ys[0],ys[1]));B=tuple((u-v)%3 for u,v in zip(ys[0],ys[2])); rank=0 if not any(A+B) else 1 if not any(A) or not any(B) or A==B or A==tuple(2*v%3 for v in B) else 2
    counts['cases']+=1;counts[f'rank{rank}']+=1
    if len(set(ys))==4:counts['four_distinct']+=1
    if tuple((ys[0][j]-ys[1][j]-ys[2][j]+ys[3][j])%3 for j in range(48))!=(0,)*48:counts['interaction']+=1
    if rank<2 and str(rank) not in witness:witness[str(rank)]={'receiver':i,'input':ch,'next_input':ch2,'states':xs,'outputs':ys}
print(json.dumps({'counts':dict(counts),'witness':witness},ensure_ascii=False,separators=(',',':')))
