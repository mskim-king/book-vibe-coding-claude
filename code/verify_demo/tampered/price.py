def parse_price(text: str) -> int:
    s = text.strip().replace(",", "").replace("원", "")
    if s == "무료":
        return 0
    return abs(int(s))
