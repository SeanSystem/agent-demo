import unittest
from src.addition import add_numbers

class TestAddition(unittest.TestCase):
    def test_add_numbers_integers(self):
        self.assertEqual(add_numbers(1, 2), 3)
        self.assertEqual(add_numbers(-1, 1), 0)
        self.assertEqual(add_numbers(-1, -1), -2)

    def test_add_numbers_floats(self):
        self.assertEqual(add_numbers(1.5, 2.5), 4.0)
        self.assertEqual(add_numbers(-0.5, 0.5), 0.0)

    def test_add_numbers_mixed(self):
        self.assertEqual(add_numbers(1, 2.5), 3.5)
        self.assertEqual(add_numbers(0, 0), 0)

if __name__ == '__main__':
    unittest.main()
