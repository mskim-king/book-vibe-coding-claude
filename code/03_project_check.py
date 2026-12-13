"""03-1·03-2 에서 보여 주는 '프로젝트 세팅 점검'을 임시 폴더에서 실제로 실행합니다.

'허술한 프로젝트'와 '갖춘 프로젝트'를 임시 폴더에 만들어 같은 점검을 돌립니다.
점검 항목은 이 책이 정한 것이며, 근거가 된 공식 문서 내용은 페이지에 따로 적었습니다.
  1. Git 저장소인가
  2. 지침 파일(CLAUDE.md 또는 .claude/CLAUDE.md)이 있고 200줄 이하인가 (공식: 파일당 200줄 이하 권장)
  3. .claude/settings.json 이 엄격한 JSON 인가 (주석·끝 쉼표 불가)
  4. .env 가 Git 에서 무시되는가 (git check-ignore)
  5. settings.local.json 이 Git 에서 무시되는가
  6. .env 읽기를 막는 deny 규칙이 있는가
표준 라이브러리와 git 만 사용합니다. 가상의 이름·메일을 쓰며 임시 폴더 밖은 건드리지 않습니다.
"""
import json
import subprocess
import tempfile
from pathlib import Path


def git(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-c", "init.defaultBranch=main", *args], cwd=cwd,
                          capture_output=True, text=True)


def ignored(cwd: Path, name: str) -> bool:
    return git(cwd, "check-ignore", "-q", name).returncode == 0


def check(root: Path) -> list[tuple[bool, str]]:
    res: list[tuple[bool, str]] = []
    is_repo = git(root, "rev-parse", "--is-inside-work-tree").returncode == 0
    res.append((is_repo, "Git 저장소"))

    md = next((p for p in (root / "CLAUDE.md", root / ".claude" / "CLAUDE.md") if p.exists()), None)
    if md is None:
        res.append((False, "지침 파일(CLAUDE.md)"))
    else:
        n = len(md.read_text(encoding="utf-8").splitlines())
        res.append((n <= 200, f"지침 파일 {md.relative_to(root)} ({n}줄, 200줄 이하 권장)"))

    sp = root / ".claude" / "settings.json"
    settings = None
    if not sp.exists():
        res.append((False, "설정 파일 .claude/settings.json"))
    else:
        try:
            settings = json.loads(sp.read_text(encoding="utf-8"))
            res.append((True, "설정 파일이 올바른 JSON"))
        except json.JSONDecodeError as e:
            res.append((False, f"설정 파일 JSON 오류: {e}"))

    res.append((is_repo and ignored(root, ".env"), ".env 가 Git 에서 무시됨"))
    res.append((is_repo and ignored(root, ".claude/settings.local.json"),
                "settings.local.json 이 Git 에서 무시됨"))

    deny = []
    if isinstance(settings, dict):
        deny = settings.get("permissions", {}).get("deny", [])
    res.append((any(r.startswith("Read(./.env") for r in deny), "deny 에 Read(./.env) 규칙"))
    return res


def report(title: str, root: Path) -> None:
    print(f"== {title} ==")
    results = check(root)
    for ok, label in results:
        print(f"  [{'OK' if ok else '확인'}] {label}")
    print(f"  → {sum(ok for ok, _ in results)}/{len(results)} 통과\n")


with tempfile.TemporaryDirectory() as tmp:
    # 1) 허술한 프로젝트: Git 없음, 지침 없음, 주석이 든 설정 파일
    bad = Path(tmp) / "bad"
    (bad / ".claude").mkdir(parents=True)
    (bad / ".env").write_text("EXAMPLE_KEY=dummy\n", encoding="utf-8")
    (bad / ".claude" / "settings.json").write_text(
        '{\n  // 주석은 안 됩니다\n  "permissions": {"deny": []}\n}\n', encoding="utf-8")
    report("허술한 프로젝트", bad)

    # 2) 갖춘 프로젝트
    good = Path(tmp) / "good"
    (good / ".claude").mkdir(parents=True)
    git(good, "init", "-q")
    (good / "CLAUDE.md").write_text(
        "# 프로젝트 안내\n\n- 테스트: `python -m unittest`\n- 문체: 합니다체\n", encoding="utf-8")
    (good / ".gitignore").write_text(".env\n.claude/settings.local.json\n", encoding="utf-8")
    (good / ".env").write_text("EXAMPLE_KEY=dummy\n", encoding="utf-8")
    (good / ".claude" / "settings.json").write_text(json.dumps({
        "$schema": "https://json.schemastore.org/claude-code-settings.json",
        "permissions": {"allow": ["Bash(python -m unittest *)"],
                        "deny": ["Read(./.env)", "Read(./.env.*)"]},
    }, indent=2) + "\n", encoding="utf-8")
    report("갖춘 프로젝트", good)
