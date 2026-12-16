# uv 설치와 활용 실습

> [!warning] 이용 조건
> 본 교육자료는 수강생 개인의 학습 목적에 한하여 이용할 수 있으며, 외부 AI 서비스에 업로드하거나 동영상을 포함한 2차 콘텐츠로 제작·재배포하는 행위를 금지합니다. 예외적 이용은 출처 표기, 비상업적 사용, 강사의 사전 동의를 모두 충족하는 경우에 한하여 허용됩니다.

| 항목 | 내용 |
| --- | --- |
| 과정 | 백엔드 개발 — 파이썬 개발 환경 |
| 주제 | uv 설치, 프로젝트 만들기, 패키지 추가, `uv run` 실행, 가상환경 켜기, `uv sync`로 되살리기, `uv export`로 배포용 패키지 목록 만들기 |
| 준비 시점 | 「0. LLM API 실습 환경 구성」 전까지 |
| 선수 조건 | VS Code가 설치돼 있고 PowerShell을 열 수 있다 |
| 실습 개수 | 7개 (2절) |

---

## 시작 전 체크리스트

> **참고:** 이 문서에서 `<작업 폴더>`는 강사가 안내한 각자의 작업 폴더 경로를 뜻한다. 작업 폴더는 기수마다 다르므로 문서에는 적지 않는다. 명령을 입력할 때 `<작업 폴더>`를 실제 경로로 바꿔 쓴다.

- [ ] 시작 메뉴에서 `PowerShell`을 검색해 열 수 있다
- [ ] 탐색기에서 `<작업 폴더>`가 있는 위치를 안다
- [ ] VS Code에 Python 확장이 설치돼 있다. VS Code 왼쪽 **Extensions**(`Ctrl+Shift+X`)에서 `Python`을 검색했을 때 **Uninstall** 버튼이 보이면 설치된 상태다

완료 후 폴더 구조는 다음과 같다.

```
<작업 폴더>\
└── uv-start\
    ├── .venv\              <- 실습 3에서 자동으로 생긴다 (가상환경)
    ├── .python-version     <- 실습 2에서 만든다 (파이썬 버전 고정)
    ├── hello.py            <- 실습 4에서 만든다
    ├── pyproject.toml      <- 실습 2에서 만든다 (필요한 패키지 목록)
    ├── requirements.txt    <- 실습 7에서 만든다 (배포 서비스용 목록)
    └── uv.lock             <- 실습 3에서 자동으로 생긴다 (설치된 정확한 버전)
```

`uv-start`는 uv를 익히는 연습 폴더다. 여기서 쓰는 명령(`uv add`, `uv run`, `uv sync`, `uv export`)은 이후 실습 폴더와 배포에서 그대로 쓴다.

---

## 1. uv 개요

uv란: 파이썬 설치, 가상환경 만들기, 패키지 설치와 기록을 한 도구로 하는 **파이썬 프로젝트 관리 도구**다.

| 하는 일 | venv + pip 방식 | uv |
| --- | --- | --- |
| 파이썬 설치 | 공식 사이트에서 설치 프로그램을 받는다 | 필요한 버전을 uv가 내려받는다 |
| 가상환경 만들기 | `python -m venv .venv` | 가상환경이 없으면 `uv add`, `uv sync`, `uv run`이 만든다 |
| 가상환경 켜기 | `.venv\Scripts\Activate.ps1` | `uv run`을 쓰면 켜지 않아도 된다 |
| 패키지 설치 | `pip install 패키지` | `uv add 패키지` |
| 설치 목록 기록 | `pip freeze > requirements.txt` (직접 실행) | `uv add`가 `pyproject.toml`과 `uv.lock`에 자동으로 기록한다 |
| 같은 환경 다시 만들기 | `pip install -r requirements.txt` | `uv sync` |

가상환경이란: 프로젝트 폴더 안에 파이썬과 패키지를 따로 담아두는 폴더(`.venv`)다. 프로젝트마다 필요한 패키지 버전이 달라서, 컴퓨터 한 곳에 모두 설치하면 버전이 서로 충돌한다.

**uv가 관리하는 파일**

| 파일 / 폴더 | 무엇인가 | git에 올리나 |
| --- | --- | --- |
| `pyproject.toml` | **내가 요구한 것.** 프로젝트 이름, 파이썬 하한 버전, 필요한 패키지 목록 | 올린다 |
| `uv.lock` | **실제로 설치된 것.** 패키지의 정확한 버전과 검증값 | 올린다 |
| `.python-version` | 이 폴더에서 쓸 파이썬 버전 | 올린다 |
| `.venv\` | 설치된 파일 덩어리. 수백 MB가 될 수 있다 | 올리지 않는다 |

**`uv.lock`이 생기는 시점**

| 명령 | `uv.lock` |
| --- | --- |
| `uv init` | 생기지 않는다 (`pyproject.toml`만 생긴다) |
| `uv add`, `uv run`, `uv sync`, `uv export`, `uv tree` | 없으면 만들고, 있으면 `pyproject.toml`과 맞는지 확인해 고친다 |
| `uv python pin` | 생기지 않는다 |

---

## 2. 실습

명령은 모두 PowerShell에서 입력한다. VS Code의 터미널(**Terminal → New Terminal**)도 PowerShell이다.

### 실습 1. uv 설치

**목표:** 어느 터미널에서든 `uv --version`이 버전을 보여주게 한다.

**요구사항**

- 이미 설치돼 있는지 먼저 확인한다
- 없으면 세 가지 설치 방법 중 하나로 설치한다
- 설치한 뒤 **새 PowerShell 창**에서 확인한다

**힌트**

- 설치 프로그램이 PATH에 uv를 등록해도, 이미 열려 있던 창은 설치 전의 PATH를 그대로 들고 있다
- PATH란: 터미널이 명령어 실행 파일을 찾는 폴더 목록이다

**결과 코드**

설치 여부 확인:

```powershell
uv --version
```

아래 메시지가 나오면 설치되지 않은 상태다.

```
uv : 'uv' 용어가 cmdlet, 함수, 스크립트 파일 또는 실행할 수 있는 프로그램 이름으로 인식되지 않습니다.
```

설치 — 셋 중 되는 것 하나만 실행한다.

```powershell
pip install uv
```

```powershell
winget install --id=astral-sh.uv -e
```

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

| 방법 | 언제 쓰나 |
| --- | --- |
| `pip install uv` | Python이 이미 설치돼 있다. 가장 간단하다 |
| `winget install --id=astral-sh.uv -e` | Windows 기본 제공 패키지 관리자로 설치한다. Python이 없어도 된다. `--id`는 설치할 프로그램 이름, `-e`는 이름이 정확히 같은 것만 고르라는 뜻이다 |
| 설치 스크립트 | 위 둘이 막힐 때 쓴다. Python이 없어도 된다. `irm`은 주소의 스크립트를 내려받고, `iex`는 받은 스크립트를 실행한다 |

PowerShell 창을 닫고 새로 연 뒤 다시 확인한다.

```powershell
uv --version
```

**확인:** 새 창에서 `uv --version`을 실행하면 아래처럼 버전이 한 줄 나온다. 숫자는 달라도 된다.

```
uv 0.13.14 (4cfccfead 2026-12-10 x86_64-pc-windows-msvc)
```

---

### 실습 2. 실습 폴더와 프로젝트 만들기

**목표:** `<작업 폴더>\uv-start` 폴더를 uv 프로젝트로 만들고 파이썬 버전을 3.12로 고정한다.

**요구사항**

- `<작업 폴더>` 아래에 `uv-start` 폴더를 만들고 이동한다
- `pyproject.toml`만 만든다 (예제 파일, git 저장소는 만들지 않는다)
- 파이썬 하한 버전을 3.12로 적고, 이 폴더에서 쓸 버전을 3.12로 고정한다

**힌트**

| 명령 부분 | 뜻 |
| --- | --- |
| `uv init` | 이 폴더를 uv 프로젝트로 만든다. `pyproject.toml`을 만든다 |
| `--bare` | `pyproject.toml`만 만든다. 빼면 `README.md`, 예제 파일, git 저장소까지 만든다 |
| `--python 3.12` | `pyproject.toml`의 `requires-python`(필요한 최소 버전)을 `>=3.12`로 적는다 |
| `uv python pin 3.12` | `.python-version` 파일을 만들어 이 폴더에서 쓸 파이썬을 3.12로 고정한다 |

> **주의:** `--python 3.12`를 빼면 PC에 설치된 파이썬 버전(예: 3.15)이 하한선으로 적힌다. 그러면 `uv python pin 3.12`가 `incompatible` 오류로 실패한다.

**결과 코드**

```powershell
cd <작업 폴더>
mkdir uv-start
cd uv-start
uv init --bare --python 3.12
uv python pin 3.12
```

출력:

```
Initialized project `uv-start`
Pinned `.python-version` to `3.12`
```

`pyproject.toml` 내용 (`type pyproject.toml`로 본다):

```toml
[project]
name = "uv-start"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = []
```

| 줄 | 뜻 |
| --- | --- |
| `name` | 프로젝트 이름. 폴더 이름에서 따왔다 |
| `requires-python` | **하한선.** "3.12 이상이면 된다" |
| `dependencies` | 필요한 패키지 목록. 아직 비어 있다 |

**확인:** `dir`을 실행하면 `.python-version`과 `pyproject.toml` 두 개가 보이고 `.venv`는 없다. 아직 아무것도 설치하지 않았기 때문이다.

---

### 실습 3. 패키지 추가하기

**목표:** `uv add` 한 번으로 가상환경이 만들어지고 패키지가 기록되는 것을 확인한다.

**요구사항**

- `uv-start` 폴더에서 `pandas`를 추가한다
- `pyproject.toml`의 `dependencies`에 `pandas`가 적혔는지 본다

**힌트**

- `uv add`란: 패키지를 설치하면서 `pyproject.toml`에 이름을 적고, 설치된 정확한 버전을 `uv.lock`에 기록하는 명령이다
- 가상환경이 없으면 먼저 만든다

**결과 코드**

```powershell
uv add pandas
```

출력 (버전 숫자는 다를 수 있다):

```
Using CPython 3.12.14
Creating virtual environment at: .venv
Resolved 5 packages in 129ms
Installed 4 packages in 1.56s
 + numpy==2.5.5
 + pandas==3.1.2
 + python-dateutil==4.0.0
 + tzdata==2026.6
```

| 출력 줄 | 뜻 |
| --- | --- |
| `Using CPython 3.12.14` | `.python-version`에 맞는 파이썬을 골랐다. PC에 3.12가 없으면 이 줄 앞에 `Downloading cpython-3.12...`가 나오고 uv가 내려받는다 |
| `Creating virtual environment at: .venv` | 가상환경 `.venv`를 만들었다 |
| `Resolved 5 packages` | 요청한 `pandas`와 그것이 필요로 하는 패키지까지 버전을 계산했다 |
| `Installed 4 packages` | `.venv`에 설치했다. `+`로 시작하는 줄이 설치된 패키지다 |

`pyproject.toml`의 `dependencies`가 바뀌었다.

```toml
dependencies = [
    "pandas>=3.1.2",
]
```

**확인:** `dir`을 실행하면 `.venv`, `.python-version`, `pyproject.toml`, `uv.lock` 네 개가 보인다. `uv pip list`를 실행하면 `numpy`, `pandas`, `python-dateutil`, `tzdata` 네 줄이 나온다.

> **주의:** uv가 만든 `.venv`에는 `pip`가 들어 있지 않다. `python -m pip install ...`을 하면 `No module named pip`이 나오는데 고장이 아니다. 패키지는 `uv add`로 추가하고, 지울 때는 `uv remove 패키지`를 쓴다.

---

### 실습 4. `uv run`으로 파일 실행하기

**목표:** 가상환경을 켜지 않고 `.venv`의 파이썬으로 파일을 실행한다.

**요구사항**

- `uv-start` 폴더에 `hello.py`를 만든다
- 파이썬 버전과 `pandas`로 만든 표, 평균 점수를 출력한다
- `uv run`으로 실행한다

**힌트**

- `uv run`이란: 가상환경을 켜지 않고도 **그 명령 하나만** `.venv`의 파이썬으로 실행하는 명령이다
- 파일은 VS Code로 `uv-start` 폴더를 연 뒤(**File → Open Folder...**) 탐색기에서 **New File...** 로 만든다

**결과 코드**

`<작업 폴더>\uv-start\hello.py`

```python
import sys

import pandas as pd

print("파이썬 버전:", sys.version.split()[0])

scores = pd.DataFrame({"이름": ["민지", "현우", "서연"], "점수": [90, 85, 77]})
print(scores)
print("평균:", scores["점수"].mean())
```

```powershell
uv run python hello.py
```

| 줄 | 의미 |
| --- | --- |
| `sys.version.split()[0]` | 지금 실행 중인 파이썬 버전 문자열에서 버전 숫자만 꺼낸다 |
| `pd.DataFrame({...})` | 이름과 점수로 표를 만든다 |
| `scores["점수"].mean()` | 점수 열의 평균을 구한다 |

**확인:** 출력이 아래와 같다. 첫 줄이 `3.12.x`이면 `.venv`의 파이썬으로 실행된 것이다.

```
파이썬 버전: 3.12.14
   이름  점수
0  민지  90
1  현우  85
2  서연  77
평균: 84.0
```

같은 폴더에서 `python hello.py`(`uv run` 없이)를 실행하면 PC에 설치된 파이썬으로 실행된다. 그 파이썬에 `pandas`가 없으면 `ModuleNotFoundError: No module named 'pandas'`가 난다. `uv run`이 하는 일이 이 차이다.

---

### 실습 5. 가상환경을 켜서 실행하기

**목표:** `uv run` 없이 `python` 명령이 `.venv`의 파이썬을 쓰게 하고, 경로로 확인한다.

**요구사항**

- `.venv`를 활성화한다
- 지금 쓰이는 `python`의 경로를 확인한다
- `python hello.py`로 실행한 뒤 가상환경을 끈다

**힌트**

- 활성화란: 지금 열린 터미널의 `python`이 가상환경 안의 것을 쓰도록 바꾸는 일이다. 터미널 창을 닫으면 풀린다
- `(Get-Command python).Source`는 지금 `python`이라고 입력했을 때 실행되는 파일의 경로를 보여준다

**결과 코드**

```powershell
.venv\Scripts\Activate.ps1
(Get-Command python).Source
python hello.py
deactivate
```

활성화 명령에서 `이 시스템에서 스크립트를 실행할 수 없으므로 ...`가 나오면, 내 계정에서 스크립트 실행을 한 번 허용한 뒤 활성화를 다시 실행한다. 확인 질문이 나오면 `Y`를 입력한다.

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

| 명령 부분 | 뜻 |
| --- | --- |
| `-ExecutionPolicy RemoteSigned` | 내 컴퓨터에서 만든 스크립트는 실행하고, 인터넷에서 받은 스크립트는 서명이 있을 때만 실행한다 |
| `-Scope CurrentUser` | 지금 로그인한 계정에만 적용한다. 관리자 권한이 필요 없고, 한 번 설정하면 유지된다 |

**확인**

| 단계 | 기대 결과 |
| --- | --- |
| 활성화 직후 | 프롬프트 앞에 `(.venv)`가 붙는다 |
| `(Get-Command python).Source` | `<작업 폴더>\uv-start\.venv\Scripts\python.exe` |
| `python hello.py` | 실습 4와 같은 출력. 첫 줄이 `파이썬 버전: 3.12.x` |
| `deactivate` 후 | 프롬프트 앞의 `(.venv)`가 사라진다 |

---

### 실습 6. 가상환경 지우고 되살리기

**목표:** `.venv`가 없어져도 `pyproject.toml`과 `uv.lock`으로 같은 환경을 다시 만들 수 있음을 확인한다.

**요구사항**

- `.venv` 폴더를 통째로 지운다
- `uv sync`로 다시 만든다
- `hello.py`가 그대로 실행되는지 본다

**힌트**

- `uv sync`란: `uv.lock`에 적힌 버전 그대로 `.venv`를 만들어 채우는 명령이다
- 다른 PC에서 같은 환경을 만들 때, 환경이 꼬였을 때 쓰는 방법과 같다

**결과 코드**

```powershell
Remove-Item -Recurse -Force .venv
uv sync
uv run python hello.py
```

| 명령 부분 | 뜻 |
| --- | --- |
| `Remove-Item` | 파일이나 폴더를 지운다 |
| `-Recurse` | 폴더 안의 내용까지 모두 지운다 |
| `-Force` | 숨김 파일까지 확인 질문 없이 지운다 |

`uv sync` 출력:

```
Using CPython 3.12.14
Creating virtual environment at: .venv
Resolved 5 packages in 1ms
Installed 4 packages in 1.59s
 + numpy==2.5.5
 + pandas==3.1.2
 + python-dateutil==4.0.0
 + tzdata==2026.6
```

**확인:** `uv sync` 출력의 `+` 줄이 실습 3과 같은 이름·같은 버전이다. 이어서 `uv run python hello.py`가 실습 4와 같은 결과를 출력한다.

---

### 실습 7. 배포 서비스용 `requirements.txt` 만들기

**목표:** `uv.lock`의 내용을 배포 서비스가 읽는 `requirements.txt` 형식으로 내보낸다.

**요구사항**

- 검증값(hash) 없이 `패키지==버전` 형식으로 만든다
- 결과를 `requirements.txt` 파일로 저장한다

**힌트**

- Streamlit Community Cloud, Render 같은 배포 서비스는 `uv.lock`을 읽지 못하고 `requirements.txt`를 읽는다
- `uv export`란: `uv.lock`을 다른 형식으로 내보내는 명령이다. 기본 형식이 `requirements.txt`다

**결과 코드**

```powershell
uv export --no-hashes --no-dev -o requirements.txt
```

| 명령 부분 | 뜻 |
| --- | --- |
| `--no-hashes` | 패키지마다 붙는 검증값을 빼고 `패키지==버전`만 적는다 |
| `--no-dev` | 개발할 때만 쓰는 패키지는 뺀다 |
| `-o requirements.txt` | 결과를 이 파일에 저장한다. 같은 내용이 화면에도 출력된다 |

`requirements.txt` 내용:

```
# This file was autogenerated by uv via the following command:
#    uv export --no-hashes --no-dev -o requirements.txt
numpy==2.5.5
    # via pandas
pandas==3.1.2
    # via uv-start
python-dateutil==4.0.0
    # via pandas
tzdata==2026.6
    # via
    #   pandas
    #   python-dateutil
```

`# via`로 시작하는 줄은 그 패키지가 왜 들어갔는지 알려주는 주석이다. 예를 들어 `numpy`는 `pandas`가 필요로 해서 들어갔다.

**확인:** `type requirements.txt`를 실행하면 `numpy==`, `pandas==`, `python-dateutil==`, `tzdata==` 네 줄이 보인다. `uv add`로 패키지를 바꿀 때마다 이 명령을 다시 실행해 파일을 맞춘다.

---

## 3. VS Code에서 가상환경 고르기

VS Code의 실행 버튼과 노트북은 직접 고른 가상환경의 파이썬을 쓴다.

1. **File → Open Folder...** 로 `<작업 폴더>\uv-start`를 연다
2. `Ctrl+Shift+P` → **Python: Select Interpreter** → 목록에서 `.venv`가 들어간 항목을 고른다
3. VS Code 오른쪽 아래 상태 표시줄의 파이썬 버전 옆에 `.venv`가 보이면 고른 것이다

목록에 `.venv`가 없으면 **Enter interpreter path...** → **Find...** 로 `<작업 폴더>\uv-start\.venv\Scripts\python.exe`를 직접 고른다.

> **참고:** 노트북 커널로 쓰려면 `ipykernel` 패키지가 필요하다. 셀 실행 시 `requires the ipykernel package` 창이 뜨면 `uv add ipykernel`을 실행한다. 이후 과정의 실습 폴더에는 이미 들어 있다.

---

## 4. 전체 완성 코드

실습 7까지 마친 `<작업 폴더>\uv-start`의 파일이다. 버전 숫자는 설치 시점에 따라 다르다.

`.python-version`

```
3.12
```

`pyproject.toml`

```toml
[project]
name = "uv-start"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = [
    "pandas>=3.1.2",
]
```

`hello.py`

```python
import sys

import pandas as pd

print("파이썬 버전:", sys.version.split()[0])

scores = pd.DataFrame({"이름": ["민지", "현우", "서연"], "점수": [90, 85, 77]})
print(scores)
print("평균:", scores["점수"].mean())
```

실습에서 입력한 명령 전체:

```powershell
cd <작업 폴더>
mkdir uv-start
cd uv-start
uv init --bare --python 3.12
uv python pin 3.12
uv add pandas
uv run python hello.py
.venv\Scripts\Activate.ps1
(Get-Command python).Source
python hello.py
deactivate
Remove-Item -Recurse -Force .venv
uv sync
uv run python hello.py
uv export --no-hashes --no-dev -o requirements.txt
```

---

## 5. 최종 확인 체크리스트

| 확인 항목 | 어디서 / 무엇을 실행 | 기대 결과 |
| --- | --- | --- |
| uv 설치 | 새 PowerShell 창에서 `uv --version` | `uv 0.x.x (...)` 한 줄 |
| 프로젝트 파일 | `<작업 폴더>\uv-start`에서 `dir` | `.venv`, `.python-version`, `hello.py`, `pyproject.toml`, `requirements.txt`, `uv.lock` |
| 파이썬 버전 고정 | 같은 폴더에서 `type .python-version` | `3.12` |
| 패키지 기록 | 같은 폴더에서 `type pyproject.toml` | `dependencies`에 `"pandas>=..."` |
| 설치된 패키지 | 같은 폴더에서 `uv pip list` | `numpy`, `pandas`, `python-dateutil`, `tzdata` |
| 실행 | 같은 폴더에서 `uv run python hello.py` | 첫 줄 `파이썬 버전: 3.12.x`, 마지막 줄 `평균: 84.0` |
| 배포용 목록 | 같은 폴더에서 `type requirements.txt` | `pandas==` 줄이 있다 |
| VS Code | `uv-start`를 연 VS Code 오른쪽 아래 상태 표시줄 | 파이썬 버전 옆에 `.venv`가 보인다 |

---

## 6. 정리

| 하려는 일 | 명령 |
| --- | --- |
| 프로젝트 만들기 | `uv init --bare --python 3.12` |
| 파이썬 버전 고정 | `uv python pin 3.12` |
| 패키지 추가 / 제거 | `uv add 패키지` / `uv remove 패키지` |
| 파일 실행 | `uv run python 파일명.py` |
| 가상환경 켜기 / 끄기 | `.venv\Scripts\Activate.ps1` / `deactivate` |
| 환경 되살리기 | `uv sync` |
| 배포용 패키지 목록 | `uv export --no-hashes --no-dev -o requirements.txt` |

이후 과정의 실습 폴더에는 `pyproject.toml`과 `uv.lock`이 이미 들어 있다. 그 폴더에서는 `uv init`, `uv add`를 하지 않고 `uv sync` 한 줄로 환경을 만든다(실습 6과 같은 동작이다). 파이썬 버전도 폴더마다 있는 `.python-version`을 uv가 따른다.

---

## 7. 자주 나는 오류와 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| 새 창에서도 `uv` 용어가 ... 인식되지 않습니다 | `pip install uv`가 PATH에 없는 폴더에 `uv.exe`를 넣었다 | 실습 1의 `winget`이나 설치 스크립트로 다시 설치하고 PowerShell을 새로 연다 |
| `The requested Python version 3.12 is incompatible with the project requires-python value of >=3.15` | `--python 3.12` 없이 `uv init`을 해서 PC의 파이썬 버전이 하한선이 됐다 | `pyproject.toml`의 `requires-python`을 `">=3.12"`로 고치고 `uv python pin 3.12`를 다시 실행한다 |
| `No pyproject.toml found in current directory or any parent directory` | `uv-start` 밖에서 `uv add`, `uv sync`, `uv export`를 실행했다 | `cd <작업 폴더>\uv-start` 후 다시 실행한다. 처음이면 실습 2부터 한다 |
| `No module named pip` | uv가 만든 `.venv`에는 `pip`가 없다 | `uv add 패키지`로 설치한다 |
| `python hello.py`에서 `ModuleNotFoundError: No module named 'pandas'` | 가상환경을 켜지 않고 PC의 파이썬으로 실행했다 | `uv run python hello.py`로 실행하거나 실습 5대로 가상환경을 켠다 |
| `이 시스템에서 스크립트를 실행할 수 없으므로 ...Activate.ps1 파일을 로드할 수 없습니다` | PowerShell이 `.ps1` 스크립트 실행을 막고 있다 | 실습 5의 `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`를 한 번 실행한다 |
| `Remove-Item`에서 `다른 프로세스가 파일을 사용 중` | VS Code나 다른 터미널이 `.venv`의 파이썬을 쓰고 있다 | `deactivate`를 실행하고 VS Code를 닫은 뒤 다시 지운다 |

---

## 부록

### 용어 사전

| 용어 | 한 줄 정의 |
| --- | --- |
| uv | 파이썬 설치, 가상환경 생성, 패키지 설치와 기록을 한 도구로 하는 프로젝트 관리 도구 |
| 가상환경 (`.venv`) | 프로젝트 폴더 안에 파이썬과 패키지를 따로 담아두는 폴더 |
| PATH | 터미널이 명령어 실행 파일을 찾는 폴더 목록 |
| `pyproject.toml` | 프로젝트 이름, 파이썬 하한 버전, 필요한 패키지 목록을 적은 파일 |
| `uv.lock` | 실제로 설치된 패키지의 정확한 버전을 적은 파일 |
| `.python-version` | 이 폴더에서 쓸 파이썬 버전을 고정하는 파일 |
| `requires-python` | `pyproject.toml`의 항목. 필요한 파이썬의 하한선 |
| `uv add` | 패키지를 설치하고 `pyproject.toml`·`uv.lock`에 기록하는 명령 |
| `uv run` | 가상환경을 켜지 않고 명령 하나를 `.venv`의 파이썬으로 실행하는 명령 |
| `uv sync` | `uv.lock` 그대로 `.venv`를 만들어 채우는 명령 |
| `uv export` | `uv.lock`을 `requirements.txt` 형식으로 내보내는 명령 |
| 활성화 | 지금 열린 터미널의 `python`이 가상환경 안의 것을 쓰도록 바꾸는 일 |
| `requirements.txt` | 설치할 패키지와 버전을 한 줄씩 적은 파일. 배포 서비스가 읽는다 |
| 의존성 (dependency) | 이 프로젝트가 동작하려면 필요한 다른 패키지 |

#### 이전 문서 용어 복습

| 용어 | 한 줄 정의 |
| --- | --- |
| `pip` | 파이썬 패키지를 내려받아 설치하는 기본 도구 |
| `venv` | 파이썬에 기본으로 들어 있는 가상환경 도구 |

### 명령어·주소 요약

| 용도 | 명령·주소 |
| --- | --- |
| uv 설치 | `pip install uv` / `winget install --id=astral-sh.uv -e` / 실습 1의 설치 스크립트 |
| uv 설치 확인 | `uv --version` |
| 프로젝트 만들기 | `uv init --bare --python 3.12` |
| 파이썬 버전 고정 | `uv python pin 3.12` |
| 패키지 추가 / 제거 | `uv add 패키지` / `uv remove 패키지` |
| 설치 목록 / 의존 관계 보기 | `uv pip list` / `uv tree` |
| 파일 실행 | `uv run python 파일명.py` |
| 가상환경 켜기 / 끄기 | `.venv\Scripts\Activate.ps1` / `deactivate` |
| 켜진 파이썬 확인 | `(Get-Command python).Source` |
| 환경 되살리기 | `.venv` 삭제 후 `uv sync` |
| 배포용 패키지 목록 | `uv export --no-hashes --no-dev -o requirements.txt` |
| 스크립트 실행 허용 (한 번만) | `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` |

#uv #가상환경 #python #환경설정
