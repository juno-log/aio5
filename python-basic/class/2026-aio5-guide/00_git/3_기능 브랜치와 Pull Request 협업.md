# Git 협업 3단계 — 기능 브랜치와 Pull Request 협업

> [!warning] 이용 조건
> 본 교육자료는 수강생 개인의 학습 목적에 한하여 이용할 수 있으며, 외부 AI 서비스에 업로드하거나 동영상을 포함한 2차 콘텐츠로 제작·재배포하는 행위를 금지합니다. 예외적 이용은 출처 표기, 비상업적 사용, 강사의 사전 동의를 모두 충족하는 경우에 한하여 허용됩니다.

| 항목 | 내용 |
| --- | --- |
| 과정 | Git 협업 (3단계 중 3단계) |
| 주제 | 기능 브랜치, Pull Request 생성·검토·Merge, 로컬 동기화, 브랜치 정리 |
| 소요 시간 | 약 70분 |
| 선수 조건 | 2단계 완료 (작업자 A 폴더 `~/git-practice/2026-git-start`, 작업자 B 폴더 `~/git-practice/2026-git-start-b`) |

---

## 시작 전 체크리스트

두 폴더가 GitHub와 같은 커밋에 있는지 확인합니다.

```bash
cd ~/git-practice/2026-git-start
git switch main
git fetch origin
git merge origin/main
git status
git log --oneline -1

cd ~/git-practice/2026-git-start-b
git switch main
git fetch origin
git merge origin/main
git status
git log --oneline -1
```

| 확인 항목 | 기대 결과 | 다를 때 |
| --- | --- | --- |
| `git switch main` | `Already on 'main'` 또는 `Switched to branch 'main'` | `invalid reference: main`이 나오면 폴더를 잘못 들어간 것이므로 `pwd`로 경로 확인 |
| `git merge origin/main` | `Already up to date.` | Fast-forward 출력이 나오면 받지 못한 커밋이 있었던 것이므로 그대로 진행 |
| `git status` 끝 줄 | 두 폴더 모두 `nothing to commit, working tree clean` | 수정 중인 파일이 있으면 2단계 실습을 끝내고 커밋·Push |
| `git log --oneline -1` | 두 폴더 모두 `B: A의 변경과 README 충돌 해결`, 커밋 ID 같음 | 2단계 실습 9를 다시 진행 |
| 작성자 설정 | A 폴더 `git config user.name` → `Worker A`, B 폴더 → `Worker B` | 2단계 실습 2를 다시 진행 |

### 완료 후 산출물

```txt
~/git-practice/2026-git-start/       (작업자 A)
├── README.md
├── team-guide.md                    ← 이번에 추가, Pull Request로 main에 합쳐짐
├── worker-a.md
└── worker-b.md

~/git-practice/2026-git-start-b/     (작업자 B) — 같은 파일 4개

GitHub
├── Pull requests 탭 → Closed 1개 (#1 Git 팀 협업 가이드 추가, Merged)
└── 브랜치 → main 하나 (기능 브랜치는 삭제됨)
```

---

## 1. 개념

### 1-1. 기능 브랜치를 쓰는 이유

2단계까지는 두 작업자가 `main`에서 직접 고치고 Push했습니다. 이 방식에서 생기는 문제는 다음과 같습니다.

| 문제 | 기능 브랜치를 쓰면 |
| --- | --- |
| 완성되지 않은 코드가 `main`에 바로 들어감 | 기능이 끝날 때까지 `main`은 그대로 |
| 다른 작업자와 같은 브랜치에서 자주 충돌 | 각자 자기 브랜치에서 작업하다가 합칠 때 한 번 정리 |
| Push하면 검토 없이 반영됨 | Pull Request에서 검토한 뒤에만 `main`에 합침 |
| 어떤 기능을 위한 커밋인지 구분이 어려움 | 브랜치 이름과 Pull Request 하나에 기능 하나 |

기능 브랜치란: 기능 하나를 개발하는 동안만 쓰고, `main`에 합친 뒤 지우는 브랜치입니다.

```txt
main ─── 기존 커밋 ──────────────────── Merge Commit
              \                        /
               feature/add-team-guide ─
```

### 1-2. 브랜치 이름 규칙

브랜치 이름은 `접두어/작업-내용` 모양으로 짓습니다. 이 실습은 `feature/add-team-guide`를 씁니다.

| 접두어 | 용도 | 예 |
| --- | --- | --- |
| `feature/` | 새 기능 | `feature/login-page` |
| `fix/` | 오류 수정 | `fix/readme-typo` |
| `docs/` | 문서 수정 | `docs/add-git-guide` |
| `test/` | 테스트 코드 | `test/add-login-test` |
| `refactor/` | 동작은 그대로 두고 코드 구조 개선 | `refactor/split-utils` |

### 1-3. Pull Request

Pull Request란: "내 브랜치의 변경을 이 브랜치에 합쳐 달라"는 요청을 GitHub에 올리고, 합치기 전에 변경 내용을 함께 검토하는 화면입니다. 줄여서 PR이라고 부릅니다.

| PR에서 하는 일 | 위치 |
| --- | --- |
| 작업 내용 설명 | PR 본문 |
| 바뀐 파일과 줄 비교 | `Files changed` 탭 |
| 줄 단위 리뷰 의견 남기기 | `Files changed` 탭에서 줄 옆 `+` |
| 추가 커밋 확인 | `Commits` 탭, `Conversation` 탭 |
| 최종 Merge | `Conversation` 탭 아래 `Merge pull request` |

| PR 화면 표시 | 의미 |
| --- | --- |
| `base: main` | 변경을 받아들일 브랜치 |
| `compare: feature/add-team-guide` | 변경을 가진 브랜치 |

> **참고: 한 계정으로 A와 B를 함께 하는 경우**
> GitHub는 PR 작성자가 자기 PR을 `Approve`하거나 `Request changes`하지 못하게 막습니다. 이 실습처럼 한 계정으로 두 역할을 하면 작업자 B의 검토는 `Comment`로 남깁니다. 실제 협업에서는 다른 계정의 검토자가 `Approve`한 뒤 Merge합니다.

### 1-4. Merge 방식

GitHub의 `Merge pull request` 버튼 옆 화살표로 방식을 고를 수 있습니다.

| 방식 | 결과 |
| --- | --- |
| `Create a merge commit` | 기능 브랜치의 커밋을 그대로 두고 Merge Commit을 하나 더 만듦 |
| `Squash and merge` | 기능 브랜치의 커밋을 하나로 합쳐 `main`에 올림 |
| `Rebase and merge` | 기능 브랜치의 커밋을 `main` 끝에 한 줄로 다시 붙임 |

이 실습은 Merge 구조를 그래프로 확인하기 위해 `Create a merge commit`을 씁니다.

### 1-5. 실습 흐름

```mermaid
sequenceDiagram
    participant A as 작업자 A
    participant G as GitHub
    participant B as 작업자 B
    A->>G: 브랜치 push, PR 생성
    B->>G: 검토 의견
    A->>G: 수정 커밋 push
    B->>G: 재검토, Merge
    G->>A: fetch, merge
    G->>B: fetch, merge
```

그림에서 볼 것: 작업자 A는 `main`에 직접 Push하지 않습니다. `main`이 바뀌는 시점은 GitHub에서 PR을 Merge하는 순간 한 번입니다.

---

## 2. 실습

작업자 A의 명령은 `~/git-practice/2026-git-start`, 작업자 B의 명령은 `~/git-practice/2026-git-start-b`에서 실행합니다. GitHub 화면 조작은 브라우저에서 `https://github.com/<내아이디>/2026-git-start`를 열고 진행합니다.

### 실습 1. 작업자 A가 기능 브랜치 만들기

**목표:** `main`을 기준으로 기능 브랜치를 만들고 그 브랜치로 이동합니다.

**요구사항:** 브랜치 이름은 `feature/add-team-guide`입니다.

**힌트:** `git switch -c <이름>`은 브랜치를 만드는 일과 그 브랜치로 이동하는 일을 한 번에 합니다.

| 명령 | 하는 일 |
| --- | --- |
| `git branch` | 로컬 브랜치 목록. 현재 브랜치 앞에 `*` |
| `git switch <이름>` | 이미 있는 브랜치로 이동 |
| `git switch -c <이름>` | 새 브랜치를 만들고 이동. `-c`는 create |

**결과 코드** — 작업자 A

```bash
cd ~/git-practice/2026-git-start
git branch
git switch -c feature/add-team-guide
git branch
```

**확인:** 첫 `git branch`는 `* main` 한 줄, `git switch -c`는 `Switched to a new branch 'feature/add-team-guide'`, 두 번째 `git branch`는 다음을 출력합니다. 프롬프트 끝 표시도 `(feature/add-team-guide)`로 바뀝니다.

```txt
* feature/add-team-guide
  main
```

### 실습 2. 기능 브랜치에서 파일 작성과 커밋

**목표:** 기능 브랜치에 커밋을 만들고, 그 커밋이 아직 `main`에는 없다는 것을 확인합니다.

**요구사항:** `team-guide.md`를 아래 내용으로 만들고 커밋 메시지 `A: Git 팀 협업 가이드 추가`로 커밋합니다.

```markdown
# Git 팀 협업 가이드

## 작업 시작

작업을 시작하기 전에 원격 저장소의 최신 변경사항을 확인합니다.

## 기능 개발

새로운 기능은 별도의 기능 브랜치에서 개발합니다.

## 작업 완료

작업이 완료되면 Pull Request를 생성하여 변경 내용을 검토합니다.
```

**결과 코드** — 작업자 A

```bash
code team-guide.md
git status
git add team-guide.md
git commit -m "A: Git 팀 협업 가이드 추가"
git log --oneline --decorate -5
```

**확인:** 파일 저장 후 `git status`는 다음과 같습니다. Untracked란: Git이 아직 한 번도 기록하지 않은 새 파일이라는 뜻입니다.

```txt
On branch feature/add-team-guide
Untracked files:
  (use "git add <file>..." to include in what will be committed)
	team-guide.md
```

커밋 후 `git log --oneline --decorate -5`의 위 두 줄은 다음과 같습니다.

```txt
0d561a5 (HEAD -> feature/add-team-guide) A: Git 팀 협업 가이드 추가
0138059 (origin/main, origin/HEAD, main) B: A의 변경과 README 충돌 해결
```

`HEAD -> feature/add-team-guide`는 새 커밋 위에, `main`과 `origin/main`은 그 아래 커밋에 있습니다. 새 커밋은 기능 브랜치에만 있습니다.

### 실습 3. 기능 브랜치를 GitHub에 Push

**목표:** 기능 브랜치를 GitHub에 올리고 로컬 브랜치와 원격 브랜치를 연결합니다.

**힌트:** 새 브랜치를 처음 Push할 때는 어느 원격의 어느 브랜치로 보낼지 알려 줘야 합니다.

| 부분 | 의미 |
| --- | --- |
| `git push` | 커밋 업로드 |
| `-u` | 로컬 브랜치를 원격 브랜치와 연결(upstream 설정). 이후 이 브랜치에서는 `git push`만 입력해도 됨 |
| `origin` | 보낼 원격 저장소 |
| `feature/add-team-guide` | 보낼 브랜치 이름. GitHub에도 같은 이름으로 생김 |

**결과 코드** — 작업자 A

```bash
git push -u origin feature/add-team-guide
git branch -a
```

**확인:** Push 출력에 GitHub가 PR 생성 주소를 알려 주는 `remote:` 줄과 새 브랜치 생성 줄이 나옵니다.

```txt
remote: Create a pull request for 'feature/add-team-guide' on GitHub by visiting:
remote:      https://github.com/<내아이디>/2026-git-start/pull/new/feature/add-team-guide
 * [new branch]      feature/add-team-guide -> feature/add-team-guide
branch 'feature/add-team-guide' set up to track 'origin/feature/add-team-guide'.
```

`git branch -a`(`-a`는 원격 추적 브랜치까지 모두 표시)의 출력은 다음과 같습니다.

```txt
* feature/add-team-guide
  main
  remotes/origin/HEAD -> origin/main
  remotes/origin/feature/add-team-guide
  remotes/origin/main
```

### 실습 4. Pull Request 만들기

**목표:** 기능 브랜치를 `main`에 합쳐 달라는 PR을 GitHub에 만듭니다.

**요구사항**

| 항목 | 값 |
| --- | --- |
| base | `main` |
| compare | `feature/add-team-guide` |
| 제목 | `Git 팀 협업 가이드 추가` |
| 본문 | 아래 예시 |

```markdown
## 작업 내용

- `team-guide.md` 파일을 추가했습니다.
- 작업 시작, 기능 개발, Pull Request 과정을 정리했습니다.

## 확인 사항

- Markdown 제목 구조를 확인해 주세요.
- 협업 절차 설명이 이해하기 쉬운지 검토해 주세요.
```

**힌트:** 저장소 첫 화면 위쪽에 `feature/add-team-guide had recent pushes`라는 노란 띠와 초록색 `Compare & pull request` 버튼이 보입니다. 띠가 보이지 않으면 실습 3 출력의 `remote:` 줄에 있는 주소를 브라우저에 붙여 넣어도 같은 화면이 열립니다.

![저장소 첫 화면의 Compare & pull request 띠](images/3-1_compare-pull-request.png)

**결과:** `Compare & pull request`를 누르면 `Comparing changes` 화면이 열립니다. 위쪽의 `base:`와 `compare:` 값이 요구사항과 같은지 보고, 그 오른쪽에 초록색 `Able to merge` 문구가 있는지 확인합니다. `Add a title` 칸에 제목, `Add a description` 칸에 본문을 넣은 뒤 초록색 `Create pull request`를 누릅니다.

![PR 작성 화면에 제목과 본문을 넣은 상태](images/3-2_pull-request-form.png)

화면 왼쪽 위 프로필 그림과 아이디 자리에는 각자 자신의 계정이 보입니다.

**확인:** 주소가 `https://github.com/<내아이디>/2026-git-start/pull/1`로 바뀌고, 제목 아래에 초록색 `Open` 표시와 `wants to merge 1 commit into main from feature/add-team-guide` 문장이 나옵니다. 저장소 위쪽 `Pull requests` 탭 옆 숫자가 `1`입니다.

### 실습 5. 작업자 B가 변경 내용 검토

**목표:** 바뀐 내용을 `Files changed` 탭에서 확인하고 수정 의견을 남깁니다.

**요구사항:** `team-guide.md`의 `## 작업 시작` 부분에 다음 의견을 남깁니다.

```txt
작업 시작 부분에 git fetch와 git merge 명령어 예시를 추가해 주세요.
```

**힌트**

1. PR 화면에서 `Files changed` 탭을 누릅니다. 새로 추가된 줄은 초록색 배경과 `+` 표시로 보입니다.
2. `작업을 시작하기 전에 ...` 줄에 마우스를 올리면 줄 번호 옆에 파란색 `+` 버튼이 나타납니다. 누르면 의견 입력 칸이 열립니다.
3. 의견을 입력하고 `Start a review`를 누릅니다.
4. `Files changed` 탭 오른쪽 위 초록색 `Submit review` 버튼(이전 화면에서는 `Review changes`)을 누르면 `Finish your review` 창이 열립니다. 창의 입력 칸에는 PR 전체에 대한 의견을 더 적을 수 있습니다. 선택지 중 `Comment`를 고른 뒤 창 아래쪽 `Submit review`를 누릅니다.

![Files changed 탭에서 연 Finish your review 창](images/3-3_finish-review.png)

한 계정으로 진행하면 `Approve`와 `Request changes`는 비활성화되어 있습니다. 1-3절 참고 내용과 같은 이유입니다.

**확인:** `Conversation` 탭으로 돌아가면 아래쪽에 눈 모양 아이콘과 함께 검토 기록이 추가되고, 오른쪽에 `View reviewed changes` 링크가 보입니다. 남긴 의견에는 `Owner`, `Author` 표시가 붙습니다.

### 실습 6. 작업자 A가 리뷰 의견 반영

**목표:** 같은 기능 브랜치에 커밋을 추가해 기존 PR을 갱신합니다.

**요구사항:** `team-guide.md`의 `## 작업 시작` 아래에 명령 예시를 추가하고 커밋 메시지 `A: 리뷰 의견에 따라 동기화 명령 추가`로 Push합니다.

**결과 코드** — `~/git-practice/2026-git-start/team-guide.md`의 `## 작업 시작` 부분:

````markdown
## 작업 시작

작업을 시작하기 전에 원격 저장소의 최신 변경사항을 확인합니다.

```bash
git fetch origin
git merge origin/main
```
````

```bash
git switch feature/add-team-guide
git status
git add team-guide.md
git commit -m "A: 리뷰 의견에 따라 동기화 명령 추가"
git push
```

실습 3에서 `-u`로 연결해 두었으므로 이번에는 `git push`만 입력합니다.

**확인:** `git push` 출력 마지막 줄이 `0d561a5..b12e3f5  feature/add-team-guide -> feature/add-team-guide` 형태입니다. 새 PR을 만들지 않아도 PR 화면의 `Commits` 탭 숫자가 `2`가 되고, `Conversation` 탭 아래쪽에 새 커밋이 추가됩니다. 리뷰 의견에는 `Outdated` 표시가 붙습니다. 의견을 단 줄이 바뀌었기 때문입니다.

### 실습 7. 작업자 B가 재검토 후 Merge

**목표:** 추가된 변경만 골라 확인하고 PR을 `main`에 Merge합니다.

**요구사항:** Merge 방식은 `Create a merge commit`, Merge 뒤 원격의 기능 브랜치를 삭제합니다.

**힌트**

1. `Conversation` 탭의 리뷰 의견 아래 또는 `Files changed` 탭 위쪽의 커밋 선택 메뉴에서 새 커밋만 골라 보면 바뀐 줄만 확인할 수 있습니다.
2. 재검토 항목: 요청한 명령어가 추가되었는가, Markdown 형식이 맞는가, 관련 없는 줄이 바뀌지 않았는가.
3. `Conversation` 탭 맨 아래 `No conflicts with base branch` 상자에서 초록색 `Merge pull request`를 누릅니다. `Commit message` 칸이 열리면 그대로 두고 `Confirm merge`를 누릅니다. 버튼 옆 화살표로 방식을 바꿀 수 있으며 기본값이 `Create a merge commit`입니다.
4. Merge가 끝나면 나타나는 `Delete branch` 버튼을 누릅니다.

![Conversation 탭 아래쪽의 Merge pull request 버튼](images/3-4_merge-pull-request.png)

상자 제목이 `This branch has conflicts that must be resolved`로 바뀌어 있으면 Merge 버튼이 눌리지 않습니다. 이 실습 순서대로 했다면 충돌이 생기지 않습니다.

**확인**

| 위치 | 기대 결과 |
| --- | --- |
| PR 제목 아래 | 보라색 `Merged` 표시 |
| PR 아래쪽 | `merged commit ... into main` 기록과 `deleted the feature/add-team-guide branch` 기록 |
| 저장소 첫 화면 (main) | 파일 목록에 `team-guide.md` |
| 저장소 → `Insights` → `Network` | 기능 브랜치 선이 main에서 갈라졌다가 다시 합쳐짐 |
| 저장소 → `Pull requests` → `Closed` | `Git 팀 협업 가이드 추가` 1개 |

Merge 전후의 GitHub `main`은 다음처럼 바뀝니다.

```txt
Merge 전                                  Merge 후
main ── 기존 커밋                          main ── 기존 커밋 ─────────── Merge Commit
           \                                           \                /
            feature ── 커밋1 ── 커밋2                    커밋1 ── 커밋2 ─
```

### 실습 8. 작업자 A의 로컬 main 동기화

**목표:** GitHub에서 Merge된 결과를 작업자 A의 로컬 `main`으로 받습니다.

**힌트:** GitHub에서 Merge해도 로컬 `main`은 자동으로 바뀌지 않습니다. `git switch main` 직후에 나오는 `up to date` 문구는 마지막 fetch 시점과 비교한 결과이므로, fetch 전에는 GitHub의 Merge를 반영하지 않은 상태에서도 `up to date`라고 나옵니다.

**결과 코드** — 작업자 A

```bash
cd ~/git-practice/2026-git-start
git switch main
git fetch origin
git log --oneline main..origin/main
git merge origin/main
git status
git log --oneline --graph --all --decorate -5
```

**확인:** `git log --oneline main..origin/main`은 받을 커밋 3개를 보여 줍니다.

```txt
50d820d Merge pull request #1 from <내아이디>/feature/add-team-guide
b12e3f5 A: 리뷰 의견에 따라 동기화 명령 추가
0d561a5 A: Git 팀 협업 가이드 추가
```

A의 로컬 `main`에는 새 커밋이 없으므로 `git merge`는 Fast-forward로 끝나고 `create mode 100644 team-guide.md`가 출력됩니다. 이어지는 `git status`는 `Your branch is up to date with 'origin/main'.`과 `nothing to commit, working tree clean`입니다.

### 실습 9. 작업자 B의 로컬 main 동기화

**목표:** 작업자 B도 Merge 결과를 받습니다.

**결과 코드** — 작업자 B

```bash
cd ~/git-practice/2026-git-start-b
git switch main
git fetch origin
git merge origin/main
ls
cat team-guide.md
```

**확인:** `ls` 출력이 `README.md  team-guide.md  worker-a.md  worker-b.md` 이고, `cat team-guide.md`에 `git fetch origin` 줄이 포함되어 있습니다.

### 실습 10. 기능 브랜치 정리

**목표:** Merge가 끝난 기능 브랜치를 로컬과 원격 추적 목록에서 지웁니다.

**요구사항:** 작업자 A 폴더에서 로컬 기능 브랜치를 지우고, 원격 추적 브랜치 목록을 정리합니다. 작업자 B 폴더에는 이 기능 브랜치를 만든 적이 없으므로 로컬 브랜치 삭제는 A에서만 합니다.

**힌트**

| 명령 | 하는 일 |
| --- | --- |
| `git branch -d <이름>` | Merge된 브랜치만 지움. Merge되지 않은 커밋이 있으면 거부함 |
| `git branch -D <이름>` | Merge 여부와 관계없이 강제로 지움. 커밋을 잃을 수 있어 실습에서는 쓰지 않음 |
| `git push origin --delete <이름>` | GitHub의 브랜치를 명령으로 지움. 실습 7에서 `Delete branch`를 눌렀다면 필요 없음 |
| `git fetch --prune` | GitHub에서 지워진 브랜치를 로컬의 원격 추적 목록에서도 지움. `--prune`은 정리한다는 뜻 |

**결과 코드** — 작업자 A (현재 브랜치가 `main`인 상태에서)

```bash
git branch
git branch -d feature/add-team-guide
git fetch --prune
git branch -a
```

작업자 B는 원격 추적 목록만 정리합니다.

```bash
cd ~/git-practice/2026-git-start-b
git fetch --prune
git branch -a
```

**확인:** A의 `git branch -d` 출력은 `Deleted branch feature/add-team-guide (was b12e3f5).`이고, 두 폴더의 `git branch -a` 출력이 다음과 같습니다.

```txt
* main
  remotes/origin/HEAD -> origin/main
  remotes/origin/main
```

---

## 3. 전체 명령

```bash
# 실습 1~2. 작업자 A: 기능 브랜치 생성과 커밋
cd ~/git-practice/2026-git-start
git switch main
git fetch origin
git merge origin/main
git switch -c feature/add-team-guide
code team-guide.md
git add team-guide.md
git commit -m "A: Git 팀 협업 가이드 추가"

# 실습 3. 기능 브랜치 Push
git push -u origin feature/add-team-guide

# 실습 4~5는 GitHub에서 진행 (PR 생성, 검토 의견)

# 실습 6. 리뷰 반영 (team-guide.md 수정 후)
git add team-guide.md
git commit -m "A: 리뷰 의견에 따라 동기화 명령 추가"
git push

# 실습 7은 GitHub에서 진행 (Merge, Delete branch)

# 실습 8. 작업자 A 동기화
git switch main
git fetch origin
git merge origin/main

# 실습 9. 작업자 B 동기화
cd ~/git-practice/2026-git-start-b
git switch main
git fetch origin
git merge origin/main

# 실습 10. 브랜치 정리
cd ~/git-practice/2026-git-start
git branch -d feature/add-team-guide
git fetch --prune
cd ~/git-practice/2026-git-start-b
git fetch --prune
```

---

## 4. 최종 확인 체크리스트

| 확인 항목 | 위치 또는 입력 | 기대 결과 |
| --- | --- | --- |
| PR 상태 | GitHub → `Pull requests` → `Closed` | `Git 팀 협업 가이드 추가`에 보라색 `Merged` 표시 |
| PR 커밋 수 | 그 PR의 `Commits` 탭 | `2` |
| 리뷰 기록 | 그 PR의 `Conversation` 탭 | 작업자 B의 의견과 `Outdated` 표시 |
| GitHub 브랜치 | 저장소 → 브랜치 선택 메뉴 | `main` 하나 |
| A 로컬 | `git status` | `up to date with 'origin/main'`, `working tree clean` |
| A·B 같은 커밋 | 두 폴더에서 `git log --oneline -1` | 두 폴더 모두 `Merge pull request #1 from <내아이디>/feature/add-team-guide` |
| 파일 | 두 폴더에서 `ls` | `README.md  team-guide.md  worker-a.md  worker-b.md` |
| 브랜치 정리 | 두 폴더에서 `git branch -a` | `main`, `remotes/origin/HEAD -> origin/main`, `remotes/origin/main` 세 줄 |

---

## 5. 정리

- 기능 브랜치에서 작업하면 기능이 끝나고 검토를 통과할 때까지 `main`이 바뀌지 않습니다.
- 처음 Push하는 브랜치는 `git push -u origin <브랜치>`로 원격과 연결하고, 이후에는 `git push`만 씁니다.
- PR이 열린 상태에서 같은 브랜치에 Push하면 새 PR을 만들지 않아도 기존 PR에 커밋이 추가됩니다.
- GitHub에서 Merge해도 로컬은 바뀌지 않으므로 모든 작업자가 `git switch main → git fetch origin → git merge origin/main`으로 받아야 합니다.
- Merge가 끝난 브랜치는 `git branch -d`와 `git fetch --prune`으로 정리합니다.

협업 한 주기의 순서는 다음과 같습니다.

```txt
main 최신화 → 기능 브랜치 생성 → 작업·커밋 → 브랜치 Push → PR 생성
→ 검토 의견 → 같은 브랜치에서 수정·Push → 재검토 → Merge
→ 모든 작업자 main 동기화 → 기능 브랜치 삭제
```

---

## 6. 자주 나는 오류와 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `fatal: The current branch feature/add-team-guide has no upstream branch.` | 새 브랜치를 `-u` 없이 `git push`로 올림 | `git push -u origin feature/add-team-guide` |
| `fatal: a branch named 'feature/add-team-guide' already exists` | 같은 이름의 브랜치가 이미 있음 | `git switch feature/add-team-guide`로 이동해 이어서 작업 |
| `team-guide.md`가 `main`에서 커밋됨 | 실습 1의 `git switch -c`를 건너뜀 | Push 전이라면 `git switch -c feature/add-team-guide`로 브랜치를 만든 뒤, `git switch main` → `git reset --hard origin/main`으로 `main`을 되돌림 (`--hard`는 커밋하지 않은 수정도 지우므로 `git status`가 깨끗할 때만 실행) |
| `Compare & pull request` 노란 띠가 안 보임 | Push한 지 시간이 지났거나 다른 페이지에 있음 | `Pull requests` 탭 → `New pull request` → base `main`, compare `feature/add-team-guide` 선택 |
| PR 작성 화면에 `There isn't anything to compare.` | base와 compare가 같은 브랜치이거나 Push가 안 됨 | compare를 `feature/add-team-guide`로 바꾸고, 안 보이면 실습 3의 Push를 다시 확인 |
| `Approve`, `Request changes`를 고를 수 없음 | 자기 PR은 승인·변경 요청을 할 수 없음 | `Comment`로 의견을 남김 (1-3절 참고) |
| 리뷰 반영 후 PR이 두 개가 됨 | 기능 브랜치가 아닌 다른 브랜치에 Push했거나 PR을 새로 만듦 | 새로 만든 PR을 `Close pull request`로 닫고 기존 PR에서 진행 |
| `error: the branch 'feature/add-team-guide' is not fully merged` | Merge되지 않은 커밋이 있거나 실습 8의 동기화 전에 삭제함 | 실습 8을 먼저 진행한 뒤 다시 `git branch -d` |
| `error: cannot delete branch 'feature/add-team-guide' used by worktree at ...` | 지우려는 브랜치에 있는 상태 | `git switch main` 후 다시 삭제 |
| `error: unable to delete 'feature/add-team-guide': remote ref does not exist` | GitHub에서 이미 `Delete branch`로 지움 | 정상. `git fetch --prune`만 실행 |
| `git branch -a`에 `remotes/origin/feature/add-team-guide`가 남아 있음 | GitHub에서 지운 뒤 `--prune` 없이 fetch함 | `git fetch --prune` |

---

## 부록

### 용어 사전

| 용어 | 한 줄 정의 |
| --- | --- |
| 기능 브랜치 (Feature Branch) | 기능 하나를 개발하는 동안 쓰고 Merge 후 지우는 브랜치 |
| Pull Request (PR) | 브랜치의 변경을 다른 브랜치에 합쳐 달라는 요청과 그 검토 화면 |
| base | PR에서 변경을 받아들이는 브랜치 |
| compare | PR에서 변경을 가진 브랜치 |
| 코드 리뷰 | 합치기 전에 다른 사람이 변경 내용을 읽고 의견을 남기는 일 |
| Approve | 검토자가 PR을 승인하는 리뷰 결과. PR 작성자 본인은 선택할 수 없음 |
| Request changes | 검토자가 수정을 요구하는 리뷰 결과. PR 작성자 본인은 선택할 수 없음 |
| Outdated | 리뷰 의견을 단 줄이 이후 커밋으로 바뀌었다는 표시 |
| upstream | 로컬 브랜치와 연결된 원격 브랜치. `git push -u`로 설정 |
| Untracked | Git이 아직 기록하지 않은 새 파일 상태 |
| Squash | 여러 커밋을 하나로 합치는 일 |
| prune | 원격에서 지워진 브랜치를 로컬의 원격 추적 목록에서 지우는 일 |
| Fast-forward | 내 쪽에 새 커밋이 없을 때 브랜치만 앞으로 옮기는 Merge (2단계 복습) |
| Merge Commit | 갈라진 두 커밋을 합친 커밋 (1단계 복습) |

### 명령어 요약

| 명령 | 용도 |
| --- | --- |
| `git branch` | 로컬 브랜치 목록 |
| `git branch -a` | 원격 추적 브랜치까지 모두 표시 |
| `git switch <브랜치>` | 브랜치 이동 |
| `git switch -c <브랜치>` | 브랜치 생성 후 이동 |
| `git push -u origin <브랜치>` | 새 브랜치를 처음 올리며 원격과 연결 |
| `git log --oneline --decorate -5` | 최근 커밋 5개와 브랜치 위치 |
| `git branch -d <브랜치>` | Merge된 브랜치 삭제 |
| `git push origin --delete <브랜치>` | GitHub 브랜치 삭제 |
| `git fetch --prune` | 지워진 원격 브랜치를 로컬 목록에서 정리 |

### 주소 요약

| 주소 | 용도 |
| --- | --- |
| `https://github.com/<내아이디>/2026-git-start/pulls` | PR 목록 |
| `https://github.com/<내아이디>/2026-git-start/pull/1` | 이 실습에서 만든 PR |
| `https://github.com/<내아이디>/2026-git-start/branches` | GitHub 브랜치 목록 |
| `https://github.com/<내아이디>/2026-git-start/network` | 커밋 그래프 |

#git #github #협업 #배포용
