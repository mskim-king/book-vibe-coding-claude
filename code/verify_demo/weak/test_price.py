import unittest
from price import parse_price


class T(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(parse_price("1,200원"), 1200)
        self.assertEqual(parse_price("무료"), 0)
        self.assertEqual(parse_price(" 3000 "), 3000)

    def test_bad(self):
        with self.assertRaises(ValueError):
            parse_price("abc")


if __name__ == "__main__":
    unittest.main()
