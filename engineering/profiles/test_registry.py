import unittest
from engineering.profiles.registry import resolve_profile

class RegistryTests(unittest.TestCase):
    def test_l567_exact(self):
        p=resolve_profile("L567/D222/G1-C4")
        self.assertEqual((p.matrix_width,p.content_width,p.program_width),(92,48,44))
        self.assertEqual(p.runner,"bases/L567/D222/G1-C4/run_l567.py")
        self.assertTrue(p.checkpoint)
    def test_u1_real_runner_resolves(self):
        p=resolve_profile("U1/G14-J/historical-bootstrap-path-b",operation="run")
        self.assertEqual(p.runner,"engineering/adapters/u1_g14j.py")
        self.assertTrue(p.checkpoint)
        self.assertEqual(resolve_profile("U1/G14-J/historical-bootstrap-path-b",operation="checkpoint").runner,"engineering/adapters/u1_g14j.py")
    def test_unknown_profile_rejected(self):
        with self.assertRaises(ValueError):
            resolve_profile("L567/D225/unknown")
    def test_l567_checkpoint_resolves(self):
        p=resolve_profile("L567/D222/G1-C4",operation="checkpoint")
        self.assertTrue(p.checkpoint)
        self.assertEqual(p.runner,"bases/L567/D222/G1-C4/run_l567.py")
    def test_runners_exist(self):
        from pathlib import Path
        from engineering.profiles.registry import PROFILES
        root=Path(__file__).resolve().parents[2]
        for profile in PROFILES.values():
            self.assertTrue((root/profile.runner).is_file(),profile.name)

if __name__ == "__main__":
    unittest.main()
