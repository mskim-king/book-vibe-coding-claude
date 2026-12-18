<!--
**상태**: 🔵 검토 중
**분류**: 05. 스킬로 나만의 방식 만들기
**태그**: #스킬 #실습
**작성일**: 2026-12-13
-->
> 📅 **최종 확인**: 2026-12-13

스킬은 폴더 하나와 파일 하나(`SKILL.md`)면 만들 수 있습니다. 이 페이지에서는 **공식 문서의 예제 스킬**과 **이 책이 만든 한국어 스킬** 두 개를 실제로 만들어 실행합니다. 모든 결과는 임시 폴더·가상 데이터로 실제 실행한 출력입니다.

![파일 하나로 스킬이 됩니다 — 만화](../assets/p05-2-comic-first.png)

## 요약

- 스킬은 `.claude/skills/<이름>/SKILL.md`(프로젝트) 또는 `~/.claude/skills/<이름>/SKILL.md`(개인)에 둡니다.
- `SKILL.md`는 **머리말(YAML) + 본문**입니다. 공식 문서: 모든 머리말 항목은 선택이며 **`description`만 권장**됩니다.
- 만들면 `/이름`으로 바로 호출해 시험하고, 결과를 읽고 고칩니다.

[TOC]

## 1. 구조

![첫 스킬 다섯 단계](../assets/p05-2-cards-steps.png)

```text
.claude/skills/
└── meeting-notes/
    └── SKILL.md        ← 이 파일이 필수
```

`SKILL.md`의 앞부분은 `---`로 감싼 머리말이고 **파일의 첫 줄에서 시작**해야 합니다. 이름(`name`)을 생략하면 폴더 이름이 스킬 이름이 됩니다(공식 문서).

자주 쓰는 머리말 항목(공식 문서의 전체 목록 중 일부)입니다.

| 항목 | 설명 |
|---|---|
| `description` | 무엇을 하고 **언제 쓰는지**. 권장. 생략하면 본문의 첫 줄이 쓰임 |
| `disable-model-invocation` | `true`면 사람이 `/이름`으로만 호출(기본 false) |
| `user-invocable` | `false`면 `/` 메뉴에서 숨김(기본 true) |
| `allowed-tools` | 스킬이 호출된 동안 **묻지 않고 쓸 수 있는 도구**(05-5) |
| `argument-hint` | 자동완성에 보일 인자 안내(예: `[issue-number]`) |
| `paths` | 이 경로의 파일을 다룰 때만 적용 |

공식 문서에는 `context: fork`(서브에이전트로 실행), `model`, `effort`, `hooks` 등도 있습니다. 모르는 항목은 무시되고, 형식이 잘못된 머리말이어도 스킬은 불러오되 항목은 적용되지 않는다고 안내됩니다(조용히 실패할 수 있으므로 05-4의 점검 스크립트를 권합니다).

첫 스킬의 폴더와 파일을 그림으로 정리하면 다음과 같습니다.

![스킬 폴더의 모습 — 카드](../assets/p05-2-cards-folders.png)

## 2. 공식 예제: 변경 요약 스킬

공식 문서의 첫 스킬 예제를 그대로 만들어 실행했습니다. `.claude/skills/summarize-changes/SKILL.md`입니다.

```markdown
---
description: Summarizes uncommitted changes and flags anything risky. Use when the user asks what changed, wants a commit message, or asks to review their diff.
---

## Current changes

!`git diff HEAD`

## Instructions

Summarize the changes above in two or three bullet points, then list any risks you notice such as missing error handling, hardcoded values, or tests that need updating. If the diff is empty, say there are no uncommitted changes.
```

본문의 ``!`git diff HEAD` ``는 **동적 컨텍스트 주입**입니다. 스킬 내용이 클로드에게 전달되기 **전에** 이 명령이 실행되어 결과가 그 자리에 들어갑니다(공식 문서).

실험 환경: 임시 Git 저장소에서 `calc.py`의 `total()`을 `sum(items)`에서 `sum(i["price"] for i in items)`로 바꾸고 **커밋하지 않은 채** 실행했습니다.

```text
$ claude -p "/summarize-changes"
**Summary**
- `total()` in `calc.py` now sums the `"price"` field of each item rather than summing the items directly.
- The function now expects `items` to be a list of dicts (or other mappings) with a `"price"` key, not a list of numbers.

**Risks**
- **Breaking change:** Any caller that passes a list of numbers will now raise `TypeError` (`'int' object is not subscriptable`).
- **No error handling:** An item without a `"price"` key raises `KeyError`. A `None` or non-numeric price raises `TypeError`.
- **Hardcoded key:** `"price"` is hardcoded, so it can't be reused for other fields such as `cost`.
- **Quantity ignored:** If items have quantities, the total will be wrong. The code sums unit prices only.
- **Tests:** Any existing tests that call `total([1, 2, 3])` need updating to pass dicts like `[{"price": 1}, ...]`. I didn't check for a test file, so confirm that tests cover the new behavior.
```

영어 스킬이라 영어로 답했습니다. 한국어로 받고 싶으면 본문에 "한국어로 씁니다"를 한 줄 넣습니다(이 책의 권장). 이 응답은 **모델이 만든 결과**이므로 실행할 때마다 표현이 다를 수 있습니다.

[[TIP("동적 주입은 '명령 실행'입니다")]]

공식 문서에 따르면 ``!`명령` ``의 결과는 **다시 검사되지 않는 일반 텍스트**로 들어가고, 명령은 권한 규칙으로 검사되지만 **확인 창이 뜨지 않으며**, 명령이 실패(종료 코드 0이 아님)하면 스킬 호출 전체가 중단됩니다. 남이 만든 스킬에 이 문법이 있으면 **무슨 명령을 실행하는지** 읽으세요. `"disableSkillShellExecution": true` 설정으로 끌 수 있다고 안내됩니다(공식 문서).

[[/TIP]]

## 3. 이 책의 한국어 스킬: 회의 메모 정리

`code/skill_demo/good/meeting-notes/SKILL.md`입니다(가상의 예시).

```markdown
---
description: 회의 메모를 결정 사항, 할 일, 미정 사항 세 부분으로 정리합니다. 사용자가 회의록 정리, 회의 요약, 할 일 추출을 요청할 때 사용합니다.
---

## 정리 순서

1. 메모에서 **결정 사항**을 모두 뽑아 한 줄씩 적습니다.
2. **할 일**은 `누가 / 무엇을 / 언제까지` 형식으로 적습니다. 모르는 항목은 "미정"으로 둡니다.
3. 결정되지 않은 논의는 **미정 사항**으로 모읍니다.
4. 메모에 없는 내용은 추측해서 적지 않습니다.

## 출력 형식

- 합니다체로 씁니다.
- 제목 세 개(결정 사항 · 할 일 · 미정 사항)를 이 순서로 사용합니다.
```

가상의 회의 메모로 직접 호출한 결과입니다(`claude -p "/meeting-notes <메모>"`).

입력 메모: "12월 둘째 주 회의. 출시일은 12월 20일로 정했고, 도윤이 금요일까지 안내문 초안을 쓰기로 함. 가격 정책은 다음 회의에서 다시 논의. 서연은 담당 미정인 테스트 계획을 확인해 보겠다고 함."

```text
## 결정 사항

- 12월 둘째 주 회의에서 출시일을 12월 20일로 정했습니다.

## 할 일

- 도윤 / 안내문 초안 작성 / 금요일까지
- 서연 / 담당이 미정인 테스트 계획 확인 / 미정
- 테스트 계획 담당자 / 미정 / 미정

## 미정 사항

- 가격 정책: 다음 회의에서 다시 논의합니다.
- 테스트 계획의 담당자: 서연이 확인한 뒤 정해질 예정입니다.
```

세 제목과 순서, 합니다체가 지켜졌습니다. 다만 **할 일 셋째 줄("테스트 계획 담당자")은 메모에 없던 항목을 만든 것**에 가깝습니다. 스킬을 써도 결과는 **사람이 읽고 확인**해야 하고, 이런 경우 본문에 "한 사람이 한 줄 이상 맡았다고 쓰지 않는다"처럼 규칙을 더해 고칩니다(05-4).

## 4. 안 보일 때

공식 문서에 따르면 스킬을 추가·수정·삭제하면 현재 세션에서 변경이 감지됩니다. 새 스킬이 목록에 없으면 `/reload-skills`를 실행하고, 이름을 바꾸거나 `name:`을 고친 뒤에는 다시 시작이 필요할 수 있습니다. `/skills`로 목록을 봅니다(번들 스킬은 제외).

## 👣 따라 하기

1. 연습용 임시 폴더에서 `git init`을 하고 `.claude/skills/meeting-notes/SKILL.md`에 위 내용을 저장합니다(저장소의 `code/skill_demo/good/meeting-notes/SKILL.md`를 복사해도 됩니다).
2. 클로드를 실행하고 `/meeting-notes` 뒤에 가상의 회의 메모를 붙여 호출합니다.
3. 결과에서 **메모에 없는 내용이 들어갔는지** 확인합니다.
4. 문제가 있으면 `SKILL.md`에 규칙을 한 줄 더하고 다시 호출합니다.
5. 마음에 들면 `git add .claude/skills`로 저장합니다.

## 🆘 막힐 때

| 증상 | 해 볼 것 |
|---|---|
| `/이름`이 목록에 없음 | 폴더 이름·`SKILL.md` 철자, 머리말이 첫 줄에서 시작하는지 확인하고 `/reload-skills` |
| 자동으로 안 불림 | `description`에 **언제 쓰는지**를 적었는지 확인합니다(05-4) |
| 머리말이 안 먹는 듯함 | 형식 오류는 조용히 무시될 수 있습니다. 05-4의 점검 스크립트를 돌립니다 |
| 동적 주입 명령이 실패해 스킬이 중단됨 | 명령을 터미널에서 먼저 실행해 보고, 실패해도 되는 명령은 공식 문서의 예외를 확인합니다 |

## ➡️ 다음 단계로

- 05-3. 용도별로 어떤 스킬을 쓸지 고릅니다.
- 05-4. 설명 문구와 구조를 다듬습니다.

## 근거·출처

오류 설명·커밋 메시지·공개 전 점검처럼 **바이브코딩에서 반복하는 일**을 스킬로 만드는 예는 05-6으로 가세요.

| 구분 | 출처 | 위치 | 비고 |
|---|---|---|---|
| 공식 문서 | [Claude Code Skills](https://code.claude.com/docs/en/skills) | 위치·머리말 항목·동적 주입·`/skills`·`/reload-skills`·첫 스킬 예제 | 2026-12-13 확인(전체 원문 확인) |
| 직접 실행 | `claude -p "/summarize-changes"`, `claude -p "/meeting-notes …"` | 위 두 출력 | 2026-12-13, `2.1.346`, 임시 폴더·가상 데이터. 모델 응답이라 실행마다 달라질 수 있음 |
| 이 책의 정리 | `code/skill_demo/good/meeting-notes` | 예제 스킬 | 이 책이 만든 가상의 예시 |

## 관련 페이지

- 05-1. 🟢 스킬이란
- 05-4. 🔴 좋은 스킬 설계
- 05-5. 🔴 스킬 관리와 공유
