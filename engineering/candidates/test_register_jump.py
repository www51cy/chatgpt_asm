import unittest
from engineering.candidates.register_jump import jump_target
from engineering.candidates.retention_projection import project

class RegisterJumpTests(unittest.TestCase):
    def test_primitive_domain(self):
        for pc in range(11):
            self.assertEqual({jump_target(pc,a,r) for a in range(9) for r in range(3)},set(range(11)))
            for arg in range(9):
                self.assertEqual(jump_target(pc,arg,0),(pc+1+arg)%11)
                self.assertEqual(jump_target(pc,arg,None),(pc+1+arg)%11)
                self.assertEqual(len({jump_target(pc,arg,r) for r in range(3)}),3)
    def test_observed_jump(self):
        self.assertEqual([jump_target(5,4,r) for r in range(3)],[10,8,6])
    def test_invalid(self):
        for a in [(11,0,0),(0,9,0),(0,0,3),(0,0,True)]:
            with self.assertRaises(ValueError): jump_target(*a)
    def test_projection_keeps_code_change_separate_from_fetch_support(self):
        a=[0]*44;b=a.copy();b[24]=1
        r=project([a,b],[0,1,2,3,4,5,10])
        self.assertEqual((r['rank_all'],r['rank_observed'],r['rank_outside']),(1,0,1))
        self.assertEqual(r['differences'],[[72]])

if __name__=='__main__': unittest.main()
