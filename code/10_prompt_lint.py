"""요청 점검기(사용량 없음): 요청문에 '다시 쓰기 7가지'가 몇 개 들어 있는지 세어 봅니다.

주의: 키워드로 세는 **거친 휴리스틱**입니다. 점수가 높다고 좋은 요청이라는 뜻은 아니고,
빠진 요소를 떠올리게 하는 체크리스트로만 쓰세요(이 책의 권장 틀이며 공식 기준이 아님).
사용법: python code/10_prompt_lint.py "요청문"   (인자가 없으면 데모 두 건)
"""
import re
import sys

CHECKS = [
    ("1 대상", r"[\w./-]+\.(py|js|ts|md|json|yaml|yml|css|html)\b|\w+\(\)|함수|파일|폴더|클래스",
     "어느 파일·함수인지 적었나"),
    ("2 증상과 기대", r"\d+|기대|대신|아니라|돌려|나옵니다|나와야|오류|에러|실패",
     "지금 무슨 일이 일어나고 무엇이 되어야 하는지(구체적 값)"),
    ("3 완료 기준", r"통과|테스트|실행(해|하|결과)|명령|확인해|검사|빌드",
     "끝났는지 확인할 방법(명령·테스트)"),
    ("4 범위 제한", r"만 고쳐|만 수정|수정하지|건드리지|바꾸지|하지 마|금지|외에는",
     "건드리면 안 되는 것"),
    ("5 한 번에 한 가지", r"먼저|우선|그다음|한 가지|하나만|단계",
     "일을 쪼갰나(순서·하나만)"),
    ("6 증거 요구", r"그대로 보여|출력|결과를 보여|명령과|증거",
     "실행한 명령과 출력을 보여 달라고 했나"),
    ("7 모르면 먼저", r"계획|먼저 물어|되물|확인이 필요|질문",
     "모호하면 먼저 계획·질문을 요청했나"),
]


def lint(text: str):
    return [(name, bool(re.search(pat, text)), hint) for name, pat, hint in CHECKS]


def show(label: str, text: str):
    res = lint(text)
    n = sum(ok for _, ok, _ in res)
    print(f"[{label}] {n}/7  {text}")
    for name, ok, hint in res:
        print(f"   {'✔' if ok else '·'} {name}" + ("" if ok else f"  ← {hint}"))
    return n


def main(argv):
    if len(argv) > 1:
        show("입력", " ".join(argv[1:]))
        return 0
    a = show("모호한 요청", "shop.py 가 이상해. 고쳐 줘.")
    b = show("다시 쓴 요청",
             "shop.py 의 total(prices, discount_percent) 이 10% 할인(10)을 줄 때 2700 이 아니라 잘못된 값을 돌려줍니다. "
             "test_shop.py 의 테스트가 모두 통과하도록 shop.py 만 고쳐 주세요. test_shop.py 는 수정하지 마세요. "
             "끝나면 'python -m unittest -q' 실행 결과를 그대로 보여 주세요.")
    return 0 if b > a else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
