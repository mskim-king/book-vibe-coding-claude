"""08_book_check.py 가 문제를 실제로 잡는지 가상 저장소로 시험합니다(사용량 없음)."""
import subprocess
import sys
import tempfile
from pathlib import Path

CHECK = Path(__file__).parent / "08_book_check.py"
OK_PAGE = "<!--\n**상태**: 🔵 검토 중\n-->\n> 📅 **최종 확인**: 2026-12-13\n\n## 본문\n내용\n"


def run(root: Path):
    p = subprocess.run([sys.executable, str(CHECK), str(root)], capture_output=True, text=True)
    return p.returncode, p.stdout


def main() -> int:
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        (root / "pages").mkdir()
        (root / "assets").mkdir()
        (root / "pages" / "01-1-ok.md").write_text(OK_PAGE, encoding="utf-8")
        (root / "TOC.md").write_text("- [ok](pages/01-1-ok.md)\n", encoding="utf-8")
        code, _ = run(root)
        r = [("정상 저장소", code == 0)]
        (root / "pages" / "01-2-bad.md").write_text(
            "# 제목이 본문에\n\n![그림](../assets/none.png)\n", encoding="utf-8")
        (root / "TOC.md").write_text("- [ok](pages/01-1-ok.md)\n- [x](pages/01-9-missing.md)\n", encoding="utf-8")
        code, out = run(root)
        r += [("문제 저장소는 실패", code == 1),
              ("H1 검출", "H1" in out), ("메타 주석 없음 검출", "메타 주석" in out),
              ("없는 이미지 검출", "none.png" in out), ("TOC 깨진 링크 검출", "01-9-missing" in out)]
    bad = 0
    for label, ok in r:
        bad += not ok
        print(("OK " if ok else "NG "), label)
    print("결과:", "모두 통과" if not bad else f"{bad}건 실패")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
