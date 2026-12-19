"""Software fixture only; never calls CoexistingBranchPool.step."""
import json, tempfile, unittest, gzip
from pathlib import Path
from checkpoint import capture_checkpoint, restore_checkpoint
from test_checkpoint import MiniPool
from segment205 import segment, load_end

def restore(cp):
    p=MiniPool(); restore_checkpoint(p,cp); return p

def advance(p,t):
    p._next_tick+=1; p.events.append(('STEP',t)); p.nodes[0].mem[0]=(p.nodes[0].mem[0]+1)%3

def row(p): return list(p.nodes[0].mem)

class SegmentTests(unittest.TestCase):
    def test_exact_two_segments_and_event_offsets(self):
        with tempfile.TemporaryDirectory() as td:
            d=Path(td); p=MiniPool(); cp=capture_checkpoint(p,run_id='fixture')
            a=segment(d/'a',cp,4,restore,row,advance,limit=2)
            b=segment(d/'b',a,6,restore,row,advance,limit=2,prior=d/'a')
            for t in range(2,6): advance(p,t)
            self.assertEqual(b,capture_checkpoint(p,run_id='fixture'))
            for name,offset in [('a',1),('b',3)]:
                e=json.loads(gzip.decompress((d/name/'events.json.gz').read_bytes()))
                self.assertEqual(e['events']['offset'],offset);self.assertEqual(len(e['events']['records']),2)
    def test_failure_blocks_restart_and_next_boundary(self):
        with tempfile.TemporaryDirectory() as td:
            d=Path(td)/'a';cp=capture_checkpoint(MiniPool(),run_id='fixture')
            def fail(p,t): raise RuntimeError('interrupted')
            with self.assertRaises(RuntimeError): segment(d,cp,4,restore,row,fail,limit=2)
            self.assertFalse((d/'status.json').exists())
            with self.assertRaises(FileNotFoundError): load_end(d)
            with self.assertRaises(FileExistsError): segment(d,cp,4,restore,row,advance,limit=2)
    def test_tampering_blocks_resume(self):
        with tempfile.TemporaryDirectory() as td:
            d=Path(td)/'a';cp=capture_checkpoint(MiniPool(),run_id='fixture')
            segment(d,cp,4,restore,row,advance,limit=2)
            (d/'events.json.gz').write_bytes(gzip.compress(b'{}'))
            with self.assertRaisesRegex(ValueError,'hash mismatch'):load_end(d)

if __name__=='__main__':unittest.main()
