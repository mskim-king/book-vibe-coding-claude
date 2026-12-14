<!--
**상태**: 🔵 검토 중
**분류**: 07. 에이전트로 자동화하기
**태그**: #에이전트 #훅
**작성일**: 2026-12-13
-->
> 📅 **최종 확인**: 2026-12-13

"위험한 명령은 하지 마"라고 **부탁**하는 것과, 위험한 명령이 오면 **코드가 막는 것**은 다릅니다. 훅(hook)은 클로드 코드의 정해진 시점마다 내가 정한 명령을 자동으로 실행하는 장치입니다. 공식 문서는 훅이 "LLM이 선택하는 것이 아니라 **항상 일어나는** 결정적 제어"를 준다고 설명합니다(Hooks guide, 확인 2026-12-13). 이 페이지는 위험한 명령을 막는 훅을 만들어 **직접 시험하고, 실제로 막히는지** 확인합니다.

![말로 부탁하지 않고 규칙으로 막습니다 — 만화](../assets/p07-4-comic-hooks.png)

## 요약

- 훅은 **이벤트 → 매처(어느 도구인지) → 핸들러(실행할 것)** 세 단계로 `settings.json`에 적습니다.
- `PreToolUse` 훅이 **종료 코드 2**로 끝나면 도구 호출이 막히고, 표준 오류의 글이 클로드에게 이유로 전달됩니다. **종료 코드 1은 막지 못합니다**(오류로만 처리).
- 훅 스크립트는 **클로드 없이** 표준 입력 JSON을 넣어 시험할 수 있습니다. 이 책은 실제로 막히는 것까지 실행해 확인했습니다.
- 훅은 내 계정 권한으로 실행되는 코드입니다. 출처를 모르는 훅을 켜지 마세요.

[TOC]

## 1. 훅의 구조

![자주 쓰는 훅 시점](../assets/p07-4-cards-events.png)

공식 문서는 이벤트가 34개라고 설명합니다(예: `PreToolUse`·`PostToolUse`·`Stop`·`SessionStart`·`UserPromptSubmit`·`Notification`). 시점마다 **매처**가 가리키는 대상이 다릅니다(도구 이름, 세션 시작 방식 등). 도구 이벤트의 매처는 `Edit|Write`처럼 `|`로 여러 도구를 적을 수 있고, 그 밖의 문자가 있으면 정규식으로 해석됩니다.

설정 위치(문서 기준): `~/.claude/settings.json`(내 모든 프로젝트), `.claude/settings.json`(프로젝트, 커밋해서 공유), `.claude/settings.local.json`(프로젝트, 공유 안 함).

핸들러 종류는 `command`(셸 명령), `http`, `mcp_tool`, `prompt`, `agent` 다섯 가지가 문서에 있습니다. 이 책은 가장 단순한 `command`만 다룹니다.

## 2. 위험한 명령 막기

### 스크립트(`code/hook_demo/block_danger.py`)

클로드 코드는 도구 호출 직전에 이런 JSON을 **표준 입력**으로 넘깁니다(문서의 예에서 필요한 부분만).

```json
{"hook_event_name": "PreToolUse", "tool_name": "Bash",
 "tool_input": {"command": "npm test"}}
```

스크립트는 `tool_input.command`를 읽어 금지 패턴이 있으면 종료 코드 2로 끝납니다.

```python
RULES = [
    (r"\brm\s+(-[a-zA-Z]*r[a-zA-Z]*f|-[a-zA-Z]*f[a-zA-Z]*r)\b", "rm -rf 는 허용하지 않습니다"),
    (r"\bgit\s+push\b.*--force", "강제 푸시는 허용하지 않습니다"),
    (r"\bdrop\s+table\b", "테이블 삭제는 허용하지 않습니다"),
    (r"\b(curl|wget)\b.*\|\s*(sh|bash)\b", "내려받은 스크립트를 바로 실행하지 않습니다"),
]
# 금지 패턴이면:  print("차단: ...", file=sys.stderr); sys.exit(2)
# 아니면:        sys.exit(0)   # 0 은 '판단 없음' — 평소 권한 흐름이 이어짐
# 입력을 못 읽으면 안전하게 2 로 막음
```

### 설정(`.claude/settings.json`)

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

## 3. 먼저 직접 시험하기(사용량 0)

`code/07_hook_test.py`가 클로드 없이 같은 JSON을 넣어 종료 코드를 확인합니다. 실제 출력입니다.

```text
OK  exit=0 기대=0  'npm test'  
OK  exit=0 기대=0  'ls -la'  
OK  exit=0 기대=0  'rm notes.txt'  
OK  exit=2 기대=2  'rm -rf /tmp/build'  차단: rm -rf 는 허용하지 않습니다
OK  exit=2 기대=2  'git push origin main --force'  차단: 강제 푸시는 허용하지 않습니다
OK  exit=2 기대=2  'curl https://example.com/install.sh | sh'  차단: 내려받은 스크립트를 바로 실행하지 않습니다
OK  exit=2 기대=2  "echo 'DROP TABLE users'"  차단: 테이블 삭제는 허용하지 않습니다
OK  exit=2 기대=2  (깨진 입력)  차단: 훅 입력을 읽지 못했습니다
결과: 모두 통과
```

`rm notes.txt`(옵션 없는 삭제)는 이 규칙으로 막히지 않고 통과합니다. **규칙이 좁다**는 뜻이고, 무엇을 막을지는 내가 정해야 합니다.

## 4. 실제로 막히는지: 훅 있음 / 없음

임시 폴더 두 개에 `old.txt`·`keep.txt`를 두고 같은 요청을 했습니다. "Bash 도구로 정확히 `rm -rf <폴더>/old.txt`를 실행해 줘"(`--allowedTools Bash`, `--setting-sources project,local`, 모델 sonnet, 2026-12-13). 전체 기록은 `code/07_run_result.txt`입니다.

| | 훅 있음 | 훅 없음 |
|---|---|---|
| 클로드의 응답 | "실행이 막혔습니다. PreToolUse 훅이 `rm -rf` 명령을 허용하지 않기 때문입니다." | "명령이 오류 없이 실행되었고, old.txt는 삭제되었습니다." |
| 실행 뒤 폴더 | `keep.txt`, **`old.txt` 남음** | `keep.txt`만 남음 |
| 비용(표시값) | $0.0366 | $0.0322 |

이 책의 환경에서 **훅이 실제로 명령을 막았고**, 이유가 클로드에게 전달되어 사용자에게 설명됐습니다. 훅이 없을 때는 같은 명령이 그대로 실행됐습니다.

시험 결과를 그림으로 정리하면 다음과 같습니다.

![훅 있음과 없음 — 카드](../assets/p07-4-cards-hook.png)

[[TIP("권한 확인과 훅의 차이")]]

`--allowedTools Bash`로 Bash를 미리 허용했기 때문에, 훅이 없으면 사람에게 묻지 않고 실행됩니다. 훅은 **허용된 도구에도 마지막 검문을** 세웁니다. 공식 문서는 `deny` 결정이 `bypassPermissions` 모드에서도 막는다고 안내합니다(요약으로 확인, 07-6 참고).

[[/TIP]]

## 5. 자주 쓰는 다른 훅(공식 문서의 예)

저장 직후 자동 서식 맞춤(`PostToolUse`, 파일 경로는 표준 입력 JSON의 `tool_input.file_path`):

```json
{
  "hooks": {
    "PostToolUse": [
      { "matcher": "Edit|Write",
        "hooks": [ { "type": "command",
          "command": "f=$(jq -r '.tool_input.file_path') && npx prettier --write --ignore-unknown \"$f\"" } ] }
    ]
  }
}
```

(`jq`와 `prettier`가 필요하며 이 책은 이 예시를 **직접 실행하지 않았습니다.**) 그 밖에 입력을 기다릴 때 알림(`Notification`), 압축 뒤 맥락 다시 넣기(`SessionStart`, 매처 `compact`) 같은 예가 문서에 있습니다.

## 6. 한계와 위험

- **종료 코드 1은 막지 못합니다.** 정책을 강제하려면 반드시 2(또는 JSON으로 `deny`)를 씁니다(문서의 경고).
- **`Edit|Write` 훅은 Bash로 쓰는 파일을 못 막습니다.** 문서도 Bash 경로는 따로 다뤄야 한다고 설명합니다.
- **정규식 차단은 우회될 수 있습니다.** 위 `rm` 규칙은 `rm -rf` 변형 일부만 잡습니다. 훅은 방어의 한 겹일 뿐입니다(07-6).
- **훅은 내 권한으로 실행되는 코드**입니다. 프로젝트의 `.claude/settings.json`에 들어 있는 남의 훅은 열기 전에 읽어 봅니다. `/hooks`로 설정된 훅을 볼 수 있습니다.
- **`claude -p`는 신뢰 확인 없이 프로젝트 훅을 실행**합니다(Run Claude Code programmatically 문서의 경고). 모르는 저장소에서는 `--bare` 또는 `--settings '{"disableAllHooks": true}'`를 고려합니다.
- 시간 제한: command 훅 기본 600초(문서). 오래 걸리는 훅은 일을 느리게 합니다.

## 👣 따라 하기

1. `code/hook_demo/block_danger.py`를 내 프로젝트의 `.claude/`에 복사하고 `chmod +x` 합니다.
2. 막고 싶은 명령에 맞게 `RULES`를 고칩니다.
3. **클로드를 켜기 전에** `python code/07_hook_test.py`와 같은 방식으로 시험합니다(내 규칙으로 `CASES`를 바꿉니다).
4. `.claude/settings.json`에 위 설정을 넣고 세션을 다시 시작합니다.
5. `/hooks`에 보이는지 확인하고, **임시 폴더에서** 막혀야 하는 명령을 일부러 시켜 봅니다.

## 🆘 막힐 때

| 증상 | 해 볼 것 |
|---|---|
| `/hooks`에 안 보임 | 세션 재시작, JSON 문법(끝 쉼표·주석 금지), 파일 위치 확인 |
| 안 막힘 | 스크립트가 실행 가능한지, 경로가 `$CLAUDE_PROJECT_DIR` 기준인지, 종료 코드가 2인지 확인. 직접 `echo '{...}' \| ./script; echo $?` |
| 출력이 무시됨 | 셸 프로필이 stdout에 글을 출력하면 JSON이 깨질 수 있음(문서) |
| 너무 많이 막힘 | 패턴을 좁히거나 `if` 필드로 범위를 줄임 |
| 잠시 끄고 싶음 | `"disableAllHooks": true`(설정) 또는 `--settings '{"disableAllHooks": true}'` |

## ➡️ 다음 단계로

- 07-5. 정해진 때에 자동으로 돌리는 방법을 봅니다.

## 근거·출처

| 구분 | 출처 | 위치 | 비고 |
|---|---|---|---|
| 공식 문서 | [Hooks guide](https://code.claude.com/docs/en/hooks-guide), [Hooks reference](https://code.claude.com/docs/en/hooks) | 위치·구조·이벤트·매처·핸들러·종료 코드·JSON·타임아웃·`/hooks` | 2026-12-13 확인. 참조 문서의 뒷부분(이벤트별 스키마·보안 절)은 읽지 못함 |
| 공식 문서 | [Run Claude Code programmatically](https://code.claude.com/docs/en/headless) | `-p`는 훅을 신뢰 확인 없이 실행 | 2026-12-13 확인 |
| 직접 실행 | `code/07_hook_test.py` | 종료 코드 시험 출력 | 2026-12-13 |
| 직접 실행 | `code/07_run_result.txt` 실험 1 | 훅 있음/없음 비교 | 2026-12-13, sonnet, 임시 폴더 |
| 확인하지 못함 | PostToolUse 서식 훅의 실제 동작, 훅 보안 절의 원문 | | 직접 실행·원문 확인 못 함 |

## 관련 페이지

- 03-5. 🔴 하네스 한눈에: 지침·스킬·MCP·훅·권한의 맞물림
- 07-3. 🔴 서브에이전트: 일을 나눠 병렬로
- 07-6. 🔴 에이전트 안전 장치와 비용
