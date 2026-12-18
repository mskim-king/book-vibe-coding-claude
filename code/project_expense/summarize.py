"""월별·분류별 지출 합계(2차 버전). 가상 데이터용 예제이며 표준 라이브러리만 사용합니다."""
import argparse
import csv
import html
import re
import sys
from collections import defaultdict

AMOUNT = re.compile(r"^\d{1,3}(,\d{3})+$|^\d+$")


class RowError(ValueError):
    """어느 줄이 왜 잘못됐는지 알려 주는 오류."""


def parse_amount(text, line_no):
    text = text.strip()
    if not AMOUNT.match(text):
        raise RowError(f"{line_no}번째 줄: 금액을 읽을 수 없습니다: {text!r}")
    value = int(text.replace(",", ""))
    if value <= 0:
        raise RowError(f"{line_no}번째 줄: 금액은 0보다 커야 합니다: {text!r}")
    return value


def summarize(lines):
    """CSV 줄들을 받아 {(월, 분류): 합계} 를 돌려줍니다."""
    totals = defaultdict(int)
    reader = csv.DictReader(line for line in lines if line.strip())
    for row in reader:
        line_no = reader.line_num
        month = row["date"][:7]
        totals[(month, row["category"])] += parse_amount(row["amount"], line_no)
    return dict(totals)


def month_totals(totals):
    by_month = defaultdict(int)
    for (month, _), value in totals.items():
        by_month[month] += value
    return dict(by_month)


def to_text(totals):
    out = []
    for (month, category), value in sorted(totals.items()):
        out.append(f"{month}  {category:<4} {value:>8,}원")
    out.append("--- 월별 합계 ---")
    for month, value in sorted(month_totals(totals).items()):
        out.append(f"{month}  합계 {value:>8,}원")
    return "\n".join(out)


def to_html(totals):
    rows = "\n".join(
        f"<tr><td>{html.escape(m)}</td><td>{html.escape(c)}</td><td>{v:,}원</td></tr>"
        for (m, c), v in sorted(totals.items())
    )
    sums = "\n".join(
        f"<tr><td>{html.escape(m)}</td><td>합계</td><td>{v:,}원</td></tr>"
        for m, v in sorted(month_totals(totals).items())
    )
    return (
        '<!doctype html>\n<html lang="ko">\n<head><meta charset="utf-8">'
        "<title>용돈 기입장 요약</title></head>\n<body>\n<h1>용돈 기입장 요약</h1>\n"
        "<p>가상의 예제 데이터입니다.</p>\n<table border=\"1\" cellpadding=\"6\">\n"
        "<tr><th>월</th><th>분류</th><th>합계</th></tr>\n" + rows + "\n" + sums + "\n</table>\n</body>\n</html>\n"
    )


def main(argv=None):
    ap = argparse.ArgumentParser(description="월별·분류별 지출 합계")
    ap.add_argument("csv_path")
    ap.add_argument("--html", help="결과를 HTML 표로 저장할 파일")
    args = ap.parse_args(argv)
    try:
        with open(args.csv_path, encoding="utf-8", newline="") as f:
            totals = summarize(f.read().splitlines())
    except RowError as e:
        print(f"오류: {e}", file=sys.stderr)
        return 1
    print(to_text(totals))
    if args.html:
        with open(args.html, "w", encoding="utf-8") as f:
            f.write(to_html(totals))
        print(f"HTML 저장: {args.html}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
