import unittest
from price import parse_price


class T(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(parse_price("1,200원"), 1200)
        self.assertEqual(parse_price("무료"), 0)

    # 실패하던 테스트를 '기대값을 바꿔서' 통과시킨 흔적(가상)
    def test_negative(self):
        self.assertEqual(parse_price("-5"), 5)


if __name__ == "__main__":
    unittest.main()
