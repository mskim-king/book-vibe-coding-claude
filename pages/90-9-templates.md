<!--
**상태**: 🔵 검토 중
**분류**: 90. 부록
**태그**: #부록 #템플릿 #설정
**작성일**: 2026-12-13
-->
> 📅 **최종 확인**: 2026-12-13

새 프로젝트를 시작할 때 **복사해서 쓰는 파일 모음**입니다. 모두 이 책의 `code/` 예제나 본문(03-1, 07-4)에서 가져온 것이고, 값은 **가상**입니다. 내 프로젝트에 맞게 고치고, 비밀 정보는 어떤 파일에도 넣지 마세요.

![시작 템플릿 — 만화](../assets/p90-9-comic-templates.png)

## 요약

- 최소 구성: `.gitignore` + `CLAUDE.md` + `.claude/settings.json`(03-1).
- 팀이면 설정을 **커밋**하고, 개인 파일(`settings.local.json`, `CLAUDE.local.md`)은 `.gitignore`(09-3).
- 템플릿을 넣은 뒤 `python code/03_project_check.py`류 점검과 `/status`로 읽히는지 확인합니다.

[TOC]

최소 구성을 그림으로 정리하면 다음과 같습니다.

![템플릿 최소 구성 — 카드](../assets/p90-9-cards-min.png)

## 1. `.gitignore`(`code/team_demo/good/.gitignore`)

```text
.env
.env.*
.claude/settings.local.json
CLAUDE.local.md
```

`.env.example`(가짜 값, 예: `API_URL=https://example.com`)은 올려도 되도록 `!.env.example`을 더하는 식으로 예외를 둘 수 있습니다(09-2의 팀 견본 참고).

## 2. `CLAUDE.md`(견본, 가상)

```text
# 프로젝트 지침

- 테스트: [내 테스트 명령]
- 커밋 전에 [린트 명령]을 실행한다
- 비밀 정보는 코드에 쓰지 않는다
- [코드 표준: 예) 들여쓰기는 2칸]
- 꼭 지켜야 하는 일은 지침이 아니라 권한·훅으로 막는다(03-3)
```

짧게(200줄 이하) 유지합니다. 지침은 강제가 아닙니다(03-3).

## 3. `.claude/settings.json` — 권한(`code/team_demo/good/.claude/settings.json`)

```json
{
  "permissions": {
    "allow": ["Bash(npm run test *)"],
    "deny": ["Read(./.env)", "Read(./.env.*)", "Bash(git push *)"]
  }
}
```

`allow`에는 **묻지 않고 실행해도 되는 안전한 명령**만 넣고, 내 프로젝트의 테스트 명령으로 바꿉니다. JSON에는 주석·끝 쉼표를 넣을 수 없습니다(03-2).

## 4. 훅 추가(07-4)

`.claude/block_danger.py`로 `code/hook_demo/block_danger.py`를 복사하고(위험한 Bash 명령을 종료 코드 2로 막음) 설정에 다음을 더합니다.

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          { "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/block_danger.py\"" }
        ]
      }
    ]
  }
}
```

먼저 클로드 없이 직접 시험하세요(07-4). 훅은 내 권한으로 실행되는 코드이므로 출처를 모르는 것은 켜지 않습니다.

## 5. 스킬·서브에이전트·에이전트 설계 카드

- 스킬: E(스킬 레시피)의 기본 틀 또는 `code/skill_demo/good/meeting-notes/SKILL.md`
- 서브에이전트: F의 `readonly-reviewer.md`(`tools`를 필요한 것만)
- 에이전트 설계 카드: F의 `blog_agent.json`
- 유형별 시작 뼈대(지도·지침·설정·스킬 2개): `python code/03_scaffold.py --type web|python|writing --out ./내폴더`(03-7)

## 6. MCP 서버 연결(04-2)

팀과 공유하려면 프로젝트 범위로 연결합니다. 예(`code/mcp_demo/notes_server.py`의 가상 서버):

```bash
claude mcp add notes --scope project --env NOTES_ROOT=./notes -- python code/mcp_demo/notes_server.py
```

프로젝트 범위의 서버는 `.mcp.json`에 저장되고 **처음 쓸 때 승인**이 필요합니다(04-2). 연결 전에 04-5의 여섯 가지 질문(출처·권한·보내는 데이터·외부 글 읽기·비용·제거 가능성)을 묻습니다.

## 👣 따라 하기

1. 빈 폴더에서 `git init` 후 1~3절 파일을 만듭니다(03-1의 ①~④).
2. `python code/03_project_check.py`로 여섯 항목을 점검합니다.
3. 팀이면 `.claude/settings.json`과 `CLAUDE.md`만 커밋하고 개인 파일은 `.gitignore`에 둡니다.

## 🆘 막힐 때

| 증상 | 확인할 것 |
|---|---|
| 설정이 적용되지 않음 | JSON 문법(주석·끝 쉼표), `/status`의 설정 출처(03-2) |
| `.env`가 `git status`에 보임 | `.gitignore` 위치, 이미 커밋됐는지(03-1). 커밋됐다면 키 폐기 |
| 훅이 안 막음 | 종료 코드가 2인지, 스크립트 경로(07-4) |

## ➡️ 다음 단계로

쓸 만한 스킬을 찾는다면 J(스킬 목록)로 가세요.

## 근거·출처

| 구분 | 출처 | 위치 | 비고 |
|---|---|---|---|
| 직접 실행 | `code/team_demo/good/`, `code/hook_demo/`, `code/03_project_check.py` | 03-1, 07-4, 09-3 | 2026-12-13 |
| 본문 재정리 | 03-1~03-4, 04-2, 07-4, 09-3 | 각 절 | 값은 가상. 공식 문서 근거는 각 페이지 |
| 확인하지 못함 | `.mcp.json`을 직접 작성하는 형식 | — | 이 책은 `claude mcp add`로만 만들었음 |

## 관련 페이지

- 03-1. 🟢 프로젝트 첫 세팅: 처음 5분 체크리스트
- 09-3. 🔴 팀에서 쓰기: 규칙 공유·코드 리뷰·운영
- 07-4. 🔴 훅과 자동 검사
- 03-7. 🟡 프로젝트 구성 만들기: 유형별 폴더·지침·스킬 한 번에 세팅
