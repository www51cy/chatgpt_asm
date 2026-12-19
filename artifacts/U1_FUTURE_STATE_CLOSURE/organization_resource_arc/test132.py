import unittest
from engineering.candidates.test_content_relation_bootstrap import make
from engineering.candidates.u1_organization_resource_arc import OrganizationResourceArcPool,allocation_arc
from checkpoint import capture_checkpoint,restore_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix


def fixture():
    p=make(OrganizationResourceArcPool);n=p.nodes[0];n.child=-1;del p.nodes[1];n.ptr=0
    # actual READ7 -> JUMP8 -> WRITE5. Existing ALLOC9 is skipped.
    n.mem[68:72]=[0,2,2,2];n.mem[72:76]=[1,1,0,0];n.mem[76:80]=[0,1,0,0];n.mem[80:84]=[2,2,2,1];n.mem[84:88]=[0,0,0,0]
    n.pc=7;p.capacity=1
    # Obtain a real full-capacity refusal at the independent native ALLOC9.
    n.pc=9;p._instr_loop(0,[0]);assert p.refusal_events and p.refusal_events[-1]['uid']==0
    n.pc=7
    for t in (1,2,3):p._instr_loop(t,[0])
    assert 0 in p.waiting_organizations
    return p

class TestOrganization(unittest.TestCase):
    def test_arc_and_grant(self):
        p=fixture();n=p.nodes[0];self.assertEqual(p.waiting_organizations[0]['roles'],(7,5,8));self.assertIn(9,allocation_arc(n.mem,7,5,8));self.assertFalse(p.copy_checks)
        self.assertTrue(p._veto_gate(0,4,0,6,69,2,0,'fixture',True));self.assertFalse(p._veto_gate(0,4,0,6,70,2,0,'fixture',True))
        self.assertEqual(n.mem[68:70],[0,2]);self.assertFalse(p._veto_gate(0,4,0,6,85,0,2,'fixture',True))
    def test_real_route_and_allocation(self):
        p=fixture();n=p.nodes[0];p.capacity=3
        # No synthetic ALLOC or extra instruction: real READ, native JUMP, then actual ALLOC.
        for t in (4,5,6):p._instr_loop(t,[0])
        self.assertEqual(n.pc,9);self.assertEqual(n.child,-1);self.assertEqual(p.organization_events[-1]['kind'],'route')
        p._instr_loop(7,[0]);self.assertNotEqual(n.child,-1);self.assertFalse(p.waiting_organizations)
    def test_restore_and_exclusions(self):
        p=fixture();cp=capture_checkpoint(p,run_id='132-test');q=restore_checkpoint(fixture(),cp);m,_=capture_node_tables(q,run_id='132-test',tick=3);ids,mat=memory_rows_to_matrix(m);self.assertEqual(mat,tuple(tuple(q.nodes[u].mem) for u in ids));self.assertEqual(cp,capture_checkpoint(q,run_id='132-test'))
        n=q.nodes[0];n.mem[80:84]=[1,2,0,0];q._prune_organizations(4);self.assertFalse(q.waiting_organizations);self.assertFalse(q._veto_gate(0,4,0,6,69,2,0,'fixture',True))
if __name__=='__main__':unittest.main()
