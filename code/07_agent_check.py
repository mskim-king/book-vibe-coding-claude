"""서브에이전트 파일(.claude/agents/*.md) 점검기(사용량을 쓰지 않음).

공식 문서 기준(확인 2026-12-13):
- name, description 은 필수
- name 은 ':' 를 포함할 수 없고 '-' 로 시작할 수 없으며 256자 이하
- tools 는 쉼표로 구분한 문자열 또는 YAML 목록
이 책의 권장(공식 요구 아님): 이름은 소문자-하이픈, 설명은 '언제 쓰는지' 포함,
읽기 전용 에이전트는 Write/Edit 를 주지 않기.
"""
import re
import sys
from pathlib import Path

KNOWN_TOOLS = {"Read", "Write", "Edit", "Grep", "Glob", "Bash", "WebFetch",
               "WebSearch", "Agent", "NotebookEdit"}


def parse(text: str):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta


def check(path: Path):
    errors, warns = [], []
    meta = parse(path.read_text(encoding="utf-8"))
    if meta is None:
        return ["맨 위에 --- 로 둘러싼 머리말이 없습니다"], warns
    name = meta.get("name", "")
    if not name:
        errors.append("name 이 없습니다(필수)")
    else:
        if ":" in name:
            errors.append("name 에 ':' 를 쓸 수 없습니다")
        if name.startswith("-"):
            errors.append("name 은 '-' 로 시작할 수 없습니다")
        if len(name) > 256:
            errors.append("name 이 256자를 넘습니다")
        if not re.fullmatch(r"[a-z0-9-]+", name):
            warns.append("이름은 소문자·숫자·하이픈을 권장합니다(이 책의 권장)")
    if not meta.get("description"):
        errors.append("description 이 없습니다(필수)")
    tools = meta.get("tools")
    if tools:
        if "," not in tools and " " in tools.strip():
            warns.append("tools 는 쉼표로 구분합니다(공식 문서의 형식은 쉼표 구분 문자열 또는 목록)")
        names = {t.strip().split("(")[0] for t in tools.split(",")}
        for t in names - KNOWN_TOOLS:
            if t and not t.startswith("mcp__"):
                warns.append(f"알 수 없는 도구 이름: {t}")
        if "read-only" in meta.get("description", "").lower() and names & {"Write", "Edit"}:
            warns.append("읽기 전용이라고 쓰고 쓰기 도구를 줬습니다")
    else:
        warns.append("tools 가 없으면 사용 가능한 모든 도구를 물려받습니다(공식 문서)")
    return errors, warns


def main(argv):
    paths = [Path(a) for a in argv[1:]] or sorted(Path(__file__).parent.glob("agent_demo/*/*.md"))
    bad = 0
    for p in paths:
        errors, warns = check(p)
        status = "오류" if errors else ("주의" if warns else "통과")
        print(f"[{status}] {p.relative_to(Path(__file__).parent) if p.is_absolute() else p}")
        for e in errors:
            print("   ❌", e)
        for w in warns:
            print("   ⚠", w)
        bad += bool(errors)
    if argv[1:]:
        return 1 if bad else 0
    # 인자가 없으면 데모 모드: good 은 통과, bad 는 오류가 나야 정상
    return 0 if bad == 1 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
