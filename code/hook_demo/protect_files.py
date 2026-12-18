#!/usr/bin/env python3
"""PreToolUse 훅 예제: 보호할 파일의 수정(Edit·Write)을 막습니다.

공식 문서의 보호 파일 예제(bash + jq)와 같은 동작을 파이썬 표준 라이브러리만으로 만든 이 책의 버전입니다.
표준 입력의 JSON 에서 tool_input.file_path 를 읽어, 보호 목록에 걸리면
종료 코드 2 와 이유(표준 오류)를 돌려줍니다. 0 은 '판단 없음'입니다.
"""
import json
import sys

PROTECTED = (".env", "package-lock.json", ".git/")


def main() -> int:
    try:
        data = json.load(sys.stdin)
        path = data.get("tool_input", {}).get("file_path", "") or ""
    except Exception:
        print("차단: 훅 입력을 읽지 못했습니다", file=sys.stderr)
        return 2
    norm = path.replace("\\", "/")
    for pattern in PROTECTED:
        if pattern in norm:
            print(f"차단: {path} 는 보호 대상입니다(패턴 '{pattern}')", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
