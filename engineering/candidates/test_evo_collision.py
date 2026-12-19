"""Pure primitive checks, no machine execution."""
import hashlib
import json
import random
import sys
from engineering.candidates.evo_collision import collision_update

def main():
    rng=random.Random(7401); n=0; addresses=set(); failures=0
    for _ in range(1024):
        s=tuple(rng.randrange(3) for _ in range(48))
        for old in range(3):
            for new in range(3):
                if old==new: continue
                a,v=collision_update(s,old,new); addresses.add(a); n+=1
                assert 0<=a<48 and v in (0,1,2) and v!=s[a]
                assert v==(s[a]+new-old)%3
                assert (a,v)==collision_update(s,old,new)
                assert a==int.from_bytes(hashlib.sha256(bytes(s)).digest()[24:],'big')%48
    for s,old,new in [([0]*47,0,1),([0]*48,1,1),([3]*48,0,1),([0]*48,False,1)]:
        try: collision_update(s,old,new)
        except ValueError: failures+=1
        else: raise AssertionError('invalid accepted')
    print(json.dumps(dict(cases=n,addresses=len(addresses),invalid_rejected=failures,python=sys.version.split()[0],machine_ticks=0)))

if __name__ == "__main__": main()
