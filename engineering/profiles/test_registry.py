import unittest
from engineering.profiles.registry import resolve_profile

class RegistryTests(unittest.TestCase):
    def test_l567_exact(self):
        p=resolve_profile("L567/D222/G1-C4")
        self.assertEqual((p.matrix_width,p.content_width,p.program_width),(92,48,44))
    def test_u1_verify_not_run(self):
        with self.assertRaises(RuntimeError):
            resolve_profile("U1/G14-J/historical-bootstrap-path-b",operation="run")
    def test_unknown_profile_rejected(self):
        with self.assertRaises(ValueError):
            resolve_profile("L567/D225/unknown")
    def test_l567_checkpoint_not_claimed(self):
        with self.assertRaises(RuntimeError):
            resolve_profile("L567/D222/G1-C4",operation="checkpoint")

if __name__ == "__main__":
    unittest.main()
