"""02-3 에서 보여 주는 Git 기본 흐름을 임시 폴더에서 실제로 실행합니다.

01-3 의 비교용 예시 페이지(sample_first/index.html)를 복사해서
  저장(commit) → 수정 → 변경 확인(status·diff) → 되돌리기(restore) → 기록(log)
을 차례로 해 보고, 각 명령의 실제 출력을 보여 줍니다. 표준 라이브러리와 git 만 사용합니다.
(개인 정보가 남지 않도록 임시 폴더 안에서만 가상의 이름·메일로 저장합니다.)
"""
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GIT = ["git", "-c", "core.pager=cat", "-c", "user.name=Book Demo", "-c", "user.email=demo@example.com",
       "-c", "init.defaultBranch=main", "-c", "advice.detachedHead=false"]


def git(cwd: Path, *args: str) -> str:
    out = subprocess.run(GIT + list(args), cwd=cwd, capture_output=True, text=True, check=True)
    return (out.stdout + out.stderr).rstrip()


def show(cmd: str, text: str) -> None:
    print(f"$ git {cmd}")
    print(text if text else "(출력 없음)")
    print()


with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp) / "my-first-page"
    work.mkdir()
    shutil.copy(HERE / "sample_first" / "index.html", work / "index.html")

    show("init", git(work, "init"))
    git(work, "add", "index.html")
    show("commit -m \"첫 버전\"", git(work, "commit", "-m", "첫 버전"))

    # 이 책이 직접 한 수정(클로드가 한 수정이 아님): 제목 색을 파란색으로
    page = work / "index.html"
    page.write_text(page.read_text(encoding="utf-8").replace("color: #6d28d9", "color: #1d4ed8"), encoding="utf-8")

    show("status --short", git(work, "status", "--short"))
    show("diff", git(work, "diff", "--no-color", "-U0"))

    git(work, "restore", "index.html")
    show("status --short  (restore 후)", git(work, "status", "--short"))

    page.write_text(page.read_text(encoding="utf-8").replace("color: #6d28d9", "color: #1d4ed8"), encoding="utf-8")
    git(work, "commit", "-am", "제목 색을 파란색으로")
    show("log --format=\"%s\"", git(work, "log", "--format=%s"))

    assert git(work, "status", "--short") == ""
    print("확인: 마지막 상태는 깨끗합니다(변경 없음).")
