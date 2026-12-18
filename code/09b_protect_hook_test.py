"""보호 파일 훅(code/hook_demo/protect_files.py)을 클로드 없이 직접 시험합니다(사용량 0)."""
import json
import subprocess
import sys
from pathlib import Path

HOOK = Path(__file__).parent / "hook_demo" / "protect_files.py"
CASES = [
    ("src/app.py", 0),
    ("README.md", 0),
    (".env", 2),
    ("config/.env.local", 2),
    ("package-lock.json", 2),
    (".git/config", 2),
]


def run(path, raw=None):
    payload = raw if raw is not None else json.dumps(
        {"hook_event_name": "PreToolUse", "tool_name": "Edit", "tool_input": {"file_path": path}})
    p = subprocess.run([sys.executable, str(HOOK)], input=payload, capture_output=True, text=True)
    return p.returncode, p.stderr.strip()


bad = 0
for path, expected in CASES:
    code, err = run(path)
    ok = code == expected
    bad += not ok
    print(f"{'OK ' if ok else 'NG '} exit={code} 기대={expected}  {path!r}  {err}")
code, err = run("", raw="not json")
ok = code == 2
bad += not ok
print(f"{'OK ' if ok else 'NG '} exit={code} 기대=2  (깨진 입력)  {err}")
print("결과:", "모두 통과" if not bad else f"{bad}건 실패")
sys.exit(1 if bad else 0)
