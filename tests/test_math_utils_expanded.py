import unittest
from src.math_utils import add, subtract, multiply, divide, square

class TestMathUtilsExpanded(unittest.TestCase):
    def test_add(self):
        self.assertEqual(add(2, 3), 5)
        self.assertEqual(add(-1, 1), 0)
        self.assertEqual(add(1.5, 2.5), 4.0)
        with self.assertRaises(TypeError):
            add("1", 2)

    def test_subtract(self):
        self.assertEqual(subtract(5, 2), 3)
        self.assertEqual(subtract(2, 5), -3)
        with self.assertRaises(TypeError):
            subtract(1, None)

    def test_multiply(self):
        self.assertEqual(multiply(3, 4), 12)
        self.assertEqual(multiply(-2, 3), -6)
        self.assertEqual(multiply(0.5, 2), 1.0)
        with self.assertRaises(TypeError):
            multiply([], 5)

    def test_divide(self):
        self.assertEqual(divide(10, 2), 5.0)
        self.assertEqual(divide(5, 2), 2.5)
        with self.assertRaises(ZeroDivisionError):
            divide(10, 0)
        with self.assertRaises(TypeError):
            divide(10, "2")

    def test_square(self):
        self.assertEqual(square(4), 16)
        self.assertEqual(square(-3), 9)
        self.assertEqual(square(0.5), 0.25)
        with self.assertRaises(TypeError):
            square("string")

if __name__ == "__main__":
    unittest.main()
