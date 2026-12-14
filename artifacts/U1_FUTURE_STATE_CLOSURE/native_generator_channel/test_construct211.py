import unittest
from construct211 import lasso, options, op, word

# Actual §200 UID3 and UID7 birth program words, not synthetic desired rule words.
BIRTHS=(('0102','1102','0211','0002','2201','0220','1121','0102','2221','0220','0010'),
        ('0101','1021','0211','0002','2201','0202','1121','0112','2221','0111','2020'))

def mem(words):return [0]*48+[int(c) for w in words for c in w]

def exhaustive(m,entry=0):
    """Independent 88-edit enumeration. Do not use implementation's candidate addresses."""
    q=lasso(m,entry)
    if q is None:return set()
    p,ops,k=q
    if (2,1) in ops or (0 not in [x[0] for x in ops]):return set()
    a=next(i for i,o in enumerate(ops) if o[0]==0)
    cyc=ops[k:]
    if a>=k or 0 in [x[0] for x in cyc] or not {(2,0)}<=set(cyc) or not any(x[0] in (1,6) for x in cyc) or not any(x[0]==4 for x in cyc):return set()
    out=set()
    for i in range(48,92):
        for v in range(3):
            if v==m[i]:continue
            n=m.copy();n[i]=v
            r=lasso(n,entry)
            if r is None or r[0]!=p or r[2]!=k:continue
            diff=[j for j,(x,y) in enumerate(zip(ops,r[1])) if x!=y]
            if len(diff)!=1:continue
            j=diff[0]
            if j<a and ops[j]==(2,0) and r[1][j]==(2,1):out.add((i,v,p[j]))
    return out

class Contract(unittest.TestCase):
    def test_exact_finite_domain(self):
        for w in BIRTHS:
            m=mem(w);before=m.copy();self.assertEqual(set(options(m)),exhaustive(m));self.assertEqual(m,before)
            self.assertEqual(set(options(m)),{(58,0,2),(58,2,2),(59,0,2),(59,2,2)})
    def test_real_supply(self):
        m=mem(BIRTHS[0]);self.assertEqual(set(options(m,2)),{(58,2,2),(59,2,2)});self.assertEqual(options(m,1),[])
    def test_incomplete_reachable_code_rejects(self):
        m=mem(BIRTHS[0]);m[48]=None;self.assertEqual(options(m),[])
    def test_unreachable_material_may_remain_unfilled(self):
        m=mem(BIRTHS[0]);m[88]=None;self.assertEqual(len(options(m)),4)
    def test_flow_and_production_unchanged(self):
        for w in BIRTHS:
            m=mem(w);p,o,k=lasso(m)
            for i,v,pc in options(m):
                n=m.copy();n[i]=v;r=lasso(n);self.assertEqual(r[0],p);self.assertEqual(r[2],k);self.assertEqual(op(n,pc),(2,1));self.assertEqual([x for j,x in enumerate(r[1]) if j!=p.index(pc)],[x for j,x in enumerate(o) if j!=p.index(pc)]);self.assertEqual(sum(a!=b for a,b in zip(m,n)),1)
    def test_existing_selfwriter_rejects(self):
        m=mem(BIRTHS[0]);m[58]=0;self.assertEqual(options(m),[])
    def test_missing_production_cycle_rejects(self):
        m=mem(BIRTHS[0]);m[68:72]=[0,1,0,0];self.assertEqual(options(m),[])
    def test_branch_rejects(self):
        m=mem(BIRTHS[0]);m[48:52]=[2,1,0,0];self.assertEqual(options(m),[])
if __name__=='__main__':unittest.main()
