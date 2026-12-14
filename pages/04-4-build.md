<!--
**상태**: 🔵 검토 중
**분류**: 04. MCP로 반복 작업 줄이기
**태그**: #MCP #개발
**작성일**: 2026-12-13
-->
> 📅 **최종 확인**: 2026-12-13

내 일에 꼭 맞는 도구가 없다면 **파이썬 함수 몇 개로 직접 MCP 서버를 만들 수 있습니다.** 이 페이지에서는 가상의 메모 폴더를 읽기 전용으로 보여 주는 작은 서버를 만들고, 시험하고, 클로드 코드에 연결합니다. 코드와 출력은 모두 이 책이 실제로 실행한 것입니다.

![작은 서버 하나 만들어 봅니다 — 만화](../assets/p04-4-comic-build.png)

## 요약

- MCP 공식 파이썬 SDK(패키지 `mcp`)로 `MCPServer`를 만들고, 함수에 `@mcp.tool()`을 붙이면 도구가 됩니다. 함수의 타입 표시와 설명 글이 자동으로 도구 정의가 됩니다(공식 문서).
- 서버는 **허용 범위를 코드로 제한**해야 합니다. 예제는 지정한 폴더 바깥을 거부합니다.
- stdio 서버는 **표준 출력에 아무것도 쓰면 안 됩니다.** 로그는 stderr로 보냅니다.

[TOC]

## 1. 준비

![서버 만들기 여섯 단계](../assets/p04-4-cards-steps.png)

공식 서버 만들기 안내(파이썬 탭)에 따르면 **Python 3.10 이상**과 **Python MCP SDK 2.0.0 이상**이 필요하고, 공식 안내는 `uv add "mcp[cli]"`로 설치합니다. 이 책은 가상 환경과 pip로 설치해 확인했습니다(공식 페이지에서 pip 안내는 확인하지 못했습니다).

```bash
python -m venv .venv
.venv/bin/pip install "mcp>=2"
```

이 책이 설치한 버전은 `mcp 2.3.0`이고 파이썬은 3.13이었습니다. SDK가 빠르게 바뀔 수 있으니 공식 문서와 버전을 확인하세요.

## 2. 서버 코드

`code/mcp_demo/notes_server.py`의 핵심입니다(전체는 저장소 참고).

```python
import os, sys
from collections import Counter
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

ROOT = Path(os.environ.get("NOTES_ROOT", ".")).resolve()
mcp = MCPServer("notes-helper")


def _inside(sub: str) -> Path:
    path = (ROOT / sub).resolve()
    if path != ROOT and ROOT not in path.parents:
        raise ToolError("허용된 폴더 바깥은 볼 수 없습니다")
    return path


@mcp.tool()
def list_files(subfolder: str = ".") -> list[str]:
    """메모 폴더 안의 파일 이름을 정렬해서 돌려줍니다(읽기 전용).

    Args:
        subfolder: 메모 폴더 기준 하위 폴더 (기본: 폴더 전체)
    """
    base = _inside(subfolder)
    print(f"list_files {subfolder}", file=sys.stderr)   # 로그는 stderr 로
    return sorted(str(p.relative_to(ROOT)) for p in base.rglob("*") if p.is_file())


@mcp.tool()
def count_by_extension() -> dict[str, int]:
    """메모 폴더의 파일을 확장자별로 센 결과를 돌려줍니다(읽기 전용)."""
    counts = Counter(p.suffix or "(확장자 없음)" for p in ROOT.rglob("*") if p.is_file())
    return dict(sorted(counts.items()))


if __name__ == "__main__":
    mcp.run(transport="stdio")
```

(실제 파일에는 자료 `notes://about`과 프롬프트 `weekly_summary`도 들어 있습니다.)

읽는 법입니다.

| 줄 | 하는 일 |
|---|---|
| `MCPServer("notes-helper")` | 서버를 만들고 이름을 붙입니다 |
| `@mcp.tool()` | 함수를 도구로 등록합니다. 타입 표시와 설명 글이 도구 정의(공식 문서: "type hints and docstrings")가 됩니다 |
| `_inside()` | 허용 폴더 바깥 경로(`..` 등)를 거부하는 **안전장치**. 클로드가 어떤 경로를 넘기든 서버가 스스로 막습니다 |
| `print(…, file=sys.stderr)` | 로그는 stderr로. stdout에 쓰면 통신이 깨집니다 |
| `mcp.run(transport="stdio")` | 표준 입출력으로 서버를 실행합니다 |

[[TIP("설명 글은 클로드가 읽는 안내문입니다")]]

도구의 설명 글(docstring)은 클로드가 **언제 이 도구를 쓸지 판단하는 근거**가 됩니다. "읽기 전용"처럼 성격을 적고, 인자가 무엇인지 분명히 쓰세요. 설명이 길수록 매번 컨텍스트를 더 차지할 수 있으므로 필요한 만큼만 씁니다(이 책의 권장).

[[/TIP]]

## 3. 시험하기

서버를 클로드에 연결하기 전에, **MCP 클라이언트 코드로 먼저 시험**합니다. `code/04_mcp_client_test.py`가 서버를 자식 프로세스로 띄우고 도구를 호출합니다. 실제 실행 결과입니다(가상의 메모 폴더, 2026-12-13).

```text
== 도구 목록 ==
- list_files: 메모 폴더 안의 파일 이름을 정렬해서 돌려줍니다(읽기 전용).
- count_by_extension: 메모 폴더의 파일을 확장자별로 센 결과를 돌려줍니다(읽기 전용).

== list_files() ==
list_files .
{'result': ['아이디어/책-제목.txt', '표.csv', '할일.md', '회의/2026-12-01.md', '회의/2026-12-08.md']}

== count_by_extension() ==
{'.csv': 1, '.md': 3, '.txt': 1}

== 바깥 경로 시도: list_files('..') ==
오류 여부: True
Error executing tool list_files: 허용된 폴더 바깥은 볼 수 없습니다

== 자료와 프롬프트 ==
resource: notes://about
prompt: weekly_summary
```

- 두 번째 블록의 `list_files .` 한 줄은 서버가 **stderr로 남긴 로그**가 화면에 함께 보인 것입니다. 통신(stdout)과 섞이지 않고 따로 흐릅니다.
- 마지막에 **`..` 로 바깥 폴더를 보려 하자 거부**되었습니다. 이 안전장치가 서버의 가장 중요한 부분입니다.
- 위 출력 중 SDK가 stderr에 찍는 안내 로그 줄(시각·서버 모듈 표시)은 생략했습니다.

(공식 안내는 파이썬 서버를 Claude Desktop 설정으로 시험합니다. 이 책은 SDK의 `Client`로 시험했고, 이 시험 방식은 공식 페이지에서 확인한 것이 아닙니다.)

## 4. 클로드 코드에 연결

04-2의 명령으로 연결합니다(이름을 `--env` 앞에!).

```bash
claude mcp add notes --env NOTES_ROOT=/연습용/메모폴더 -- python /경로/notes_server.py
claude mcp list
```

이 책의 실행에서 `notes: … - √ Connected`가 나왔고, 04-3에서 `claude -p`로 서버의 도구를 호출해 응답을 받았습니다. `python`은 **`mcp` 패키지가 설치된 파이썬**이어야 합니다(가상 환경의 파이썬 경로를 쓰는 것이 안전합니다).

## 5. 만들 때의 안전 규칙

안전 규칙을 그림으로 정리하면 다음과 같습니다.

![서버를 만들 때 지킬 것 — 카드](../assets/p04-4-cards-safety.png)

- **허용 범위를 코드로 제한**합니다(폴더·도메인·행위). 클로드의 판단에 맡기지 않습니다.
- 처음에는 **읽기 전용**으로 만들고, 쓰기 기능은 확인 단계를 둔 뒤에 더합니다.
- 비밀(토큰·키)은 코드에 적지 않고 **환경 변수**로 받습니다(예제의 `NOTES_ROOT`처럼).
- 서버가 외부 글(웹·메일)을 읽는다면 프롬프트 주입 위험을 가정하고 도구 범위를 줄입니다.
- 코드는 **직접 읽어 본 뒤** 연결합니다. 이 책의 예제도 연결 전에 코드를 읽으세요.

## 👣 따라 하기

1. 가상 환경에 `mcp>=2`를 설치합니다.
2. `code/mcp_demo/make_notes.py`로 가짜 메모 폴더를 만들고 `04_mcp_client_test.py`를 실행해 위 출력과 비교합니다(SDK가 없으면 건너뜁니다).
3. `notes_server.py`에 도구 하나를 더합니다(예: 파일 개수만 세는 `count_files`). 설명 글을 쓰고 다시 시험합니다.
4. 안전장치를 일부러 빼 보고 `..`가 통과하는지 확인한 뒤, 되돌립니다(연습용 폴더에서만).
5. 연결해서 클로드에게 새 도구로 질문해 봅니다.

## 🆘 막힐 때

| 증상 | 해 볼 것 |
|---|---|
| `No module named mcp` | 서버를 실행하는 파이썬에 SDK가 설치되었는지 확인합니다. 가상 환경의 파이썬 경로를 씁니다 |
| `cannot import name 'MCPServer'` | SDK 버전이 2.0.0 미만일 수 있습니다. 버전을 확인하고 업그레이드합니다 |
| 연결되자마자 끊김 | 서버가 `print()`로 stdout에 글을 쓰고 있지 않은지 확인합니다 |
| 도구가 안 보임 | `@mcp.tool()` 데코레이터와 설명 글이 있는지, 서버가 실제로 시작되는지(직접 실행) 확인합니다 |
| 환경 변수가 안 읽힘 | `--env` 뒤에 `KEY=값`이 있는지, 이름이 `--env` 앞에 있는지 확인합니다 |

## ➡️ 다음 단계로

- 04-5. 남이 만든 서버를 연결할 때의 기준표
- 5부. 반복 절차를 스킬로

## 근거·출처

| 구분 | 출처 | 위치 | 비고 |
|---|---|---|---|
| 공식 문서 | [MCP 서버 만들기(파이썬)](https://modelcontextprotocol.io/docs/develop/build-server) | Python 3.10+, SDK 2.0.0+, `MCPServer`, `@mcp.tool()`, `mcp.run(transport="stdio")`, stdout 금지 | 2026-12-13 확인(앞 약 4만 자만 원문 확인) |
| 직접 실행 | `code/04_mcp_client_test.py`, `code/mcp_demo/` | 도구 목록·호출·거부 출력 | 2026-12-13, `mcp 2.3.0`, Python 3.13, 임시 폴더·가상 데이터 |
| 직접 실행 | `claude mcp add/list` | 연결 확인 | 2026-12-13, `2.1.346` |
| 확인하지 못함 | 공식 페이지의 pip 설치 안내, MCP Inspector의 파이썬 사용법, SDK `Client` 시험 방식의 공식 안내 | | 이 책에서 확인하지 못함 |

## 관련 페이지

- 04-1. 🟡 MCP란
- 04-2. 🟡 MCP 연결 실습
- 04-5. 🟡 연결 도구 고르기
