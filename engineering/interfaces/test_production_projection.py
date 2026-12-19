"""Read-only full-history regression for the verified §200 source archive."""
import collections, csv, gzip, hashlib, json, os, shutil, tempfile, unittest
from pathlib import Path
from production_projection import project, normalized, states, verify

def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))

class ProjectionTest(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(normalized([0,2,2,2],True),(2,0))
        self.assertEqual(normalized([0,2,1,2],True),(2,1))
        self.assertEqual(normalized([1,0,2,1],True),(3,2))
        self.assertEqual(normalized([0,2,2,2],False),(2,8))

    def test_manifest_rejects_tampering(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td); (p/'states.jsonl').write_text('altered');(p/'SHA256SUMS').write_text('0'*64+'  states.jsonl\n')
            with self.assertRaises(ValueError): verify(p)

    def test_attempt_rejects_unconfirmed_state(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);(p/'states.jsonl').write_text('[0,[]]\n');(p/'attempts.jsonl').write_text('["attempt",0]\n["done",1]\n')
            with self.assertRaises(ValueError): list(states(p))

    def test_full_archive(self):
        p=Path(os.environ['ASM_PROJECTION_ARCHIVE']); before=verify(p)
        with tempfile.TemporaryDirectory() as td:
            a=Path(td)/'a';b=Path(td)/'b';m=project(p,a);m2=project(p,b)
            self.assertEqual(m,m2)
            self.assertEqual({q.name:q.read_bytes() for q in a.iterdir()},{q.name:q.read_bytes() for q in b.iterdir()})
            self.assertEqual((m['observed_ticks'],m['allocations'],m['births'],m['material_rows'],m['generator_versions'],m['opportunity_windows'],m['product_links']),(68488,15,14,1380,30,28,49))
            w=[z for z in rows(a/'opportunity_matrix.csv') if z['uid']=='11']
            self.assertEqual([int(z['rows']) for z in w],[97,5032,1,2]);self.assertEqual(sum(int(z['active_A']) for z in w),53);self.assertEqual(sum(int(z['pc_A']) for z in w),0);self.assertEqual(sum(int(z['next_fetch_records']) for z in w),125);self.assertEqual(sum(int(z['next_native_alloc']) for z in w),0)
            tx=rows(a/'production_matrix.csv');self.assertEqual([int(z['filled_92']) for z in tx],[92]*14+[2]);self.assertEqual(len({(z['parent_uid'],z['child_uid']) for z in tx}),15)
            mat=rows(a/'production_material.csv');self.assertEqual(len({(z['child_uid'],z['address']) for z in mat}),1380)
            prod=rows(a/'generator_products.csv');batch=[z for z in prod if z['origin_tick']=='27793' and int(z['address'])>=48]
            self.assertEqual(len(batch),29);self.assertEqual(len({z['provenance_ref'] for z in batch}),29)
            self.assertEqual({(z['last_prior_read_load_tick'],z['last_prior_read_load_op'],z['fetch_reg_before'],z['matches_birth_value']) for z in batch},{('27671','6','2','1')})
            e=json.load(gzip.open(p/'events.json.gz','rt'))
            def resolve(ref): k,i=ref.split(':');return e[k][int(i)]
            for z in prod:
                origin=resolve(z['origin_ref']);fetch=resolve(z['fetch_ref']);write=resolve(z['provenance_ref'])
                self.assertEqual((str(origin['writer']),str(origin['tick'])),(z['writer_uid'],z['origin_tick']))
                self.assertEqual((str(fetch['tick']),str(fetch['uid']),str(fetch['pc'])),(z['write_tick'],z['writer_uid'],z['pc']))
                self.assertEqual((str(write['recipient']),str(write['ptr']),str(write['new'])),(z['recipient_uid'],z['address'],z['new_value']))
            with self.assertRaises(FileExistsError): project(p,a)
        self.assertEqual(before,verify(p))

if __name__=='__main__': unittest.main()
