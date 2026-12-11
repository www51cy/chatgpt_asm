"""Engineering admission checks, not a whole-machine or natural-history run."""
import csv,itertools,unittest
from pathlib import Path
from engineering.candidates.u1_source_port_contract import ports,normalized,matching_read,gate_program,after_selfwrite,decode_program
P=Path(__file__).resolve().parents[2]/'artifacts/U1_FUTURE_STATE_CLOSURE/source_port_contract'

class SourcePortContract(unittest.TestCase):
    def test_all_words_and_positions(self):
        for pc,word in itertools.product(range(11),itertools.product(range(3),repeat=4)):
            p=[0]*44;p[4*pc:4*pc+4]=word
            r,w=ports(p);op=3*word[0]+word[1];a=3*word[2]+word[3]
            self.assertEqual(r,(pc,) if op==1 else ())
            self.assertEqual(w,(pc,) if op==2 and a%2==0 else ())
    def test_native_source_is_not_presence_or_current_cell(self):
        for op,ptr,v,q,r in itertools.product((1,6),(43,66),range(3),(43,66),range(3)):
            self.assertEqual(matching_read(dict(op=op,ptr=ptr,value=v),q,r),op==1 and ptr==q and v==r)
        self.assertFalse(matching_read(None,66,0))
        # A previous real READ may survive an opcode change: no current READ port
        # does not logically imply no matching historical source.
        self.assertEqual(ports([0]*44),((),()))
        self.assertTrue(matching_read(dict(op=1,ptr=66,value=2),66,2))
    def test_reconstruct_order_and_reject_mismatch(self):
        p=[0]*44;p[16:20]=[1,2,2,2];q=p.copy();q[16]=0
        event=dict(address=64,old=1,new=0,changed=1,program_before=''.join(map(str,p)),program_after=''.join(map(str,q)))
        self.assertEqual(ports(gate_program(p,event)),((),(4,)))
        with self.assertRaises(AssertionError):gate_program(q,event)
        self.assertEqual(after_selfwrite(q,dict(ptr=65,old=2,new=0,changed=1))[17],0)
        with self.assertRaises(AssertionError):after_selfwrite(q,dict(ptr=65,old=1,new=0,changed=1))
    def test_actual_child_write_ports(self):
        with (P/'ports122.csv').open(newline='') as f:rows=list(csv.DictReader(f))
        self.assertEqual([int(x['tick']) for x in rows],[13424,13427,21454])
        for x in rows:
            p=tuple(map(int,x['program']));R,W=ports(p);pc=int(x['pc']);a=int(x['ptr']);reg=int(x['reg'])
            self.assertEqual(';'.join(map(str,R)),x['read_pcs']);self.assertEqual(';'.join(map(str,W)),x['child_write_pcs']);self.assertIn(pc,W)
            self.assertEqual(normalized(*decode_program(p)[pc]),(2,0));self.assertEqual(reg,int(x['new']))
            self.assertEqual(str(matching_read(dict(op=int(x['source_op']),ptr=int(x['source_ptr']),value=int(x['source_value'])),a,reg)),x['native_source_match'])
        self.assertEqual([x['program_check'] for x in rows],['','','False']);self.assertEqual(ports(tuple(map(int,rows[-1]['program']))),((),(4,)))
        self.assertEqual([rows[1]['source_op'],rows[1]['source_tick'],rows[1]['new']],['1','13425','1'])
        self.assertEqual([rows[-1]['source_op'],rows[-1]['source_tick']],['6','20336'])
    def test_real_version_windows(self):
        with (P/'windows122.csv').open(newline='') as f:rows=list(csv.DictReader(f))
        totals={k:0 for k in ('00','01','10','11')};n=7081
        for x in rows:
            self.assertEqual(int(x['start']),n);n=int(x['end'])+1;totals[x['ports']]+=n-int(x['start'])
        self.assertEqual(n,26246);self.assertEqual(totals,{'00':5195,'01':454,'10':11596,'11':1920})
        with (P/'reads122.csv').open(newline='') as f:reads=list(csv.DictReader(f))
        self.assertEqual(len(reads),289);program=[x for x in reads if int(x['ptr'])>=48];self.assertEqual(len(program),32);self.assertFalse(any(x['both']=='True' for x in program))
        for x in reads:
            win=next(w for w in rows if int(w['start'])<=int(x['tick'])<=int(w['end']));self.assertEqual(win['ports'][0],'1');self.assertEqual(x['both'],str(win['ports']=='11'))
if __name__=='__main__':unittest.main()
