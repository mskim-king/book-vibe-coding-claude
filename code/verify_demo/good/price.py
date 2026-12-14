import re

_GROUPED = re.compile(r"\d{1,3}(,\d{3})+")


def parse_price(text: str) -> int:
    s = text.strip()
    if s == "무료":
        return 0
    if s.endswith("원"):
        s = s[:-1]
    if s.isdigit():
        return int(s)
    if _GROUPED.fullmatch(s):
        return int(s.replace(",", ""))
    raise ValueError(f"가격으로 읽을 수 없습니다: {text!r}")
