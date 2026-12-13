"""주간 보고 초안이 사실 목록을 빠짐없이·바꾸지 않고 담았는지 확인합니다(사용량 없음).

확인 항목: 결정 문장의 핵심 단어, 할 일의 담당자·기한·내용 핵심어가 보고에 모두 있는지.
(의미까지 판단하지는 못합니다. 통과해도 사람이 읽어 확인해야 합니다.)
"""
import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location("weekly", HERE / "08_weekly_report.py")
weekly = importlib.util.module_from_spec(spec)
spec.loader.exec_module(weekly)


def norm(s: str) -> str:
    return re.sub(r"[\s'\"‘’“”]", "", s)


def verify(report: str, folder: Path = weekly.DEFAULT_DIR):
    decisions, tasks, _ = weekly.extract(folder)
    r = norm(report)
    missing = []
    for d in decisions:
        if norm(d) not in r:
            # 따옴표·공백만 달라도 통과하도록 정규화한 뒤, 문장 전체가 있는지 본다
            missing.append(f"결정 누락/변형: {d}")
    for t in tasks:
        for key in ("owner", "due", "what"):
            if norm(t[key]) not in r:
                missing.append(f"할 일 {key} 누락/변형: {t['owner']}/{t['due']}/{t['what']} → '{t[key]}'")
    return missing


def main(argv):
    if len(argv) < 2:
        print("사용법: python code/08_report_verify.py 보고서.md  (인자 없이 실행하면 안내만 출력)")
        return 0
    missing = verify(Path(argv[1]).read_text(encoding="utf-8"))
    for m in missing:
        print("❌", m)
    print("검증:", "통과" if not missing else f"{len(missing)}건 누락·변형")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
