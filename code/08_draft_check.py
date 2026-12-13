"""블로그 초안 점검기(사용량을 쓰지 않음). 가상 초안만 다룹니다.

규칙은 이 책의 권장입니다(공식 규격 아님):
- 제목(첫 줄 '# '), '## 요약', '## 본문', '## 출처' 구역이 있어야 함
- 출처 구역에 https 링크가 1개 이상
- 'TODO'·'XXX'·'OOO' 같은 자리표시자가 남아 있으면 안 됨
- 비밀 정보처럼 보이는 문자열 금지(예: sk- 로 시작하는 긴 키, ghp_ 토큰)
- 과장·보장 표현 금지(예: '무조건', '100% 보장', '반드시 수익')
- 본문이 너무 짧거나(200자 미만) 너무 길면(6000자 초과) 주의
"""
import re
import sys
from pathlib import Path

PLACEHOLDERS = ["TODO", "XXX", "OOO", "여기에 입력"]
SECRET_PATTERNS = [r"\bsk-[A-Za-z0-9_-]{16,}", r"\bghp_[A-Za-z0-9]{20,}", r"(?i)api[_-]?key\s*[:=]\s*\S{8,}"]
HYPE = ["무조건", "100% 보장", "반드시 수익", "절대 실패"]


def section(text: str, name: str) -> str:
    m = re.search(rf"^##\s*{name}\s*\n(.*?)(?=^##\s|\Z)", text, re.S | re.M)
    return m.group(1) if m else ""


def check(text: str):
    errors, warns = [], []
    if not re.match(r"^# \S", text):
        errors.append("첫 줄이 '# 제목' 이 아닙니다")
    for name in ("요약", "본문", "출처"):
        if not section(text, name).strip():
            errors.append(f"'## {name}' 구역이 없거나 비어 있습니다")
    if not re.search(r"https://\S+", section(text, "출처")):
        errors.append("출처 구역에 https 링크가 없습니다")
    for ph in PLACEHOLDERS:
        if ph in text:
            errors.append(f"자리표시자가 남아 있습니다: {ph}")
    for pat in SECRET_PATTERNS:
        if re.search(pat, text):
            errors.append("비밀 정보처럼 보이는 문자열이 있습니다(삭제하고 키를 폐기하세요)")
            break
    for h in HYPE:
        if h in text:
            errors.append(f"과장·보장 표현: {h}")
    n = len(section(text, "본문"))
    if n and n < 200:
        warns.append(f"본문이 짧습니다({n}자)")
    if n > 6000:
        warns.append(f"본문이 깁니다({n}자)")
    return errors, warns


def main(argv):
    paths = [Path(a) for a in argv[1:]]
    if not paths:
        print("사용법: python code/08_draft_check.py 초안.md [...]  (인자 없이 실행하면 안내만 출력)")
        return 0
    bad = 0
    for p in paths:
        errors, warns = check(p.read_text(encoding="utf-8"))
        status = "오류" if errors else ("주의" if warns else "통과")
        print(f"[{status}] {p}")
        for e in errors:
            print("   ❌", e)
        for w in warns:
            print("   ⚠", w)
        bad += bool(errors)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
