import itertools,json,random,hashlib
from pathlib import Path
from asm_core.state import candidate_step,reference_step,flat,unpack
from paired_port import pair_update,paired_step
from collections import Counter
r=Counter()
for a,b in itertools.product(range(3),repeat=2):
    images={pair_update((a,b),x,y) for x,y in itertools.product(range(3),repeat=2)}
    assert len(images)==9
    for x,y in itertools.product(range(3),repeat=2):
        p,q=pair_update((a,b),x,y)
        assert ((p-a)%3,(q-b)%3)==(x,y)
        for d in (1,2):
            assert pair_update((a,b),(x+d)%3,y)==((p+d)%3,q)
            assert pair_update((a,b),x,(y+d)%3)==(p,(q+d)%3)
        r['pair_cases']+=1
# Fixed deterministic synthetic coverage; no natural state search.
rng=random.Random(76)
for tr in itertools.product(range(3),repeat=6):
    for ch in ('中','A','😀'):
        z=unpack([rng.randrange(3) for _ in range(42)]+list(tr))
        n=flat(candidate_step(z,ch)); assert n==flat(reference_step(z,ch))
        o=flat(paired_step(z,ch)); allowed=set()
        for i in range(3):
            if (tr[i],tr[i+3])==(1,2):
                allowed.update([14*i+5,14*i+6]); j,k=(i-1)%3,(i+1)%3
                assert tuple((o[14*i+s]-n[14*i+s])%3 for s in (5,6))==(n[14*j+6],n[14*k+6])
                r['active_ports']+=1
                if n[14*j+6] and n[14*k+6]:r['both_nonzero']+=1
        assert all(x==y or i in allowed for i,(x,y) in enumerate(zip(n,o)))
        r['content_cases']+=1
        if not allowed: assert n==o; r['inactive_cases']+=1
        if n!=o:r['changed_cases']+=1
print(json.dumps(dict(r),sort_keys=True))
