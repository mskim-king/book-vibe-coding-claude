# ci: skip
"""06-6: '같은 질문을 되풀이할 때' 지침(프로젝트 지도)이 토큰을 얼마나 줄이는지 직접 측정합니다.

⚠️ `claude -p` 를 여러 번 실제로 실행하므로 사용량(구독 한도 또는 API 비용)을 씁니다.
그래서 코드 검사(CI)에서는 건너뜁니다. 실행 전에 예산 상한을 확인하세요.

측정 방식 (06_measure.py 와 같은 방식)
- 임시 폴더에 가상 프로젝트(파일 12개)를 만들고, 같은 질문을 조건마다 REPEAT 번 보냅니다.
    질문: "이 프로젝트의 폴더 구조와 테스트 실행 명령을 세 줄 이내로 알려 줘."
  A 지도 없음      : 새 세션마다 클로드가 파일을 읽어 가며 알아냄
  B 지도 있음      : CLAUDE.md 6줄에 폴더 구조·테스트 명령을 적어 둠 (새 세션마다)
  C 같은 세션 반복 : A 와 같은 프로젝트에서 질문을 한 세션 안에서 두 번 묻고, 두 번째 요청을 측정
- '총 입력 토큰' = input + cache_creation + cache_read. 값이 아니라 조건 사이의 차이를 봅니다.
- 도구는 읽기 전용(Read, Glob, Grep)만 허용합니다.
사용법: python code/06_reuse_measure.py [--repeat 3] [--budget 2.0]
"""
import argparse
import json
import os
import statistics
import subprocess
import tempfile
from pathlib import Path

PROMPT = "이 프로젝트의 폴더 구조와 테스트 실행 명령을 세 줄 이내로 알려 줘."
SPENT = 0.0

FILES = {
    "README.md": "# 가계부 도구\n간단한 가계부 계산 모음입니다.\n",
    "app/__init__.py": "",
    "app/ledger.py": "def total(items):\n    return sum(i['amount'] for i in items)\n",
    "app/report.py": "from .ledger import total\n\ndef summary(items):\n    return f'합계 {total(items)}'\n",
    "app/cli.py": "from .report import summary\n\ndef main():\n    print(summary([]))\n",
    "tests/__init__.py": "",
    "tests/test_ledger.py": "import unittest\nfrom app.ledger import total\n\nclass T(unittest.TestCase):\n    def test_total(self):\n        self.assertEqual(total([{'amount': 3}, {'amount': 4}]), 7)\n",
    "tests/test_report.py": "import unittest\nfrom app.report import summary\n\nclass T(unittest.TestCase):\n    def test_summary(self):\n        self.assertEqual(summary([{'amount': 2}]), '합계 2')\n",
    "data/sample.csv": "date,amount\n2026-01-01,3000\n",
    "docs/notes.md": "메모: 월별 보고서는 나중에 추가합니다.\n",
    "scripts/run_tests.sh": "python -m unittest discover -s tests\n",
    "requirements.txt": "# 표준 라이브러리만 사용\n",
}
MAP = """# 가계부 도구
- 코드: app/ (ledger.py 합계, report.py 요약, cli.py 실행)
- 테스트: tests/ (unittest)
- 데이터: data/sample.csv, 문서: docs/
- 테스트 실행 명령: python -m unittest discover -s tests
- 질문에 답할 때 위 내용이 맞으면 파일을 다시 읽지 말고 그대로 답할 것
"""


def run(cwd, prompt, extra=(), persist=False):
    global SPENT
    cmd = ["claude", "-p", prompt, "--model", "sonnet", "--output-format", "json",
           "--max-budget-usd", "0.3", "--strict-mcp-config", "--setting-sources", "project,local",
           "--allowedTools", "Read,Glob,Grep", *extra]
    if not persist:
        cmd.append("--no-session-persistence")
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300, env=dict(os.environ))
    try:
        d = json.loads(p.stdout)
    except json.JSONDecodeError:
        print("  ! JSON 해석 실패:", p.stdout[:200], p.stderr[:200])
        return None
    u = d.get("usage", {})
    r = {"input": u.get("input_tokens", 0), "cache_write": u.get("cache_creation_input_tokens", 0),
         "cache_read": u.get("cache_read_input_tokens", 0), "output": u.get("output_tokens", 0),
         "cost": d.get("total_cost_usd", 0.0), "turns": d.get("num_turns"), "session_id": d.get("session_id")}
    r["total_input"] = r["input"] + r["cache_write"] + r["cache_read"]
    SPENT += r["cost"]
    return r


def mkproj(root, name, with_map):
    d = root / name
    for rel, text in FILES.items():
        f = d / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=d, check=True)
    if with_map:
        (d / "CLAUDE.md").write_text(MAP, encoding="utf-8")
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeat", type=int, default=3)
    ap.add_argument("--budget", type=float, default=2.0)
    a = ap.parse_args()
    tmp = Path(tempfile.mkdtemp(prefix="reuse_"))
    res = {}

    def show(label, i, r, extra=""):
        print(f"  {i}회: 총입력 {r['total_input']:,} (입력 {r['input']:,} / 캐시쓰기 {r['cache_write']:,} / 캐시읽기 {r['cache_read']:,}) 출력 {r['output']} 비용 ${r['cost']:.4f} 턴 {r['turns']} {extra}")

    for label, with_map in (("A 지도 없음(새 세션)", False), ("B 지도 6줄 있음(새 세션)", True)):
        print(f"[{label}]")
        res[label] = []
        d = mkproj(tmp, label[0].lower(), with_map)
        for i in range(1, a.repeat + 1):
            if SPENT > a.budget:
                print("예산 상한 초과: 중단"); break
            r = run(d, PROMPT)
            if r:
                res[label].append(r); show(label, i, r)

    label = "C 지도 없음, 같은 세션에서 두 번째 질문"
    print(f"[{label}]")
    res[label] = []
    c = mkproj(tmp, "c", False)
    for i in range(1, a.repeat + 1):
        if SPENT > a.budget:
            print("예산 상한 초과: 중단"); break
        r1 = run(c, PROMPT, persist=True)
        if not r1:
            continue
        r2 = run(c, PROMPT, ["--resume", r1["session_id"]], persist=True)
        if r2:
            res[label].append(r2); show(label, i, r2, f"(1번째 요청: 총입력 {r1['total_input']:,}, 턴 {r1['turns']})")

    print("\n===== 요약(중앙값 / 최소~최대) =====")
    base = None
    for label, rs in res.items():
        if not rs:
            continue
        m = statistics.median(r["total_input"] for r in rs)
        c_ = statistics.median(r["cost"] for r in rs)
        t = statistics.median(r["turns"] for r in rs)
        lo, hi = min(r["total_input"] for r in rs), max(r["total_input"] for r in rs)
        if base is None:
            base = m
        print(f"{label}: 총입력 {m:,.0f} ({lo:,}~{hi:,}) 비용 ${c_:.4f} 턴 {t:g} A 대비 {m - base:+,.0f}")
    print(f"\n이 스크립트가 쓴 금액(표시값 합계): ${SPENT:.4f}")


if __name__ == "__main__":
    main()
