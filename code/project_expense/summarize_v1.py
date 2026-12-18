"""1차 시도(실패하는 버전): 월별·분류별 지출 합계. 가상 데이터용 예제입니다."""
import csv
import sys
from collections import defaultdict


def summarize(path):
    totals = defaultdict(int)
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            month = row["date"][:7]
            totals[(month, row["category"])] += int(row["amount"])
    return totals


if __name__ == "__main__":
    for (month, category), total in sorted(summarize(sys.argv[1]).items()):
        print(month, category, total)
