import unittest
from profiles import resolve_profile

class ProfileRegistryTests(unittest.TestCase):
    def test_l567_exact_profile_resolves(self):
        p = resolve_profile("L567/D222/G1-C4")
        self.assertEqual((p.matrix_width,p.content_width,p.program_width),(92,48,44))
        self.assertEqual(p.status,"run")
    def test_u1_verification_is_not_misrepresented_as_run(self):
        with self.assertRaises(RuntimeError):
            resolve_profile("U1/G14-J/historical-bootstrap-path-b",operation="run")
    def test_no_cross_base_fallback(self):
        with self.assertRaises(ValueError):
            resolve_profile("L567/D225/unknown")
    def test_l567_checkpoint_is_explicitly_blocked(self):
        with self.assertRaises(RuntimeError):
            resolve_profile("L567/D222/G1-C4",operation="checkpoint")

if __name__ == "__main__":
    unittest.main(verbosity=2)
