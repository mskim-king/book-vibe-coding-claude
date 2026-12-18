"""05-4: 스킬(SKILL.md)을 점검하는 이 책의 교육용 도구.

점검 항목에는 두 종류가 있습니다.
  [공식] 공식 문서에 적힌 규칙
    - 스킬 작성 모범 사례: name 은 64자 이하의 소문자·숫자·하이픈, 'anthropic'·'claude' 포함 불가,
      description 은 비어 있지 않고 1,024자 이하, XML 태그 불가, 본문 500줄 이하,
      description 은 3인칭으로, '무엇을 하는지'와 '언제 쓰는지'를 함께 적기, 경로는 슬래시(/) 사용
    - Claude Code: frontmatter 는 파일 첫 줄에서 시작, 목록에서 description 은 1,536자까지만 사용
  [책] 이 책이 만든 간단한 휴리스틱(공식 규칙이 아님)
    - '언제 쓰는지'를 나타내는 말(사용합니다·때·use when 등)이 있는가
    - 1인칭·2인칭 표현(I, you, 저는, 제가, 당신)이 있는가
표준 라이브러리만 사용합니다.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent / "skill_demo"


def parse(text: str):
    """아주 단순한 frontmatter 해석(키: 값 한 줄 형식만)."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text, "frontmatter 가 첫 줄에서 시작하지 않음"
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        return None, text, "frontmatter 닫는 --- 가 없음"
    meta = {}
    for ln in lines[1:end]:
        if ":" in ln:
            k, v = ln.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, "\n".join(lines[end + 1:]), None


def check(skill_dir: Path):
    out = []  # (구분, 통과 여부, 설명)
    md = skill_dir / "SKILL.md"
    if not md.exists():
        return [("공식", False, "SKILL.md 가 없음")]
    meta, body, err = parse(md.read_text(encoding="utf-8"))
    if meta is None:
        return [("공식", False, err)]
    name = meta.get("name", skill_dir.name)
    desc = meta.get("description", "")

    out.append(("공식", len(name) <= 64 and re.fullmatch(r"[a-z0-9-]+", name) is not None,
                f"name '{name}': 64자 이하, 소문자·숫자·하이픈만"))
    out.append(("공식", not re.search(r"anthropic|claude", name.lower()),
                "name 에 예약어(anthropic, claude)가 없음"))
    out.append(("공식", 0 < len(desc) <= 1024, f"description 이 비어 있지 않고 1,024자 이하 ({len(desc)}자)"))
    out.append(("공식", not re.search(r"<[^>]+>", desc), "description 에 XML 태그가 없음"))
    n = len(body.splitlines())
    out.append(("공식", n <= 500, f"본문 500줄 이하 ({n}줄)"))
    out.append(("공식", "\\" not in body, "본문에 역슬래시 경로(Windows 식)가 없음"))
    first_person = re.search(r"\b(I|you|your)\b|저는|제가|당신", desc, re.I)
    out.append(("책", not first_person, "description 이 1·2인칭이 아님(3인칭 권장)"))
    when = re.search(r"사용합니다|사용할 때|요청할 때|\bwhen\b|\buse\b", desc, re.I)
    out.append(("책", bool(when), "description 에 '언제 쓰는지'가 들어 있음"))
    return out


bad_total = 0
for kind in (sys.argv[1:] or ("good", "bad")):
    for d in sorted((HERE / kind).iterdir()):
        print(f"== {kind}/{d.name} ==")
        res = check(d)
        for tag, ok, label in res:
            print(f"  [{'OK' if ok else '확인'}] ({tag}) {label}")
        print(f"  → {sum(ok for _, ok, _ in res)}/{len(res)} 통과\n")
