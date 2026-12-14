<!--
**상태**: 🔵 검토 중
**분류**: 01. 시작하기
**태그**: #기초 #설치
**작성일**: 2026-12-13
-->
> 📅 **최종 확인**: 2026-12-13

이 페이지에서는 클로드 코드를 쓰기 위한 준비를 마칩니다. 준비물은 **계정, 터미널, 설치 명령** 세 가지입니다. 설치 명령은 공식 문서에 적힌 것만 소개합니다.

![준비물은 세 가지면 됩니다 — 만화](../assets/p01-2-comic-prepare.png)

## 요약

- 클로드 코드는 **Pro·Max·Ultra·Team·Enterprise 구독 또는 Console 계정**이 필요합니다. 무료 claude.ai 플랜에는 포함되지 않습니다.
- 공식 문서가 권장하는 설치는 **명령 한 줄**(네이티브 설치)이고, 설치 후 `claude --version`으로 확인합니다.
- 처음 `claude`를 실행하면 **브라우저에서 로그인**합니다.

[TOC]

## 1. 계정 준비

공식 설정 문서는 계정 조건을 이렇게 적습니다.

> "Claude Code requires a Pro, Max, Ultra, Team, Enterprise, or Console account. The free claude.ai plan does not include Claude Code access."

| 로그인 방법 | 설명 |
|---|---|
| Claude 구독 (Pro, Max, Ultra, Team, Enterprise) | 빠른 시작 문서가 '권장'으로 표시한 방법 |
| Claude Console | 선불 크레딧으로 API를 쓰는 방법 |
| 클라우드 제공업체 (Amazon Bedrock, Google Cloud, Microsoft Foundry) | 회사 환경 등에서 쓰는 방법 |

로그인 방법을 그림으로 정리하면 다음과 같습니다.

![로그인 방법 세 가지 — 카드](../assets/p01-2-cards-login.png)

각 플랜의 가격과 사용 한도는 이 책에서 확인하지 못했습니다. 바뀌기 쉬운 정보이므로 가입 전에 공식 요금 안내를 직접 확인하세요. 비용을 아끼는 방법은 6부에서 직접 측정하며 다룹니다.

## 2. 내 컴퓨터 확인

공식 설정 문서가 적은 시스템 조건입니다.

| 항목 | 조건 |
|---|---|
| 운영체제 | macOS 13.0 이상, Windows 10 1809 이상 또는 Windows Server 2019 이상, Ubuntu 20.04 이상, Debian 10 이상, Alpine Linux 3.19 이상 |
| 메모리·CPU | RAM 4GB 이상, x64 또는 ARM64 프로세서 |
| 네트워크 | 인터넷 연결 필요 |
| 셸 | Bash, Zsh, PowerShell, CMD |
| 지역 | Anthropic이 지원하는 국가에서만 사용 가능 |

Windows에서는 **Git for Windows**가 있으면 클로드가 Bash 도구를 쓸 수 있어 권장됩니다. 없으면 PowerShell을 대신 사용합니다. WSL(리눅스용 윈도우 하위 시스템)에서 쓸 때는 필요하지 않습니다.

## 3. 설치

![내 컴퓨터에 맞는 설치 방법](../assets/p01-2-cards-install.png)

공식 문서가 **권장(Recommended)** 으로 표시한 네이티브 설치 명령입니다.

| 환경 | 명령 |
|---|---|
| macOS · Linux · WSL | `curl -fsSL https://claude.ai/install.sh \| bash` |
| Windows PowerShell | `irm https://claude.ai/install.ps1 \| iex` |
| Windows CMD | `curl -fsSL https://claude.ai/install.cmd -o install.cmd && install.cmd && del install.cmd` |

대안도 있습니다. 다만 아래 두 방법은 **자동으로 업데이트되지 않으므로** 내가 직접 업그레이드해야 합니다.

| 방법 | 설치 | 업그레이드 |
|---|---|---|
| Homebrew | `brew install --cask claude-code` | `brew upgrade claude-code` |
| WinGet | `winget install Anthropic.ClaudeCode` | `winget upgrade Anthropic.ClaudeCode` |

[[TIP("설치 명령은 공식 주소인지 확인하세요")]]

위 명령은 인터넷의 설치 파일을 받아 바로 실행합니다. **이 책이나 다른 글에서 복사하기 전에, 공식 문서의 같은 명령과 주소(`claude.ai/install.…`)가 맞는지 비교하세요.** 이 책과 문서가 다르면 공식 문서를 따릅니다. 이는 이 책의 권장 습관이며, 공식 문서의 요구 사항은 아닙니다.

[[/TIP]]

## 4. 설치 확인

설치가 끝나면 **새 터미널 창**에서 버전을 확인합니다.

```bash
claude --version
```

공식 빠른 시작 문서는 이 명령이 "버전 번호 다음에 `(Claude Code)`"를 출력한다고 설명합니다. 이 책을 쓰면서 직접 실행한 결과입니다(2026-12-13, 리눅스 환경).

```text
2.1.346 (Claude Code)
```

버전 번호는 독자마다 다르고 시간이 지나면 바뀝니다. **번호가 아니라 `(Claude Code)`가 보이는지** 확인하세요. 같은 명령에 `--help`를 붙이면 사용법이 나오며, 첫머리는 이렇습니다(직접 실행한 결과, 일부).

```text
Usage: claude [options] [command] [prompt]

Claude Code - starts an interactive session by default, use -p/--print for
non-interactive output
```

문제가 있을 때 쓰는 진단 명령으로 `claude doctor`가 공식 설정 문서에 소개되어 있습니다.

## 5. 업데이트와 첫 로그인

- 네이티브 설치는 **백그라운드에서 자동으로 업데이트**되고, 새 버전은 **다음에 클로드 코드를 시작할 때** 적용됩니다.
- 직접 업데이트하려면 `claude update`를 실행합니다. 최신이면 "Claude Code is up to date (버전)"이 나온다고 문서에 적혀 있습니다.
- 처음 `claude`를 실행하면 로그인을 요구합니다. 구독이나 Console 계정이라면 **브라우저에서 안내에 따라 인증**합니다. 로그인은 나중에 `/login`으로 바꿀 수 있습니다.
- 환경 변수 `ANTHROPIC_API_KEY`를 설정해 두었고 클로드 코드가 물어볼 때 승인하면 로그인 단계를 건너뜁니다. API 키는 **누구에게도 보이지 않게** 보관하세요.

로그아웃과 계정 전환의 자세한 방법은 이 책에서 확인하지 못했습니다. 공식 인증(Authentication) 문서를 참고하세요.

## 👣 따라 하기

1. 가입한 계정으로 클로드 코드를 쓸 수 있는지 확인합니다(무료 플랜은 불가).
2. 내 운영체제에 맞는 설치 명령을 **공식 문서와 대조한 뒤** 실행합니다.
3. 터미널을 닫고 새로 열어 `claude --version`을 실행합니다.
4. `(Claude Code)`가 보이면 준비 끝입니다. 로그인은 다음 페이지에서 첫 실행할 때 합니다.

## 🆘 막힐 때

| 증상 | 해 볼 것 |
|---|---|
| `claude` 명령을 찾을 수 없다고 나옴 | 설치 직후에는 **새 터미널 창**을 열어 다시 시도합니다(일반적인 방법). 그래도 안 되면 공식 설치 문제 해결 문서를 확인하세요. 이 책에서는 원인을 확인하지 못했습니다 |
| Windows에서 Bash 관련 오류 | Git for Windows 설치를 고려합니다. 찾지 못하면 설정 파일에 `CLAUDE_CODE_GIT_BASH_PATH`를 지정하라고 공식 설정 문서에 안내되어 있습니다 |
| 로그인이 안 됨 | 쓰려는 계정이 Pro·Max·Ultra·Team·Enterprise 구독이나 Console 계정인지, 무료 플랜이 아닌지 확인합니다 |
| 설치한 방법이 헷갈림 | Homebrew·WinGet 설치는 자동 업데이트가 없습니다. 위 표의 업그레이드 명령을 씁니다 |

[[TIP("지우기 전에 알아 둘 것")]]

설정 폴더(`~/.claude`)까지 지우면 **설정, 허용한 도구 목록, MCP 설정, 대화 기록이 함께 사라진다**고 공식 설정 문서가 경고합니다. 지우기 전에 필요한 것은 백업하세요. 제거 명령은 공식 문서를 따릅니다.

[[/TIP]]

## ➡️ 다음 단계로

- 01-3. 첫 프로그램을 말로 만들기

## 근거·출처

| 구분 | 출처 | 위치 | 비고 |
|---|---|---|---|
| 공식 문서 | [Advanced setup](https://code.claude.com/docs/en/setup) | 시스템 요구 사항, 설치, 업데이트, 인증, 제거 | 2026-12-13 확인. 문서에 날짜·버전 표시 없음 |
| 공식 문서 | [Quickstart](https://code.claude.com/docs/en/quickstart) | 준비물, 설치, `claude --version`, 첫 로그인 | 2026-12-13 확인 |
| 공식 문서 | [Claude Code overview](https://code.claude.com/docs/en/overview) | 계정 조건, 설치 방법 요약 | 2026-12-13 확인 |
| 직접 실행 | `claude --version`, `claude --help` | 2.1.346 (Claude Code) | 2026-12-13, 이 책 작성 환경(리눅스) |

## 관련 페이지

- 01-1. 🟢 바이브코딩이란: 할 수 있는 일, 못 하는 일
- 01-3. 🟢 첫 프로그램을 말로 만들기
