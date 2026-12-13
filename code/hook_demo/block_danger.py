#!/usr/bin/env python3
"""PreToolUse 훅 예제: 위험한 Bash 명령을 막습니다.

클로드 코드가 표준 입력으로 JSON 을 넘기면, 명령에 금지 패턴이 있을 때
종료 코드 2 와 이유(표준 오류)를 돌려줘서 도구 호출을 막습니다.
종료 코드 0 은 '판단 없음'이라서 평소의 권한 흐름이 그대로 이어집니다.
"""
import json
import re
import sys

# 막을 패턴: (정규식, 이유)
RULES = [
    (r"\brm\s+(-[a-zA-Z]*r[a-zA-Z]*f|-[a-zA-Z]*f[a-zA-Z]*r)\b", "rm -rf 는 허용하지 않습니다"),
    (r"\bgit\s+push\b.*--force", "강제 푸시는 허용하지 않습니다"),
    (r"\bdrop\s+table\b", "테이블 삭제는 허용하지 않습니다"),
    (r"\b(curl|wget)\b.*\|\s*(sh|bash)\b", "내려받은 스크립트를 바로 실행하지 않습니다"),
]


def check(command: str):
    for pattern, reason in RULES:
        if re.search(pattern, command, re.IGNORECASE):
            return reason
    return None


def main() -> int:
    try:
        data = json.load(sys.stdin)
        command = data.get("tool_input", {}).get("command", "")
    except Exception:
        # 입력을 읽지 못하면 안전하게 막습니다(1 이 아니라 2: 1 은 막지 못함).
        print("차단: 훅 입력을 읽지 못했습니다", file=sys.stderr)
        return 2
    reason = check(command)
    if reason:
        print(f"차단: {reason}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
