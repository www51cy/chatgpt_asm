import itertools
import unittest
from self_write_combine import write_value

class AlgebraTests(unittest.TestCase):
    def test_all_child_words(self):
        for a, old, r in itertools.product(range(0, 9, 2), (None, 0, 1, 2), range(3)):
            self.assertEqual(write_value(a, old, r), r)

    def test_old_self_aliases(self):
        for a, old, r in itertools.product((1, 3, 5), range(3), range(3)):
            self.assertEqual(write_value(a, old, r), r)

    def test_new_alias_and_inverse(self):
        for old, r in itertools.product(range(3), repeat=2):
            z = write_value(7, old, r)
            self.assertEqual(z, (old+r)%3)
            self.assertEqual(write_value(7, z, (-r)%3), old)

    def test_both_inputs_are_effective(self):
        for fixed in range(3):
            self.assertEqual(len({write_value(7, old, fixed) for old in range(3)}), 3)
            self.assertEqual(len({write_value(7, fixed, r) for r in range(3)}), 3)
            self.assertEqual(len({write_value(1, old, fixed) for old in range(3)}), 1)

    def test_not_permanent_accumulation(self):
        for old, r in itertools.product(range(3), repeat=2):
            z = old
            for _ in range(3):
                z = write_value(7, z, r)
            self.assertEqual(z, old)

    def test_reject_illegal_inputs(self):
        for args in ((-1,0,0),(9,0,0),(True,0,0),(7,None,1),(1,None,2),(7,3,1),(7,0,None),(7,0,True)):
            with self.assertRaises(ValueError):
                write_value(*args)

if __name__ == '__main__':
    unittest.main(verbosity=2)
