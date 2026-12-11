# Git 협업 0단계 — Git 설치와 GitHub 계정 준비

> [!warning] 이용 조건
> 본 교육자료는 수강생 개인의 학습 목적에 한하여 이용할 수 있으며, 외부 AI 서비스에 업로드하거나 동영상을 포함한 2차 콘텐츠로 제작·재배포하는 행위를 금지합니다. 예외적 이용은 출처 표기, 비상업적 사용, 강사의 사전 동의를 모두 충족하는 경우에 한하여 허용됩니다.

> **참고: 이미 설치한 경우**
> Git과 VS Code가 이미 설치되어 있고 GitHub 계정도 있다면 실습 1~3과 실습 5를 건너뜁니다. 대신 [실습 4. 설치 결과 확인](#실습-4-설치-결과-확인)의 표를 그대로 확인하고, 다른 값이 나오면 그 절의 수정 명령을 실행합니다. 예전에 기본 옵션으로 설치한 경우 기본 브랜치 이름이 `master`로 되어 있는 일이 많습니다.

| 항목 | 내용 |
| --- | --- |
| 과정 | Git 협업 (준비 단계) |
| 주제 | Git for Windows 설치 옵션, GitHub 계정, 커밋 작성자 설정 |
| 소요 시간 | 약 40분 (이미 설치한 경우 10분) |
| 선수 조건 | Windows 10 또는 11, 인터넷 연결, 가입에 쓸 이메일 주소 |
| 다음 단계 | 0-1단계 Git 기본 명령과 첫 Push |

---

## 시작 전 체크리스트

| 확인 항목 | 방법 | 기대 결과 |
| --- | --- | --- |
| Windows 버전 | `Win + R` → `winver` 입력 → `Enter` | 창에 `Windows 10` 또는 `Windows 11`이 보임 |
| 관리자 권한 | 설치 파일을 실행할 때 `이 앱이 디바이스를 변경할 수 있도록 허용하시겠어요?` 창에서 `예`를 누를 수 있음 | `예` 버튼이 눌림. 회사·학교 관리 PC라 막혀 있으면 담당자에게 설치를 요청 |
| 이메일 | 메일함에 로그인할 수 있음 | GitHub 인증 코드를 받을 수 있음 |

### 완료 후 상태

```txt
내 컴퓨터
├── VS Code              ← 터미널에서 code 명령으로 열 수 있음
├── Git for Windows      ← Git Bash, git 명령
│   └── 시스템 설정       ← 설치 화면에서 고른 값 (기본 브랜치 main, pull 동작 merge 등)
└── ~/.gitconfig         ← 내 커밋 작성자 이름과 이메일

GitHub
└── <내아이디> 계정       ← 이메일 인증 완료, 로그인 상태
```

> **주의: `<내아이디>` 표기**
> 이 문서와 다음 단계 문서의 `<내아이디>`는 본인의 GitHub 아이디로 바꿔 입력합니다. 꺾쇠(`<`, `>`)까지 지웁니다.

---

## 1. 개념

### 1-1. 설치하는 프로그램

| 이름 | 하는 일 | 이 과정에서 쓰는 곳 |
| --- | --- | --- |
| Git | 파일의 변경 이력을 기록하고 되돌리는 버전 관리 프로그램 | 모든 실습의 `git` 명령 |
| Git for Windows | Windows용 Git 설치 묶음. Git, Git Bash, 로그인 도우미(Git Credential Manager)가 함께 설치됨 | 설치 파일 |
| Git Bash | Git for Windows에 들어 있는 터미널 프로그램. Linux식 명령(`ls`, `pwd`, `mkdir -p`)을 쓸 수 있음 | 모든 명령을 입력하는 창 |
| GitHub | Git 저장소를 인터넷에 올려 두고 다른 사람과 주고받는 웹 서비스 | 원격 저장소, Pull Request |
| VS Code | 코드 편집기. Git이 메시지 입력을 요구할 때 열리는 편집기로도 씀 | 파일 수정, 충돌 해결 |

Git은 내 컴퓨터에서 동작하는 프로그램이고 GitHub는 인터넷에 있는 서비스입니다. Git만 있어도 내 컴퓨터 안에서 버전 관리를 할 수 있고, 다른 사람과 이력을 주고받을 때 GitHub가 필요합니다.

### 1-2. Git 설정이 저장되는 세 곳

`git config` 명령으로 보고 바꾸는 설정은 범위에 따라 세 곳에 나뉘어 저장됩니다.

| 범위 | 옵션 | 저장 위치 | 누가 정하는가 |
| --- | --- | --- | --- |
| 시스템 | `--system` | `C:\Program Files\Git\etc\gitconfig` | Git for Windows 설치 화면에서 고른 값 |
| 사용자 | `--global` | `C:\Users\<사용자명>\.gitconfig` | 내가 `git config --global ...`로 설정 |
| 저장소 | `--local` | 저장소 폴더 안 `.git\config` | 해당 저장소에서만 쓰는 값 (2단계에서 사용) |

같은 항목이 여러 곳에 있으면 범위가 좁은 쪽(저장소 → 사용자 → 시스템 순)이 이깁니다. 옵션 없이 `git config --get <항목>`을 실행하면 세 곳을 모두 따져 실제로 쓰이는 값 하나를 보여 줍니다.

### 1-3. 설치 화면에서 기본값을 바꾸는 두 곳

Git for Windows 설치 화면은 열 개가 넘지만, 이 과정에서는 **두 화면만** 기본값을 바꿉니다.

| 화면 | 기본값 | 이 과정에서 고르는 값 | 바꾸는 이유 |
| --- | --- | --- | --- |
| Choosing the default editor used by Git | Vim | Visual Studio Code | Vim은 입력 방식이 달라 처음 쓰면 창을 빠져나오지 못하는 일이 생김 |
| Adjusting the name of the initial branch in new repositories | Let Git decide (`master`) | Override, `main` | GitHub에서 만든 저장소는 `main`을 쓰므로 내 컴퓨터에서 만든 저장소도 이름을 맞춤 |

나머지 화면은 기본값 그대로 `Next`를 누릅니다. 그중 `git pull` 동작 화면의 기본값 `Merge`는 1단계 실습의 전제이므로 바꾸지 않습니다.

---

## 2. 실습

### 실습 1. VS Code 설치

**목표:** VS Code를 설치하고 터미널에서 `code` 명령으로 열 수 있게 합니다.

**요구사항:** Git보다 먼저 설치합니다. Git 설치 화면에서 편집기로 VS Code를 고를 때 VS Code가 설치되어 있지 않으면 `Next` 버튼이 눌리지 않습니다.

**힌트**

1. 브라우저에서 `https://code.visualstudio.com`에 접속해 `Download for Windows` 버튼을 누릅니다.
2. 내려받은 `VSCodeUserSetup-x64-<버전>.exe`를 실행합니다.
3. 사용권 계약에 동의하고 `다음`을 누릅니다.
4. `추가 작업 선택` 화면에서 `PATH에 추가(다시 시작한 후 사용 가능)`가 체크되어 있는지 확인합니다. 영어 화면에서는 `Add to PATH (requires shell restart)`입니다. 이 항목이 꺼져 있으면 터미널에서 `code` 명령을 찾지 못합니다.
5. `설치` → `마침`을 누릅니다.

**확인:** 시작 메뉴에서 `Visual Studio Code`를 검색하면 프로그램이 나오고, 실행하면 `Welcome` 탭이 열립니다. `code` 명령은 Git 설치 뒤 실습 4에서 확인합니다.

### 실습 2. Git for Windows 내려받기

**목표:** 최신 Git for Windows 설치 파일을 받습니다.

**힌트**

1. 브라우저에서 `https://git-scm.com/install/windows`에 접속합니다. 예전 주소 `https://git-scm.com/downloads/win`으로 들어가도 이 주소로 옮겨집니다.
2. `Click here to download`를 누르거나, 아래쪽 목록에서 `Git for Windows/x64 Setup`을 누릅니다.
3. 내려받은 파일 이름이 `Git-<버전>-64-bit.exe` 형태인지 확인합니다.

| 목록의 항목 | 고르는 경우 |
| --- | --- |
| `Git for Windows/x64 Setup` | 대부분의 Windows PC (Intel·AMD CPU) |
| `Git for Windows/ARM64 Setup` | ARM CPU를 쓰는 노트북 (Snapdragon 등) |

**확인:** 내려받기 폴더에 `Git-2.` 으로 시작하고 `-64-bit.exe`로 끝나는 파일이 있습니다. 2026년 12월 기준 최신 버전은 2.56.1입니다.

> **참고: winget으로 설치하기**
> 같은 페이지에 `winget install --id Git.Git -e --source winget` 명령도 안내되어 있습니다. 이 명령은 설치 화면 없이 기본값으로 설치하므로 기본 브랜치 이름이 `master`가 됩니다. winget으로 설치했다면 실습 4의 수정 명령으로 값을 맞춥니다.

### 실습 3. 설치 화면별 선택

**목표:** 설치 화면에서 이 과정에 맞는 값을 고릅니다.

**요구사항:** 아래 표의 순서대로 진행합니다. **굵게 표시한 두 화면**만 기본값을 바꾸고, 나머지는 보이는 그대로 `Next`를 누릅니다.

| 순서 | 화면 제목 | 고를 값 | 결과로 저장되는 설정 |
| --- | --- | --- | --- |
| 1 | Information (GNU General Public License) | `Next` | 없음 |
| 2 | Select Destination Location | 그대로 (`C:\Program Files\Git`) | 없음 |
| 3 | Select Components | 그대로 | 없음 |
| 4 | Select Start Menu Folder | 그대로 (`Git`) | 없음 |
| 5 | **Choosing the default editor used by Git** | 목록에서 `Use Visual Studio Code as Git's default editor` | `core.editor` = VS Code 경로 `--wait` |
| 6 | **Adjusting the name of the initial branch in new repositories** | `Override the default branch name for new repositories` 선택, 아래 칸에 `main` | `init.defaultBranch` = `main` |
| 7 | Adjusting your PATH environment | 그대로 (`Git from the command line and also from 3rd-party software`, Recommended) | PATH에 Git 추가 |
| 8 | Choosing the SSH executable | 그대로 (`Use bundled OpenSSH`) | 없음 |
| 9 | Choosing HTTPS transport backend | 그대로 (`Use the native Windows Secure Channel library`) | `http.sslBackend` = `schannel` |
| 10 | Configuring the line ending conversions | 그대로 (`Checkout Windows-style, commit Unix-style line endings`) | `core.autocrlf` = `true` |
| 11 | Configuring the terminal emulator to use with Git Bash | 그대로 (`Use MinTTY (the default terminal of MSYS2)`) | 없음 |
| 12 | Choose the default behavior of `git pull` | 그대로 (`Merge`) | `pull.rebase` = `false` |
| 13 | Choose a credential helper | 그대로 (`Git Credential Manager`) | `credential.helper` = `manager` |
| 14 | Configuring extra options | 그대로 (`Enable file system caching`만 체크) 두고 `Install` | `core.fscache` = `true` |
| 15 | Completing the Git Setup Wizard | `Launch Git Bash` 체크, `View Release Notes` 체크 해제 후 `Finish` | 없음 |

**힌트**

- 8번 SSH 화면은 PC에 따라 나오지 않습니다. 나오지 않으면 그대로 다음 화면으로 넘어갑니다.
- 14번 화면의 버튼이 `Install`이 아니라 `Next`이면 다음에 `Configuring experimental options` 화면이 나옵니다. 그 화면에서는 아무것도 체크하지 않고 `Install`을 누릅니다.
- 15번 화면의 `View Release Notes`는 기본으로 체크되어 있어 그대로 두면 브라우저에 영문 변경 내역이 열립니다. 실습에는 필요 없습니다.
- 5번 화면에서 VS Code를 골랐는데 `Next`가 회색으로 비활성화되어 있으면 VS Code가 설치되지 않은 상태입니다. 설치 창을 닫고 실습 1부터 다시 합니다.
- 6번 화면의 `Let Git decide`는 설명에 `(currently: "master")`라고 적혀 있습니다. 이 항목을 그대로 두면 내 컴퓨터에서 만든 저장소의 첫 브랜치가 `master`가 됩니다.
- 12번 화면의 선택지 이름은 설치 파일 버전에 따라 `Default (fast-forward or merge)`로 보일 수 있습니다. 첫 번째 선택지가 기본값이며 같은 설정을 저장합니다.

아래 그림은 Git 2.49.0 설치 화면입니다. 창 제목의 버전 숫자는 내려받은 파일에 따라 다르고, 화면 제목과 선택지 문구는 같습니다.

5번 화면에서 목록을 펼쳐 `Use Visual Studio Code as Git's default editor`를 고른 상태입니다. 빨간 `(WARNING!)` 문구는 이 설정이 지금 Windows 사용자에게만 적용된다는 안내이며 그대로 진행합니다.

![5번 화면에서 Visual Studio Code를 고른 상태](images/0_editor-vscode.png)

7번 화면은 가운데 `Git from the command line and also from 3rd-party software`에 점이 찍힌 상태가 기본값입니다.

![7번 화면의 PATH 기본 선택](images/0_path-environment.png)

10번 화면은 첫 번째 `Checkout Windows-style, commit Unix-style line endings`에 점이 찍힌 상태가 기본값입니다. 설명 끝의 `("core.autocrlf" is set to "true")`가 실습 4에서 확인할 값입니다.

![10번 화면의 줄바꿈 변환 기본 선택](images/0_line-endings.png)

**결과:** 마지막 화면에서 `Finish`를 누르면 Git Bash 창이 열립니다. 창 첫 줄에 `<윈도우사용자명>@<컴퓨터이름> MINGW64 ~` 형태의 표시가 보이고 그 아래에 `$`가 깜박입니다.

### 실습 4. 설치 결과 확인

**목표:** 설치 화면에서 고른 값이 실제로 저장되었는지 Git Bash에서 확인합니다.

**요구사항:** 아래 명령을 Git Bash에 한 줄씩 입력하고 결과를 표와 대조합니다.

```bash
git --version
code --version
git config --get init.defaultBranch
git config --get pull.rebase
git config --get core.autocrlf
git config --get credential.helper
git config --get core.editor
```

| 명령 | 기대 결과 | 다르게 나오면 |
| --- | --- | --- |
| `git --version` | `git version 2.` 으로 시작하는 한 줄 (뒤 숫자는 버전에 따라 다름) | `bash: git: command not found`이면 Git Bash가 아닌 다른 창에서 실행한 것. 시작 메뉴에서 `Git Bash`를 열어 다시 실행 |
| `code --version` | 첫 줄에 `1.` 으로 시작하는 버전 번호, 모두 세 줄 | 아래 오류 표의 `bash: code: command not found` 행 참고 |
| `git config --get init.defaultBranch` | `main` | `master`가 나오거나 아무것도 나오지 않으면 아래 수정 명령 1 |
| `git config --get pull.rebase` | `false` | `true`가 나오거나 아무것도 나오지 않으면 아래 수정 명령 2 |
| `git config --get core.autocrlf` | `true` | 다른 값이면 아래 수정 명령 3 |
| `git config --get credential.helper` | `manager` | 아무것도 나오지 않으면 Git for Windows를 다시 설치하면서 13번 화면에서 `Git Credential Manager` 선택 |
| `git config --get core.editor` | `"C:\Users\<사용자명>\AppData\Local\Programs\Microsoft VS Code\bin\code" --wait` 형태 | 아무것도 나오지 않으면 아래 수정 명령 4 |

설치 화면을 다시 거치지 않고 값을 맞추는 수정 명령입니다. 필요한 번호만 실행합니다.

```bash
# 수정 명령 1: 새 저장소의 첫 브랜치 이름을 main으로
git config --global init.defaultBranch main

# 수정 명령 2: 갈라진 상태에서 git pull 하면 merge
git config --global pull.rebase false

# 수정 명령 3: 줄바꿈 변환 (Windows 기본값)
git config --global core.autocrlf true

# 수정 명령 4: 메시지 입력 편집기를 VS Code로
git config --global core.editor "code --wait"
```

| 부분 | 의미 |
| --- | --- |
| `git config` | Git 설정을 보거나 바꾸는 명령 |
| `--global` | 사용자 범위(`~/.gitconfig`)에 저장. 1-2절 표 참고 |
| `--get <항목>` | 해당 항목의 실제 적용 값 한 줄을 출력. 값이 없으면 아무것도 출력하지 않음 |
| `init.defaultBranch` | `git init`으로 새 저장소를 만들 때 첫 브랜치 이름 |
| `pull.rebase` | `false`면 `git pull`이 merge로 합침, `true`면 rebase로 합침 |
| `core.autocrlf` | `true`면 커밋할 때 Windows 줄바꿈(CRLF)을 LF로, 파일을 꺼낼 때 LF를 CRLF로 바꿈 |
| `core.editor` | 커밋 메시지 등을 입력받을 때 Git이 여는 편집기. `--wait`는 VS Code 탭을 닫을 때까지 Git이 기다리게 함 |

**확인:** 7개 명령의 결과가 모두 표의 기대 결과와 같습니다.

### 실습 5. GitHub 계정 만들기

**목표:** GitHub 계정을 만들고 이메일 인증까지 마칩니다.

**요구사항**

| 항목 | 정하는 기준 |
| --- | --- |
| Email | 자주 확인하는 이메일. 인증 코드가 이 주소로 옴 |
| Password | GitHub 화면의 조건(길이, 숫자·소문자 포함)을 만족하는 비밀번호 |
| Username | 영문 소문자·숫자·하이픈(`-`)으로 된 아이디. 저장소 주소 `https://github.com/<내아이디>/...`에 그대로 들어감 |

**힌트**

1. 브라우저에서 `https://github.com/signup`에 접속합니다.
2. 이메일, 비밀번호, 아이디(Username), 국가(Your Country/Region)를 입력하고 `Create account`(또는 `Continue`)를 누릅니다. 아이디를 입력하면 바로 아래에 사용 가능 여부가 표시됩니다.
3. 사람인지 확인하는 퍼즐이 나오면 화면 안내대로 풉니다.
4. 가입한 이메일로 온 인증 코드(launch code)를 입력합니다.
5. 로그인 화면이 나오면 방금 만든 아이디와 비밀번호로 로그인합니다.

가입 화면 순서와 문구는 GitHub가 자주 바꿉니다. 위 순서와 조금 달라도 입력하는 항목(이메일, 비밀번호, 아이디, 인증 코드)은 같습니다.

**확인**

| 위치 | 기대 결과 |
| --- | --- |
| `https://github.com` 오른쪽 위 | 프로필 사진(처음에는 기본 무늬 그림)이 보임 |
| 프로필 사진 → `Settings` → 왼쪽 `Emails` | 가입 이메일 옆에 `Primary` 표시, `Unverified` 표시가 없음 |
| 브라우저 주소창에 `https://github.com/<내아이디>` | 내 프로필 페이지가 열림 |

> **주의: 아이디와 이메일을 적어 둔다**
> 아이디는 저장소 주소에, 가입 이메일은 다음 실습의 커밋 작성자 이메일에 씁니다. GitHub 비밀번호는 Git Bash에 입력하지 않습니다. 첫 Push 때 브라우저 로그인 창으로 승인하며, 0-1단계에서 다룹니다.

### 실습 6. 커밋 작성자 정보 등록

**목표:** 커밋에 기록될 이름과 이메일을 사용자 범위에 등록합니다.

**요구사항:** 이름은 본인 이름, 이메일은 실습 5의 GitHub 가입 이메일을 씁니다.

**결과 코드**

```bash
git config --global user.name "홍길동"
git config --global user.email "gildong@example.com"
git config --global --list
```

| 부분 | 의미 |
| --- | --- |
| `user.name` | 커밋에 기록되는 작성자 이름. GitHub 아이디와 같지 않아도 됨 |
| `user.email` | 커밋에 기록되는 작성자 이메일. GitHub 계정 이메일과 같아야 GitHub 화면에서 커밋이 내 프로필과 연결됨 |
| `--list` | 해당 범위의 설정을 모두 출력 |

`user.name`과 `user.email`은 로그인 정보와 관계가 없습니다. GitHub에 올릴 권한은 0-1단계의 브라우저 로그인으로 확인하고, 이 두 값은 커밋 이력에 누가 만들었는지 적는 데만 씁니다.

**확인:** `git config --global --list` 출력에 아래 두 줄이 있습니다. 실습 4에서 수정 명령을 실행했다면 그 항목도 함께 보입니다.

```txt
user.name=홍길동
user.email=gildong@example.com
```

### 실습 7. Git Bash 기본 조작

**목표:** 다음 단계부터 쓰는 폴더 이동 명령과 복사·붙여넣기 방법을 익힙니다.

**요구사항:** 홈 폴더 아래 `git-practice` 폴더를 만들고 그 안으로 이동합니다. 이 폴더는 0-1단계부터 3단계까지 계속 씁니다.

**결과 코드**

```bash
pwd
mkdir -p ~/git-practice
cd ~/git-practice
pwd
ls -a
cd ~
```

| 명령 | 의미 |
| --- | --- |
| `pwd` | 현재 위치한 폴더 경로 출력 (print working directory) |
| `~` | 홈 폴더. Windows의 `C:\Users\<사용자명>`과 같은 곳 |
| `mkdir -p <폴더>` | 폴더 생성. `-p`는 이미 있으면 오류 없이 넘어가고, 중간 폴더가 없으면 함께 만듦 |
| `cd <폴더>` | 해당 폴더로 이동. `cd ~`는 홈 폴더로 이동 |
| `ls -a` | 현재 폴더의 파일 목록. `-a`는 이름이 `.`으로 시작하는 숨김 항목까지 표시 |

Git Bash는 Windows 경로를 `/c/Users/...` 형태로 표시합니다. 드라이브 문자 `C:`가 `/c`로 바뀌고 `\` 대신 `/`를 씁니다.

| Windows 탐색기 | Git Bash |
| --- | --- |
| `C:\Users\gildong` | `/c/Users/gildong` 또는 `~` |
| `C:\Users\gildong\git-practice` | `/c/Users/gildong/git-practice` 또는 `~/git-practice` |

Git Bash 창에서는 `Ctrl + C`, `Ctrl + V`가 일반 프로그램과 다르게 동작합니다. `Ctrl + C`는 실행 중인 명령을 멈추는 키입니다.

| 하려는 일 | Git Bash에서 |
| --- | --- |
| 복사 | 마우스로 글자를 드래그하면 바로 복사됨 |
| 붙여넣기 | `Shift + Insert`, 또는 마우스 오른쪽 클릭 → `Paste` |
| 이전에 입력한 명령 다시 불러오기 | 위쪽 화살표 키 |
| 실행 중인 명령 멈추기 | `Ctrl + C` |

**확인:** 두 번째 `pwd`의 출력이 `/c/Users/<사용자명>/git-practice`이고, `ls -a`의 출력이 `./  ../` 두 개뿐입니다. Git Bash의 `ls`는 폴더 이름 뒤에 `/`를 붙여 보여 줍니다.

---

## 3. 전체 명령

설치 화면 선택은 실습 3의 표를 따르고, 설치 뒤 Git Bash에서 실행하는 명령은 다음과 같습니다.

```bash
# 설치 결과 확인
git --version
code --version
git config --get init.defaultBranch
git config --get pull.rebase
git config --get core.autocrlf
git config --get credential.helper
git config --get core.editor

# 값이 다를 때만 해당 줄 실행
git config --global init.defaultBranch main
git config --global pull.rebase false
git config --global core.autocrlf true
git config --global core.editor "code --wait"

# 커밋 작성자 등록
git config --global user.name "홍길동"
git config --global user.email "gildong@example.com"
git config --global --list

# 실습 폴더 준비
mkdir -p ~/git-practice
cd ~/git-practice
pwd
```

---

## 4. 최종 확인 체크리스트

모두 Git Bash 또는 브라우저에서 확인합니다.

| 확인 항목 | 입력 또는 위치 | 기대 결과 |
| --- | --- | --- |
| Git 설치 | `git --version` | `git version 2.` 으로 시작 |
| VS Code 명령 | `code --version` | 버전 번호가 세 줄 |
| 기본 브랜치 | `git config --get init.defaultBranch` | `main` |
| pull 동작 | `git config --get pull.rebase` | `false` |
| 로그인 도우미 | `git config --get credential.helper` | `manager` |
| 커밋 작성자 이름 | `git config --global user.name` | 본인 이름 |
| 커밋 작성자 이메일 | `git config --global user.email` | GitHub 가입 이메일 |
| 실습 폴더 | `ls -d ~/git-practice` | `/c/Users/<사용자명>/git-practice/` |
| GitHub 로그인 | 브라우저 `https://github.com` | 오른쪽 위에 프로필 사진 |
| GitHub 이메일 인증 | `Settings` → `Emails` | 가입 이메일에 `Unverified` 표시 없음 |

---

## 5. 정리

- Git은 내 컴퓨터의 버전 관리 프로그램이고, GitHub는 저장소를 인터넷에 두고 주고받는 서비스입니다.
- Git 설정은 시스템·사용자·저장소 세 범위에 저장되고, 범위가 좁은 쪽이 우선합니다.
- 설치 화면에서는 편집기(VS Code)와 첫 브랜치 이름(`main`) 두 곳만 바꿉니다. `git pull` 동작은 기본값 `Merge`(`pull.rebase=false`)를 유지합니다.
- `user.name`, `user.email`은 커밋 기록에 남는 작성자 정보이고 로그인과는 관계가 없습니다.
- Git Bash는 `~`(홈 폴더)와 `/c/...` 경로를 쓰고, 붙여넣기는 `Shift + Insert`입니다.

---

## 6. 자주 나는 오류와 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| 편집기 화면에서 VS Code를 골랐는데 `Next`가 눌리지 않음 | VS Code가 설치되지 않았음 | Git 설치 창을 닫고 VS Code를 먼저 설치한 뒤 Git 설치를 처음부터 다시 실행 |
| `bash: git: command not found` | 명령 프롬프트·PowerShell 등 다른 창에서 입력했거나, 설치 직후 이미 열려 있던 창을 씀 | 시작 메뉴에서 `Git Bash`를 새로 열어 실행 |
| `bash: code: command not found` | VS Code 설치 때 `PATH에 추가`가 꺼져 있었거나, VS Code 설치 전에 연 Git Bash 창을 씀 | Git Bash 창을 모두 닫고 새로 열어 다시 확인. 그래도 안 되면 VS Code에서 `Ctrl + Shift + P` → `Shell Command: Install 'code' command in PATH` 실행, 또는 `PATH에 추가`를 켜고 VS Code 재설치 |
| `git config --get init.defaultBranch`가 `master` | 6번 화면에서 `Let Git decide`를 그대로 둠 | `git config --global init.defaultBranch main` |
| `git config --get pull.rebase`가 `false`가 아니거나 아무것도 출력하지 않음 | 12번 화면에서 `Merge` 외의 값을 고름 | `git config --global pull.rebase false` |
| 커밋할 때 Vim 화면이 열려 빠져나올 수 없음 | 5번 화면에서 편집기를 Vim 그대로 둠 | `Esc` 키 → `:q!` 입력 → `Enter`로 빠져나온 뒤 `git config --global core.editor "code --wait"` |
| GitHub 가입 화면에서 아이디 칸 아래에 사용할 수 없다는 빨간 문구 | 다른 사람이 이미 쓰는 아이디 | 숫자나 하이픈을 붙여 다른 아이디 입력 |
| 인증 코드 메일이 오지 않음 | 스팸함으로 분류되었거나 이메일 주소 오타 | 스팸함 확인. 없으면 인증 코드 입력 화면의 재전송 링크를 누름 |
| `ls -a ~/git-practice` 결과가 `No such file or directory` | `mkdir -p ~/git-practice`를 실행하지 않았거나 철자가 다름 | `mkdir -p ~/git-practice` 다시 실행 |

---

## 부록

### 용어 사전

| 용어 | 한 줄 정의 |
| --- | --- |
| 버전 관리 | 파일이 바뀐 이력을 기록해 두고 필요할 때 예전 상태를 다시 불러오는 일 |
| Git | 내 컴퓨터에서 동작하는 버전 관리 프로그램 |
| GitHub | Git 저장소를 인터넷에 올려 두고 공유·협업하는 웹 서비스 |
| Git Bash | Git for Windows에 포함된 터미널. Linux식 명령을 쓸 수 있음 |
| 저장소 (Repository) | 파일과 그 파일의 변경 이력을 담은 폴더 |
| 브랜치 (Branch) | 커밋을 가리키는 이름표. 첫 브랜치 이름은 `init.defaultBranch`로 정함 |
| `main` | GitHub가 새 저장소에 쓰는 기본 브랜치 이름 |
| PATH | 명령 이름만 입력해도 프로그램을 찾을 수 있게 운영체제가 살펴보는 폴더 목록 |
| CRLF / LF | 줄바꿈 문자. Windows는 CRLF, macOS·Linux는 LF를 씀 |
| Git Credential Manager | GitHub 로그인 정보를 Windows에 안전하게 저장해 Push 때 대신 제출하는 도우미 |
| `~` | 홈 폴더를 뜻하는 기호. `C:\Users\<사용자명>` |

### 명령어 요약

| 명령 | 용도 |
| --- | --- |
| `git --version` | 설치된 Git 버전 확인 |
| `code --version` | VS Code 명령 등록 확인 |
| `git config --get <항목>` | 실제 적용되는 설정값 확인 |
| `git config --global <항목> <값>` | 사용자 범위에 설정 저장 |
| `git config --global --list` | 사용자 범위 설정 전체 보기 |
| `git config --system --list` | 설치 화면에서 저장된 시스템 설정 전체 보기 |
| `pwd` | 현재 폴더 경로 |
| `mkdir -p <폴더>` | 폴더 생성 |
| `cd <폴더>` | 폴더 이동 |
| `ls -a` | 숨김 항목까지 파일 목록 보기 |

### 주소 요약

| 주소 | 용도 |
| --- | --- |
| `https://code.visualstudio.com` | VS Code 내려받기 |
| `https://git-scm.com/install/windows` | Git for Windows 내려받기 |
| `https://github.com/signup` | GitHub 가입 |
| `https://github.com/settings/emails` | GitHub 계정 이메일 확인 |
| `https://github.com/<내아이디>` | 내 프로필 페이지 |

#git #github #설치 #배포용
