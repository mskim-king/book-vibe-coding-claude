"""평가 세트 실행기(사용량 없음): 초안 점검기가 사례마다 기대대로 판정하는지 봅니다.

평가 세트는 '정답이 정해진 사례 모음'입니다. 규칙을 고칠 때마다 돌려서 예전에 잡던 것을
놓치지 않는지(회귀) 확인합니다. 마지막 사례처럼 점검기가 놓치는 것은 '알려진 한계'로
표시하고 숨기지 않습니다.
"""
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location("draft_check", HERE / "08_draft_check.py")
dc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dc)

BODY = "이 글은 가상의 예시 본문입니다. 평가 세트가 길이 규칙에 걸리지 않도록 충분히 긴 문장을 반복해서 씁니다. " * 3
KNOWN_LIMITS = {"hype-variant"}


def main() -> int:
    cases = json.loads((HERE / "08_eval_cases.json").read_text(encoding="utf-8"))
    passed = known = unexpected = 0
    for c in cases:
        errors, _ = dc.check(c["text"].replace("__BODY__", BODY))
        got = "fail" if errors else "pass"
        ok = got == c["expect"]
        if ok:
            passed += 1
            tag = "OK "
        elif c["id"] in KNOWN_LIMITS:
            known += 1
            tag = "한계"
        else:
            unexpected += 1
            tag = "NG "
        print(f"{tag} {c['id']:14} 기대={c['expect']:4} 실제={got:4}  {c['note']}")
    print(f"결과: 기대대로 {passed}/{len(cases)}, 알려진 한계 {known}, 예상 밖 실패 {unexpected}")
    return 1 if unexpected else 0


if __name__ == "__main__":
    sys.exit(main())
