"""명세(SPEC.md)에서 직접 뽑은 '독립 검증' 테스트입니다. 구현을 쓴 쪽(AI)이 만든 테스트와 별개입니다.

사용법: python spec_tests.py <price.py 가 있는 폴더>   (인자가 없으면 good 폴더)
"""
import importlib.util
import sys
import unittest
from pathlib import Path


def load(folder: Path):
    spec = importlib.util.spec_from_file_location("price_under_test", folder / "price.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.parse_price


class SpecTests(unittest.TestCase):
    parse = None

    def test_plain_and_spaces(self):
        for text, want in [("3000", 3000), (" 3000 ", 3000), ("0", 0)]:
            with self.subTest(text=text):
                self.assertEqual(self.parse(text), want)

    def test_comma_valid(self):
        for text, want in [("1,200", 1200), ("12,345", 12345), ("1,234,567", 1234567)]:
            with self.subTest(text=text):
                self.assertEqual(self.parse(text), want)

    def test_comma_invalid(self):
        for text in ["1,2000", "12,34", ",200", "1,,200", "1,200,"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    self.parse(text)

    def test_won_suffix_and_free(self):
        self.assertEqual(self.parse("1,200원"), 1200)
        self.assertEqual(self.parse("무료"), 0)

    def test_errors(self):
        for text in ["", "   ", "-5", "-1,200원", "abc", "12.5", "원", "1 200"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    self.parse(text)


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "good"
    SpecTests.parse = staticmethod(load(folder))
    unittest.main(argv=["spec_tests"], verbosity=1)
