"""에이전트 실행 기록(JSONL) 남기기와 요약(사용량 없음).

한 줄에 한 번의 실행: 시각, 작업 이름, 결과(ok/fail/blocked), 비용(표시값), 메모.
`claude -p --output-format json` 의 total_cost_usd 를 그대로 옮겨 적는 용도입니다.
"""
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

DEFAULT = Path(__file__).parent / "logs_demo" / "agent.jsonl"


def log_run(path: Path, task: str, result: str, cost_usd: float | None = None, note: str = ""):
    assert result in {"ok", "fail", "blocked"}, "result 는 ok/fail/blocked 중 하나"
    rec = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "task": task, "result": result, "cost_usd": cost_usd, "note": note}
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def summary(path: Path) -> str:
    rows = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    res = Counter(r["result"] for r in rows)
    cost = sum(r["cost_usd"] or 0 for r in rows)
    lines = [f"실행 {len(rows)}건: " + ", ".join(f"{k} {v}" for k, v in sorted(res.items())),
             f"표시 비용 합계: ${cost:.4f}"]
    for r in rows:
        if r["result"] != "ok":
            lines.append(f"  주의: {r['task']} → {r['result']} ({r['note']})")
    return "\n".join(lines)


if __name__ == "__main__":
    print(summary(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT))
