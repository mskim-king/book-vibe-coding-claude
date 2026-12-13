"""승인 흐름 시험(사용량 없음). 임시 폴더에서 시나리오를 돌립니다."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
SCRIPT = HERE / "08_approve_publish.py"
GOOD = HERE / "blog_demo" / "drafts" / "good.md"
BAD = HERE / "blog_demo" / "drafts" / "bad.md"


def run(*args):
    p = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)
    return p.returncode, [((p.stdout + p.stderr).strip().splitlines() or [""])[0][:70]]


def main() -> int:
    results = []
    with tempfile.TemporaryDirectory() as d:
        good = Path(d) / "good.md"
        bad = Path(d) / "bad.md"
        shutil.copy(GOOD, good)
        shutil.copy(BAD, bad)
        steps = [
            ("승인 없이 발행 준비", ("prepare", str(good)), 1),
            ("점검 실패 초안 승인", ("approve", str(bad)), 1),
            ("점검 통과 초안 승인", ("approve", str(good)), 0),
            ("승인된 초안 발행 준비", ("prepare", str(good)), 0),
        ]
        for label, args, expect in steps:
            code, tail = run(*args)
            results.append((label, code == expect, code, tail))
        good.write_text(good.read_text(encoding="utf-8") + "\n한 줄 추가\n", encoding="utf-8")
        code, tail = run("prepare", str(good))
        results.append(("승인 뒤 초안 수정 → 발행 준비", code == 1, code, tail))
    bad_count = 0
    for label, ok, code, tail in results:
        bad_count += not ok
        print(f"{'OK ' if ok else 'NG '} exit={code}  {label}  {tail[0] if tail else ''}")
    print("결과:", "모두 통과" if not bad_count else f"{bad_count}건 실패")
    return 1 if bad_count else 0


if __name__ == "__main__":
    sys.exit(main())
