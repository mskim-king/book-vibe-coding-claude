"""프로젝트 점검기(사용량 없음): 팀에서 같이 쓰기 전에 보는 최소 안전 점검.

점검 항목은 이 책의 권장이며 공식 요구가 아닙니다. 근거가 되는 공식 문서 내용:
- .claude/settings.json 은 커밋해 팀이 공유하고, 개인 설정은 .claude/settings.local.json (설정 문서)
- CLAUDE.local.md 는 .gitignore 에 넣으라고 안내(메모리 문서)
- permissions.deny 의 Read(./.env) 규칙으로 .env 읽기를 막는 예(설정 문서)
- CLAUDE.md 는 200줄 이하 권장(비용 관리 문서)
예외: 루트의 .audit-allow 에 적힌 경로(글로브)는 비밀 검사에서 건너뜁니다. 가짜 값을 일부러 둔 시험 파일용이며,
      무엇을 예외로 둘지는 사람이 확인해서 정합니다.
사용법: python code/09_project_audit.py [프로젝트 폴더]   (인자 없으면 good/bad 데모)
"""
import fnmatch
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
SECRET_PATTERNS = [
    (r"\bghp_[A-Za-z0-9]{20,}", "GitHub 토큰 모양"),
    (r"\bsk-[A-Za-z0-9_-]{16,}", "sk- 키 모양"),
    (r"(?i)\b(api[_-]?key|secret|token|password)\b\s*[:=]\s*[\"'][^\"']{8,}[\"']", "키·비밀번호 대입 모양"),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "개인 키 헤더"),
]
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv"}
TEXT_EXT = {".py", ".js", ".ts", ".json", ".yaml", ".yml", ".md", ".txt", ".env", ".sh", ".toml", ".ini", ""}


def read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:
        return {"__error__": str(e)}


def audit(root: Path):
    errors, warns = [], []
    gi = (root / ".gitignore")
    gi_text = gi.read_text(encoding="utf-8") if gi.exists() else ""
    gi_lines = {l.strip() for l in gi_text.splitlines()}
    if not any(l in gi_lines for l in (".env", ".env*", "*.env")):
        errors.append(".gitignore 에 .env 가 없습니다(비밀 정보 파일이 커밋될 수 있음)")
    for name in (".claude/settings.local.json", "CLAUDE.local.md"):
        if not any(name in l or name.split("/")[-1] in l for l in gi_lines):
            warns.append(f".gitignore 에 {name} 가 없습니다(개인 설정이 공유될 수 있음)")

    st = root / ".claude" / "settings.json"
    if st.exists():
        s = read_json(st)
        if "__error__" in s:
            errors.append(f".claude/settings.json 이 올바른 JSON 이 아닙니다: {s['__error__']}")
        else:
            perm = s.get("permissions", {})
            deny = perm.get("deny", [])
            if not any(str(d).startswith("Read(./.env") for d in deny):
                warns.append("permissions.deny 에 Read(./.env) 규칙이 없습니다")
            if any(a in ("Bash", "Bash(*)") for a in perm.get("allow", [])):
                errors.append("permissions.allow 에 범위 없는 Bash 가 있습니다(모든 셸 명령 허용)")
    else:
        warns.append(".claude/settings.json 이 없습니다(팀 공유 설정 없음)")

    cm = root / "CLAUDE.md"
    if cm.exists():
        n = len(cm.read_text(encoding="utf-8").splitlines())
        if n > 200:
            warns.append(f"CLAUDE.md 가 {n}줄입니다(200줄 이하 권장)")
    else:
        warns.append("CLAUDE.md 가 없습니다")

    allow_file = root / ".audit-allow"
    allow = [l.strip() for l in allow_file.read_text(encoding="utf-8").splitlines()
             if l.strip() and not l.startswith("#")] if allow_file.exists() else []
    for p in sorted(root.rglob("*")):
        if not p.is_file() or any(part in SKIP_DIRS for part in p.parts):
            continue
        rel = p.relative_to(root).as_posix()
        if any(fnmatch.fnmatch(rel, pat) for pat in allow):
            continue  # 사람이 '가짜 값'이라고 확인해 예외로 적어 둔 파일
        if p.suffix.lower() not in TEXT_EXT or p.stat().st_size > 500_000:
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except Exception:
            continue
        for pat, label in SECRET_PATTERNS:
            if re.search(pat, text):
                errors.append(f"{p.relative_to(root)}: {label} 발견(실제 키라면 폐기하고 교체)")
                break
    return errors, warns


def report(root: Path, label=None):
    errors, warns = audit(root)
    status = "오류" if errors else ("주의" if warns else "통과")
    print(f"[{status}] {label or root}")
    for e in errors:
        print("   ❌", e)
    for w in warns:
        print("   ⚠", w)
    return bool(errors)


def main(argv):
    if len(argv) > 1:
        return 1 if report(Path(argv[1]).resolve()) else 0
    good = report(HERE / "team_demo" / "good", "team_demo/good")
    bad = report(HERE / "team_demo" / "bad", "team_demo/bad")
    return 0 if (not good and bad) else 1  # 데모: good 통과, bad 오류가 정상


if __name__ == "__main__":
    sys.exit(main(sys.argv))
