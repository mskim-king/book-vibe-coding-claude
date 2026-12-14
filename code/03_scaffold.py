"""03-7: 프로젝트 유형별 '시작 뼈대'(지침·설정·지도·스킬)를 한 번에 만들고, 만든 뼈대를 점검합니다.

사용법
  python code/03_scaffold.py                       # 인자 없음: 임시 폴더에 세 유형을 만들어 점검 (CI에서도 실행됨)
  python code/03_scaffold.py --type web --out ./my-site   # 실제 폴더에 만들기 (이미 있는 파일은 덮어쓰지 않음)
유형: web(웹페이지), python(파이썬 스크립트·데이터), writing(문서·글쓰기)

만드는 것 (모두 이 책의 설명용 기본값이며, 내 프로젝트에 맞게 고쳐 쓰세요)
  CLAUDE.md                      짧은 지침 + 프로젝트 지도 가져오기(@docs/PROJECT_MAP.md)
  docs/PROJECT_MAP.md            폴더 구조·실행/테스트 명령 (한 번 적고 계속 재사용)
  .claude/settings.json          .env 읽기 차단(deny)
  .claude/skills/<이름>/SKILL.md 유형별 스킬 2개 (description 만으로 쓰임새가 드러나게)
  .gitignore                     .env, settings.local.json 제외
표준 라이브러리와 git 만 사용합니다.
"""
import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path

TYPES = {
    "web": {
        "label": "웹페이지",
        "map": "- 화면: index.html, css/style.css, js/app.js\n- 열어 보기: index.html 을 브라우저로 열기\n- 확인: 브라우저에서 직접 눌러 보기 (자동 테스트 없음)",
        "rules": "- 문체: 화면 문구는 합니다체\n- 새 라이브러리를 추가하기 전에 먼저 물어볼 것",
        "skills": {
            "page-check": "웹페이지를 수정한 뒤 깨진 링크·빠진 이미지·모바일 폭 문제를 점검합니다. 화면을 바꾼 작업을 마칠 때 사용합니다.",
            "copy-style": "화면 문구를 합니다체와 짧은 문장으로 다듬습니다. 버튼·안내 문구를 새로 쓰거나 고칠 때 사용합니다.",
        },
    },
    "python": {
        "label": "파이썬 스크립트·데이터",
        "map": "- 코드: src/, 테스트: tests/, 데이터: data/ (원본은 수정 금지)\n- 실행: python src/main.py\n- 테스트: python -m unittest discover -s tests",
        "rules": "- 데이터 원본(data/)은 수정하지 말고 복사본으로 작업\n- 변경 뒤에는 테스트 명령을 실행해 결과를 보고할 것",
        "skills": {
            "run-tests": "테스트를 실행하고 실패한 항목만 요약합니다. 코드를 바꾼 뒤 확인이 필요할 때 사용합니다.",
            "data-summary": "CSV 데이터의 열·행 수·빈 값을 요약합니다. 새 데이터 파일을 처음 열어 볼 때 사용합니다.",
        },
    },
    "writing": {
        "label": "문서·글쓰기",
        "map": "- 원고: drafts/, 확정본: final/, 자료: refs/\n- 확정본은 사람이 검토한 뒤에만 옮김",
        "rules": "- 문체는 합니다체\n- 확인하지 못한 사실은 쓰지 말고 '확인하지 못함'으로 표시",
        "skills": {
            "proofread": "원고의 맞춤법·문체(합니다체)·중복 표현을 점검해 고칠 곳만 목록으로 보여 줍니다. 초안을 끝낸 뒤 사용합니다.",
            "source-check": "원고의 사실 주장마다 출처가 있는지 표로 정리합니다. 발행 전에 사용합니다.",
        },
    },
}


def write_new(path: Path, text: str) -> bool:
    """이미 있으면 덮어쓰지 않고 False."""
    if path.exists():
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return True


def scaffold(kind: str, out: Path) -> list[str]:
    t = TYPES[kind]
    made = []
    out.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "-c", "init.defaultBranch=main", "init", "-q"], cwd=out, check=True)
    files = {
        "CLAUDE.md": f"# {t['label']} 프로젝트\n\n@docs/PROJECT_MAP.md\n\n## 규칙\n{t['rules']}\n",
        "docs/PROJECT_MAP.md": f"## 프로젝트 지도\n{t['map']}\n",
        ".claude/settings.json": json.dumps({"permissions": {"deny": ["Read(./.env)", "Read(./.env.*)"]}}, indent=2) + "\n",
        ".gitignore": ".env\n.claude/settings.local.json\n",
    }
    for name, desc in t["skills"].items():
        files[f".claude/skills/{name}/SKILL.md"] = f"---\nname: {name}\ndescription: {desc}\n---\n\n## 할 일\n1. (여기에 단계별 절차를 적습니다)\n"
    for rel, text in files.items():
        if write_new(out / rel, text):
            made.append(rel)
    return made


def verify(out: Path) -> list[tuple[bool, str]]:
    r = []
    md = out / "CLAUDE.md"
    n = len(md.read_text(encoding="utf-8").splitlines()) if md.exists() else 0
    r.append((md.exists() and n <= 200, f"CLAUDE.md {n}줄 (200줄 이하 권장)"))
    imp = re.findall(r"^@(\S+)", md.read_text(encoding="utf-8"), re.M) if md.exists() else []
    r.append((bool(imp) and all((out / p).exists() for p in imp), f"가져오는 파일이 실제로 있음: {imp}"))
    try:
        s = json.loads((out / ".claude/settings.json").read_text(encoding="utf-8"))
        r.append(("Read(./.env)" in s["permissions"]["deny"], "settings.json 올바른 JSON + .env deny"))
    except (OSError, ValueError, KeyError):
        r.append((False, "settings.json 오류"))
    (out / ".env").write_text("EXAMPLE_KEY=dummy\n", encoding="utf-8")
    ig = subprocess.run(["git", "check-ignore", "-q", ".env"], cwd=out).returncode == 0
    r.append((ig, ".env 가 Git 에서 무시됨"))
    for sk in sorted((out / ".claude/skills").glob("*/SKILL.md")):
        txt = sk.read_text(encoding="utf-8")
        m = re.match(r"---\nname: ([a-z0-9-]{1,64})\ndescription: (.+)\n---\n", txt)
        ok = bool(m) and m.group(1) == sk.parent.name and len(m.group(2)) <= 1024 and "사용합니다" in m.group(2)
        r.append((ok, f"스킬 {sk.parent.name}: name·description 형식, '언제 쓰는지' 포함"))
    return r


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--type", choices=TYPES)
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.type:
        out = Path(a.out or f"./my-{a.type}")
        made = scaffold(a.type, out)
        print(f"{out} 에 {len(made)}개 파일을 만들었습니다 (이미 있던 파일은 건드리지 않음):")
        for m in made:
            print("  +", m)
        for ok, label in verify(out):
            print(f"  [{'OK' if ok else '확인'}] {label}")
        return
    with tempfile.TemporaryDirectory() as tmp:
        for kind in TYPES:
            out = Path(tmp) / kind
            made = scaffold(kind, out)
            res = verify(out)
            print(f"== {kind} ({TYPES[kind]['label']}): 파일 {len(made)}개 생성 ==")
            for m in made:
                print("  +", m)
            for ok, label in res:
                print(f"  [{'OK' if ok else '확인'}] {label}")
            print(f"  → {sum(ok for ok, _ in res)}/{len(res)} 통과\n")
        again = scaffold("web", Path(tmp) / "web")
        print(f"이미 만든 web 폴더에 다시 실행하면 새로 만드는 파일: {len(again)}개 (덮어쓰기 없음)")


if __name__ == "__main__":
    main()
