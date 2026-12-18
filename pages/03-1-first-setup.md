<!--
**상태**: 🔵 검토 중
**분류**: 03. 프로젝트 세팅과 하네스
**태그**: #설정
**작성일**: 2026-12-13
-->
> 📅 **최종 확인**: 2026-12-13

새 프로젝트를 시작할 때 처음 5분만 들이면, 나중에 "비밀 파일이 올라갔다", "설정이 안 먹는다", "되돌릴 수가 없다" 같은 고생을 크게 줄일 수 있습니다. 이 페이지는 **여섯 가지를 갖췄는지 점검**하는 체크리스트입니다.

![처음 5분이면 됩니다 — 만화](../assets/p03-1-comic-first.png)

## 요약

- 처음 5분 순서는 **Git → 무시 목록(.gitignore) → 지침(CLAUDE.md) → 설정(.claude/settings.json) → 점검**입니다.
- 비밀 파일(`.env` 등)은 **Git에 올리지 않고(.gitignore)**, **클로드가 읽지 못하게(deny 규칙)** 두 겹으로 막습니다.
- 이 책의 점검 스크립트로 여섯 항목을 한 번에 확인할 수 있습니다.

[TOC]

## 1. 여섯 가지 점검 항목

![첫 세팅 체크리스트](../assets/p03-1-cards-checklist.png)

| # | 항목 | 왜 필요한가 | 이 책이 근거로 삼은 것 |
|---|---|---|---|
| 1 | Git 저장소 | 고치다 망쳐도 되돌릴 안전망 | 02-3 |
| 2 | 지침 파일 | 매 세션 읽는 프로젝트 안내 | 공식 메모리 문서: 파일당 200줄 이하 목표 |
| 3 | 설정 파일이 올바른 JSON | 틀리면 설정이 적용되지 않을 수 있음 | 공식 설정 문서: 엄격한 JSON(주석·끝 쉼표 불가) |
| 4 | `.env`가 Git에서 무시됨 | 비밀이 저장 기록에 남지 않게 | 이 책의 권장(02-3) |
| 5 | `settings.local.json`이 무시됨 | 개인 설정이 팀에 공유되지 않게 | 공식 설정 문서 |
| 6 | `Read(./.env)` deny 규칙 | 클로드가 비밀 파일을 읽지 못하게 | 공식 권한 문서 |

## 2. 순서대로 따라 하기

다 마치면 프로젝트 폴더가 아래처럼 됩니다(그림의 '점검 번호'는 위 1절 표의 번호입니다).

![세팅이 끝난 프로젝트 폴더 — 폴더 카드](../assets/p03-1-cards-folder.png)

**① Git 시작** (02-3 참고)

```bash
git init
```

**② 무시 목록 만들기** — `.gitignore`에 아래 두 줄을 적습니다.

```text
.env
.claude/settings.local.json
```

공식 설정 문서는 클로드가 `settings.local.json`을 처음 쓸 때 `**/.claude/settings.local.json`을 **전역 Git 제외 목록**에 넣어 준다고 안내합니다. 직접 만든 경우에는 `.gitignore`에 적으라고 합니다. 공식 메모리 문서는 `CLAUDE.local.md`도 `.gitignore`에 넣으라고 안내합니다.

**③ 지침 파일 만들기** — 클로드에게 `/init`을 요청하면 시작용 `CLAUDE.md`를 만들어 줍니다(공식 문서: 빌드 명령·테스트 방법·발견한 관례를 담음. 이미 있으면 덮어쓰지 않고 개선을 제안). 쓰는 법은 03-3에서 다룹니다.

**④ 설정 파일 만들기** — `.claude/settings.json`을 만듭니다. 비밀 파일 읽기를 막는 규칙을 넣은 최소 예시입니다(공식 설정·권한 문서의 예시를 바탕으로 한 것).

```json
{
  "$schema": "https://json.schemastore.org/claude-code-settings.json",
  "permissions": {
    "allow": ["Bash(python -m unittest *)"],
    "deny": ["Read(./.env)", "Read(./.env.*)"]
  }
}
```

`allow`에는 **묻지 않고 실행해도 되는 안전한 명령**만 넣습니다. 이 예시의 `python -m unittest`는 이 책이 임의로 고른 예이며, 내 프로젝트의 테스트 명령으로 바꿉니다.

**⑤ 점검하기** — 이 책의 점검 스크립트(`code/03_project_check.py`)를 임시 폴더에서 실행한 결과입니다(2026-12-13). 스크립트가 만든 '허술한 프로젝트'와 '갖춘 프로젝트'에 같은 점검을 합니다.

```text
== 허술한 프로젝트 ==
  [확인] Git 저장소
  [확인] 지침 파일(CLAUDE.md)
  [확인] 설정 파일 JSON 오류: Expecting property name enclosed in double quotes: line 2 column 3 (char 4)
  [확인] .env 가 Git 에서 무시됨
  [확인] settings.local.json 이 Git 에서 무시됨
  [확인] deny 에 Read(./.env) 규칙
  → 0/6 통과

== 갖춘 프로젝트 ==
  [OK] Git 저장소
  [OK] 지침 파일 CLAUDE.md (4줄, 200줄 이하 권장)
  [OK] 설정 파일이 올바른 JSON
  [OK] .env 가 Git 에서 무시됨
  [OK] settings.local.json 이 Git 에서 무시됨
  [OK] deny 에 Read(./.env) 규칙
  → 6/6 통과
```

'JSON 오류' 문장은 **파이썬이 낸 오류 메시지**이며 클로드 코드의 메시지가 아닙니다. 허술한 쪽의 설정 파일에는 `//` 주석을 넣어 두었는데, 엄격한 JSON에서는 주석을 쓸 수 없다는 점을 보여 주려는 것입니다.

[[TIP("이 점검은 이 책의 도구입니다")]]

`03_project_check.py`는 이 책이 만든 **교육용 점검 도구**이고 공식 도구가 아닙니다. 공식 상태 점검은 `claude doctor`입니다(03-2, 03-6). 또 `deny` 규칙이 있어도 공식 문서는 "Bash에서는 일부 명령이 거부된 파일을 읽거나 바꿀 수 있다"고 경고하므로, 비밀 파일은 **프로젝트 폴더 밖에 두고 .gitignore와 deny를 함께 쓰는 것**을 권합니다(이 책의 권장).

[[/TIP]]

## 👣 따라 하기

1. 연습용 새 폴더를 만들고 `git init`을 합니다.
2. `.gitignore`에 위 두 줄을 적습니다.
3. 클로드를 실행해 `/init`으로 `CLAUDE.md`를 만들게 합니다.
4. `.claude/settings.json`을 위 예시대로 만듭니다.
5. `.env`라는 이름의 연습 파일(내용은 가짜 값)을 만들고, `git status`에 나오지 않는지 확인합니다.
6. 클로드에게 "`.env` 파일을 읽어 줘"라고 요청해 보고, 규칙이 막는지 확인합니다.

## 🆘 막힐 때

| 증상 | 해 볼 것 |
|---|---|
| `.env`가 `git status`에 보임 | `.gitignore`에 적었는지, 이미 커밋된 적이 있는지 확인합니다. 이미 커밋했다면 저장 기록에 남아 있으므로 그 키는 **폐기하고 새로 발급**합니다(이 책의 권장) |
| 설정이 적용되지 않음 | JSON이 올바른지(주석·끝 쉼표) 확인하고 03-2의 확인 방법을 씁니다 |
| `/init`이 만든 지침이 너무 김 | 200줄 이하로 줄입니다. 03-3 참고 |
| deny를 넣었는데 읽힘 | 규칙 문법(`Read(./.env)`)과 파일 위치를 확인하고 `/permissions`로 규칙이 보이는지 봅니다 |

## ➡️ 다음 단계로

- 03-2. 설정 파일이 어디에 있고 무엇이 우선하는지 알아봅니다.
- 03-3. 지침 파일을 제대로 쓰는 법.

## 근거·출처

설정 전체를 **무엇부터 어디까지** 할지는 03-8로 가세요.

| 구분 | 출처 | 위치 | 비고 |
|---|---|---|---|
| 공식 문서 | [Claude Code Settings](https://code.claude.com/docs/en/settings) | 설정 파일·`$schema`·`settings.local.json` 처리·엄격한 JSON | 2026-12-13 확인 |
| 공식 문서 | [Claude Code Memory](https://code.claude.com/docs/en/memory) | `/init`, 200줄 이하 목표, `CLAUDE.local.md`와 `.gitignore` | 2026-12-13 확인 |
| 공식 문서 | [Claude Code Permissions](https://code.claude.com/docs/en/permissions) | `Read(./.env)` deny, Bash 경고 | 2026-12-13 확인 |
| 직접 실행 | `code/03_project_check.py` | 점검 출력 | 2026-12-13, 임시 폴더. 점검 항목은 이 책이 정했고 공식 도구가 아님 |

## 관련 페이지

- 02-3. 🟡 파일·폴더·Git 기초
- 03-2. 🟡 설정 파일의 구조: 범위와 우선순위
- 03-4. 🟡 권한과 승인 모드
