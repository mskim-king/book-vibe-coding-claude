"""회의록(가상 데이터)에서 결정·할 일을 뽑아 주간 보고의 '사실 목록'을 만듭니다(사용량 없음).

LLM 이 문장을 다듬더라도, 사실(결정·담당자·기한)이 빠지거나 바뀌지 않았는지
08_report_verify 단계에서 기계로 확인합니다. 형식: '- 할 일: 담당 / 기한 / 내용'
"""
import re
import sys
from pathlib import Path

DEFAULT_DIR = Path(__file__).parent / "doc_demo" / "meetings"


def extract(folder: Path):
    decisions, tasks, memos = [], [], []
    for f in sorted(folder.glob("*.md")):
        for line in f.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^- (결정|할 일|메모): (.*)$", line)
            if not m:
                continue
            kind, body = m.groups()
            if kind == "결정":
                decisions.append(body)
            elif kind == "할 일":
                owner, due, what = [x.strip() for x in body.split("/", 2)]
                tasks.append({"owner": owner, "due": due, "what": what})
            else:
                memos.append(body)
    return decisions, tasks, memos


def facts_text(folder: Path = DEFAULT_DIR) -> str:
    decisions, tasks, memos = extract(folder)
    out = ["[결정]"] + [f"- {d}" for d in decisions]
    out += ["[할 일]"] + [f"- {t['owner']} / {t['due']} / {t['what']}" for t in tasks]
    out += ["[메모]"] + [f"- {m}" for m in memos]
    return "\n".join(out)


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_DIR
    print(facts_text(folder))
