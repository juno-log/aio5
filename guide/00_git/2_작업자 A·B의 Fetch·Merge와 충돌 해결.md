# Git 협업 2단계 — 작업자 A·B의 Fetch·Merge와 충돌 해결

> [!warning] 이용 조건
> 본 교육자료는 수강생 개인의 학습 목적에 한하여 이용할 수 있으며, 외부 AI 서비스에 업로드하거나 동영상을 포함한 2차 콘텐츠로 제작·재배포하는 행위를 금지합니다. 예외적 이용은 출처 표기, 비상업적 사용, 강사의 사전 동의를 모두 충족하는 경우에 한하여 허용됩니다.

| 항목 | 내용 |
| --- | --- |
| 과정 | Git 협업 (3단계 중 2단계) |
| 주제 | 다른 작업자가 Push한 커밋을 가져와 내 작업과 통합 |
| 소요 시간 | 약 60분 |
| 선수 조건 | 1단계 완료 (GitHub 저장소 `2026-git-start`와 로컬 폴더 `~/git-practice/2026-git-start`) |
| 다음 단계 | 3단계 기능 브랜치와 Pull Request 협업 |

---

## 시작 전 체크리스트

1단계에서 만든 로컬 저장소가 깨끗한 상태인지 확인합니다. Git Bash에서 실행합니다.

```bash
cd ~/git-practice/2026-git-start
git status
git log --oneline -1
```

| 확인 항목 | 기대 결과 | 다를 때 |
| --- | --- | --- |
| 폴더 이동 | 오류 없이 이동 | `No such file or directory`가 나오면 1단계 실습 2(Clone)부터 진행 |
| `git status` 첫 줄 | `On branch main` | 다른 브랜치 이름이 나오면 `git switch main` |
| `git status` 끝 줄 | `nothing to commit, working tree clean` | `You have unmerged paths`가 나오면 1단계 실습 7을 끝내거나 `git merge --abort` |
| 프롬프트 끝 표시 | `(main)` | `MERGING`이 붙어 있으면 위와 같이 처리 |
| `git log --oneline -1` | `README 충돌 해결` 커밋 | 다른 커밋이면 1단계 실습 7의 Push까지 끝났는지 확인 |

### 완료 후 산출물

```txt
~/git-practice/
├── 2026-git-start/       ← 작업자 A (1단계 폴더를 그대로 사용)
│   ├── README.md
│   ├── worker-a.md
│   └── worker-b.md
└── 2026-git-start-b/     ← 작업자 B (이번에 새로 Clone)
    ├── README.md
    ├── worker-a.md
    └── worker-b.md
```

두 폴더와 GitHub의 `README.md` 마지막 줄이 모두 `오늘의 학습 목표: 작업자 A·B의 Git 협업 및 Merge 충돌 해결`이 됩니다.

---

## 1. 개념

### 1-1. 1단계와 2단계의 차이

| 구분 | 1단계 | 2단계 |
| --- | --- | --- |
| 원격에 커밋을 만드는 쪽 | GitHub 웹 편집기 | 작업자 A의 로컬 저장소 |
| 로컬 저장소 수 | 1개 | 2개 (같은 저장소를 두 폴더에 Clone) |
| Push하는 작업자 | 로컬 1곳 | A와 B 각각 |
| 커밋 작성자 구분 | 한 사람 | 폴더마다 다른 작성자 설정 |
| 재현하는 상황 | 충돌 원리 | 실제 협업 흐름 |

### 1-2. 세 개의 main은 서로 독립적이다

```txt
작업자 A의 main   (~/git-practice/2026-git-start)
작업자 B의 main   (~/git-practice/2026-git-start-b)
GitHub의 main     (각 폴더에서는 origin/main으로 보임)
```

두 폴더가 같은 GitHub 저장소와 연결되어 있어도 작업 파일, 로컬 `main`, Staging Area, 로컬 커밋, 저장소별 Git 설정은 폴더마다 따로 있습니다. 다른 작업자가 Push해도 내 폴더는 자동으로 바뀌지 않으므로, 다른 사람의 작업을 받으려면 `git fetch origin`과 `git merge origin/main`을 직접 실행해야 합니다.

### 1-3. GitHub 인증과 커밋 작성자

| 구분 | 정하는 것 | 설정 위치 |
| --- | --- | --- |
| GitHub 인증 | 이 컴퓨터가 저장소에 Push할 권한이 있는가 | 첫 Push 때 브라우저 로그인 (컴퓨터 전체에 한 번) |
| `user.name`, `user.email` | 커밋에 기록되는 작성자 이름 | `git config` (전역 또는 저장소별) |

이 실습은 한 GitHub 계정으로 두 폴더에서 Push하지만, 폴더마다 작성자를 다르게 설정해 커밋 이력에서 A와 B를 구분합니다.

| 설정 범위 | 옵션 | 적용 대상 | 저장 위치 |
| --- | --- | --- | --- |
| 전역 | `--global` | 이 컴퓨터의 모든 저장소 | `~/.gitconfig` |
| 저장소별 | `--local` | 명령을 실행한 저장소 하나 | 그 저장소의 `.git/config` |

두 범위에 모두 값이 있으면 `--local` 값이 우선합니다.

### 1-4. Fast-forward Merge

Fast-forward란: 현재 브랜치에 새 커밋이 없고 합칠 브랜치가 그 뒤로 커밋을 더 가지고 있을 때, Merge Commit을 만들지 않고 브랜치 이름만 앞으로 옮기는 Merge입니다. 출력에 `Fast-forward`가 찍히고 충돌이 나지 않습니다.

| 상황 | Merge 결과 |
| --- | --- |
| 내 쪽에 새 커밋 없음, 원격에만 새 커밋 | Fast-forward |
| 양쪽에 새 커밋, 서로 다른 파일이나 줄 수정 | 자동 Merge Commit 생성 |
| 양쪽에 새 커밋, 같은 줄을 다르게 수정 | 충돌 |

### 1-5. 충돌 실습 흐름

```mermaid
sequenceDiagram
    participant A as 작업자 A
    participant G as GitHub
    participant B as 작업자 B
    A->>G: 수정, push
    B->>B: 같은 줄 수정
    B-xG: push 거절
    G->>B: fetch, merge 충돌
    B->>G: 해결, push
    G->>A: fetch, merge
```

그림에서 볼 것: A가 먼저 Push했기 때문에 충돌은 나중에 Push하려던 B의 폴더에서 나고, 해결도 B가 합니다. A는 B가 올린 결과를 받기만 합니다.

---

## 2. 실습

명령을 실행하기 전에 지금 어느 폴더에 있는지 프롬프트의 경로를 확인합니다. 작업자 A는 `~/git-practice/2026-git-start`, 작업자 B는 `~/git-practice/2026-git-start-b` 입니다.

### 실습 1. 작업자 B의 로컬 저장소 만들기

**목표:** 같은 GitHub 저장소를 다른 이름의 폴더에 한 번 더 Clone해 작업자 B의 저장소를 만듭니다.

**요구사항:** `~/git-practice/2026-git-start-b` 폴더로 Clone합니다.

**힌트:** `git clone <주소> <폴더 이름>`처럼 주소 뒤에 폴더 이름을 주면 저장소 이름 대신 그 이름으로 폴더를 만듭니다.

**결과 코드**

```bash
cd ~/git-practice
git clone https://github.com/<내아이디>/2026-git-start.git 2026-git-start-b
cd 2026-git-start-b
git status
git log --oneline -1
```

**확인:** `git status`가 `Your branch is up to date with 'origin/main'.`을 출력하고, `git log --oneline -1`이 작업자 A 폴더와 같은 `README 충돌 해결` 커밋을 보여 줍니다. `ls ~/git-practice`를 실행하면 `2026-git-start/`와 `2026-git-start-b/` 두 폴더가 보입니다. 0-1단계를 진행했다면 `git-basic/`, `git-basic-copy/`도 함께 나옵니다. Git Bash의 `ls`는 폴더 이름 뒤에 `/`를 붙여 파일과 구분합니다.

### 실습 2. 작업자별 커밋 작성자 설정

**목표:** 두 폴더에 서로 다른 작성자를 설정해 커밋 이력에서 A와 B를 구분합니다.

**요구사항**

| 폴더 | `user.name` | `user.email` |
| --- | --- | --- |
| `2026-git-start` | `Worker A` | `worker-a@example.com` |
| `2026-git-start-b` | `Worker B` | `worker-b@example.com` |

**힌트:** 이 폴더에만 적용하려면 `--local` 옵션을 씁니다. `--global`을 쓰면 컴퓨터 전체의 작성자가 바뀌어 다른 저장소의 커밋에도 `Worker A`가 기록됩니다.

**결과 코드**

```bash
cd ~/git-practice/2026-git-start
git config --local user.name "Worker A"
git config --local user.email "worker-a@example.com"

cd ~/git-practice/2026-git-start-b
git config --local user.name "Worker B"
git config --local user.email "worker-b@example.com"
```

**확인:** 각 폴더에서 `git config user.name`을 실행합니다.

| 폴더 | `git config user.name` 출력 |
| --- | --- |
| `2026-git-start` | `Worker A` |
| `2026-git-start-b` | `Worker B` |
| `~/git-practice` (저장소 밖) | 시작 전 체크리스트에서 설정한 본인 이름 |

### 실습 3. 충돌 없는 협업 — A가 만든 파일을 B가 받기

**목표:** 다른 작업자가 Push한 커밋을 fetch로 확인하고 merge로 받습니다.

**요구사항**

1. 작업자 A가 `worker-a.md`를 만들어 커밋 메시지 `A: 작업자 A 문서 추가`로 커밋하고 Push합니다.
2. 작업자 B가 fetch로 새 커밋을 확인한 뒤 merge합니다.

**힌트:** `echo "내용" > 파일`은 파일을 새로 만들어 내용을 쓰고, `>>`는 파일 끝에 한 줄을 덧붙입니다.

**결과 코드**

(1) 작업자 A — `~/git-practice/2026-git-start`

```bash
cd ~/git-practice/2026-git-start
echo "# 작업자 A 문서" > worker-a.md
echo "작업자 A가 작성한 내용입니다." >> worker-a.md
git add worker-a.md
git commit -m "A: 작업자 A 문서 추가"
git push
```

(2) 작업자 B — `~/git-practice/2026-git-start-b`

```bash
cd ~/git-practice/2026-git-start-b
ls
git fetch origin
git log --oneline main..origin/main
git merge origin/main
ls
cat worker-a.md
```

**확인**

| 시점 | 작업자 B 폴더의 `ls` 출력 |
| --- | --- |
| fetch 전 | `README.md` |
| merge 후 | `README.md  worker-a.md` |

`git log --oneline main..origin/main`은 `A: 작업자 A 문서 추가` 한 줄을 출력합니다. B에는 새 커밋이 없으므로 `git merge` 출력은 Fast-forward입니다.

```txt
Updating c56326c..d827187
Fast-forward
 worker-a.md | 2 ++
 1 file changed, 2 insertions(+)
 create mode 100644 worker-a.md
```

### 실습 4. 충돌 없는 협업 — B가 만든 파일을 A가 받기

**목표:** 역할을 바꿔 같은 흐름을 한 번 더 진행합니다.

**요구사항**

1. 작업자 B가 `worker-b.md`를 만들어 커밋 메시지 `B: 작업자 B 문서 추가`로 커밋하고 Push합니다.
2. 작업자 A가 fetch와 merge로 받습니다.

**결과 코드**

(1) 작업자 B — `~/git-practice/2026-git-start-b`

```bash
echo "# 작업자 B 문서" > worker-b.md
echo "작업자 B가 작성한 내용입니다." >> worker-b.md
git add worker-b.md
git commit -m "B: 작업자 B 문서 추가"
git push
```

(2) 작업자 A — `~/git-practice/2026-git-start`

```bash
cd ~/git-practice/2026-git-start
git fetch origin
git log --oneline main..origin/main
git merge origin/main
ls
```

**확인:** 작업자 A 폴더의 `ls` 출력이 `README.md  worker-a.md  worker-b.md` 이고, GitHub 저장소 첫 화면에도 세 파일이 보입니다.

### 실습 5. 충돌 실습용 공통 문장 준비

**목표:** 두 작업자가 같은 줄을 고칠 수 있도록 `README.md`에 공통 문장을 넣고 두 폴더를 같은 커밋으로 맞춥니다.

**요구사항:** 작업자 A가 `README.md` 마지막에 아래 줄을 추가해 커밋 메시지 `충돌 실습용 공통 문장 추가`로 Push하고, 작업자 B가 받습니다.

```markdown
오늘의 학습 목표: Git 협업 이해
```

**결과 코드**

(1) 작업자 A — `~/git-practice/2026-git-start`

```bash
code README.md
git add README.md
git commit -m "충돌 실습용 공통 문장 추가"
git push
```

(2) 작업자 B — `~/git-practice/2026-git-start-b`

```bash
cd ~/git-practice/2026-git-start-b
git fetch origin
git merge origin/main
git status
```

**확인:** 두 폴더 모두에서 `git status`가 `Your branch is up to date with 'origin/main'.`과 `nothing to commit, working tree clean`을 출력하고, `tail -1 README.md`가 `오늘의 학습 목표: Git 협업 이해`를 출력합니다.

### 실습 6. 같은 줄을 서로 다르게 수정

**목표:** A가 먼저 Push한 상태에서 B의 Push가 거절되는 것을 확인합니다.

**요구사항**

| 순서 | 작업자 | `오늘의 학습 목표:` 줄을 바꿀 내용 | 커밋 메시지 | Push |
| --- | --- | --- | --- | --- |
| 1 | A | `오늘의 학습 목표: 작업자 A의 Git 협업 실습` | `A: README 학습 목표 수정` | 함 |
| 2 | B | `오늘의 학습 목표: 작업자 B의 Merge 충돌 실습` | `B: README 학습 목표 수정` | 시도 |

**힌트:** B는 A의 변경을 fetch하지 않은 상태에서 고쳐야 합니다. 순서 2를 시작하기 전에 B 폴더에서 fetch나 merge를 실행하지 않습니다.

**결과 코드**

(1) 작업자 A — `~/git-practice/2026-git-start`

```bash
cd ~/git-practice/2026-git-start
code README.md
git add README.md
git commit -m "A: README 학습 목표 수정"
git push
```

(2) 작업자 B — `~/git-practice/2026-git-start-b`

```bash
cd ~/git-practice/2026-git-start-b
code README.md
git add README.md
git commit -m "B: README 학습 목표 수정"
git push
```

**확인:** A의 Push는 성공하고, B의 Push는 다음처럼 거절됩니다.

```txt
 ! [rejected]        main -> main (fetch first)
error: failed to push some refs to 'https://github.com/<내아이디>/2026-git-start.git'
hint: Updates were rejected because the remote contains work that you do not
hint: have locally.
```

A와 B가 같은 공통 커밋에서 서로 다른 커밋을 만들었고 A가 먼저 올렸기 때문에, GitHub에는 B가 모르는 커밋이 있습니다.

```txt
                         A: README 학습 목표 수정     ← GitHub main
                        /
충돌 실습용 공통 문장 ──
                        \
                         B: README 학습 목표 수정     ← 작업자 B의 main
```

### 실습 7. 작업자 B가 fetch와 merge로 충돌 확인

**목표:** 갈라진 그래프를 확인하고 merge로 충돌을 일으킵니다.

**요구사항:** 작업자 B 폴더에서 fetch, 그래프 확인, merge, 충돌 파일 확인을 차례로 진행합니다.

**결과 코드** — `~/git-practice/2026-git-start-b`

```bash
git fetch origin
git log --oneline --graph --all --decorate -4
git merge origin/main
git status
code README.md
```

`-4`는 최근 커밋 4개만 보여 주는 옵션입니다.

**확인:** 그래프는 다음과 같습니다. 커밋 ID는 사람마다 다릅니다.

```txt
* 55ddb97 (HEAD -> main) B: README 학습 목표 수정
| * 82e90da (origin/main, origin/HEAD) A: README 학습 목표 수정
|/
* fcbefba 충돌 실습용 공통 문장 추가
* 82616a8 B: 작업자 B 문서 추가
```

`git merge` 출력에 `CONFLICT (content): Merge conflict in README.md`가 나오고, `git status`에 `both modified:   README.md`가 나옵니다. `README.md`의 충돌 부분은 다음과 같습니다.

```txt
<<<<<<< HEAD
오늘의 학습 목표: 작업자 B의 Merge 충돌 실습
=======
오늘의 학습 목표: 작업자 A의 Git 협업 실습
>>>>>>> origin/main
```

| 영역 | 내용 | VS Code 버튼 이름 |
| --- | --- | --- |
| `HEAD` 쪽 | Merge를 실행한 작업자 B의 로컬 내용 | `Current Change` |
| `origin/main` 쪽 | 작업자 A가 Push한 원격 내용 | `Incoming Change` |

### 실습 8. 작업자 B가 충돌 해결 후 Push

**목표:** 두 작업자의 의도를 합친 문장으로 충돌을 해결하고 결과를 올립니다.

**요구사항:** 충돌 부분 다섯 줄을 아래 한 줄로 바꾸고, 커밋 메시지 `B: A의 변경과 README 충돌 해결`로 Merge를 끝낸 뒤 Push합니다.

```markdown
오늘의 학습 목표: 작업자 A·B의 Git 협업 및 Merge 충돌 해결
```

**결과 코드** — `~/git-practice/2026-git-start-b/README.md` 최종 내용:

```markdown
# 2026 Git Start

GitHub 웹에서 추가한 내용입니다.

로컬 컴퓨터에서 추가한 내용입니다.
오늘의 학습 목표: 작업자 A·B의 Git 협업 및 Merge 충돌 해결
```

```bash
git add README.md
git status
git commit -m "B: A의 변경과 README 충돌 해결"
git log --oneline --graph --all --decorate -5
git push
```

**확인:** `git add` 뒤 `git status`에 `All conflicts fixed but you are still merging.`이 나오고, 커밋 뒤 프롬프트 끝의 `MERGING`이 사라집니다. 그래프는 다음과 같고 Push는 성공합니다.

```txt
*   0138059 (HEAD -> main) B: A의 변경과 README 충돌 해결
|\
| * 82e90da (origin/main, origin/HEAD) A: README 학습 목표 수정
* | 55ddb97 B: README 학습 목표 수정
|/
* fcbefba 충돌 실습용 공통 문장 추가
```

### 실습 9. 작업자 A가 최종 결과 동기화

**목표:** B가 올린 Merge 결과를 A의 폴더로 받아 세 저장소를 같은 커밋으로 맞추고, 커밋 작성자를 확인합니다.

**결과 코드** — `~/git-practice/2026-git-start`

```bash
cd ~/git-practice/2026-git-start
git fetch origin
git log --oneline main..origin/main
git merge origin/main
tail -1 README.md
git log --pretty=format:"%h | %an <%ae> | %s" -5
```

`--pretty=format:`은 커밋을 원하는 모양으로 출력하는 옵션입니다.

| 기호 | 출력되는 값 |
| --- | --- |
| `%h` | 짧은 커밋 ID |
| `%an` | 작성자 이름 (author name) |
| `%ae` | 작성자 이메일 (author email) |
| `%s` | 커밋 메시지 첫 줄 (subject) |

**확인:** A에는 새 커밋이 없으므로 `git merge`가 Fast-forward로 끝납니다. `tail -1 README.md`가 `오늘의 학습 목표: 작업자 A·B의 Git 협업 및 Merge 충돌 해결`을 출력하고, 작성자 이력은 다음과 같습니다.

```txt
0138059 | Worker B <worker-b@example.com> | B: A의 변경과 README 충돌 해결
55ddb97 | Worker B <worker-b@example.com> | B: README 학습 목표 수정
82e90da | Worker A <worker-a@example.com> | A: README 학습 목표 수정
fcbefba | Worker A <worker-a@example.com> | 충돌 실습용 공통 문장 추가
82616a8 | Worker B <worker-b@example.com> | B: 작업자 B 문서 추가
```

같은 GitHub 계정으로 Push했어도 작성자는 폴더별 `--local` 설정대로 기록됩니다.

---

## 3. 전체 명령

```bash
# 실습 1. 작업자 B 저장소
cd ~/git-practice
git clone https://github.com/<내아이디>/2026-git-start.git 2026-git-start-b

# 실습 2. 작성자 설정
cd ~/git-practice/2026-git-start
git config --local user.name "Worker A"
git config --local user.email "worker-a@example.com"
cd ~/git-practice/2026-git-start-b
git config --local user.name "Worker B"
git config --local user.email "worker-b@example.com"

# 실습 3. A가 파일 추가 → B가 받기
cd ~/git-practice/2026-git-start
echo "# 작업자 A 문서" > worker-a.md
echo "작업자 A가 작성한 내용입니다." >> worker-a.md
git add worker-a.md
git commit -m "A: 작업자 A 문서 추가"
git push
cd ~/git-practice/2026-git-start-b
git fetch origin
git merge origin/main

# 실습 4. B가 파일 추가 → A가 받기
echo "# 작업자 B 문서" > worker-b.md
echo "작업자 B가 작성한 내용입니다." >> worker-b.md
git add worker-b.md
git commit -m "B: 작업자 B 문서 추가"
git push
cd ~/git-practice/2026-git-start
git fetch origin
git merge origin/main

# 실습 5. 공통 문장 (README.md 마지막 줄 추가 후)
git add README.md
git commit -m "충돌 실습용 공통 문장 추가"
git push
cd ~/git-practice/2026-git-start-b
git fetch origin
git merge origin/main

# 실습 6. 같은 줄 수정
cd ~/git-practice/2026-git-start          # A: README.md 수정 후
git add README.md
git commit -m "A: README 학습 목표 수정"
git push
cd ~/git-practice/2026-git-start-b        # B: README.md 수정 후
git add README.md
git commit -m "B: README 학습 목표 수정"
git push                                  # 거절됨

# 실습 7~8. B가 충돌 해결
git fetch origin
git merge origin/main                     # 충돌 → README.md 수정 후
git add README.md
git commit -m "B: A의 변경과 README 충돌 해결"
git push

# 실습 9. A가 동기화
cd ~/git-practice/2026-git-start
git fetch origin
git merge origin/main
```

---

## 4. 최종 확인 체크리스트

| 확인 항목 | 폴더 | 입력 | 기대 결과 |
| --- | --- | --- | --- |
| A 최신 상태 | `2026-git-start` | `git status` | `up to date with 'origin/main'`, `working tree clean` |
| B 최신 상태 | `2026-git-start-b` | `git status` | `up to date with 'origin/main'`, `working tree clean` |
| 같은 커밋 | 두 폴더 각각 | `git log --oneline -1` | 두 폴더 모두 `B: A의 변경과 README 충돌 해결`, 커밋 ID도 같음 |
| 파일 목록 | 두 폴더 각각 | `ls` | `README.md  worker-a.md  worker-b.md` |
| 최종 문장 | 두 폴더 각각 | `tail -1 README.md` | `오늘의 학습 목표: 작업자 A·B의 Git 협업 및 Merge 충돌 해결` |
| 작성자 구분 | 어느 폴더든 | 실습 9의 `git log --pretty=...` | `Worker A`와 `Worker B`가 섞여 나옴 |
| 첫 Push 거절 | — | 실습 6의 B 출력 | `! [rejected] ... (fetch first)` 를 직접 봤음 |
| GitHub 반영 | 브라우저 | 저장소 → `README.md` | 마지막 줄이 최종 문장 |

---

## 5. 정리

- 같은 저장소를 Clone한 폴더라도 로컬 `main`과 작업 파일은 따로 움직이므로, 다른 작업자의 커밋은 `git fetch origin` → `git merge origin/main`으로 직접 받아야 합니다.
- 내 쪽에 새 커밋이 없으면 merge는 Fast-forward로 끝나고, 양쪽에 새 커밋이 있으면서 같은 줄을 고쳤으면 충돌이 납니다.
- 충돌은 `git merge`를 실행한 작업자의 폴더에서 나므로 그 작업자가 해결하고 Push합니다. 다른 작업자는 그 결과를 다시 받습니다.
- 작업을 시작할 때마다 `fetch → 원격 변경 확인 → merge → 수정 → add → commit → push` 순서를 지키면 충돌 범위가 작아집니다.

---

## 6. 자주 나는 오류와 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| 실습 6에서 B의 Push가 거절되지 않음 | B가 수정 전에 fetch·merge를 해서 A의 커밋을 이미 받았음 | 정상 동작이지만 충돌 실습이 안 되므로 두 사람 모두 같은 줄을 다시 다르게 고쳐 실습 6부터 반복 |
| 실습 7에서 충돌 없이 Merge Commit만 생김 | A와 B가 서로 다른 줄을 고쳤음 | `README.md`에서 고친 위치를 확인하고, 같은 줄을 다르게 고쳐 다시 진행 |
| 작성자가 모두 본인 이름으로 나옴 | 실습 2에서 `--local`을 빠뜨리거나 다른 폴더에서 실행함 | 각 폴더에서 `git config user.name`을 확인하고 실습 2를 다시 실행. 이미 만든 커밋의 작성자는 바뀌지 않음 |
| 다른 저장소의 커밋에도 `Worker A`가 기록됨 | `--local` 대신 `--global`로 설정함 | `git config --global user.name "본인 이름"`으로 전역 값을 되돌림 |
| `fatal: destination path '2026-git-start-b' already exists` | 같은 이름의 폴더가 이미 있음 | 이전에 만든 폴더를 쓰거나, 폴더를 지우고 다시 Clone |
| merge 후 파일이 안 보임 | 다른 작업자의 폴더에서 `ls`를 실행함 | 프롬프트 경로를 확인하고 해당 작업자 폴더로 `cd` |
| `error: Merging is not possible because you have unmerged files.` | 이전 충돌을 끝내지 않은 상태 | 충돌 파일 수정 → `git add` → `git commit`, 또는 `git merge --abort` 후 다시 시작 |

---

## 부록

### 용어 사전

| 용어 | 한 줄 정의 |
| --- | --- |
| 작업자 (Worker) | 이 실습에서 저장소 폴더 하나를 맡은 역할. 한 사람이 A와 B를 모두 맡아도 됨 |
| 원격 추적 브랜치 | `origin/main`처럼 원격 브랜치의 위치를 로컬에 기록한 브랜치. fetch할 때 갱신 |
| Fast-forward | 내 쪽에 새 커밋이 없을 때 Merge Commit 없이 브랜치만 앞으로 옮기는 Merge |
| Merge 충돌 | 같은 파일의 같은 줄이 양쪽에서 다르게 바뀌어 자동으로 합칠 수 없는 상태 |
| Merge Commit | 갈라진 두 커밋을 합친 커밋. 부모 커밋이 둘 |
| Current Change | 충돌 표시에서 `HEAD` 쪽, 즉 Merge를 실행한 쪽의 내용 |
| Incoming Change | 충돌 표시에서 합치려고 가져온 브랜치 쪽의 내용 |
| author | 커밋 작성자. `user.name`과 `user.email`로 기록 |
| `--local` | 현재 저장소에만 적용하는 `git config` 범위 |
| `--global` | 이 컴퓨터의 모든 저장소에 적용하는 `git config` 범위 |
| diverged | 로컬과 원격이 같은 커밋에서 서로 다른 커밋으로 갈라진 상태 (1단계 복습) |
| Staging Area | 다음 커밋에 넣을 변경을 모아 두는 곳 (1단계 복습) |

### 명령어 요약

| 명령 | 용도 |
| --- | --- |
| `git clone <주소> <폴더>` | 지정한 이름의 폴더로 Clone |
| `git config --local user.name "<이름>"` | 현재 저장소의 커밋 작성자 이름 설정 |
| `git config user.name` | 현재 위치에서 적용되는 작성자 이름 확인 |
| `git fetch origin` | 원격 커밋 다운로드 |
| `git log --oneline main..origin/main` | 원격에만 있는 커밋 확인 |
| `git merge origin/main` | 원격 변경을 현재 브랜치에 합침 |
| `git log --oneline --graph --all --decorate -4` | 최근 커밋 4개를 그래프로 확인 |
| `tail -1 <파일>` | 파일 마지막 줄 출력 |
| `echo "<내용>" > <파일>` | 파일을 새로 만들고 내용 쓰기 |
| `echo "<내용>" >> <파일>` | 파일 끝에 한 줄 추가 |

### 주소 요약

| 주소 | 용도 |
| --- | --- |
| `https://github.com/<내아이디>/2026-git-start` | 실습 저장소 첫 화면 |
| `https://github.com/<내아이디>/2026-git-start/commits/main` | main 브랜치 커밋 목록 (작성자 이름 확인) |

#git #github #협업 #배포용
