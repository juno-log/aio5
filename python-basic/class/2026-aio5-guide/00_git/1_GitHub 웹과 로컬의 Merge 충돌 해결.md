# Git 협업 1단계 — GitHub 웹과 로컬의 Merge 충돌 해결

> [!warning] 이용 조건
> 본 교육자료는 수강생 개인의 학습 목적에 한하여 이용할 수 있으며, 외부 AI 서비스에 업로드하거나 동영상을 포함한 2차 콘텐츠로 제작·재배포하는 행위를 금지합니다. 예외적 이용은 출처 표기, 비상업적 사용, 강사의 사전 동의를 모두 충족하는 경우에 한하여 허용됩니다.

| 항목 | 내용 |
| --- | --- |
| 과정 | Git 협업 (3단계 중 1단계) |
| 주제 | 원격 변경 때문에 Push가 거절되는 상황과 Merge 충돌 해결 |
| 소요 시간 | 약 50분 |
| 선수 조건 | 0단계 Git 설치와 GitHub 계정 준비, 0-1단계 Git 기본 명령과 첫 Push |
| 다음 단계 | 2단계 작업자 A·B의 Fetch·Merge와 충돌 해결 |

---

## 시작 전 체크리스트

모든 명령은 **Git Bash**에서 실행합니다. 시작 메뉴에서 `Git Bash`를 검색해 엽니다.

| 확인 항목 | 입력 | 기대 결과 |
| --- | --- | --- |
| Git 설치 | `git --version` | `git version 2.` 으로 시작하는 한 줄 |
| VS Code 명령 등록 | `code --version` | 버전 번호가 세 줄 나옴 |
| 커밋 작성자 이름 | `git config --global user.name` | 본인 이름 한 줄 |
| 커밋 작성자 이메일 | `git config --global user.email` | 본인 이메일 한 줄 |
| pull 동작 설정 | `git config --get pull.rebase` | `false` |
| GitHub 로그인 | 브라우저로 `https://github.com` 접속 | 오른쪽 위에 내 프로필 사진이 보임 |

체크리스트 중 다른 결과가 나오는 항목이 있으면 0단계 문서의 실습 4(설치 결과 확인)를 먼저 진행합니다. 작성자 이름이나 이메일 확인에서 아무것도 나오지 않으면 커밋할 때 `Author identity unknown` 오류가 나므로 먼저 설정합니다. 이메일은 GitHub 가입 이메일을 쓰면 GitHub 화면에서 커밋이 내 계정과 연결됩니다.

```bash
git config --global user.name "홍길동"
git config --global user.email "gildong@example.com"
```

`pull.rebase` 확인에서 `false`가 아닌 결과가 나오는 경우는 [1-4. pull 동작은 설정에 따라 다르다](#1-4-pull-동작은-설정에-따라-다르다)에서 다룹니다. 이 실습은 `pull` 대신 `fetch`와 `merge`를 따로 쓰므로 실습 진행에는 영향이 없습니다.

### 완료 후 산출물

```txt
내 컴퓨터
~/git-practice/
└── 2026-git-start/        ← GitHub 저장소를 Clone한 폴더
    ├── .git/              ← 커밋 이력 (숨김 폴더)
    └── README.md          ← 충돌을 해결한 최종 파일

GitHub
<내아이디>/2026-git-start
└── main 브랜치 커밋 4개
    ├── Initial commit
    ├── GitHub에서 README 수정
    ├── 로컬에서 README 수정
    └── README 충돌 해결 (Merge Commit)
```

> **주의: `<내아이디>` 표기**
> 이 문서의 `<내아이디>`는 본인의 GitHub 아이디로 바꿔 입력합니다. 꺾쇠(`<`, `>`)까지 지웁니다. 꺾쇠를 남긴 채 Git Bash에 입력하면 꺾쇠가 파일 입출력 기호로 해석되어 `bash: 내아이디: No such file or directory` 오류가 납니다.

---

## 1. 개념

### 1-1. 로컬 저장소와 원격 저장소

| 용어 | 위치 | 설명 |
| --- | --- | --- |
| 로컬 저장소 | 내 컴퓨터 | 작업 파일과 `.git` 폴더(커밋 이력)를 가진 폴더 |
| 원격 저장소 | GitHub | 여러 사람이 커밋을 주고받는 공용 저장소 |
| `origin` | 로컬 설정 | 원격 저장소 주소에 붙인 별칭. Clone하면 자동으로 등록됨 |
| `main` | 로컬 | 내 컴퓨터의 main 브랜치 |
| `origin/main` | 로컬 | 마지막으로 fetch한 시점의 GitHub main을 기록해 둔 브랜치 (원격 추적 브랜치) |

원격 추적 브랜치란: 원격 저장소 브랜치의 위치를 로컬에 기록해 둔 읽기 전용 브랜치입니다. `git fetch`를 실행할 때만 갱신되므로, GitHub에 새 커밋이 올라와도 fetch하기 전에는 `origin/main`이 예전 위치에 머뭅니다.

### 1-2. 충돌을 만드는 두 가지 구조

| 구분 | GitHub 웹·로컬 구조 (1단계) | 작업자 A·B 구조 (2단계) |
| --- | --- | --- |
| 작업 환경 | 로컬 저장소 1개 + GitHub 웹 편집기 | 서로 다른 로컬 저장소 2개 |
| 작업자 | 한 사용자가 두 환경을 사용 | 두 명 또는 한 명이 두 역할 |
| 커밋 위치 | 로컬은 로컬 커밋, 웹은 원격에 직접 커밋 | A와 B가 각각 로컬에서 커밋 |
| 원격 반영 | 웹 커밋은 즉시 원격에 반영 | 각 작업자가 `git push` 실행 |
| 충돌 원인 | 웹과 로컬에서 같은 부분을 다르게 수정 | 두 작업자가 같은 부분을 다르게 수정 |
| 적합한 목적 | 충돌 원리를 빠르게 재현 | 실제 협업 흐름 재현 |

두 구조 모두 같은 공통 커밋에서 서로 다른 커밋이 하나씩 생기므로 결과는 같습니다.

```txt
                  GitHub 웹 커밋        ← origin/main
                 /
공통 커밋 ──────
                 \
                  로컬 커밋             ← main
```

로컬 `main`과 `origin/main`이 이렇게 서로 다른 커밋을 가진 상태를 Git은 **diverged**(갈라짐)라고 표현합니다.

### 1-3. 네 가지 동기화 명령

| 명령 | 하는 일 | 내 작업 파일이 바뀌는가 |
| --- | --- | --- |
| `git fetch origin` | GitHub의 새 커밋을 내려받아 `origin/main`을 갱신 | 바뀌지 않음 |
| `git merge origin/main` | `origin/main`의 커밋을 현재 브랜치에 합침 | 바뀜 |
| `git pull` | `fetch`와 `merge`(또는 `rebase`)를 연속 실행 | 바뀜 |
| `git push` | 내 로컬 커밋을 GitHub에 올림 | GitHub 저장소가 바뀜 |

이 실습은 원격 변경을 합치기 전에 눈으로 확인하기 위해 `fetch`와 `merge`를 나눠 실행합니다.

### 1-4. pull 동작은 설정에 따라 다르다

갈라진 상태에서 `git pull`을 실행하면 `pull.rebase` 설정에 따라 결과가 달라집니다.

| `git config --get pull.rebase` 결과 | 해당하는 경우 | 갈라진 상태에서 `git pull` 결과 |
| --- | --- | --- |
| `false` | Git for Windows를 기본 옵션으로 설치 | fetch 후 merge를 시도하고, 충돌이 있으면 충돌을 표시 |
| `true` | 사용자가 직접 설정 | fetch 후 rebase를 시도 (이 과정에서 다루지 않음) |
| 아무것도 나오지 않음 | macOS·Linux, 설치 옵션을 바꾼 경우 | `fatal: Need to specify how to reconcile divergent branches.` 로 멈춤 |

세 번째 경우에 Git for Windows 기본 설치와 같은 동작을 원하면 다음 명령을 한 번 실행합니다.

```bash
git config --global pull.rebase false
```

### 1-5. 실습 흐름

```mermaid
sequenceDiagram
    participant W as GitHub 웹
    participant R as GitHub 원격
    participant L as 로컬
    R->>L: git clone
    W->>R: README 수정 커밋
    L->>L: README 수정 커밋
    L-xR: git push (거절)
    R->>L: git fetch
    L->>L: git merge, 충돌 해결
    L->>R: git push
```

그림에서 볼 것: 웹 커밋이 원격에 먼저 들어가 있기 때문에 로컬의 첫 `push`가 거절되고, `fetch`와 `merge`를 거친 뒤의 두 번째 `push`는 성공합니다.

---

## 2. 실습

실습 2부터 실습 7까지 수정하는 파일은 모두 `~/git-practice/2026-git-start/README.md` 하나입니다.

### 실습 1. GitHub 저장소 만들기

**목표:** 실습에 쓸 원격 저장소를 GitHub에 만듭니다.

**요구사항**

| 항목 | 값 |
| --- | --- |
| Repository name | `2026-git-start` |
| 공개 범위 | Public |
| README 추가 | 켬 |

**힌트:** GitHub 오른쪽 위의 `+` 버튼 → `New repository`에서 만듭니다. README 추가 항목은 화면 버전에 따라 `Add README` 스위치 또는 `Add a README file` 체크박스로 보입니다.

**결과:** 저장소 첫 화면에 `README.md` 파일 하나와 커밋 1개(`Initial commit`)가 있습니다. README 본문은 `# 2026-git-start` 한 줄입니다.

**확인:** 브라우저 주소창이 `https://github.com/<내아이디>/2026-git-start` 이고, 파일 목록 위의 커밋 수 표시가 `1 Commit` 입니다.

### 실습 2. 로컬 컴퓨터에 Clone

**목표:** GitHub 저장소를 내 컴퓨터로 복제합니다.

**요구사항:** 홈 폴더 아래 `git-practice` 폴더를 만들고 그 안에 Clone합니다.

**힌트:** `git clone` 명령의 각 부분은 다음과 같습니다.

| 부분 | 의미 |
| --- | --- |
| `git clone` | 원격 저장소 전체(파일과 커밋 이력)를 내려받아 새 폴더를 만드는 명령 |
| `https://github.com/<내아이디>/2026-git-start.git` | 내려받을 저장소 주소. GitHub 저장소 화면의 초록색 `Code` 버튼 → `HTTPS` 탭에 있는 주소와 같음 |

**결과 코드**

```bash
mkdir -p ~/git-practice
cd ~/git-practice
git clone https://github.com/<내아이디>/2026-git-start.git
cd 2026-git-start
git status
git remote -v
```

| 명령 | 의미 |
| --- | --- |
| `mkdir -p ~/git-practice` | 홈 폴더(`C:\Users\<사용자명>`) 아래 `git-practice` 폴더 생성. `-p`는 이미 있으면 오류 없이 넘어감 |
| `cd 2026-git-start` | Clone으로 생긴 저장소 폴더로 이동 |
| `git remote -v` | 등록된 원격 저장소 별칭과 주소 표시. `-v`는 주소까지 보여 주는 옵션 |

`git clone`이 아래 작업을 한 번에 처리하므로 Clone한 저장소에서는 `git init`이나 `git remote add origin ...`을 다시 실행하지 않습니다.

```txt
저장소 폴더 생성 → 파일·커밋 이력 다운로드 → .git 생성 → origin 등록 → main 브랜치 연결
```

**확인:** `git status`와 `git remote -v`의 출력이 다음과 같습니다.

```txt
On branch main
Your branch is up to date with 'origin/main'.

nothing to commit, working tree clean
```

```txt
origin  https://github.com/<내아이디>/2026-git-start.git (fetch)
origin  https://github.com/<내아이디>/2026-git-start.git (push)
```

### 실습 3. GitHub 웹에서 README 수정

**목표:** GitHub 웹 편집기로 원격 저장소에 직접 커밋을 만듭니다.

**요구사항:** `README.md`를 아래 내용으로 바꾸고 커밋 메시지 `GitHub에서 README 수정`으로 커밋합니다.

```markdown
# 2026 Git Start

GitHub 웹에서 추가한 내용입니다.
```

**힌트:** 저장소 화면에서 `README.md` 파일 이름을 눌러 파일 화면으로 들어간 뒤, 오른쪽 위의 연필 아이콘(`Edit this file`)을 누릅니다. 내용을 고친 뒤 초록색 `Commit changes...` 버튼을 누르면 커밋 창이 열립니다. `Commit message` 칸에 메시지를 넣고, `Commit directly to the main branch`가 선택된 상태에서 `Commit changes`를 누릅니다.

**결과:** GitHub `main`에는 커밋이 2개가 되고, 로컬에는 아직 1개입니다.

```txt
GitHub origin/main : Initial commit → GitHub에서 README 수정
로컬 main          : Initial commit
```

**확인:** GitHub 저장소 첫 화면의 커밋 수 표시가 `2 Commits` 이고, README 본문에 `GitHub 웹에서 추가한 내용입니다.`가 보입니다. 로컬에서 `cat README.md`를 실행하면 아직 `# 2026-git-start` 한 줄이 나옵니다.

### 실습 4. 로컬에서 README 수정 후 Push

**목표:** 원격에 내가 모르는 커밋이 있을 때 Push가 거절되는 것을 확인합니다.

**요구사항:** 로컬 `README.md`를 실습 3과 **같은 줄을 다른 내용으로** 바꾸고, 커밋 메시지 `로컬에서 README 수정`으로 커밋한 뒤 Push합니다.

```markdown
# 2026 Git Start

로컬 컴퓨터에서 추가한 내용입니다.
```

**힌트:** 같은 위치를 서로 다르게 고쳐야 Git이 두 내용을 자동으로 합치지 못하고 충돌이 납니다. 파일은 `code README.md`로 VS Code에서 열어 고칩니다.

**결과 코드**

```bash
code README.md
git status
git add README.md
git commit -m "로컬에서 README 수정"
git push
```

| 명령 | 의미 |
| --- | --- |
| `git add README.md` | 수정한 파일을 다음 커밋에 넣을 목록(Staging Area)에 올림 |
| `git commit -m "..."` | Staging Area의 내용으로 커밋 생성. `-m`은 커밋 메시지를 바로 적는 옵션 |
| `git push` | 현재 브랜치의 커밋을 `origin`에 올림 |

이 컴퓨터에서 처음 Push하면 GitHub 로그인 창이 뜹니다. `Sign in with your browser`를 눌러 브라우저에서 승인하면 이후에는 다시 묻지 않습니다. 비밀번호 입력 방식은 GitHub에서 지원하지 않습니다.

**확인:** `git push` 출력이 다음처럼 거절됩니다.

```txt
 ! [rejected]        main -> main (fetch first)
error: failed to push some refs to 'https://github.com/<내아이디>/2026-git-start.git'
hint: Updates were rejected because the remote contains work that you do not
hint: have locally. This is usually caused by another repository pushing to
hint: the same ref. If you want to integrate the remote changes, use
hint: 'git pull' before pushing again.
```

GitHub에는 로컬에 없는 커밋(`GitHub에서 README 수정`)이 있으므로, 그대로 받아들이면 그 커밋이 사라집니다. Git은 원격 커밋을 지우지 않기 위해 Push를 거절합니다.

### 실습 5. fetch로 원격 커밋 확인

**목표:** 작업 파일은 그대로 둔 채 GitHub의 새 커밋만 내려받아 두 브랜치가 갈라진 모양을 확인합니다.

**요구사항:** fetch 후 전체 커밋 그래프, 원격에만 있는 커밋, 로컬에만 있는 커밋을 각각 출력합니다.

**결과 코드**

```bash
git fetch origin
git log --oneline --graph --all --decorate
git log --oneline main..origin/main
git log --oneline origin/main..main
```

| 부분 | 의미 |
| --- | --- |
| `--oneline` | 커밋 하나를 한 줄(짧은 ID + 메시지)로 표시 |
| `--graph` | 브랜치가 갈라지고 합쳐지는 모양을 선으로 표시 |
| `--all` | 현재 브랜치뿐 아니라 `origin/main` 등 모든 브랜치 표시 |
| `--decorate` | 커밋 옆에 그 커밋을 가리키는 브랜치 이름 표시 |
| `main..origin/main` | `origin/main`에는 있고 `main`에는 없는 커밋 |
| `origin/main..main` | `main`에는 있고 `origin/main`에는 없는 커밋 |

**확인:** 커밋 ID는 사람마다 다르고 나머지는 같습니다.

```txt
* 109b39e (HEAD -> main) 로컬에서 README 수정
| * ae16897 (origin/main, origin/HEAD) GitHub에서 README 수정
|/
* 1f3bf10 Initial commit
```

| 명령 | 출력 |
| --- | --- |
| `git log --oneline main..origin/main` | `ae16897 GitHub에서 README 수정` |
| `git log --oneline origin/main..main` | `109b39e 로컬에서 README 수정` |

`cat README.md`를 다시 실행하면 여전히 `로컬 컴퓨터에서 추가한 내용입니다.`가 나옵니다. fetch는 작업 파일을 바꾸지 않습니다.

### 실습 6. merge로 충돌 발생시키기

**목표:** `origin/main`을 로컬 `main`에 합치면서 충돌이 나는 것을 확인하고 충돌 표시를 읽습니다.

**요구사항:** `git merge origin/main`을 실행하고 `git status`와 `README.md` 내용을 확인합니다.

**결과 코드**

```bash
git merge origin/main
git status
code README.md
```

**확인:** `git merge` 출력이 다음과 같습니다.

```txt
Auto-merging README.md
CONFLICT (content): Merge conflict in README.md
Automatic merge failed; fix conflicts and then commit the result.
```

Git Bash 프롬프트 끝의 브랜치 표시가 다음처럼 바뀝니다. Merge를 시작했지만 충돌 때문에 끝내지 못한 상태라는 뜻입니다.

```txt
(main|MERGING)
```

`git status` 출력은 다음과 같습니다.

```txt
On branch main
Your branch and 'origin/main' have diverged,
and have 1 and 1 different commits each, respectively.
  (use "git pull" if you want to integrate the remote branch with yours)

You have unmerged paths.
  (fix conflicts and run "git commit")
  (use "git merge --abort" to abort the merge)

Unmerged paths:
  (use "git add <file>..." to mark resolution)
	both modified:   README.md
```

| 메시지 | 의미 |
| --- | --- |
| `have diverged` | 로컬과 원격에 서로 다른 커밋이 있음 |
| `1 and 1 different commits` | 로컬에만 1개, 원격에만 1개 |
| `unmerged paths` | 아직 합치지 못한 파일이 있음 |
| `both modified` | 양쪽에서 같은 파일을 수정함 |

`README.md`에는 다음 충돌 표시가 생깁니다.

```txt
# 2026 Git Start

<<<<<<< HEAD
로컬 컴퓨터에서 추가한 내용입니다.
=======
GitHub 웹에서 추가한 내용입니다.
>>>>>>> origin/main
```

| 표시 | 의미 |
| --- | --- |
| `<<<<<<< HEAD` | 여기부터 현재 브랜치(로컬 `main`)의 내용 |
| `=======` | 로컬 내용과 원격 내용의 경계 |
| `>>>>>>> origin/main` | 여기까지 합치려는 브랜치(`origin/main`)의 내용 |

### 실습 7. 충돌 해결 후 Push

**목표:** 최종 내용을 직접 정하고 Merge Commit을 만들어 GitHub에 올립니다.

**요구사항:** 두 내용을 모두 남기고, 충돌 표시 세 줄을 지운 뒤 커밋 메시지 `README 충돌 해결`로 Merge를 끝내고 Push합니다.

**힌트:** 충돌을 해결하는 방법은 세 가지입니다.

| 방법 | 남는 내용 |
| --- | --- |
| 로컬 내용만 유지 | `로컬 컴퓨터에서 추가한 내용입니다.` |
| GitHub 내용만 유지 | `GitHub 웹에서 추가한 내용입니다.` |
| 둘 다 유지 (이 실습) | 두 문장 모두 |

VS Code는 충돌 영역 바로 위에 버튼을 띄웁니다. 버튼을 쓴 뒤에도 파일 내용을 눈으로 확인하고 `Ctrl + S`로 저장합니다.

| 버튼 | 결과 |
| --- | --- |
| `Accept Current Change` | 로컬(`HEAD`) 내용만 남김 |
| `Accept Incoming Change` | 원격(`origin/main`) 내용만 남김 |
| `Accept Both Changes` | 두 내용을 모두 남김 |
| `Compare Changes` | 두 내용을 나란히 비교 |

**결과 코드**

`~/git-practice/2026-git-start/README.md` 최종 내용:

```markdown
# 2026 Git Start

GitHub 웹에서 추가한 내용입니다.

로컬 컴퓨터에서 추가한 내용입니다.
```

```bash
git add README.md
git status
git commit -m "README 충돌 해결"
git log --oneline --graph --all --decorate
git push
```

충돌을 해결한 파일에 `git add`를 실행하면 Git에게 "이 파일의 충돌은 해결했다"고 알리는 효과가 있습니다.

**확인**

`git add` 직후 `git status`에 다음 줄이 나옵니다. 파일 충돌은 해결했지만 Merge Commit은 아직 만들지 않았다는 뜻입니다.

```txt
All conflicts fixed but you are still merging.
  (use "git commit" to conclude merge)
```

`git commit` 후 프롬프트 끝의 `MERGING` 표시가 사라지고 `(main)`만 남습니다. 커밋 그래프는 다음과 같습니다.

```txt
*   c56326c (HEAD -> main) README 충돌 해결
|\
| * ae16897 (origin/main, origin/HEAD) GitHub에서 README 수정
* | 109b39e 로컬에서 README 수정
|/
* 1f3bf10 Initial commit
```

Merge Commit이란: 갈라진 두 커밋을 하나로 합친 커밋입니다. 부모 커밋이 둘이라 그래프에서 두 선이 만나는 지점에 찍힙니다.

`git push` 출력 마지막 줄이 `ae16897..c56326c  main -> main` 형태이고, GitHub 저장소 첫 화면의 커밋 수가 `4 Commits`, README 본문에 두 문장이 모두 보입니다.

### 참고. Merge를 취소하는 방법

충돌을 해결하다가 처음부터 다시 하고 싶으면 Merge 전 상태로 되돌립니다.

```bash
git merge --abort
```

`git merge --abort`는 진행 중인 Merge만 취소합니다. Merge 전에 만든 로컬 커밋(`로컬에서 README 수정`)은 그대로 남습니다. Merge가 진행 중이 아닐 때 실행하면 `fatal: There is no merge to abort (MERGE_HEAD missing).`가 나옵니다.

---

## 3. 전체 명령

```bash
# 실습 2. Clone
mkdir -p ~/git-practice
cd ~/git-practice
git clone https://github.com/<내아이디>/2026-git-start.git
cd 2026-git-start

# 실습 3은 GitHub 웹에서 진행

# 실습 4. 로컬 수정 후 Push 시도 (거절됨)
code README.md
git add README.md
git commit -m "로컬에서 README 수정"
git push

# 실습 5. 원격 커밋 확인
git fetch origin
git log --oneline --graph --all --decorate
git log --oneline main..origin/main
git log --oneline origin/main..main

# 실습 6. Merge (충돌 발생)
git merge origin/main
git status

# 실습 7. README.md 수정 후
git add README.md
git commit -m "README 충돌 해결"
git push
```

---

## 4. 최종 확인 체크리스트

`~/git-practice/2026-git-start` 폴더의 Git Bash에서 확인합니다.

| 확인 항목 | 입력 또는 위치 | 기대 결과 |
| --- | --- | --- |
| 작업 상태 | `git status` | `Your branch is up to date with 'origin/main'.` 과 `nothing to commit, working tree clean` |
| 커밋 이력 | `git log --oneline` | 위에서부터 `README 충돌 해결`, `로컬에서 README 수정`, `GitHub에서 README 수정`, `Initial commit` 4줄 |
| 충돌 표시 제거 | `grep -c "<<<<<<<" README.md` | `0` |
| 최종 파일 | `cat README.md` | 두 문장이 모두 있음 |
| GitHub 반영 | 브라우저에서 저장소 첫 화면 | `4 Commits`, README에 두 문장 |
| GitHub 그래프 | 저장소 → `Insights` 탭 → `Network` | main 선이 한 번 갈라졌다가 다시 합쳐짐 |

---

## 5. 정리

- 원격에 로컬에 없는 커밋이 있으면 원격 커밋을 지우지 않기 위해 Push가 거절됩니다.
- `git fetch`는 원격 커밋을 `origin/main`에만 받아 오고 작업 파일은 바꾸지 않으므로, 합치기 전에 무엇이 바뀌었는지 볼 수 있습니다.
- 같은 파일의 같은 위치를 양쪽에서 다르게 고치면 Git이 어느 쪽을 남길지 정할 수 없어 Merge 충돌이 납니다. 충돌은 오류가 아니라 사람이 결정해야 하는 상태입니다.
- 충돌 해결 순서는 `파일 수정 → 충돌 표시 삭제 → git add → git commit → git push` 입니다.

---

## 6. 자주 나는 오류와 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `bash: 내아이디: No such file or directory` | 주소의 `<내아이디>`를 꺾쇠까지 그대로 입력함 | 꺾쇠를 지우고 본인 GitHub 아이디로 바꿔 입력 |
| `fatal: not a git repository` | 저장소 폴더 밖에서 Git 명령을 실행함 | `cd ~/git-practice/2026-git-start` 후 다시 실행 |
| `Author identity unknown` / `Please tell me who you are.` | 커밋 작성자 이름·이메일 미설정 | 시작 전 체크리스트의 `git config --global user.name` / `user.email` 설정 |
| `bash: code: command not found` | VS Code 설치 때 PATH 추가를 하지 않음 | VS Code를 열고 `Ctrl + Shift + P` → `Shell Command: Install 'code' command in PATH`, 또는 VS Code를 PATH 옵션을 켜고 재설치한 뒤 Git Bash를 새로 엶 |
| Push할 때 아이디·비밀번호를 물은 뒤 `Authentication failed` | GitHub는 비밀번호 인증을 지원하지 않음 | 로그인 창에서 `Sign in with your browser`를 선택해 브라우저로 승인 |
| `error: Merging is not possible because you have unmerged files.` | 충돌을 해결하지 않은 채 다시 `git merge`를 실행함 | 충돌 파일을 고치고 `git add` → `git commit`으로 먼저 Merge를 끝냄 |
| `fatal: Need to specify how to reconcile divergent branches.` | `pull.rebase` 설정이 없는 상태에서 `git pull` 실행 | 1-4절의 `git config --global pull.rebase false` 실행 후 다시 pull, 또는 `fetch`와 `merge`를 따로 실행 |
| 커밋 후 README에 `<<<<<<<` 줄이 남아 있음 | 충돌 표시를 지우지 않고 `git add`함 | 파일에서 표시 세 줄을 지우고 저장 → `git add README.md` → `git commit -m "충돌 표시 제거"` → `git push` |
| `git merge`가 충돌 없이 끝남 | 웹과 로컬에서 서로 다른 줄을 고쳤음 | 정상 동작. 충돌을 보려면 같은 줄을 다르게 고쳐 실습 3~6을 다시 진행 |

---

## 부록

### 용어 사전

| 용어 | 한 줄 정의 |
| --- | --- |
| 저장소 (Repository) | 파일과 그 파일의 모든 변경 이력을 담은 폴더 |
| 커밋 (Commit) | 특정 시점의 파일 상태를 이력에 기록한 것 |
| 브랜치 (Branch) | 커밋을 가리키는 이름표. 새 커밋을 만들면 앞으로 이동함 |
| `HEAD` | 지금 작업 중인 브랜치(또는 커밋)를 가리키는 표시 |
| Clone | 원격 저장소를 통째로 내려받아 로컬 저장소를 만드는 일 |
| `origin` | Clone한 원격 저장소 주소의 기본 별칭 |
| 원격 추적 브랜치 | `origin/main`처럼 원격 브랜치의 위치를 로컬에 기록한 브랜치. fetch할 때 갱신 |
| Staging Area | 다음 커밋에 넣을 변경을 모아 두는 곳. `git add`로 올림 |
| Fetch | 원격의 새 커밋을 내려받되 작업 파일은 바꾸지 않는 동작 |
| Merge | 다른 브랜치의 변경을 현재 브랜치에 합치는 동작 |
| Pull | Fetch와 Merge(또는 Rebase)를 연속 실행하는 동작 |
| Push | 로컬 커밋을 원격 저장소에 올리는 동작 |
| diverged | 로컬과 원격이 같은 커밋에서 서로 다른 커밋으로 갈라진 상태 |
| Merge 충돌 | 같은 파일의 같은 위치가 양쪽에서 다르게 바뀌어 자동으로 합칠 수 없는 상태 |
| Merge Commit | 갈라진 두 커밋을 합친 커밋. 부모 커밋이 둘 |

### 명령어 요약

| 명령 | 용도 |
| --- | --- |
| `git clone <주소>` | 원격 저장소 복제 |
| `git status` | 현재 브랜치, 수정된 파일, Merge 진행 여부 확인 |
| `git remote -v` | 원격 저장소 별칭과 주소 확인 |
| `git add <파일>` | 파일을 Staging Area에 올림. 충돌 해결 완료 표시로도 씀 |
| `git commit -m "<메시지>"` | 커밋 생성 |
| `git push` | 로컬 커밋 업로드 |
| `git fetch origin` | 원격 커밋 다운로드 (작업 파일 변경 없음) |
| `git merge origin/main` | 원격 추적 브랜치를 현재 브랜치에 합침 |
| `git merge --abort` | 진행 중인 Merge 취소 |
| `git log --oneline --graph --all --decorate` | 전체 커밋 그래프 확인 |
| `git log --oneline A..B` | B에는 있고 A에는 없는 커밋 확인 |

### 주소 요약

| 주소 | 용도 |
| --- | --- |
| `https://github.com/new` | 새 저장소 만들기 |
| `https://github.com/<내아이디>/2026-git-start` | 실습 저장소 첫 화면 |
| `https://github.com/<내아이디>/2026-git-start/network` | 커밋 그래프 (Insights → Network) |

#git #github #협업 #배포용
