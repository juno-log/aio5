# Git 협업 0-1단계 — Git 기본 명령과 첫 Push

> [!warning] 이용 조건
> 본 교육자료는 수강생 개인의 학습 목적에 한하여 이용할 수 있으며, 외부 AI 서비스에 업로드하거나 동영상을 포함한 2차 콘텐츠로 제작·재배포하는 행위를 금지합니다. 예외적 이용은 출처 표기, 비상업적 사용, 강사의 사전 동의를 모두 충족하는 경우에 한하여 허용됩니다.

| 항목 | 내용 |
| --- | --- |
| 과정 | Git 협업 (준비 단계) |
| 주제 | `init`, `status`, `add`, `commit`, `log`, `diff`, `remote add`, `push`, `clone`, `pull` |
| 소요 시간 | 약 60분 |
| 선수 조건 | 0단계 Git 설치와 GitHub 계정 준비 완료 |
| 다음 단계 | 1단계 GitHub 웹과 로컬의 Merge 충돌 해결 |

---

## 시작 전 체크리스트

모든 명령은 **Git Bash**에서 실행합니다.

| 확인 항목 | 입력 | 기대 결과 |
| --- | --- | --- |
| 커밋 작성자 이름 | `git config --global user.name` | 본인 이름 한 줄 |
| 커밋 작성자 이메일 | `git config --global user.email` | GitHub 가입 이메일 한 줄 |
| 첫 브랜치 이름 | `git config --get init.defaultBranch` | `main` |
| VS Code 명령 | `code --version` | 버전 번호가 세 줄 |
| 실습 폴더 | `ls -d ~/git-practice` | `/c/Users/<사용자명>/git-practice/` |
| GitHub 로그인 | 브라우저로 `https://github.com` 접속 | 오른쪽 위에 내 프로필 사진이 보임 |

하나라도 다르면 0단계 문서의 실습 4(설치 결과 확인), 실습 6(커밋 작성자 등록), 실습 7(실습 폴더 만들기)을 먼저 진행합니다. 특히 첫 브랜치 이름이 `master`이면 이 문서의 실습 7에서 `error: src refspec main does not match any` 오류가 납니다.

### 완료 후 산출물

```txt
내 컴퓨터
~/git-practice/
├── git-basic/            ← git init 으로 만든 저장소 (실습 1~8, 10)
│   ├── .git/             ← 커밋 이력 (숨김 폴더)
│   ├── README.md
│   └── hello.py
└── git-basic-copy/       ← GitHub 저장소를 Clone한 폴더 (실습 9)

GitHub
<내아이디>/git-basic
└── main 브랜치 커밋 3개
    ├── 프로젝트 시작
    ├── hello.py에 인사말 추가
    └── 다른 폴더에서 README 수정
```

> **주의: `<내아이디>` 표기**
> 이 문서의 `<내아이디>`는 본인의 GitHub 아이디로 바꿔 입력합니다. 꺾쇠(`<`, `>`)까지 지웁니다. 꺾쇠를 남긴 채 Git Bash에 입력하면 꺾쇠가 파일 입출력 기호로 해석되어 `bash: 내아이디: No such file or directory` 오류가 납니다.

---

## 1. 개념

### 1-1. Git의 세 영역

| 영역 | 위치 | 들어가는 방법 |
| --- | --- | --- |
| 작업 폴더 (Working Directory) | 내가 파일을 열고 고치는 폴더 | VS Code 등으로 파일 수정 |
| Staging Area | `.git` 폴더 안의 목록 | `git add <파일>` |
| 로컬 저장소 (Repository) | `.git` 폴더 안의 커밋 이력 | `git commit -m "<메시지>"` |
| 원격 저장소 | GitHub | `git push` |

Staging Area란: 다음 커밋에 넣을 변경을 골라 모아 두는 곳입니다. 파일 열 개를 고쳤어도 그중 세 개만 `add`하면 그 세 개만 커밋에 들어갑니다.

```mermaid
sequenceDiagram
    participant W as 작업 폴더
    participant S as Staging Area
    participant R as 로컬 저장소
    W->>W: 파일 만들기, 수정
    W->>S: git add
    S->>R: git commit
    W->>W: 다시 수정
    W->>S: git add
    S->>R: git commit
```

그림에서 볼 것: 파일 수정은 작업 폴더에서만 일어나고, `add`를 거친 변경만 `commit`으로 저장소에 들어갑니다.

### 1-2. 파일의 네 가지 상태와 `git status` 문구

`git status`는 파일이 어느 상태인지 아래 문구로 알려 줍니다.

| 상태 | 뜻 | `git status`에 나오는 문구 | 다음에 할 일 |
| --- | --- | --- | --- |
| Untracked | Git이 아직 한 번도 기록하지 않은 새 파일 | `Untracked files:` | `git add` |
| Modified | 기록된 적 있는 파일을 고쳤지만 아직 `add`하지 않음 | `Changes not staged for commit:` | `git add` |
| Staged | `add`해서 다음 커밋에 들어갈 예정 | `Changes to be committed:` | `git commit` |
| Committed | 마지막 커밋과 내용이 같음 | `nothing to commit, working tree clean` | 없음 |

```txt
새 파일 ── add ──> Staged ── commit ──> Committed
                     ^                      │
                     └──── add ── Modified <┘ (파일 수정)
```

### 1-3. 로컬 저장소와 GitHub를 잇는 두 방법

| 구분 | `git init` + `git remote add` | `git clone` |
| --- | --- | --- |
| 시작점 | 내 컴퓨터에 파일이 먼저 있음 | GitHub에 저장소가 먼저 있음 |
| `.git` 폴더 | `git init`으로 직접 만듦 | 자동으로 만들어짐 |
| `origin` 등록 | `git remote add origin <주소>`로 직접 등록 | 자동으로 등록됨 |
| 파일·커밋 이력 다운로드 | 하지 않음 | 함 |
| 첫 Push | `git push -u origin main` | `git push` |
| 이 문서의 실습 | 실습 2, 실습 7 | 실습 9 |

1단계부터는 GitHub에서 저장소를 먼저 만들고 `git clone`으로 시작합니다. Clone한 폴더에서는 `git init`과 `git remote add`를 다시 실행하지 않습니다.

---

## 2. 실습

실습 1부터 실습 8까지와 실습 10은 `~/git-practice/git-basic` 폴더에서, 실습 9는 `~/git-practice/git-basic-copy` 폴더에서 진행합니다.

### 실습 1. 실습 폴더와 파일 만들기

**목표:** 버전 관리할 폴더와 파일 두 개를 만듭니다.

**요구사항:** `~/git-practice/git-basic` 폴더에 아래 두 파일을 만듭니다.

`README.md`

```markdown
# 나의 첫 Git 프로젝트

Git 기본 명령을 연습하는 저장소입니다.
```

`hello.py`

```python
# 첫 번째 Python 파일
print("Hello, Git!")
```

**힌트:** `code <파일이름>`을 실행하면 VS Code에 빈 탭이 열립니다. 내용을 붙여 넣고 `Ctrl + S`로 저장해야 파일이 실제로 생깁니다.

**결과 코드**

```bash
mkdir -p ~/git-practice/git-basic
cd ~/git-practice/git-basic
code README.md
code hello.py
ls
```

**확인:** 두 탭을 저장한 뒤 Git Bash에서 `ls`를 실행하면 `README.md  hello.py`가 나옵니다. 저장하지 않았으면 아무것도 나오지 않습니다.

### 실습 2. 저장소 만들기 (`git init`)

**목표:** 현재 폴더를 Git 저장소로 만들고, 아직 아무것도 기록되지 않은 상태를 확인합니다.

**결과 코드**

```bash
git init
ls -a
git status
```

| 명령 | 의미 |
| --- | --- |
| `git init` | 현재 폴더에 `.git` 폴더를 만들어 Git 저장소로 지정. 첫 브랜치 이름은 `init.defaultBranch` 값(`main`)을 따름 |
| `ls -a` | 숨김 항목까지 표시. `.git`은 이름이 `.`으로 시작해 `ls`만으로는 보이지 않음 |
| `git status` | 현재 브랜치와 파일 상태 표시 |

**확인:** `git init`이 아래 한 줄을 출력합니다. 경로는 사용자마다 다릅니다.

```txt
Initialized empty Git repository in C:/Users/<사용자명>/git-practice/git-basic/.git/
```

`ls -a`에 `.git/`이 보이고, Git Bash 프롬프트 끝에 `(main)`이 붙습니다. `git status`는 두 파일을 `Untracked files`로 보여 줍니다.

```txt
On branch main

No commits yet

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	README.md
	hello.py

nothing added to commit but untracked files present (use "git add" to track)
```

> **주의: `.git` 폴더를 지우지 않는다**
> `.git` 폴더가 이 저장소의 커밋 이력 전체입니다. 지우면 파일은 남지만 이력은 모두 사라집니다.

### 실습 3. Staging Area에 올리기 (`git add`)

**목표:** 파일 하나만 올렸을 때와 전부 올렸을 때의 차이를 `git status`로 확인합니다.

**결과 코드**

```bash
git add hello.py
git status
git add .
git status
```

| 명령 | 의미 |
| --- | --- |
| `git add hello.py` | `hello.py` 하나만 Staging Area에 올림 |
| `git add .` | 현재 폴더 아래의 모든 변경을 올림. `.`은 현재 폴더를 뜻함 |

**확인:** 첫 번째 `git status`에서는 `hello.py`만 `Changes to be committed`로 옮겨지고 `README.md`는 아직 `Untracked files`에 남습니다.

```txt
Changes to be committed:
  (use "git rm --cached <file>..." to unstage)
	new file:   hello.py

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	README.md
```

두 번째 `git status`에서는 두 파일이 모두 `Changes to be committed` 아래에 `new file:`로 나옵니다.

### 실습 4. 첫 커밋 (`git commit`)

**목표:** Staging Area의 내용을 첫 커밋으로 저장하고 이력을 확인합니다.

**요구사항:** 커밋 메시지는 `프로젝트 시작`입니다.

**결과 코드**

```bash
git commit -m "프로젝트 시작"
git log
git log --oneline
```

| 부분 | 의미 |
| --- | --- |
| `git commit` | Staging Area의 내용으로 새 커밋을 만듦 |
| `-m "프로젝트 시작"` | 커밋 메시지를 명령 안에서 바로 지정. 빼면 0단계에서 정한 편집기(VS Code)가 열려 메시지를 입력받음 |
| `git log` | 커밋 이력을 최신순으로 자세히 표시 |
| `--oneline` | 커밋 하나를 `짧은 해시 메시지` 한 줄로 줄여 표시 |

**확인:** `git commit` 출력 첫 줄에 `(root-commit)`이 붙습니다. root-commit이란: 부모가 없는 저장소의 첫 커밋입니다. 해시(`7785dc6` 자리)는 사람마다 다릅니다.

```txt
[main (root-commit) 7785dc6] 프로젝트 시작
 2 files changed, 5 insertions(+)
 create mode 100644 README.md
 create mode 100644 hello.py
```

`git log`는 작성자, 날짜, 메시지를 보여 줍니다. `Author` 줄이 0단계에서 등록한 이름과 이메일입니다.

```txt
commit 7785dc6412d9d49d44e82df6e0ba68ee4da9f0df (HEAD -> main)
Author: 홍길동 <gildong@example.com>
Date:   Sat Dec 5 07:07:18 2026 +0900

    프로젝트 시작
```

> **참고: 출력 아래에 `:` 이나 `(END)` 가 보이고 입력이 안 될 때**
> 출력이 화면보다 길면 Git이 한 화면씩 끊어 보여 주는 모드로 들어갑니다. `q`를 누르면 빠져나옵니다.

### 실습 5. 파일 수정 후 두 번째 커밋 (`git diff`)

**목표:** 수정한 내용을 커밋 전에 확인하고 두 번째 커밋을 만듭니다.

**요구사항:** `hello.py` 맨 아래에 한 줄을 추가하고, 커밋 메시지 `hello.py에 인사말 추가`로 커밋합니다.

**결과 코드** — `~/git-practice/git-basic/hello.py` 전체:

```python
# 첫 번째 Python 파일
print("Hello, Git!")
print("Git 기본 명령을 배우고 있습니다.")
```

```bash
code hello.py
git status
git diff
git add hello.py
git commit -m "hello.py에 인사말 추가"
git log --oneline
```

| 명령 | 의미 |
| --- | --- |
| `git diff` | 작업 폴더와 Staging Area의 차이, 즉 아직 `add`하지 않은 수정 내용을 줄 단위로 표시 |

**확인:** `git status`가 `hello.py`를 `modified:`로 표시합니다.

```txt
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   hello.py
```

`git diff`는 추가한 줄 앞에 `+`를 붙여 보여 줍니다.

```txt
@@ -1,2 +1,3 @@
 # 첫 번째 Python 파일
 print("Hello, Git!")
+print("Git 기본 명령을 배우고 있습니다.")
```

| `git diff` 출력 부분 | 의미 |
| --- | --- |
| `@@ -1,2 +1,3 @@` | 수정 전 1번 줄부터 2줄이, 수정 후 1번 줄부터 3줄이 됨 |
| `+`로 시작하는 줄 | 추가된 줄 |
| `-`로 시작하는 줄 | 삭제된 줄 (이번에는 없음) |
| 공백으로 시작하는 줄 | 바뀌지 않은 앞뒤 줄 |

커밋 뒤 `git log --oneline`에 두 줄이 최신순으로 나옵니다.

```txt
deeb9d7 (HEAD -> main) hello.py에 인사말 추가
7785dc6 프로젝트 시작
```

### 실습 6. GitHub에 빈 저장소 만들기

**목표:** 내 컴퓨터의 커밋을 올릴 빈 원격 저장소를 GitHub에 만듭니다.

**요구사항**

| 항목 | 값 |
| --- | --- |
| Repository name | `git-basic` |
| 공개 범위 | Public |
| README 추가 | **끔** |
| .gitignore, license | 선택하지 않음 (`None`) |

**힌트:** GitHub 오른쪽 위의 `+` 버튼 → `New repository`, 또는 주소창에 `https://github.com/new`를 입력합니다. README 항목은 화면 버전에 따라 `Add README` 스위치 또는 `Add a README file` 체크박스로 보입니다. 모두 입력한 뒤 초록색 `Create repository`를 누릅니다.

README를 켜면 GitHub 쪽에 내 컴퓨터에 없는 커밋이 하나 생겨, 실습 7의 Push가 거절됩니다. 이 상황은 1단계에서 일부러 만들어 다룹니다.

**확인:** 주소가 `https://github.com/<내아이디>/git-basic`이고, 파일 목록 대신 `Quick setup` 안내와 저장소 주소(`https://github.com/<내아이디>/git-basic.git`)가 보입니다. 그 아래 `push an existing repository from the command line`이 들어간 제목 밑에 명령 세 줄이 있습니다. 실습 7에서 같은 명령을 실행합니다.

### 실습 7. 원격 저장소 등록과 첫 Push

**목표:** 로컬 저장소에 GitHub 주소를 `origin`으로 등록하고 커밋 두 개를 올립니다.

**결과 코드**

```bash
cd ~/git-practice/git-basic
git remote add origin https://github.com/<내아이디>/git-basic.git
git remote -v
git push -u origin main
git status
```

| 부분 | 의미 |
| --- | --- |
| `git remote add` | 원격 저장소 주소를 별칭과 함께 등록 |
| `origin` | 등록할 별칭. 관례상 첫 원격 저장소를 `origin`으로 부름 |
| `git remote -v` | 등록된 별칭과 주소 확인. `-v`는 주소까지 보여 주는 옵션 |
| `git push` | 로컬 커밋을 원격 저장소에 올림 |
| `-u` | 로컬 `main`이 앞으로 `origin`의 `main`을 따라가도록 연결(upstream 설정). 한 번 해 두면 다음부터 `git push`, `git pull`만 입력해도 됨 |
| `origin main` | `origin`에 `main` 브랜치를 올림 |

GitHub가 보여 준 명령 세 줄 중 가운데 `git branch -M main`은 현재 브랜치 이름을 `main`으로 바꾸는 명령입니다. 0단계에서 첫 브랜치 이름을 `main`으로 정했으므로 이미 `main`이라 실행하지 않아도 됩니다. 확인하려면 `git branch --show-current`를 실행합니다.

이 컴퓨터에서 처음 Push하면 `Connect to GitHub` 로그인 창이 뜹니다. 파란색 `Sign in with your browser`를 누릅니다.

![처음 Push할 때 뜨는 Connect to GitHub 창](images/0-1_gcm-sign-in.png)

브라우저에 GitHub 승인 화면이 열리면 초록색 승인 버튼(`Authorize ...`)을 누릅니다. 브라우저에 GitHub 로그인이 안 되어 있으면 로그인 화면이 먼저 나옵니다. 승인이 끝나면 브라우저 탭에 `Authentication Succeeded`가 나옵니다. 이 탭을 닫고 Git Bash로 돌아오면 Push가 이어져 있습니다.

![승인 뒤 브라우저에 나오는 Authentication Succeeded 화면](images/0-1_gcm-auth-succeeded.png)

로그인 정보는 Git Credential Manager가 Windows에 저장하므로 이후에는 다시 묻지 않습니다. GitHub 비밀번호를 Git Bash에 직접 입력하는 방식은 GitHub에서 지원하지 않습니다.

**확인:** `git remote -v` 출력이 두 줄입니다.

```txt
origin  https://github.com/<내아이디>/git-basic.git (fetch)
origin  https://github.com/<내아이디>/git-basic.git (push)
```

`git push -u origin main` 출력의 마지막 세 줄이 아래와 같습니다. 그 위에 `Enumerating objects`, `Writing objects` 같은 진행 표시 줄이 먼저 나옵니다.

```txt
To https://github.com/<내아이디>/git-basic.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
```

`git status`에 `Your branch is up to date with 'origin/main'.` 줄이 새로 생깁니다. `-u`로 연결했기 때문에 Git이 로컬 `main`과 `origin/main`을 비교해 알려 주는 줄입니다.

### 실습 8. GitHub에서 결과 확인

**목표:** 올린 커밋과 파일이 GitHub 화면에 보이는지 확인합니다.

**요구사항:** 브라우저에서 `https://github.com/<내아이디>/git-basic`을 새로 고침합니다.

**확인**

| 위치 | 기대 결과 |
| --- | --- |
| 파일 목록 | `README.md`, `hello.py` 두 개 |
| 파일 목록 위 커밋 수 표시 | `2 Commits` |
| 파일 목록 아래 | `README.md` 내용이 제목 `나의 첫 Git 프로젝트`로 표시됨 |
| `2 Commits` 클릭 | `hello.py에 인사말 추가`, `프로젝트 시작` 두 커밋. 작성자 이름 옆에 내 프로필 사진 |

작성자 옆에 프로필 사진 대신 회색 기본 그림이 보이면 커밋 이메일(`user.email`)이 GitHub 계정 이메일과 다른 상태입니다. Push는 정상이며, 다음 커밋부터 맞추려면 0단계 실습 6의 명령으로 이메일을 고칩니다.

### 실습 9. 다른 폴더에 Clone해서 수정 후 Push

**목표:** 다른 컴퓨터에서 같은 저장소로 작업하는 상황을 폴더 하나로 흉내 냅니다.

**요구사항:** `~/git-practice/git-basic-copy` 폴더에 Clone하고, `README.md` 맨 아래에 한 줄을 추가해 커밋 메시지 `다른 폴더에서 README 수정`으로 Push합니다.

**결과 코드** — `~/git-practice/git-basic-copy/README.md` 전체:

```markdown
# 나의 첫 Git 프로젝트

Git 기본 명령을 연습하는 저장소입니다.

추가 내용: 다른 폴더에서 수정했습니다.
```

```bash
cd ~/git-practice
git clone https://github.com/<내아이디>/git-basic.git git-basic-copy
cd git-basic-copy
git log --oneline
code README.md
git add README.md
git commit -m "다른 폴더에서 README 수정"
git push
```

| 부분 | 의미 |
| --- | --- |
| `git clone <주소>` | 저장소를 통째로 내려받아 새 폴더를 만듦. `origin` 등록과 upstream 연결까지 자동으로 처리 |
| `git-basic-copy` | 만들 폴더 이름. 생략하면 저장소 이름(`git-basic`)으로 만드는데, 같은 이름 폴더가 이미 있어 오류가 남 |
| `git push` | Clone한 폴더는 upstream이 이미 연결되어 있어 `-u origin main` 없이 올라감 |

**확인:** Clone 직후 `git log --oneline`이 실습 5와 같은 두 커밋을 보여 줍니다. 해시까지 같습니다. `git push` 출력 마지막 두 줄은 아래 형태입니다.

```txt
To https://github.com/<내아이디>/git-basic.git
   deeb9d7..220121b  main -> main
```

`deeb9d7..220121b`는 GitHub의 `main`이 `deeb9d7`에서 `220121b`로 옮겨졌다는 뜻입니다.

### 실습 10. 원래 폴더에서 Pull

**목표:** 원래 폴더 `git-basic`이 GitHub의 새 커밋을 아직 모르는 상태를 확인하고, `git pull`로 받아옵니다.

**결과 코드**

```bash
cd ~/git-practice/git-basic
git status
git pull
git log --oneline
cat README.md
```

| 명령 | 의미 |
| --- | --- |
| `git pull` | GitHub의 새 커밋을 내려받아(fetch) 현재 브랜치에 합침(merge) |
| `cat README.md` | 파일 내용을 터미널에 출력 |

**확인:** 첫 `git status`는 GitHub에 새 커밋이 있는데도 아래처럼 출력합니다.

```txt
On branch main
Your branch is up to date with 'origin/main'.

nothing to commit, working tree clean
```

`git status`는 인터넷에 접속하지 않고 내 컴퓨터에 기록된 `origin/main`과 비교하기 때문에, GitHub에서 새로 받아오기 전까지는 `up to date`라고 표시합니다. 이 기록을 갱신하는 명령이 1단계에서 다루는 `git fetch`입니다.

`git pull` 출력에 `Fast-forward`가 보입니다. Fast-forward란: 내 브랜치에 새 커밋이 없어서 합칠 것 없이 브랜치 이름표만 앞으로 옮기는 방식입니다. 아래 줄들 위에 `remote: Enumerating objects` 같은 진행 표시 줄이 먼저 나옵니다.

```txt
From https://github.com/<내아이디>/git-basic
   deeb9d7..220121b  main       -> origin/main
Updating deeb9d7..220121b
Fast-forward
 README.md | 2 ++
 1 file changed, 2 insertions(+)
```

`git log --oneline`이 세 줄이 되고, `cat README.md` 마지막 줄이 `추가 내용: 다른 폴더에서 수정했습니다.`입니다.

```txt
220121b (HEAD -> main, origin/main, origin/HEAD) 다른 폴더에서 README 수정
deeb9d7 hello.py에 인사말 추가
7785dc6 프로젝트 시작
```

`origin/HEAD` 표시는 버전과 설정에 따라 보이지 않을 수 있습니다.

> **참고: 1단계로 이어지는 상황**
> 이번에는 원래 폴더에 새 커밋이 없어서 Fast-forward로 끝났습니다. 양쪽에서 동시에 커밋을 만들면 Fast-forward가 불가능해 Push가 거절되고, 같은 줄을 고쳤다면 충돌이 납니다. 1단계에서 이 상황을 만들어 해결합니다.

---

## 3. 전체 명령

`<내아이디>`는 본인 GitHub 아이디로 바꿉니다. 파일 내용은 실습 1, 5, 9의 결과 코드를 따릅니다.

```bash
# 실습 1~5: 로컬 저장소
mkdir -p ~/git-practice/git-basic
cd ~/git-practice/git-basic
code README.md
code hello.py
git init
git status
git add hello.py
git status
git add .
git commit -m "프로젝트 시작"
git log --oneline
code hello.py
git diff
git add hello.py
git commit -m "hello.py에 인사말 추가"

# 실습 6: GitHub에서 README 없이 git-basic 저장소 생성

# 실습 7: 원격 등록과 첫 Push
git remote add origin https://github.com/<내아이디>/git-basic.git
git remote -v
git push -u origin main

# 실습 9: 다른 폴더에 Clone, 수정, Push
cd ~/git-practice
git clone https://github.com/<내아이디>/git-basic.git git-basic-copy
cd git-basic-copy
code README.md
git add README.md
git commit -m "다른 폴더에서 README 수정"
git push

# 실습 10: 원래 폴더에서 Pull
cd ~/git-practice/git-basic
git status
git pull
git log --oneline
```

---

## 4. 최종 확인 체크리스트

| 확인 항목 | 입력 또는 위치 | 기대 결과 |
| --- | --- | --- |
| 원래 폴더 이력 | `cd ~/git-practice/git-basic` 후 `git log --oneline` | 세 줄. 맨 위가 `다른 폴더에서 README 수정` |
| Clone 폴더 이력 | `cd ~/git-practice/git-basic-copy` 후 `git log --oneline` | 원래 폴더와 해시까지 같은 세 줄 |
| 작업 상태 | 두 폴더 각각 `git status` | `nothing to commit, working tree clean` |
| 원격 등록 | `git remote -v` | `origin  https://github.com/<내아이디>/git-basic.git` 두 줄 |
| upstream 연결 | `git status` | `Your branch is up to date with 'origin/main'.` |
| GitHub 커밋 수 | `https://github.com/<내아이디>/git-basic` | `3 Commits` |
| GitHub README | 같은 화면 아래쪽 | 마지막 줄에 `추가 내용: 다른 폴더에서 수정했습니다.` |
| 실습 폴더 목록 | `ls ~/git-practice` | `git-basic/  git-basic-copy/` |

---

## 5. 정리

- 파일 수정은 작업 폴더에서, `git add`는 Staging Area로, `git commit`은 로컬 저장소로 옮기는 단계입니다.
- `git status`의 문구(`Untracked files`, `Changes not staged for commit`, `Changes to be committed`, `working tree clean`)로 파일 상태를 판단합니다.
- 내 컴퓨터에서 시작한 저장소는 `git init` + `git remote add origin` + `git push -u origin main`으로 GitHub에 연결합니다.
- GitHub에 있는 저장소는 `git clone`으로 시작하며 `origin`과 upstream이 자동으로 설정됩니다.
- `git status`는 마지막으로 받아온 `origin/main`과 비교하므로, 다른 곳에서 Push한 커밋은 `pull`이나 `fetch` 전까지 보이지 않습니다.

---

## 6. 자주 나는 오류와 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `fatal: not a git repository (or any of the parent directories): .git` | `git init` 전이거나 저장소 폴더 밖에서 실행함 | `cd ~/git-practice/git-basic` 후 다시 실행. 폴더 안인데도 나오면 `git init` 실행 |
| `Author identity unknown` / `Please tell me who you are.` | 커밋 작성자 이름·이메일 미설정 | 0단계 실습 6의 `git config --global user.name`, `user.email` 설정 후 다시 커밋 |
| `error: src refspec main does not match any` | 커밋이 하나도 없거나, 현재 브랜치 이름이 `master` | `git log --oneline`으로 커밋 확인. `git branch --show-current`가 `master`면 `git branch -M main` 후 다시 Push |
| `error: remote origin already exists.` | `git remote add origin`을 두 번 실행함 | 주소를 고치려면 `git remote set-url origin https://github.com/<내아이디>/git-basic.git` |
| `remote: Repository not found.` | 주소의 아이디·저장소 이름 오타, 또는 실습 6을 하지 않음 | `git remote -v`로 주소 확인 후 `git remote set-url origin <바른 주소>` |
| `! [rejected]        main -> main (fetch first)` | 실습 6에서 README를 켠 채 저장소를 만들어 GitHub에 다른 커밋이 있음 | GitHub 저장소 `Settings` → 맨 아래 `Delete this repository`로 지우고, README를 끈 채 다시 만든 뒤 Push |
| `fatal: destination path 'git-basic-copy' already exists and is not an empty directory.` | 같은 이름 폴더에 Clone을 두 번 실행함 | 이미 Clone된 폴더이므로 `cd git-basic-copy`로 들어가 이어서 진행 |
| `warning: in the working copy of 'README.md', LF will be replaced by CRLF the next time Git touches it` | 파일이 LF 줄바꿈으로 저장되어 있음 | 경고이므로 그대로 진행. 0단계의 `core.autocrlf=true` 설정이 커밋 때 줄바꿈을 맞춤 |
| `git log` 뒤 `:` 또는 `(END)`가 보이고 명령을 입력할 수 없음 | 출력이 길어 화면 단위 보기 모드로 들어감 | `q` 키 |
| 커밋 메시지 없이 `git commit`을 입력해 VS Code 탭이 열림 | `-m` 옵션을 빠뜨림 | 열린 탭 첫 줄에 메시지를 쓰고 저장한 뒤 탭을 닫으면 커밋됨. 그냥 닫으면 `Aborting commit due to empty commit message.`로 취소됨 |
| 다른 폴더에서 Push했는데 원래 폴더 `git status`가 `up to date` | `git status`는 인터넷에 접속하지 않음 | 정상 동작. `git pull`로 받아옴 |

---

## 부록

### 용어 사전

| 용어 | 한 줄 정의 |
| --- | --- |
| 작업 폴더 (Working Directory) | 내가 파일을 열고 고치는 폴더 |
| Staging Area | 다음 커밋에 넣을 변경을 모아 두는 곳. `git add`로 올림 |
| 저장소 (Repository) | 파일과 변경 이력을 담은 폴더. 이력은 `.git` 폴더에 있음 |
| 커밋 (Commit) | 특정 시점의 파일 상태를 메시지와 함께 이력에 기록한 것 |
| 해시 (Hash) | 커밋마다 붙는 고유 번호. `7785dc6`처럼 앞 7자리로 줄여 씀 |
| root-commit | 부모가 없는 저장소의 첫 커밋 |
| `HEAD` | 지금 작업 중인 브랜치(또는 커밋)를 가리키는 표시 |
| 원격 저장소 (Remote) | GitHub처럼 다른 곳에 있는 저장소 |
| `origin` | 원격 저장소 주소의 기본 별칭 |
| upstream | 로컬 브랜치가 Push·Pull할 때 따라가는 원격 브랜치. `-u`로 연결 |
| `origin/main` | 마지막으로 받아온 GitHub `main`의 위치를 내 컴퓨터에 기록한 것 |
| Clone | 원격 저장소를 통째로 내려받아 로컬 저장소를 만드는 일 |
| Push | 로컬 커밋을 원격 저장소에 올리는 일 |
| Pull | 원격의 새 커밋을 내려받아 현재 브랜치에 합치는 일 |
| Fast-forward | 내 쪽에 새 커밋이 없어 브랜치 이름표만 앞으로 옮기는 합치기 방식 |
| Git Credential Manager | GitHub 로그인 정보를 Windows에 저장해 Push 때 대신 제출하는 도우미 |

### 명령어 요약

| 명령 | 용도 |
| --- | --- |
| `git init` | 현재 폴더를 Git 저장소로 만듦 |
| `git status` | 브랜치와 파일 상태 확인 |
| `git add <파일>` | 파일을 Staging Area에 올림 |
| `git add .` | 현재 폴더의 모든 변경을 올림 |
| `git commit -m "<메시지>"` | 커밋 생성 |
| `git log` | 커밋 이력 자세히 보기 |
| `git log --oneline` | 커밋 이력 한 줄씩 보기 |
| `git diff` | 아직 `add`하지 않은 수정 내용 보기 |
| `git branch --show-current` | 현재 브랜치 이름 |
| `git remote add origin <주소>` | 원격 저장소 등록 |
| `git remote -v` | 원격 저장소 주소 확인 |
| `git remote set-url origin <주소>` | 등록된 원격 주소 변경 |
| `git push -u origin main` | 첫 Push와 upstream 연결 |
| `git push` | upstream이 연결된 브랜치 Push |
| `git clone <주소> <폴더>` | 원격 저장소를 지정한 폴더 이름으로 복제 |
| `git pull` | 원격 커밋을 받아 현재 브랜치에 합침 |

### 주소 요약

| 주소 | 용도 |
| --- | --- |
| `https://github.com/new` | 새 저장소 만들기 |
| `https://github.com/<내아이디>/git-basic` | 실습 저장소 첫 화면 |
| `https://github.com/<내아이디>/git-basic.git` | Clone·remote 등록에 쓰는 저장소 주소 |
| `https://github.com/<내아이디>/git-basic/commits/main` | 커밋 목록 |

#git #github #기본명령 #배포용
