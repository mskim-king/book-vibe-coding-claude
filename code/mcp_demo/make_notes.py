"""예제용 가짜 메모 폴더를 만듭니다(내용은 모두 가상)."""
import sys
from pathlib import Path

root = Path(sys.argv[1])
for rel, text in {
    "회의/2026-12-01.md": "가상의 회의 메모",
    "회의/2026-12-08.md": "가상의 회의 메모",
    "아이디어/책-제목.txt": "가상의 아이디어",
    "할일.md": "가상의 할 일",
    "표.csv": "a,b\n1,2\n",
}.items():
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
