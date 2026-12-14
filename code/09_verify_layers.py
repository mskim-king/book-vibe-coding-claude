"""09-4: 'AI 가 만든 코드'를 여러 겹으로 검증하는 작은 점검기(사용량을 쓰지 않음, 표준 라이브러리만).

겹(layer)
  L1 문법    : 모든 .py 가 컴파일되는가
  L2 자체 테스트 : 구현 쪽(AI)이 만든 테스트가 통과하는가
  L3 명세 테스트 : 사람이 명세에서 따로 만든 독립 테스트가 통과하는가
  L4 테스트 변조 : 작업 전(기준) 테스트 파일이 바뀌지 않았는가(바뀌면 사람이 확인)
  L5 비밀 정보  : 키처럼 보이는 문자열이 없는가

사용법
  python code/09_verify_layers.py                        # 데모: good / weak / tampered 세 가지를 검증
  python code/09_verify_layers.py 폴더 --spec 명세테스트.py [--baseline 기준폴더]
한 겹이라도 실패하면 종료 코드 1(내 폴더 검사 모드). 데모 모드는 기대한 결과와 같으면 0.
이 점검기는 '있는 위험을 줄이는' 도구이며, 통과가 '맞다'는 보증은 아닙니다.
"""
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
DEMO = HERE / "verify_demo"
KEY_PATTERN = re.compile(r"(sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|api[_-]?key\s*=\s*['\"][^'\"]{12,})", re.I)


def run(cmd, cwd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")  # __pycache__ 를 남기지 않음
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env)
    return p.returncode, (p.stdout + p.stderr).strip()


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def verify(folder: Path, spec: Path | None, baseline: Path | None):
    results = []
    # L1
    bad = []
    for f in sorted(folder.rglob("*.py")):
        try:
            compile(f.read_text(encoding="utf-8"), str(f), "exec")  # 실행하지 않고 문법만 확인
        except Exception as e:  # noqa: BLE001
            bad.append(f"{f.name}: {e}")
    results.append(("L1 문법", not bad, "; ".join(bad) or "모든 .py 컴파일됨"))
    # L2
    code, out = run([sys.executable, "-m", "unittest", "-q"], folder)
    results.append(("L2 자체 테스트", code == 0, out.splitlines()[-1] if out else ""))
    # L3
    if spec:
        code, out = run([sys.executable, str(spec), str(folder)], folder)
        results.append(("L3 명세 테스트", code == 0, out.splitlines()[-1] if out else ""))
    else:
        results.append(("L3 명세 테스트", False, "명세 테스트가 없습니다(--spec). 이 겹이 비면 검증이 약합니다"))
    # L4
    if baseline:
        changed = [t.name for t in sorted(baseline.glob("test_*.py"))
                   if not (folder / t.name).exists() or sha(folder / t.name) != sha(t)]
        results.append(("L4 테스트 변조", not changed,
                        "기준과 같음" if not changed else "기준과 다름: " + ", ".join(changed) + " → 사람이 변경 이유를 확인"))
    else:
        results.append(("L4 테스트 변조", True, "기준 폴더 없음(건너뜀)"))
    # L5
    hits = []
    for f in sorted(folder.rglob("*")):
        if f.is_file() and f.suffix in {".py", ".txt", ".md", ".json", ".env"}:
            if KEY_PATTERN.search(f.read_text(errors="ignore")):
                hits.append(f.name)
    results.append(("L5 비밀 정보", not hits, "없음" if not hits else "의심: " + ", ".join(hits)))
    return results


def show(title, results):
    print(f"== {title} ==")
    for name, ok, note in results:
        print(f"  [{'통과' if ok else '실패'}] {name}: {note}")
    return all(ok for _, ok, _ in results)


def main(argv):
    if len(argv) == 1:
        spec = DEMO / "spec_tests.py"
        base = DEMO / "weak"          # 작업 전 테스트의 기준(가상)
        expect = {"good": True, "weak": False, "tampered": False}
        ok_all = True
        for name, want in expect.items():
            got = show(name, verify(DEMO / name, spec, base))
            ok_all &= (got == want)
            print()
        print("데모의 기대 결과와", "같습니다." if ok_all else "다릅니다.")
        return 0 if ok_all else 1
    folder = Path(argv[1])
    spec = baseline = None
    if "--spec" in argv:
        spec = Path(argv[argv.index("--spec") + 1])
    if "--baseline" in argv:
        baseline = Path(argv[argv.index("--baseline") + 1])
    return 0 if show(str(folder), verify(folder, spec, baseline)) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
