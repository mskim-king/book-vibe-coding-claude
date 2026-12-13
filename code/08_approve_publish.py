"""'점검 → 사람 승인 → 발행 준비' 흐름 예제(사용량을 쓰지 않음, 네트워크 전송 없음).

- check   : 초안 점검(08_draft_check 규칙)
- approve : 사람이 초안을 읽고 승인했다는 기록을 남김(초안의 SHA-256 해시를 함께 저장)
- prepare : 승인 기록의 해시가 '지금 초안'과 같을 때만 발행 요청 본문을 만들어 출력
            (워드프레스 REST API 의 글 생성 본문 모양, status 는 항상 draft)

핵심: 승인 뒤에 초안이 한 글자라도 바뀌면 해시가 달라져 발행 준비가 거부됩니다.
이 스크립트는 실제로 전송하지 않습니다. 전송 코드는 이 책이 직접 실행해 보지 않았으므로 싣지 않습니다.
"""
import argparse
import hashlib
import importlib.util
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location("draft_check", HERE / "08_draft_check.py")
draft_check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(draft_check)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def approval_path(draft: Path) -> Path:
    return draft.with_suffix(".approval.json")


def cmd_check(draft: Path) -> int:
    errors, warns = draft_check.check(draft.read_text(encoding="utf-8"))
    for e in errors:
        print("❌", e)
    for w in warns:
        print("⚠", w)
    print("점검:", "통과" if not errors else "실패")
    return 1 if errors else 0


def cmd_approve(draft: Path, who: str) -> int:
    if cmd_check(draft) != 0:
        print("점검에 실패한 초안은 승인할 수 없습니다")
        return 1
    rec = {"draft": draft.name, "sha256": sha(draft), "approved_by": who,
           "approved_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    approval_path(draft).write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
    print("승인 기록 저장:", approval_path(draft).name)
    return 0


def cmd_prepare(draft: Path) -> int:
    ap = approval_path(draft)
    if not ap.exists():
        print("거부: 승인 기록이 없습니다")
        return 1
    rec = json.loads(ap.read_text(encoding="utf-8"))
    if rec.get("sha256") != sha(draft):
        print("거부: 승인 뒤에 초안이 바뀌었습니다(해시 불일치). 다시 읽고 승인하세요")
        return 1
    if cmd_check(draft) != 0:
        return 1
    lines = draft.read_text(encoding="utf-8").splitlines()
    title = lines[0].lstrip("# ").strip()
    payload = {"title": title, "content": "\n".join(lines[1:]).strip(), "status": "draft"}
    print("발행 준비 완료(전송하지 않음). 요청 본문:")
    print(json.dumps(payload, ensure_ascii=False, indent=2)[:400])
    return 0


def main(argv):
    if not argv:
        print("사용법: python code/08_approve_publish.py {check|approve|prepare} 초안.md [--by 이름]  (시험은 08_flow_test.py)")
        return 0
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["check", "approve", "prepare"])
    ap.add_argument("draft", type=Path)
    ap.add_argument("--by", default="사람")
    a = ap.parse_args(argv)
    if a.command == "check":
        return cmd_check(a.draft)
    if a.command == "approve":
        return cmd_approve(a.draft, a.by)
    return cmd_prepare(a.draft)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
