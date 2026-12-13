# ci: skip
"""06-5: 같은 일을 방식만 바꿔 비교하는 토큰 측정 스크립트.

⚠️ 이 스크립트는 `claude -p` 를 여러 번 실제로 실행하므로 사용량(구독 한도 또는 API 비용)을 씁니다.
그래서 코드 검사(CI)에서는 건너뜁니다. 실행 전에 아래 설정과 예산 상한을 확인하세요.

측정 방식
- 임시 폴더에 조건별 프로젝트를 만들고, 같은 짧은 요청("OK 라고만 답해.")을 조건마다 REPEAT 번 보냅니다.
- 각 실행의 `--output-format json` 결과에서 usage 를 읽습니다.
  '총 입력 토큰' = input_tokens + cache_creation_input_tokens + cache_read_input_tokens
  (도구를 쓰지 않은 한 번의 요청이면 이 값이 그 요청의 컨텍스트 크기에 해당합니다)
- 환경(내 컴퓨터의 연결·플러그인)이 기본 크기를 정하므로 '절대값'이 아니라 '조건 사이의 차이'를 봅니다.
- 중앙값(median)과 최소·최대를 함께 출력합니다.
사용법: python code/06_measure.py  [--repeat 3] [--budget 4.0]
"""
import argparse
import json
import os
import shutil
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROMPT = "OK 라고만 답해."
SPENT = 0.0


def run(cwd: Path, prompt: str, extra: list[str], env_extra: dict | None = None, persist: bool = False):
    global SPENT
    cmd = ["claude", "-p", prompt, "--model", "sonnet", "--output-format", "json",
           "--max-budget-usd", "0.3", "--strict-mcp-config", "--setting-sources", "project,local"] + extra
    if not persist:
        cmd.append("--no-session-persistence")
    env = dict(os.environ, **(env_extra or {}))
    p = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=240)
    try:
        d = json.loads(p.stdout)
    except json.JSONDecodeError:
        print("  ! JSON 해석 실패:", p.stdout[:200], p.stderr[:200])
        return None
    u = d.get("usage", {})
    r = {
        "input": u.get("input_tokens", 0),
        "cache_write": u.get("cache_creation_input_tokens", 0),
        "cache_read": u.get("cache_read_input_tokens", 0),
        "output": u.get("output_tokens", 0),
        "cost": d.get("total_cost_usd", 0.0),
        "turns": d.get("num_turns"),
        "session_id": d.get("session_id"),
        "error": d.get("is_error"),
    }
    r["total_input"] = r["input"] + r["cache_write"] + r["cache_read"]
    SPENT += r["cost"]
    return r


def mkproj(root: Path, name: str) -> Path:
    d = root / name
    d.mkdir(parents=True)
    subprocess.run(["git", "init", "-q"], cwd=d, check=True)
    return d


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeat", type=int, default=3)
    ap.add_argument("--budget", type=float, default=4.0, help="이 스크립트가 쓸 총 금액 상한(USD, 표시된 값 기준)")
    a = ap.parse_args()

    tmp = Path(tempfile.mkdtemp(prefix="measure_"))
    results: dict[str, list] = {}
    mcp_cfg = tmp / "mcp30.json"
    mcp_cfg.write_text(json.dumps({"mcpServers": {"many": {
        "type": "stdio", "command": sys.executable, "args": [str(HERE / "mcp_demo" / "many_tools_server.py")],
        "env": {"TOOL_COUNT": "30"}}}}), encoding="utf-8")

    conds = {}
    # A. 기준: 빈 프로젝트
    conds["A 기준(빈 프로젝트)"] = (mkproj(tmp, "a"), [], None)
    # B/C. CLAUDE.md 길이
    b = mkproj(tmp, "b")
    (b / "CLAUDE.md").write_text("\n".join(f"- 규칙 {n}: 파일 이름은 소문자와 하이픈으로 씁니다." for n in range(1, 11)) + "\n", encoding="utf-8")
    conds["B CLAUDE.md 10줄"] = (b, [], None)
    b2 = mkproj(tmp, "b2")
    (b2 / "CLAUDE.md").write_text("\n".join(f"- 규칙 {n}: 파일 이름은 소문자와 하이픈으로 쓰고, 단어 사이는 하이픈으로 잇습니다 (예시 {n})." for n in range(1, 101)) + "\n", encoding="utf-8")
    conds["B2 CLAUDE.md 100줄"] = (b2, [], None)
    c = mkproj(tmp, "c")
    (c / "CLAUDE.md").write_text("\n".join(f"- 규칙 {n}: 파일 이름은 소문자와 하이픈으로 쓰고, 단어 사이는 하이픈으로 잇습니다 (예시 {n})." for n in range(1, 401)) + "\n", encoding="utf-8")
    conds["C CLAUDE.md 400줄"] = (c, [], None)
    # D. 스킬 20개
    d = mkproj(tmp, "d")
    for n in range(1, 21):
        s = d / ".claude" / "skills" / f"demo-skill-{n:02d}"
        s.mkdir(parents=True)
        (s / "SKILL.md").write_text(
            "---\ndescription: " + f"{n}번 예시 스킬입니다. 보고서 양식을 맞추거나 표를 정리할 때 쓰며, 사용자가 {n}번 양식을 요청할 때 사용합니다. 실제 동작은 없습니다.\n---\n\n본문은 쓰지 않습니다.\n",
            encoding="utf-8")
    conds["D 스킬 20개"] = (d, [], None)
    # E/F. MCP 도구 30개 (기본 / 도구 검색 끔)
    e = mkproj(tmp, "e")
    conds["E MCP 도구 30개(기본)"] = (e, ["--mcp-config", str(mcp_cfg)], None)
    f0 = mkproj(tmp, "f0")
    conds["F0 MCP 없음(ENABLE_TOOL_SEARCH=false)"] = (f0, [], {"ENABLE_TOOL_SEARCH": "false"})
    f = mkproj(tmp, "f")
    conds["F MCP 도구 30개(ENABLE_TOOL_SEARCH=false)"] = (f, ["--mcp-config", str(mcp_cfg)], {"ENABLE_TOOL_SEARCH": "false"})

    for label, (cwd, extra, envx) in conds.items():
        print(f"[{label}]")
        results[label] = []
        for i in range(a.repeat):
            if SPENT > a.budget:
                print("예산 상한 초과: 중단")
                break
            r = run(cwd, PROMPT, extra, envx)
            if r:
                results[label].append(r)
                print(f"  {i+1}회: 총입력 {r['total_input']:,} (입력 {r['input']:,} / 캐시쓰기 {r['cache_write']:,} / 캐시읽기 {r['cache_read']:,}) 출력 {r['output']} 비용 ${r['cost']:.4f} 턴 {r['turns']}")

    # H. 긴 답을 받은 뒤의 같은 질문(같은 세션) — 새 세션(A)과 비교
    g = mkproj(tmp, "g")
    label = "H 긴 답변(약 200줄)을 받은 뒤 같은 질문(같은 세션 2번째 요청)"
    results[label] = []
    print(f"[{label}]")
    for i in range(a.repeat):
        if SPENT > a.budget:
            print("예산 상한 초과: 중단")
            break
        r1 = run(g, "'측정용 문장입니다.'로 끝나는 서로 다른 한 문장을 번호를 붙여 200줄 써 줘. 다른 말은 하지 마.", [], persist=True)
        if not r1:
            continue
        r2 = run(g, PROMPT, ["--resume", r1["session_id"]], persist=True)
        if r2:
            results[label].append(r2)
            print(f"  {i+1}회: 1번째 요청 출력 {r1['output']:,} 토큰 → 2번째 요청 총입력 {r2['total_input']:,} (캐시쓰기 {r2['cache_write']:,} / 캐시읽기 {r2['cache_read']:,}) 비용 ${r2['cost']:.4f} 턴 {r2['turns']}")

    print("\n===== 요약(중앙값 / 최소~최대) =====")
    base = None
    for label, rs in results.items():
        if not rs:
            continue
        ti = [r["total_input"] for r in rs]
        med = statistics.median(ti)
        if base is None:
            base = med
        cs = [r["cost"] for r in rs]
        print(f"{label}: 총입력 {med:,.0f} ({min(ti):,}~{max(ti):,}) / 기준 대비 {med-base:+,.0f} / 비용 중앙값 ${statistics.median(cs):.4f} / n={len(rs)}")
    print(f"\n이 스크립트가 쓴 금액 합계(표시값): ${SPENT:.2f}")
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
