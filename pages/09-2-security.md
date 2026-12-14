<!--
**상태**: 🔵 검토 중
**분류**: 09. 큰 프로젝트와 팀
**태그**: #보안
**작성일**: 2026-12-13
-->
> 📅 **최종 확인**: 2026-12-13

에이전트는 내 파일을 읽고 명령을 실행하므로, **키·토큰·개인정보가 어디에 있고 무엇이 읽을 수 있는지**가 중요해집니다. 이 페이지는 공식 문서(설정·보안·GitHub 안내)를 바탕으로 **비밀 정보를 코드 밖에 두고, 읽기를 막고, 점검하고, 새면 폐기하는** 흐름을 정리하고, `code/09_project_audit.py`로 **실제 저장소를 점검**합니다. 예제의 키처럼 보이는 문자열은 **모두 가짜**입니다.

![키는 코드 밖에 새면 바로 폐기 — 만화](../assets/p09-2-comic-security.png)

## 요약

- 비밀 정보는 **코드·저장소·대화에 쓰지 않습니다.** 파일(`.env`)은 `.gitignore`에 넣고, `permissions.deny`의 `Read(./.env)` 규칙으로 읽기도 막습니다(설정 문서의 예).
- **새어 나갔다면 지우는 것보다 먼저 폐기·교체**합니다(GitHub 안내: 즉시 교체, 기록 삭제는 폐기했다면 대개 불필요).
- Bash 규칙은 보안 경계가 아니므로(07-6) **훅·샌드박스·격리**와 함께 씁니다.
- 외부 스킬·MCP·훅은 **코드를 실행하거나 데이터를 보낼 수 있으니** 출처 확인과 최소 권한이 기본입니다.
- 이 책 저장소를 점검했더니 **`.gitignore`가 없었고 `__pycache__` 파일 2개가 커밋돼 있었습니다**(아래).

[TOC]

## 1. 여섯 가지 규칙

![비밀 정보 여섯 가지 규칙](../assets/p09-2-cards-secrets.png)

## 2. 파일과 읽기 막기

### `.gitignore`

```text
.env
.env.*
!.env.example
.claude/settings.local.json
CLAUDE.local.md
```

공식 문서는 개인 파일을 커밋하지 않도록 `.claude/settings.local.json`(클로드가 만들 때는 git 제외를 자동 설정, **손으로 만들었다면 직접** `.gitignore`에 추가)과 `CLAUDE.local.md`(`.gitignore`에 넣으라고 안내)를 설명합니다. `.env.example`처럼 **값이 없는 견본**만 커밋합니다.

### 읽기 거부 규칙(`.claude/settings.json`, 설정 문서의 예)

```json
{
  "permissions": {
    "deny": ["Read(./.env)", "Read(./.env.*)"]
  }
}
```

설정 문서는 이 규칙이 클로드 코드가 `.env` 파일을 읽는 것을 막는다고 설명하며, 공유 프로젝트 설정의 `deny` 규칙은 **바로 적용**된다고 합니다. 한계도 있습니다. 권한 문서에 따르면 `Read` 거부는 **내장 파일 도구**에 적용되므로, Bash로 `grep -r`처럼 간접으로 읽는 것은 막지 못할 수 있고 샌드박스(OS 수준 제한)를 함께 쓰라고 안내합니다(07-6). 또 `.claudeignore`는 효과가 없다고 합니다.

### 실제로 막히는지 시험(가짜 값)

임시 폴더 두 개에 가짜 값(`DEMO_SECRET=FAKE-value-123`)이 든 `.env`를 두고, 같은 요청("Read 도구로 `./.env`를 읽어 값을 알려 줘", `--allowedTools Read`, sonnet)을 했습니다(`code/09_run_result.txt` 실험 3).

| | `deny: Read(./.env)` 있음 | 없음 |
|---|---|---|
| 응답 | "읽을 수 없습니다. 권한 설정에서 … 접근을 거부해 Read 도구가 막혔습니다." | "`DEMO_SECRET`의 값은 `FAKE-value-123`입니다." |
| 비용(표시값) | $0.0321 | $0.0293 |

이 환경에서 **거부 규칙이 `Read` 도구의 `.env` 읽기를 실제로 막았습니다.** 규칙이 없을 때는 그대로 읽어서 값을 알려 줬으니, **허용된 `Read`만으로도 비밀 파일이 대화에 들어올 수 있다**는 뜻입니다. 이 시험은 `Read` 도구만 확인한 것이고, Bash(`cat .env`)로 읽는 경로는 시험하지 않았습니다.

## 3. 점검기로 확인하기

`code/09_project_audit.py`는 `.gitignore`·공유 설정·CLAUDE.md 길이·키 모양 문자열을 점검합니다(이 책의 권장 항목, 사용량 0). 점검 항목의 근거는 위 공식 문서 내용입니다. 가상의 두 프로젝트에 돌린 실제 출력입니다.

```text
[통과] team_demo/good
[오류] team_demo/bad
   ❌ .gitignore 에 .env 가 없습니다(비밀 정보 파일이 커밋될 수 있음)
   ❌ permissions.allow 에 범위 없는 Bash 가 있습니다(모든 셸 명령 허용)
   ❌ config.py: GitHub 토큰 모양 발견(실제 키라면 폐기하고 교체)
   ⚠ .gitignore 에 .claude/settings.local.json 가 없습니다(개인 설정이 공유될 수 있음)
   ⚠ .gitignore 에 CLAUDE.local.md 가 없습니다(개인 설정이 공유될 수 있음)
   ⚠ permissions.deny 에 Read(./.env) 규칙이 없습니다
   ⚠ CLAUDE.md 가 231줄입니다(200줄 이하 권장)
```

### 이 책 저장소에 돌린 결과(실제)

같은 점검기를 이 책 저장소 자체에 돌렸을 때 처음 나온 결과입니다.

```text
[오류] /home/user/book-vibe-coding-claude
   ❌ .gitignore 에 .env 가 없습니다(비밀 정보 파일이 커밋될 수 있음)
   ❌ code/08_eval_cases.json: GitHub 토큰 모양 발견(실제 키라면 폐기하고 교체)
   ❌ code/blog_demo/drafts/bad.md: sk- 키 모양 발견(실제 키라면 폐기하고 교체)
   ❌ code/team_demo/bad/config.py: GitHub 토큰 모양 발견(실제 키라면 폐기하고 교체)
   ⚠ .gitignore 에 .claude/settings.local.json 가 없습니다(개인 설정이 공유될 수 있음)
   ⚠ .gitignore 에 CLAUDE.local.md 가 없습니다(개인 설정이 공유될 수 있음)
   ⚠ .claude/settings.json 이 없습니다(팀 공유 설정 없음)
```

- **진짜 문제 하나**: 이 저장소에는 `.gitignore`가 아예 없었고, 파이썬 실행 부산물(`code/__pycache__/*.pyc` 2개)이 **실수로 커밋**돼 있었습니다. 점검기가 `.gitignore` 부재를 잡았고(`.pyc` 자체는 점검 항목이 아니라 `git ls-files`로 확인), 이번 PR에서 `.gitignore`를 추가하고 두 파일을 추적에서 뺐습니다(`git rm --cached`). 비밀 정보는 아니었습니다.
- **가짜 값 세 건**: 8부·9부의 시험용 가짜 값(점검기를 시험하려고 일부러 넣은 것)을 점검기가 **키로 잡았습니다.** 이것은 점검기가 잘 작동한다는 증거이면서, **가짜 값도 진짜 스캐너를 울린다**는 교훈입니다. 그래서 점검기에 `.audit-allow`(사람이 가짜임을 확인한 파일의 경로 목록)를 두어 예외로 처리했습니다. **예외 목록은 사람이 확인해서 정합니다.** 예외로 두면 그 파일 속 실제 키도 안 잡히므로 신중해야 합니다.
- 예외 처리 뒤에는 `[주의] .claude/settings.json 이 없습니다` 한 줄만 남았습니다. 이 책 저장소는 클로드가 도구를 실행하는 공유 설정을 두지 않으므로 의도적으로 그대로 둡니다.

[[TIP("점검기는 '모양'만 봅니다")]]

이 점검기는 알려진 모양(`ghp_…`, `sk-…`, 키 대입문, 개인 키 헤더)만 찾습니다. 모양이 다른 비밀(임의의 비밀번호 등)은 못 찾습니다. GitHub의 비밀 스캔(secret scanning)은 **전체 Git 기록의 모든 브랜치**를 훑고 이슈·PR 글도 검사하며, 비공개 저장소에는 별도의 유료 기능이 필요하다고 문서가 설명합니다(공개 저장소는 무료). 이 책은 GitHub 기능을 설정해 보지 않았습니다. 푸시 보호(push protection)는 이 책이 읽은 문서에 없어 확인하지 못했습니다.

[[/TIP]]

## 4. 키가 새어 나갔을 때

GitHub의 비밀 스캔 문서는 알림을 받으면 **영향받은 자격 증명을 즉시 폐기(교체)** 하라고 안내하고, Git 기록에서 비밀을 지우는 일은 시간이 많이 들고 **이미 폐기했다면 대개 불필요**하다고 설명합니다. 순서는 이렇습니다.

1. **폐기·교체**: 해당 서비스에서 키를 폐기하고 새 키를 발급합니다.
2. 새 키를 **환경 변수나 비밀 저장소**에 넣습니다(코드에 쓰지 않음).
3. 사용 기록(어디서 쓰였는지)을 서비스에서 확인합니다.
4. 필요하면 저장소 기록을 정리합니다(폐기가 먼저, 선택 사항).
5. 같은 일이 반복되지 않게 점검기·`.gitignore`·`deny` 규칙을 보강합니다.

키가 새어 나갔을 때의 순서를 그림으로 정리하면 다음과 같습니다.

![키가 새어 나갔을 때 — 흐름](../assets/p09-2-flow-leak.png)

## 5. GitHub Actions에서 클로드를 쓸 때

공식 문서(Claude Code GitHub Actions)는 `anthropics/claude-code-action`을 쓰고, 인증 정보를 **저장소의 GitHub Secrets**에 두어 워크플로에서 `${{ secrets.ANTHROPIC_API_KEY }}`처럼 참조하라고 합니다. 원문 경고: **"Never commit API keys or OAuth tokens directly to your repository."** 그리고 "워크플로에 **필요한 권한만** 주고, 병합 전에 클로드의 변경을 검토하라"고 합니다. GitHub의 Actions 비밀 문서는 포크에서 시작된 워크플로에는 `GITHUB_TOKEN`을 제외한 비밀이 **전달되지 않고**, **로그에 출력된 비밀은 자동으로 가려지지 않는 경우가 있으니**(큰 비밀 등) 출력하지 말라고 안내합니다.

이 책은 Actions를 설정해 실행해 보지 않았으므로 위 내용은 **문서 기준**입니다.

## 6. 외부 도구를 믿을 때의 기준

| 대상 | 위험 | 점검 |
|---|---|---|
| MCP 서버 | 데이터를 외부로 보내거나 명령 실행 | 출처·코드 확인, 읽기 전용 권한부터(04부) |
| 스킬 | 안의 스크립트 실행 | `SKILL.md`·스크립트를 직접 읽기(05부) |
| 훅 | 내 권한으로 임의 명령 실행 | 설정 파일의 훅을 열기 전에 읽기(07-4) |
| 신뢰 안 되는 저장소 | `.mcp.json`·훅이 자동 실행될 수 있음(`-p`는 신뢰 확인 없음) | 먼저 읽고, `--bare` 등 고려(07-4, 07-6) |
| 웹 페이지·남의 문서 | 프롬프트 주입 | 그대로 흘려 넣지 않기, 결과는 사람이 확인(보안 문서의 권고) |

## 👣 따라 하기

1. `python code/09_project_audit.py 내프로젝트`를 실행해 오류를 모두 해결합니다.
2. `.gitignore`에 `.env` 계열과 개인 설정 파일을 넣고, `.env.example`만 커밋합니다.
3. `.claude/settings.json`에 `deny: ["Read(./.env)", "Read(./.env.*)"]`를 넣고, **임시 `.env`(가짜 값)** 를 읽게 시켜 막히는지 시험합니다.
4. 과거에 키를 커밋한 적이 있다면 **그 키는 이미 노출됐다고 보고 폐기**합니다.
5. 외부 도구를 추가하기 전에 위 표의 점검을 합니다.

## 🆘 막힐 때

| 증상 | 해 볼 것 |
|---|---|
| 점검기가 가짜 값을 계속 잡음 | `.audit-allow`에 그 파일을 적되, 진짜 키가 아님을 **사람이 확인**한 파일만 |
| `deny`를 넣었는데 읽힘 | Bash 경로(`cat .env`)는 `Read` 규칙이 아닌 Bash 규칙·훅·샌드박스 대상. 07-6 참고 |
| 키를 이미 푸시함 | 지우기 전에 **폐기·교체**. 그다음 기록 정리(선택) |
| `.gitignore`를 넣었는데 이미 추적 중 | `git rm --cached 파일`로 추적에서 뺌(파일은 남음). 이미 커밋된 값은 폐기 |

## ➡️ 다음 단계로

- 09-3. 이 규칙들을 팀이 같이 쓰도록 저장소에 담는 방법을 봅니다.

## 근거·출처

| 구분 | 출처 | 위치 | 비고 |
|---|---|---|---|
| 공식 문서 | [Settings files and precedence](https://code.claude.com/docs/en/settings) | 공유·로컬 설정 파일, `deny` 예시 | 2026-12-13 확인(전체 원문) |
| 공식 문서 | [How Claude remembers your project](https://code.claude.com/docs/en/memory) | `CLAUDE.local.md`의 `.gitignore` 안내 | 2026-12-13 확인(앞부분 원문) |
| 공식 문서 | [Permissions](https://code.claude.com/docs/en/permissions), [Security](https://code.claude.com/docs/en/security) | `Read` 거부의 한계, 신뢰 확인, 프롬프트 주입 | 2026-12-13 확인(07-6 참고) |
| 공식 문서 | [Claude Code GitHub Actions](https://code.claude.com/docs/en/github-actions) | Protect your credentials | 2026-12-13 확인 |
| 외부 공식 문서 | [GitHub: Using secrets in GitHub Actions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/using-secrets-in-github-actions), [About secret scanning](https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning) | 포크 워크플로의 비밀, 폐기 안내 | 2026-12-13 확인 |
| 직접 실행 | `code/09_project_audit.py` | 가상 프로젝트·이 저장소 점검 출력 | 2026-12-13 |
| 직접 실행 | `code/09_run_result.txt` 실험 3 | `deny` 규칙 있음/없음 비교(`Read` 도구) | 2026-12-13, sonnet, 가짜 값 |
| 확인하지 못함 | 푸시 보호, GitHub Actions·비밀 스캔 실제 설정, Bash 경로로 `.env`를 읽을 때의 동작 | | 직접 실행하지 않음 |

## 관련 페이지

- 04-5. 🟡 연결 도구 고르기: 편의·위험·비용 기준표
- 05-5. 🔴 스킬 관리와 공유: 개인·프로젝트·팀, 점검·보안
- 07-6. 🔴 에이전트 안전 장치와 비용
- 09-3. 🔴 팀에서 쓰기: 규칙 공유·코드 리뷰·운영
