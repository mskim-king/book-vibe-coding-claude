<!--
**상태**: 🔵 검토 중
**분류**: 04. MCP로 반복 작업 줄이기
**태그**: #MCP #실습
**작성일**: 2026-12-13
-->
> 📅 **최종 확인**: 2026-12-13

이 페이지에서는 이 책의 예제 서버(04-4에서 만듭니다)를 **실제로 연결·확인·제거**해 봅니다. 모든 출력은 임시 폴더에서 실제로 실행한 결과이고, 경로는 `<임시폴더>`, `<저장소>`로 줄여 적었습니다. 예제 서버는 가상의 메모 폴더를 **읽기만** 합니다.

![한 줄로 연결합니다 — 만화](../assets/p04-2-comic-connect.png)

## 요약

- 연결은 `claude mcp add <이름> … -- <명령>`(로컬 프로그램) 또는 `claude mcp add --transport http <이름> <주소>`(원격)로 합니다.
- 범위는 **local(기본)·project·user**. project는 `.mcp.json`에 저장되어 팀과 공유되고, **처음 쓸 때 승인**이 필요합니다.
- `claude mcp list`로 상태(Connected·Pending approval·Needs authentication 등)를 확인하고, `claude mcp remove`로 지웁니다.

[TOC]

## 1. 추가하는 명령

공식 문서가 안내하는 형식입니다.

| 종류 | 명령 |
|---|---|
| 원격(HTTP) | `claude mcp add --transport http <이름> <주소>` |
| 원격(HTTP) + 헤더 | `claude mcp add --transport http <이름> <주소> --header "Authorization: Bearer …"` |
| 내 컴퓨터의 프로그램(stdio) | `claude mcp add <이름> -- <명령> [인자…]` |
| 환경 변수 | `-e KEY=값` 또는 `--env KEY=값` |
| 범위 | `-s` 또는 `--scope` (`local`·`user`·`project`, 기본 `local`) |

추가 명령의 형식을 그림으로 정리하면 다음과 같습니다.

![서버 추가 명령 — 카드](../assets/p04-2-cards-add.png)

- `--` 앞은 클로드의 옵션, 뒤는 서버를 실행하는 명령입니다.
- SSE(`--transport sse`)는 deprecated이며 가능하면 HTTP를 씁니다(공식 문서).
- JSON으로 한 번에 넣는 `claude mcp add-json`과, Claude Desktop 설정을 가져오는 `claude mcp add-from-claude-desktop`도 있습니다(`claude mcp --help` 확인).
- 비밀(토큰)을 `--header` 같은 옵션에 직접 적으면 **셸 기록과 설정 파일에 남습니다.** 공식 `.mcp.json` 문서의 `${변수}` 확장(아래 4번)을 쓰면 값을 파일에 적지 않아도 됩니다(이 책의 권장).

[[TIP("자주 하는 실수: --env 바로 뒤의 이름")]]

`--env`는 값을 여러 개 받기 때문에 **서버 이름을 `--env` 바로 뒤에 두면 이름이 환경 변수로 읽힙니다.** 이 책이 실제로 실행했을 때 아래 오류가 나왔습니다(공식 문서도 같은 점을 경고합니다).

```text
$ claude mcp add --scope project --env NOTES_ROOT=./notes notes -- python server.py
Invalid environment variable format: notes, environment variables should be added as: -e KEY1=value1 -e KEY2=value2
```

해결은 **이름을 먼저** 쓰는 것입니다: `claude mcp add notes --scope project --env NOTES_ROOT=… -- python server.py`

[[/TIP]]

## 2. 직접 해 보기: project 범위

```text
$ claude mcp add notes --scope project --env NOTES_ROOT=<임시폴더>/notes -- python <저장소>/code/mcp_demo/notes_server.py
Added stdio MCP server notes with command: python <저장소>/code/mcp_demo/notes_server.py to project config
File modified: <임시폴더>/.mcp.json
```

생긴 `.mcp.json` 파일입니다.

```json
{
  "mcpServers": {
    "notes": {
      "type": "stdio",
      "command": "python",
      "args": ["<저장소>/code/mcp_demo/notes_server.py"],
      "env": { "NOTES_ROOT": "<임시폴더>/notes" }
    }
  }
}
```

(실제 출력은 `args`가 여러 줄로 나뉘어 있으나 같은 내용입니다.) 이어서 상태를 봅니다. 아래 결과에서 이 책의 환경에 따로 연결되어 있던 다른 서버 한 줄은 생략했습니다.

```text
$ claude mcp list
Checking MCP server health…

notes: python <저장소>/code/mcp_demo/notes_server.py - ⏸ Pending approval (run `claude` to approve)
```

`⏸ Pending approval`입니다. 공식 문서에 따르면 **project 범위의 `.mcp.json` 서버는 대화형 세션에서 처음 쓰기 전에 승인**을 받고, 선택을 초기화하려면 `claude mcp reset-project-choices`를 씁니다. `claude mcp list`의 `--help` 설명도 "승인되지 않은 `.mcp.json` 서버는 연결하지 않는다"고 적고 있습니다.

```text
$ claude mcp get notes
notes:
  Scope: Project config (shared via .mcp.json)
  Status: ⏸ Pending approval (run `claude` to approve)
  Type: stdio
  Command: python
  Args: <저장소>/code/mcp_demo/notes_server.py
  Environment:
    NOTES_ROOT=<임시폴더>/notes

To remove this server, run: claude mcp remove notes -s project
```

```text
$ claude mcp remove notes
Removed MCP server "notes" from project config
File modified: <임시폴더>/.mcp.json
```

[[TIP("남이 준 .mcp.json은 읽고 승인하세요")]]

저장소에 `.mcp.json`이 들어 있으면 그 안의 `command`가 **내 컴퓨터에서 실행될 프로그램**입니다. 승인 화면이 나오면 명령과 인자를 읽고, 모르는 것은 승인하지 않습니다. 공식 문서에 따르면 `claude -p`(비대화형), Agent SDK, 대부분의 클라우드 세션은 **묻지 않고 불러오므로**, 그런 환경에서는 `--strict-mcp-config` 등으로 직접 제한해야 합니다.

[[/TIP]]

## 3. local 범위(기본)

같은 서버를 범위 지정 없이 추가하면 local이 됩니다.

```text
$ claude mcp add notes --env NOTES_ROOT=<임시폴더>/notes -- python <저장소>/code/mcp_demo/notes_server.py
Added stdio MCP server notes with command: python <저장소>/code/mcp_demo/notes_server.py to local config
File modified: /root/.claude.json [project: <임시폴더>]

$ claude mcp list
Checking MCP server health…

notes: python <저장소>/code/mcp_demo/notes_server.py - √ Connected

$ claude mcp get notes
notes:
  Scope: Local config (private to you in this project)
  Status: √ Connected
  …
To remove this server, run: claude mcp remove notes -s local
```

local은 승인 없이 곧바로 `√ Connected`가 됩니다. 설정은 홈 폴더의 `~/.claude.json`에 이 프로젝트 항목으로 저장됩니다(위 출력의 `File modified`). 이 책의 실행 환경에서는 `/root/.claude.json`이었습니다.

## 4. 범위 비교와 우선순위

![MCP 서버 세 가지 범위](../assets/p04-2-cards-scopes.png)

| 범위 | 적용 대상 | 공유 | 저장 위치(공식 문서) |
|---|---|---|---|
| local(기본) | 이 프로젝트에서 나만 | 안 함 | `~/.claude.json` |
| project | 이 프로젝트 | 버전 관리로 공유 | `.mcp.json` |
| user | 내 모든 프로젝트 | 안 함 | `~/.claude.json` |

- 같은 이름의 서버가 여러 곳에 있으면 **local → project → user → 플러그인 제공 → claude.ai 커넥터** 순으로 하나가 쓰이고, **필드를 합치지 않고 그 항목 전체가** 쓰입니다(공식 문서).
- 조직이 `managedMcpServers` 설정으로 정한 서버는 이들보다 위입니다. 허용·거부 목록(`allowedMcpServers`, `deniedMcpServers`)의 문법은 **이 책이 확인하지 못했습니다**.
- `.mcp.json`에서는 `command`, `args`, `env`, `url`, `headers`에 `${변수}` 또는 `${변수:-기본값}`을 쓸 수 있습니다. 값이 없는 변수는 문자 그대로 남고 경고가 나옵니다(공식 문서).

## 5. 세션 안에서: /mcp

- `/mcp`: 서버 목록과 상태, 인증(로그인)·재연결·프로젝트별 끄기를 합니다(공식 문서).
- 원격 서버가 401·403을 돌려주면 "인증 필요"로 표시되고, `/mcp`에서 안내에 따라 브라우저로 로그인합니다. 토큰은 안전하게 저장되고 자동 갱신된다고 안내됩니다. `claude mcp login/logout <이름>`으로 셸에서도 할 수 있습니다.
- `claude mcp remove`는 로컬에 저장된 토큰을 지우지만 **서버 쪽에서 취소하지는 않으므로**, 취소하려면 먼저 `claude mcp logout`을 합니다(공식 문서).
- `@서버:프로토콜://자원` 형식으로 서버의 자료를 불러올 수 있고, 서버의 프롬프트는 `/mcp__서버__프롬프트` 형태의 슬래시 명령으로 실행됩니다(후자는 문서 요약 기반으로 이 책은 실행해 보지 않았습니다).

## 👣 따라 하기

1. 임시 폴더를 만들고 `git init`을 합니다.
2. 이 책의 `code/mcp_demo/make_notes.py <폴더>`로 가짜 메모를 만듭니다(04-4에서 서버 코드를 설명합니다).
3. 위 2번 명령으로 project 범위에 추가하고 `claude mcp list`를 실행해 `Pending approval`이 나오는지 봅니다.
4. `claude`를 실행해 승인 화면의 명령을 읽고 승인한 뒤 `/mcp`에서 `Connected`를 확인합니다.
5. 끝나면 `claude mcp remove notes -s project`로 정리합니다.

## 🆘 막힐 때

| 증상 | 해 볼 것 |
|---|---|
| `Invalid environment variable format: <이름>` | 서버 이름을 `--env` 앞에 둡니다(위 TIP) |
| `Pending approval` | 대화형 `claude`를 실행해 승인합니다. 의도하지 않은 서버면 승인하지 말고 제거합니다 |
| `Needs authentication` | `/mcp`에서 로그인합니다(원격 서버) |
| `Failed to connect` | `/mcp`의 `Issue:` 줄을 읽고, 명령 경로·환경 변수를 확인합니다. 시작이 느리면 `MCP_TIMEOUT`을 늘릴 수 있습니다(공식 문서) |
| 서버가 시작되자마자 끊김 | stdio 서버가 표준 출력에 글을 찍고 있지 않은지 확인합니다(04-1) |

## ➡️ 다음 단계로

- 04-3. 연결한 서버에 반복 작업을 맡겨 봅니다.
- 04-4. 서버를 직접 만들어 봅니다.

## 근거·출처

| 구분 | 출처 | 위치 | 비고 |
|---|---|---|---|
| 공식 문서 | [Claude Code MCP](https://code.claude.com/docs/en/mcp) | 추가 명령·범위·우선순위·`.mcp.json`·승인·`/mcp`·인증·토큰 제거 | 2026-12-13 확인(문서 약 17만 9천 자까지 원문, 끝 약 1만 자는 요약) |
| 직접 실행 | `claude mcp add/list/get/remove`, `claude mcp --help` | 위 출력 | 2026-12-13, `2.1.346 (Claude Code)`, 임시 폴더, 가상 데이터 |
| 확인하지 못함 | 허용·거부 목록 문법, MCP 프롬프트 슬래시 명령의 실제 실행 | | 이 책에서 실행·확인하지 않음 |

## 관련 페이지

- 03-2. 🟡 설정 파일의 구조
- 04-1. 🟡 MCP란
- 04-4. 🔴 나만의 MCP 도구 만들기
