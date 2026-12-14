<!--
**상태**: 🔵 검토 중
**분류**: 10. 막힐 때
**태그**: #해결 #설치 #한도
**작성일**: 2026-12-13
-->
> 📅 **최종 확인**: 2026-12-13

막혔을 때 가장 먼저 할 일은 **증상을 한 줄로 적는 것**입니다. "안 돼요"가 아니라 "`claude` 입력 시 command not found"처럼 적으면, 이 페이지의 표에서 바로 찾을 수 있습니다. 설치·로그인·한도·성능은 **공식 문제 해결 문서(2026-12-13 확인)** 를, 같은 실수 반복은 **이 책의 실험과 앞 부의 내용**을 근거로 정리했습니다.

![증상 → 원인 → 해결 — 만화](../assets/p10-1-comic-symptoms.png)

## 요약

- 먼저 **읽기 전용 진단**: `claude --version`, `claude doctor`(세션 안에서는 `/doctor`), 연결 도구는 `/mcp`.
- 설치가 안 되면 **PATH, 네트워크, 설치 방식 중복**을 차례로 봅니다.
- 한도 메시지는 **기다리거나, 모델을 바꾸거나, 범위를 줄이는** 세 가지가 전부입니다.
- 같은 실수가 반복되면 **같은 대화에서 세 번째로 고치게 하지 말고** `/clear` 후 요청을 다시 씁니다.
- `rm -rf ~/.claude` 같은 **초기화는 마지막 수단**입니다.

[TOC]

## 1. 진단 명령부터

![진단 명령 세 가지](../assets/p10-1-cards-diagnose.png)

저자가 실제로 실행한 결과입니다(`code/10_run_result.txt`).

```text
$ claude --version
2.1.346 (Claude Code)

$ claude doctor        # 핵심 줄만 발췌
Running: native (2.1.346)
Platform: linux-x64
Search: OK (/usr/bin/rg)
Auto-updates: disabled (set by env: DISABLE_AUTOUPDATER)
API connectivity: API answered HTTP 200
(경고 3건: 설치 방식 'unknown', /root/.local/bin/claude 없음, /opt/node22/bin/claude 에 npm 전역 설치 잔존)
```

- 경고 3건은 **저자의 클라우드 컨테이너 구성**에서 나온 것입니다. 이 책은 `claude install` 같은 권고를 **적용하지 않았습니다**(여러분의 컴퓨터가 아니기 때문입니다).
- 같은 경고가 **여러분의 컴퓨터에서 나오면** 공식 문서의 뜻은 이렇습니다: 설치가 둘 이상 겹쳐 있거나, 설정 정보가 비어 있다는 신호입니다. 권고대로 한 가지 설치만 남기면 됩니다.
- 공식 문서 설명: `claude doctor`는 **읽기 전용 진단**이고, 세션 안의 `/doctor`는 고칠 방법을 제안합니다.

## 2. 설치가 안 될 때

| 증상 | 가능한 원인 | 해결(공식 문서) |
|---|---|---|
| `claude: command not found` | 실행 파일은 `~/.local/bin/claude` 인데 PATH 에 없음 | zsh: `echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc && source ~/.zshrc`, bash(Linux)는 `~/.bashrc`, macOS bash 는 `~/.bash_profile`. 그다음 `claude --version` |
| 버전이 이상하거나 두 개가 보임 | 여러 방식으로 중복 설치 | `which -a claude` 로 확인하고 **한 가지 설치만** 남김 |
| 설치 중 권한 오류 | 설정 파일·폴더 소유권 | 문서가 `chmod u+w ~/.zshrc` 와 `~/.claude/downloads`, `~/.local/share/claude` 등의 소유권 확인을 안내 |
| `npm install -g` 가 권한 오류 | 시스템 폴더에 설치 시도 | **`sudo npm install -g` 는 쓰지 말라**고 문서가 안내(Node 18 이상 필요) |
| 설치 스크립트가 HTML 을 돌려줌, 다운로드 실패 | 네트워크·프록시·지역 제한 | `curl -sI https://downloads.claude.ai/claude-code-releases/latest` 가 200 인지 확인. 프록시는 `HTTPS_PROXY`, 사내 인증서는 `NODE_EXTRA_CA_CERTS` |
| `Killed` | 메모리 부족 | 문서에 오류 표가 있음(세부 해결은 문서 참조) |
| `Release verification failed` | 내려받은 파일 검증 실패 | `claude update` 또는 `claude install` |
| 자동 업데이트 실패 | 업데이트 중 오류 | `claude update` |

설치 명령 모음(공식 설정 문서, 확인 2026-12-13):

| 방식 | 명령 | 자동 업데이트 |
|---|---|---|
| 네이티브(macOS·Linux·WSL) | `curl -fsSL https://claude.ai/install.sh \| bash` | 있음 |
| 네이티브(Windows PowerShell) | `irm https://claude.ai/install.ps1 \| iex` | 있음 |
| Homebrew | `brew install --cask claude-code` | 없음 |
| WinGet | `winget install Anthropic.ClaudeCode` | 없음 |
| npm | `npm install -g @anthropic-ai/claude-code@latest` | — |

[[TIP("스크립트를 파이프로 실행하기 전에")]]

`curl ... | bash` 는 내려받은 스크립트를 **바로 실행**합니다. 공식 문서의 안내이지만, 불안하면 먼저 파일로 내려받아 읽어 보고 실행할 수 있습니다. 출처 주소가 **공식 문서에 적힌 것과 같은지** 꼭 확인하세요.

[[/TIP]]

### WSL·Windows

- WSL 은 **WSL 터미널 안에서** 설치하고 실행합니다. WSL1 에서 `Exec format error` 가 나면 `wsl --set-version <배포판> 2` 로 WSL 2 로 바꿉니다(문서).
- `exec: node: not found` 는 Windows 쪽 경로(`/mnt/c`)를 쓸 때 나는 오류로 문서에 있습니다.
- 파일 검색이 느리면 프로젝트를 `/mnt/c` 가 아니라 **WSL 의 `/home/` 아래**로 옮기라고 문서가 안내합니다.
- Windows 는 Git for Windows 를 권장하며, 위치는 `CLAUDE_CODE_GIT_BASH_PATH` 로 알려 줄 수 있습니다(문서).

## 3. 로그인·계정이 안 될 때

| 증상 | 해결(공식 문서) |
|---|---|
| 로그인 자체가 안 됨 | 문서상 **Pro·Max·Ultra·Team·Enterprise·Console 계정**이 필요합니다(무료 요금제는 해당 없음). |
| 계정을 바꾸고 싶음, 꼬임 | `/logout` 후 다시 시작하거나 `claude auth login` |
| 브라우저가 안 열림 | 로그인 화면에서 `c` 를 눌러 **주소를 복사**해 직접 붙여 넣기 |
| `That doesn't look like the full code` | 붙여 넣은 코드가 잘림. `#` 이 포함된 **전체**를 복사 |
| `API Error: 403 Request not allowed` | 계정·프록시·지역 문제일 수 있음 → 문서 참조 |
| `Login expired · Please run /login` | `/login` 으로 다시 로그인 |
| macOS 에서 키체인 문제 | `claude doctor` 로 확인 |
| `ANTHROPIC_API_KEY` 를 설정했더니 로그인 화면이 안 나옴 | 키를 승인했다면 로그인 안내를 건너뜁니다(문서). **어떤 방식으로 접속 중인지** 의식하세요. |

이 책은 **`/en/authentication` 페이지는 열람하지 못했습니다**(확인하지 못함). 위 내용은 문제 해결·설정 문서에서 확인한 것입니다. 결제·계정 관련은 claude.ai 의 "Get help" 로 문의하라고 문서가 안내합니다.

## 4. 한도·오류 메시지

| 메시지 | 뜻 | 할 일 |
|---|---|---|
| `You've hit your session limit` | 현재 사용 구간의 한도 도달 | 초기화될 때까지 기다리기, 또는 모델·범위 줄이기 |
| `weekly limit` / `Opus limit` / `Sonnet limit` | 주간·모델별 한도 도달 | 다른 모델로 바꾸거나 기다리기 |
| `Usage credits ran out…` | 추가 사용량(크레딧) 소진 | 크레딧 상태 확인 |
| `Credit balance is too low` | 콘솔(API) 잔액 부족 | 잔액 충전 |
| `429` | 요청이 너무 많음 | 자동으로 **최대 10번까지 재시도**합니다(지출 한도 때문의 429 는 재시도하지 않음) |
| `529 Overloaded` | 서비스 과부하. **한도에 포함되지 않음** | `status.claude.com` 확인, 기다리거나 `/model` 로 변경 |

- 위 표의 메시지 문구와 의미는 공식 오류 문서(2026-12-13)에서 확인했습니다. 다만 **한도 항목의 세부 설명은 요약으로만 확인**했으므로, 정확한 초기화 시각 등은 `/usage` 와 공식 문서를 직접 보세요.
- 한도를 덜 쓰는 방법은 6부(06-3 절약 기법, 06-4 모델·한도·비용 관리)에서 다뤘습니다.

## 5. 느리거나 멈출 때

| 증상 | 해결(공식 문서) |
|---|---|
| 대화가 길어져 느려짐 | `/compact` 를 자주, 큰 작업 사이엔 **새로 시작** |
| 검색이 느림·실패 | 큰 빌드 폴더를 `.gitignore` 에 넣기. 내장 ripgrep 이 문제면 시스템 ripgrep 설치 후 `USE_BUILTIN_RIPGREP=0`. `claude doctor` 의 `Search` 줄로 확인 |
| 플러그인·MCP·훅이 원인 같음 | `claude --safe-mode` 로 **그것들 없이** 시작해 비교 |
| 메모리 2.5GB 경고 | 재시작 후 `claude --continue` |
| 멈춤 | `Ctrl+C` 후 `claude --resume` |
| 자동 압축이 계속 반복 | `/compact`, `/clear`, 서브에이전트로 나누기 |

[[TIP("/heapdump 는 공유하지 마세요")]]

문서에 따르면 `/heapdump` 가 만드는 스냅샷에는 **대화와 자격 증명이 들어 있습니다.** 버그 보고에 첨부해야 한다면 `-diagnostics.json` 파일만 붙이세요.

[[/TIP]]

연결 도구(MCP)가 안 보일 때는 세션 안에서 `/mcp` 로 상태를 봅니다. 터미널에서는 `claude mcp list` 를 쓸 수 있고, 이 책 4부에서 직접 실행해 확인했습니다. 다만 이번에 확인한 **문제 해결 문서에는 이 명령이 없었고**, MCP 전용 문제 해결 페이지는 열람하지 못했습니다(확인하지 못함).

## 6. 같은 실수가 반복될 때

"방금 고쳤는데 또 같은 실수를 해요"는 가장 흔한 막힘입니다. 원인과 해법은 대체로 세 가지입니다.

| 원인 | 해법 | 이 책의 위치 |
|---|---|---|
| 규칙이 **대화에만** 있고 파일에 없음 | 반복되는 규칙은 `CLAUDE.md` 에 한 줄로 | 03부 |
| 같은 대화에 **틀린 시도가 쌓여** 있음 | 두 번 고쳐도 안 되면 `/clear` 후 **배운 점을 넣어 요청을 다시 쓰기** | 10-2 |
| "절대 하면 안 되는 일"을 말로만 부탁함 | 말이 아니라 **권한 `deny` 규칙이나 훅**으로 막기 | 07-4, 09-2 |
| 한 번에 너무 많은 일을 시킴 | 한 가지씩, 계획 먼저 | 09-1 |

- "두 번 고쳐도 안 되면 `/clear`" 는 공식 모범 사례 문서의 안내를 바탕으로 한 정리입니다. 이 책이 **횟수별 효과를 측정하지는 않았습니다.**
- 말로 부탁한 규칙은 **어겨질 수 있습니다.** 어기면 안 되는 것은 07-4(훅)와 09-2(`deny`)처럼 **도구가 막게** 하세요.

반복되는 이유와 해법을 그림으로 정리하면 다음과 같습니다.

![같은 실수가 반복될 때 — 카드](../assets/p10-1-cards-repeat.png)

## 7. 마지막 수단: 초기화

| 하려는 일 | 명령 | **사라지는 것** |
|---|---|---|
| 로그인 상태만 초기화 | `/logout` | 로그인 정보 |
| 이 프로젝트의 클로드 설정 초기화 | `rm -rf .claude`, `rm -f .mcp.json` | 프로젝트 설정·훅·연결 도구 설정 |
| 내 전체 설정 초기화 | `rm -rf ~/.claude`, `rm ~/.claude.json` | **모든 설정, 허용한 도구, MCP 설정, 대화 기록** |

초기화 세 가지와 사라지는 것을 그림으로 정리하면 다음과 같습니다.

![초기화 세 가지 — 카드](../assets/p10-1-cards-reset.png)

공식 문서가 안내하는 명령입니다. 지우기 전에 **백업**(폴더 복사)하고, 위의 진단과 `--safe-mode` 를 먼저 시도하세요. 이 책은 이 명령을 **직접 실행하지 않았습니다.**

버그라고 생각되면 세션 안의 `/feedback` 으로 보내거나 공식 GitHub 저장소(anthropics/claude-code)에 이슈를 등록합니다(문서). `/bug` 명령은 이번에 확인한 문서에서 찾지 못했습니다(확인하지 못함).

## 👣 따라 하기

1. 막힌 증상을 **한 줄**로 적습니다(오류 문구 그대로).
2. `claude --version` 과 `claude doctor` 를 실행해 경고를 읽습니다.
3. 위 표에서 증상을 찾아 **하나만** 시도합니다.
4. 안 풀리면 `claude --safe-mode` 로 플러그인·MCP·훅 영향을 가립니다.
5. 같은 실수 반복이면 `/clear` 후 10-2 의 방법으로 요청을 다시 씁니다.

## 🆘 막힐 때

| 증상 | 확인할 것 |
|---|---|
| 표에 내 증상이 없음 | 오류 문구를 그대로 복사해 공식 문서(troubleshooting·errors)에서 검색 |
| 해결 명령이 내 컴퓨터에서 다르게 동작 | 운영체제(WSL 여부)와 설치 방식(`which -a claude`)을 먼저 확인 |
| 문서와 내 화면의 메시지가 다름 | 버전이 다를 수 있음. `claude --version` 확인 후 `claude update` |

## ➡️ 다음 단계로

증상이 환경이 아니라 **요청 때문**이라면 10-2 로 가세요.

## 근거·출처

| 구분 | 출처 | 위치 | 비고 |
|---|---|---|---|
| 공식 문서 | Claude Code 문제 해결 | 로그인·성능·검색·초기화 | 확인 2026-12-13 |
| 공식 문서 | Claude Code 설치 문제 해결 | PATH·권한·네트워크·WSL | 앞부분 원문, 뒷부분은 요약으로만 확인 |
| 공식 문서 | Claude Code 설정(설치 방식) | 설치 명령·업데이트 | 확인 2026-12-13 |
| 공식 문서 | 오류 참조 | 한도·429·529 | 앞부분 원문, 한도 세부는 요약으로만 확인 |
| 직접 실행 | `claude --version`, `claude doctor` | `code/10_run_result.txt` | 저자의 클라우드 컨테이너 |
| 확인하지 못함 | 인증 문서, MCP 문제 해결 페이지, `/bug` | — | 열람하지 못함 |

## 관련 페이지

- 10-2. 🟢 요청 다시 쓰기 7가지와 하면 안 되는 것
- 06-4. 🟡 모델·한도·비용 관리
- 07-4. 🔴 훅과 자동 검사
- 09-2. 🔴 보안과 비밀 정보: 키 관리, 외부 도구 신뢰
