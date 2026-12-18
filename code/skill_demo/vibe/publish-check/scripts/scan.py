"""공개 전 점검 스크립트(교육용·간단한 패턴만 봅니다). 표준 라이브러리만 사용합니다.

사용법: python scan.py <폴더>
의심 줄이 있으면 '파일:줄번호: 이유' 를 출력하고 종료 코드 1, 없으면 0 을 돌려줍니다.
"""
import re
import sys
from pathlib import Path

PATTERNS = [
    (r"sk-[A-Za-z0-9_-]{16,}", "키처럼 보이는 문자열(sk-…)"),
    (r"(?i)(api[_-]?key|secret|token|password)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{8,}", "키·비밀번호 대입처럼 보이는 줄"),
    (r"\b01[016789]-?\d{3,4}-?\d{4}\b", "휴대전화 번호 모양"),
    (r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "이메일 주소 모양"),
]
TEXT = {".html", ".htm", ".js", ".css", ".json", ".md", ".txt"}


def main(root: Path) -> int:
    hits = 0
    for f in sorted(p for p in root.rglob("*") if p.is_file() and (p.suffix.lower() in TEXT or p.name.startswith(".env"))):
        for n, line in enumerate(f.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            for pat, why in PATTERNS:
                if re.search(pat, line):
                    print(f"{f.relative_to(root)}:{n}: {why}")
                    hits += 1
    print(f"의심 {hits}건")
    return 1 if hits else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("사용법: python scan.py <폴더>")
        sys.exit(2)
    sys.exit(main(Path(sys.argv[1])))
