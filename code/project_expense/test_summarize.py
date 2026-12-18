"""SPEC.md 에서 따로 만든 테스트(구현을 보지 않고 명세만 보고 작성)."""
import unittest

from summarize import RowError, summarize, to_html

HEAD = "date,category,amount,memo"


class SpecTests(unittest.TestCase):
    def test_comma_amount(self):
        t = summarize([HEAD, '2026-11-03,식비,"12,500",a', "2026-11-04,식비,500,b"])
        self.assertEqual(t[("2026-11", "식비")], 13000)

    def test_bad_comma_position(self):
        with self.assertRaises(RowError):
            summarize([HEAD, '2026-11-03,식비,"1,2000",a'])

    def test_not_a_number_reports_line(self):
        with self.assertRaises(RowError) as cm:
            summarize([HEAD, "2026-11-03,식비,100,a", "2026-11-04,식비,abc,b"])
        self.assertIn("3번째 줄", str(cm.exception))

    def test_zero_or_negative(self):
        for bad in ("0", "-500"):
            with self.assertRaises(RowError):
                summarize([HEAD, f"2026-11-03,식비,{bad},a"])

    def test_blank_line_skipped(self):
        t = summarize([HEAD, "", "2026-11-03,교통,1500,a", "   "])
        self.assertEqual(t, {("2026-11", "교통"): 1500})

    def test_months_split(self):
        t = summarize([HEAD, "2026-11-30,식비,100,a", "2026-12-01,식비,200,b"])
        self.assertEqual(len(t), 2)

    def test_html_escapes(self):
        page = to_html({("2026-11", "<b>식비</b>"): 100})
        self.assertNotIn("<b>식비</b>", page)
        self.assertIn("&lt;b&gt;", page)


if __name__ == "__main__":
    unittest.main()
