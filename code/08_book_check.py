"""책 원고 저장소 점검기(사용량을 쓰지 않음).

이 책 저장소(book-vibe-coding-claude)의 규칙을 기계로 확인합니다. 규칙의 출처는
이 저장소의 CLAUDE.md 이며, 위키독스 공식 문서가 아닙니다(위키독스 문서는 이 책이
자동 열람하지 못해 확인하지 못했습니다).

점검 항목
1. pages/*.md 본문에 H1('# 제목')이 없어야 함(코드 블록 안은 제외)
2. 본문 페이지(파일명 '부-순번-slug.md')는 맨 위 메타 주석과 '📅 최종 확인' 줄이 있어야 함
3. 이미지 링크(../assets/...)의 파일이 실제로 있어야 함
4. TOC.md 가 가리키는 pages/ 파일이 실제로 있어야 함
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BODY_NAME = re.compile(r"^\d{2}-\d+-[\w-]+\.md$")


def strip_code(text: str) -> str:
    return re.sub(r"```.*?```", "", text, flags=re.S)


def check_page(path: Path):
    problems = []
    text = path.read_text(encoding="utf-8")
    plain = strip_code(text)
    if re.search(r"^# \S", plain, re.M):
        problems.append("본문에 H1('# 제목')이 있습니다")
    if BODY_NAME.match(path.name):
        if not text.lstrip().startswith("<!--"):
            problems.append("맨 위 메타 주석이 없습니다")
        if "📅 **최종 확인**" not in text:
            problems.append("'📅 최종 확인' 줄이 없습니다")
    for m in re.finditer(r"!\[[^\]]*\]\((\.\./assets/[^)]+)\)", plain):
        if not (path.parent / m.group(1)).resolve().exists():
            problems.append(f"이미지 파일이 없습니다: {m.group(1)}")
    return problems


def check_toc(root: Path):
    toc = root / "TOC.md"
    problems = []
    if not toc.exists():
        return ["TOC.md 가 없습니다"]
    for m in re.finditer(r"\(pages/([^)]+\.md)\)", toc.read_text(encoding="utf-8")):
        if not (root / "pages" / m.group(1)).exists():
            problems.append(f"TOC 가 가리키는 파일이 없습니다: pages/{m.group(1)}")
    return problems


def main(argv):
    root = Path(argv[1]).resolve() if len(argv) > 1 else ROOT
    pages = sorted((root / "pages").glob("*.md"))
    bad = 0
    for p in pages:
        problems = check_page(p)
        if problems:
            bad += 1
            print(f"[문제] {p.name}")
            for q in problems:
                print("   -", q)
    toc_problems = check_toc(root)
    for q in toc_problems:
        print("[문제] TOC.md:", q)
    print(f"점검한 페이지 {len(pages)}개 · 문제 있는 페이지 {bad}개 · TOC 문제 {len(toc_problems)}건")
    return 1 if (bad or toc_problems) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
