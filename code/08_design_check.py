"""에이전트 설계 카드(JSON) 점검기(사용량을 쓰지 않음).

이 책의 설계 틀(8부 08-1)을 기계로 확인합니다. 공식 규격이 아니라 이 책의 권장 틀입니다.
"""
import json
import sys
from pathlib import Path

REQUIRED = ["name", "goal", "role", "tools", "forbidden", "approval",
            "stop_rules", "budget_usd", "logging", "success_check"]
BROAD_TOOLS = {"Bash", "Write", "Edit", "WebFetch"}  # 범위 지정 없이 쓰면 넓은 권한
VAGUE = ["알아서", "잘 ", "적당히", "최대한"]


def check(card: dict):
    errors, warns = [], []
    for key in REQUIRED:
        if key not in card or card[key] in ("", [], {}):
            errors.append(f"'{key}' 항목이 비어 있습니다")
    goal = card.get("goal", "")
    if any(v in goal for v in VAGUE):
        warns.append("목표에 모호한 표현이 있습니다(알아서·잘·적당히·최대한): 확인 방법이 있는 문장으로")
    broad = [t for t in card.get("tools", []) if t in BROAD_TOOLS]
    if broad:
        warns.append(f"범위 지정 없는 넓은 도구: {', '.join(broad)} (예: Write(drafts/**) 처럼 범위를 줍니다)")
    text = json.dumps(card, ensure_ascii=False)
    publishes = any(w in text for w in ("발행", "publish", "게시", "전송"))
    appr = card.get("approval") or {}
    if publishes and not appr.get("before"):
        errors.append("발행·전송 단계가 있는데 승인(approval.before)이 없습니다")
    if not card.get("stop_rules"):
        errors.append("멈춤 규칙(stop_rules)이 없으면 언제 멈출지 알 수 없습니다")
    b = card.get("budget_usd")
    if b is not None and not isinstance(b, (int, float)):
        errors.append("budget_usd 는 숫자여야 합니다")
    return errors, warns


def main(argv):
    base = Path(__file__).parent / "agent_design"
    paths = [Path(a) for a in argv[1:]] or [base / "blog_agent.json", base / "bad_agent.json"]
    bad = 0
    for p in paths:
        errors, warns = check(json.loads(p.read_text(encoding="utf-8")))
        status = "오류" if errors else ("주의" if warns else "통과")
        print(f"[{status}] {p.name}")
        for e in errors:
            print("   ❌", e)
        for w in warns:
            print("   ⚠", w)
        bad += bool(errors)
    if argv[1:]:
        return 1 if bad else 0
    return 0 if bad == 1 else 1  # 데모: good 통과, bad 오류가 정상


if __name__ == "__main__":
    sys.exit(main(sys.argv))
