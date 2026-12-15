<!--
**상태**: 🔵 검토 중
**분류**: 02. 기본기
**태그**: #기본기 #GitHub
**작성일**: 2026-12-13
-->
> 📅 **최종 확인**: 2026-12-13

Git으로 내 컴퓨터에 기록을 쌓았다면, GitHub에 올리면 **백업**이 되고 **다른 사람과 함께** 일할 수 있습니다. 이 페이지에서는 GitHub가 무엇인지, 저장소·브랜치·Pull request·Merge의 흐름은 어떻게 되는지, 클로드와 어떻게 함께 쓰는지 알아봅니다. 이 책의 원고도 같은 흐름(가지를 만들어 쓰고, Pull request로 합침)으로 만들고 있습니다.

![내 컴퓨터에서 GitHub으로 — 만화](../assets/p02-4-comic-github.png)

## 요약

- GitHub은 **Git으로 관리하는 프로젝트(저장소)를 클라우드에 보관하고 협업 도구를 더한 플랫폼**입니다.
- 협업의 기본 순서는 **브랜치 만들기 → 고치기 → Pull request → 검토 → Merge** 입니다.
- 클로드에게 "create a pr for my changes"처럼 요청해 Pull request를 만들 수 있지만, **올리기 전에 내용을 반드시 읽어 봅니다.**

[TOC]

## 1. GitHub과 Git은 어떻게 다른가

GitHub 공식 문서의 설명입니다.

> "GitHub builds on Git by hosting your Git projects, called repositories, in the cloud, as well as adding planning and collaboration tools."

둘의 차이를 그림으로 정리하면 다음과 같습니다.

![Git과 GitHub — 카드](../assets/p02-4-cards-vs.png)

| 구분 | 역할 | 위치 |
|---|---|---|
| Git | 파일 변경을 기록하는 버전 관리 도구 | 내 컴퓨터 |
| GitHub | Git 저장소를 보관하고 협업 도구(Pull request 등)를 제공하는 서비스 | 인터넷 |

## 2. 저장소 만들기

GitHub 공식 'Hello World' 안내의 순서입니다. 화면 문구는 바뀔 수 있습니다.

1. 로그인한 뒤 오른쪽 위의 **+** 메뉴에서 **New repository**를 누릅니다.
2. **Repository name**에 이름을 적습니다.
3. **Public**(공개) 또는 **Private**(비공개)을 고릅니다.
4. **Add a README file**은 선택 사항입니다.
5. **Create repository**를 누릅니다.

[[TIP("처음에는 Private을 권합니다")]]

공식 안내는 Public과 Private 중 고르라고만 하고, 차이를 따로 설명하지 않습니다. **이 책의 권장**은 이렇습니다. 처음에는 **Private**으로 시작하고, 저장소 안에 비밀번호·키·개인정보가 없는지 확인한 뒤에 Public으로 바꿉니다. Public 저장소는 누구나 볼 수 있습니다. 저장한 기록에도 남으므로, 한 번 올린 비밀 정보는 지워도 기록에 남을 수 있다는 점을 기억하세요.

[[/TIP]]

## 3. 내 컴퓨터와 GitHub 연결하기

연결하려면 로그인(인증)이 필요합니다. GitHub의 명령줄 도구 `gh`의 공식 매뉴얼은 로그인에 대해 이렇게 설명합니다.

- `gh auth login`의 기본 방식은 **웹 브라우저로 인증하는 방식**입니다. 받은 토큰은 시스템의 안전한 저장소에 보관됩니다.
- 로그인 상태는 `gh auth status`로 확인합니다.
- `git push`와 `pull` 같은 작업이 쓰는 방식(`ssh` 또는 `https`)은 로그인 중에 고르거나 `--git-protocol`로 정합니다.

비밀번호로 직접 푸시하는 방법은 이번에 확인한 GitHub 문서에서 찾지 못했습니다. 공식 인증 문서를 확인하고, **개인 액세스 토큰이나 키를 채팅·파일·저장소에 붙여 넣지 마세요.**

`gh`를 설치하는 방법은 이 책에서 확인하지 않았습니다. 공식 `gh` 안내를 참고하세요.

## 4. 브랜치와 Pull request

![GitHub 네 가지 용어](../assets/p02-4-cards-flow.png)

| 용어 | 뜻(GitHub 공식 문서) |
|---|---|
| 브랜치(branch) | 저장소의 **여러 버전을 동시에** 두는 방법. 기본 브랜치는 `main`이고, 새 브랜치는 그 시점의 `main`을 복사한 것 |
| Pull request(PR) | 고친 내용을 **합쳐 달라고 제안하고 검토를 요청**하는 것. 바뀐 줄(diff)이 보입니다 |
| base | 변경을 **합치고 싶은 대상 브랜치** |
| compare(head) | **내가 고친 브랜치** |
| Merge | 검토를 마친 변경을 대상 브랜치에 합침 |

공식 문서의 흐름을 정리하면 아래와 같습니다.

1. 저장소 화면의 **Branch** 메뉴에서 새 브랜치를 만들고, 그 브랜치에서 파일을 고쳐 저장합니다.
2. 저장소 화면에 노란 안내줄이 나타나면 **Compare & pull request**를 누릅니다.
3. **base**에 합칠 브랜치를, **compare**에 내가 고친 브랜치를 고릅니다.
4. 제목과 설명을 쓰고 **Create pull request**를 누릅니다.
5. 검토가 끝나면 아래쪽의 **Merge pull request**, 이어서 **Confirm merge**를 누릅니다. 필요하면 **Delete branch**로 쓰고 난 브랜치를 지웁니다.

주의할 점도 문서에 있습니다.

- Pull request는 **서로 다른 두 브랜치 사이에서만** 열 수 있습니다.
- 합치려는 변경이 서로 **충돌**하면, GitHub이 알려 주고 충돌을 해결할 때까지 **합치기를 막습니다.**

## 5. 클로드와 함께 쓰기

공식 '자주 쓰는 작업' 문서는 Pull request를 말로 요청하는 방법을 소개합니다.

> "You can create pull requests by asking Claude directly ("create a pr for my changes"), or guide Claude through it step-by-step."

이 책의 권장 순서를 그림으로 정리하면 다음과 같습니다.

![PR을 올리기까지 — 흐름](../assets/p02-4-flow-pr.png)

- 같은 문서에 따르면 클로드가 `gh pr create`로 PR을 만들면 세션이 그 PR과 연결됩니다. `gh`는 이 문장에만 나오며, 설정 방법은 그 페이지에 없습니다.
- 문서의 주의 사항: **"클로드가 만든 PR을 올리기 전에 검토하고, 위험하거나 고려할 점을 짚어 달라고 요청하라."**
- 이 책의 권장 순서는 이렇습니다. 클로드에게 PR을 만들게 한 뒤 **제목·설명·바뀐 파일을 직접 읽고**, 비밀 정보가 섞이지 않았는지 확인하고, 합치기(Merge)는 **내가 직접** 눌러 허용합니다.

[[TIP("main을 보호하세요")]]

혼자 쓰는 저장소라도 작업은 **새 브랜치**에서 하고 `main`에는 PR로 합치는 습관을 들이세요. 잘못된 변경이 바로 `main`에 들어가는 일을 막아 줍니다. 클로드가 알아서 `main`에 올리지 못하게 막는 설정은 3부(권한)에서 다룹니다. 브랜치 보호 기능은 이번에 확인한 GitHub 문서에는 없어서 이 책에서는 확인하지 못했습니다.

[[/TIP]]

## 👣 따라 하기

1. GitHub에 로그인해 **Private** 저장소를 만듭니다(예: `my-first-page`).
2. 01-3의 폴더에서 Git 저장소를 연결해 올립니다. 연결 주소와 명령은 저장소를 만든 직후 GitHub이 화면에 안내합니다.
3. GitHub 화면에서 새 브랜치를 만들고, `index.html`의 제목을 한 줄 고쳐 저장합니다.
4. **Compare & pull request**로 PR을 만들어 base와 compare가 어느 브랜치인지 확인한 뒤 **Merge pull request**를 눌러 봅니다.
5. 합쳐진 `main`에 고친 제목이 들어갔는지 확인합니다.

## 🆘 막힐 때

| 증상 | 해 볼 것 |
|---|---|
| 올릴 때 로그인(인증)을 요구함 | `gh auth login`의 브라우저 방식으로 로그인하고 `gh auth status`로 확인합니다 |
| PR 만들기 버튼이 안 보임 | 브랜치를 새로 만들어 고친 뒤 **서로 다른 두 브랜치** 사이인지 확인합니다 |
| Merge가 막힘 | 충돌이 있다는 뜻일 수 있습니다. GitHub이 알려 주는 충돌을 먼저 해결합니다. 클로드에게 충돌 설명을 요청해도 되지만 결과를 직접 확인하세요 |
| 비밀번호를 올려 버림 | 저장소를 **Private으로 바꾸고**, 해당 키는 **즉시 폐기하고 새로 발급**합니다. 지운 파일도 기록에 남을 수 있습니다 |
| 클로드가 올리려는 내용이 이상함 | 01-4의 승인 화면에서 **No**를 고르고 이유를 알려 줍니다 |

## ➡️ 다음 단계로

- 3부 03-1. 프로젝트 첫 세팅: 처음 5분 체크리스트

<!-- crosslinks:start -->
[[TIP("📚 시리즈 함께 보기")]]

- 『깃허브 사용법 총정리』 [09-3. 목적별 꼭 필요한 깃허브 정보: 바이브코딩·개인·팀·자동화·보안](https://wikidocs.net/517797) — 바이브코딩·팀·보안 등 목적별로 먼저 챙길 깃허브 정보를 봅니다

[[/TIP]]
<!-- crosslinks:end -->

## 근거·출처

| 구분 | 출처 | 위치 | 비고 |
|---|---|---|---|
| 공식 문서 | [About GitHub and Git](https://docs.github.com/en/get-started/start-your-journey/about-github-and-git) | GitHub과 Git의 정의 | 2026-12-13 확인 |
| 공식 문서 | [Hello World](https://docs.github.com/en/get-started/start-your-journey/hello-world) | 저장소 만들기, 브랜치, PR, Merge, 충돌 | 2026-12-13 확인 |
| 공식 문서 | [Creating a pull request](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/creating-a-pull-request) | base·compare, 서로 다른 두 브랜치 | 2026-12-13 확인 |
| 공식 문서 | [gh auth login](https://cli.github.com/manual/gh_auth_login) · [gh auth status](https://cli.github.com/manual/gh_auth_status) | 기본 인증 방식, 상태 확인 | 2026-12-13 확인 |
| 공식 문서 | [Common workflows (Claude Code)](https://code.claude.com/docs/en/common-workflows) | PR 요청 방법, 검토 주의 | 2026-12-13 확인 |
| 확인하지 못함 | 비밀번호 푸시 방법, 브랜치 보호 설정, `gh` 설치 방법, 커밋 이름·메일 설정 | – | 이번에 읽은 문서에 없음 |

## 관련 페이지

- 02-3. 🟡 파일·폴더·Git 기초: 되돌리는 안전망
- 03-1. 🟢 프로젝트 첫 세팅: 처음 5분 체크리스트
