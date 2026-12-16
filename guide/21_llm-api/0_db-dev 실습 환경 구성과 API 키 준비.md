# 0. LLM API 실습 환경 구성 — db-dev 폴더, uv 가상환경, API 키

> [!warning] 이용 조건
> 본 교육자료는 수강생 개인의 학습 목적에 한하여 이용할 수 있으며, 외부 AI 서비스에 업로드하거나 동영상을 포함한 2차 콘텐츠로 제작·재배포하는 행위를 금지합니다. 예외적 이용은 출처 표기, 비상업적 사용, 강사의 사전 동의를 모두 충족하는 경우에 한하여 허용됩니다.

| 항목 | 내용 |
| --- | --- |
| 과정 | 백엔드 개발 — LLM API 기초 |
| 주제 | `db-dev` 폴더 만들기, 실습 폴더 배치, `uv sync`로 가상환경 만들기, VS Code 노트북 커널 연결, Gemini·OpenAI API 키 준비 |
| 선수 조건 | 「uv 설치와 활용 실습」을 끝내 `uv --version`이 나온다 |

끝났는지는 [7. 동작 확인](#7-동작-확인)의 스크립트가 통과하는지로 판단한다.

---

## 시작 전 체크리스트

> **참고:** 이 문서에서 `<작업 폴더>`는 강사가 안내한 각자의 작업 폴더 경로를 뜻한다. 작업 폴더는 기수마다 다르므로 문서에는 적지 않는다. 명령을 입력할 때 `<작업 폴더>`를 실제 경로로 바꿔 쓴다.

- [ ] 새 PowerShell 창에서 `uv --version`을 실행하면 `uv 0.13.14 (...)`처럼 버전이 한 줄 나온다. 숫자는 달라도 된다. `uv` 용어가 ... 인식되지 않는다고 나오면 「uv 설치와 활용 실습」의 실습 1을 먼저 끝낸다
- [ ] VS Code에 Python 확장과 Jupyter 확장이 설치돼 있다. VS Code 왼쪽 **Extensions**(`Ctrl+Shift+X`)에서 `Python`, `Jupyter`를 검색했을 때 둘 다 **Uninstall** 버튼이 보이면 설치된 상태다. Jupyter 확장이 없으면 **Install**을 누른다
- [ ] 구글 계정이 있다 (Gemini 키 발급용)

완료 후 폴더 구조는 다음과 같다.

```
<작업 폴더>\
└── db-dev\                  <- 1절에서 만든다
    └── 0_llm-api\           <- 2절에서 넣는다
        ├── .venv\           <- 3절에서 만든다 (가상환경)
        ├── notebooks\       <- 노트북 01~05
        ├── .env             <- 5절에서 만든다 (키를 넣는 파일)
        ├── .env.example
        ├── .gitignore
        ├── .python-version
        ├── app.py
        ├── check_setup.py   <- 7절에서 만든다
        ├── pyproject.toml
        ├── requirements.txt
        └── uv.lock
```

`db-dev`는 LLM API부터 데이터베이스·채팅 서비스·Streamlit까지의 실습 폴더를 모아 두는 폴더다. 가상환경은 실습 폴더마다 하나씩 그 안에 만든다. 이후 실습도 같은 순서로 진행한다.

| 순서 | 이 문서 (LLM API) | 이후 실습 |
| --- | --- | --- |
| 실습 폴더 넣기 | `db-dev\0_llm-api` | `db-dev\1_supabase-basic-test` 등 |
| 가상환경 만들기 | `0_llm-api`에서 `uv sync` | 그 폴더에서 `uv sync` |
| 노트북 커널 | `0_llm-api\.venv` | 그 폴더의 `.venv` |

---

## 1. db-dev 폴더 만들기

PowerShell을 열고 실행한다.

```powershell
cd <작업 폴더>
mkdir db-dev
```

| 명령 | 하는 일 |
| --- | --- |
| `cd <작업 폴더>` | 작업 폴더로 이동한다 |
| `mkdir db-dev` | `db-dev` 폴더를 만든다. 이미 있으면 `이미 있습니다` 오류가 나는데, 무시하고 다음 절로 간다 |

`dir`을 실행해 목록에 `db-dev`가 보이면 된다.

---

## 2. 실습 폴더 넣기

교육생 공유 저장소의 `21_llm-api` 폴더에서 `0_llm-api.zip`을 내려받아 `<작업 폴더>\db-dev` 폴더에 압축을 푼다.

압축을 풀면 `<작업 폴더>\db-dev\0_llm-api` 폴더가 생긴다. 탐색기에서 아래처럼 확인한다.

| 탐색기에서 보이는 모습 | 상태 | 할 일 |
| --- | --- | --- |
| `db-dev` 안에 `0_llm-api`가 있고, 그 안에 `pyproject.toml`, `uv.lock`, `notebooks`가 보인다 | 맞다 | 3절로 진행한다 |
| `db-dev\0_llm-api\0_llm-api`처럼 같은 이름이 두 번 겹친다 | 압축 프로그램이 폴더를 한 번 더 만들었다 | 안쪽 `0_llm-api`를 `db-dev` 바로 아래로 옮기고 빈 바깥 폴더를 지운다 |
| `0_llm-api`가 `db-dev` 바깥(작업 폴더 바로 아래 등)에 있다 | 위치가 다르다 | `0_llm-api` 폴더를 `db-dev` 안으로 옮긴다 |

> **주의:** 폴더 이름 `0_llm-api`를 바꾸지 않는다. 노트북 05가 `db-dev`에서 `cd 0_llm-api`로 이동해 서버를 띄우는 순서로 되어 있다.

---

## 3. 가상환경 만들기

실습 폴더로 이동해 `uv sync`를 실행한다.

```powershell
cd <작업 폴더>\db-dev\0_llm-api
uv sync
```

| 명령 | 하는 일 |
| --- | --- |
| `cd <작업 폴더>\db-dev\0_llm-api` | 실습 폴더로 이동한다. `uv sync`는 `pyproject.toml`이 있는 폴더에서 실행해야 한다 |
| `uv sync` | `.python-version`에 적힌 파이썬(3.11)을 쓰고, `uv.lock`에 적힌 버전 그대로 `.venv`를 만들어 패키지를 설치한다 |

출력 (숫자는 다를 수 있다):

```
Using CPython 3.11.16
Creating virtual environment at: .venv
Resolved 76 packages in 17ms
Installed 69 packages in 6.87s
```

| 출력 줄 | 뜻 |
| --- | --- |
| `Using CPython 3.11.16` | 이 폴더의 `.python-version`(3.11)에 맞는 파이썬을 골랐다. PC에 3.11이 없으면 이 줄 앞에 `Downloading cpython-3.11...`이 나오고 uv가 내려받는다 |
| `Creating virtual environment at: .venv` | `0_llm-api` 안에 가상환경 `.venv`를 만들었다 |
| `Resolved 76 packages` | `uv.lock`에서 설치할 패키지 목록을 읽었다 |
| `Installed 69 packages` | `.venv`에 설치했다 |

설치 확인:

```powershell
uv run python -c "import google.genai, openai, pandas, fastapi; print('패키지 준비 완료')"
```

`패키지 준비 완료`가 나오면 성공이다. `uv run`은 가상환경을 켜지 않고 이 명령 하나만 `.venv`의 파이썬으로 실행한다. 노트북 05와 `app.py`가 쓰는 `fastapi`, `uvicorn`도 이때 함께 설치됐다.

> **주의:** uv가 만든 `.venv`에는 `pip`가 들어 있지 않다. `python -m pip install ...`을 하면 `No module named pip`이 나오는데 고장이 아니다. 패키지는 `uv add 패키지`로 추가한다.

### uv를 쓸 수 없을 때

교육장 방화벽 등으로 uv 설치가 끝까지 막힌 경우에만 이 방법을 쓴다. 실습 내용은 같다. Python 3.11 이상이 미리 설치돼 있어야 한다.

```powershell
cd <작업 폴더>\db-dev\0_llm-api
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

| 명령 | 하는 일 |
| --- | --- |
| `python -m venv .venv` | 설치된 파이썬으로 `.venv` 가상환경을 만든다 |
| `.venv\Scripts\Activate.ps1` | 이 터미널 창이 `.venv`를 쓰도록 켠다. 프롬프트 앞에 `(.venv)`가 붙는다 |
| `pip install -r requirements.txt` | 파일에 적힌 패키지를 적힌 버전 그대로 설치한다. `requirements.txt`는 `uv export`로 `uv.lock`에서 뽑아낸 것이라 버전이 같다 |

이 방법으로 만들었다면 이 문서와 노트북의 `uv run 명령`은 가상환경을 켠 상태에서 `uv run`을 빼고 실행한다. 예: `uv run python check_setup.py` → `python check_setup.py`.

활성화 명령에서 `이 시스템에서 스크립트를 실행할 수 없으므로 ...`가 나오면 10절 표를 본다.

---

## 4. VS Code에서 노트북 커널 연결

커널이란: 노트북 셀의 코드를 실제로 실행하는 파이썬 프로세스다. VS Code가 어느 가상환경의 파이썬으로 셀을 실행할지 고르는 것이 커널 선택이다.

1. VS Code에서 **File → Open Folder...** 로 `<작업 폴더>\db-dev` 폴더를 연다
2. 왼쪽 탐색기에서 `0_llm-api` → `notebooks` → `01_first_call.ipynb`를 연다
3. 노트북 우측 상단 **Select Kernel** 클릭 → **Python Environments...**
4. 목록에서 `.venv (Python 3.11.16)`처럼 `0_llm-api` 아래의 `.venv`를 고른다
5. 우측 상단 커널 표시가 `.venv (Python 3.11.x)`로 바뀌면 연결된 것이다

`db-dev`를 열어 두면 이후 실습 폴더도 같은 창에서 열 수 있다. 커널은 실습 폴더마다 그 폴더의 `.venv`를 고른다.

**목록에 `.venv`가 보이지 않거나 어느 것인지 헷갈리면** 경로를 직접 지정한다.

1. `Ctrl+Shift+P` → **Python: Select Interpreter**
2. **Enter interpreter path...** → **Find...**
3. `<작업 폴더>\db-dev\0_llm-api\.venv\Scripts\python.exe`를 고른다
4. 노트북의 **Select Kernel**을 다시 눌러 같은 `.venv`를 고른다

---

## 5. API 키 준비

VS Code 터미널(**Terminal → New Terminal**)을 연다. `db-dev`를 열었으므로 터미널은 `db-dev`에서 시작한다. 실습 폴더로 이동해 `.env.example`을 복사한다.

```powershell
cd 0_llm-api
copy .env.example .env
```

| 명령 | 하는 일 |
| --- | --- |
| `cd 0_llm-api` | `db-dev`에서 실습 폴더로 이동한다 |
| `copy .env.example .env` | 예시 파일을 복사해 `.env`를 만든다 |

> **주의:** `.env.example`을 직접 고치지 않는다. `.env`는 git에 올라가지 않지만 `.env.example`은 올라가는 파일이다. 복사본인 `.env`만 편집한다.

노트북의 `load_dotenv()`는 노트북이 있는 `notebooks` 폴더에서 시작해 상위 폴더로 올라가며 `.env`를 찾는다. 그래서 `0_llm-api\.env`에 두면 `notebooks` 안의 노트북 01~05가 모두 이 파일을 읽는다.

### 5-1. Gemini 키 — 각자 발급 (무료)

1. 브라우저에서 https://aistudio.google.com/apikey 에 접속해 구글 계정으로 로그인한다
2. 처음 접속하면 서비스 약관 동의 화면이 나온다. 동의하면 AI Studio가 **기본 프로젝트와 API 키를 자동으로 하나 만든다**
3. **API Keys** 화면 목록에 키가 보이면 그 키를 쓴다. 목록이 비어 있으면 **Create API key**를 누르고, 안내 창에서 새 프로젝트를 골라 키를 만든다. 결제수단 등록은 필요 없다
4. 키 문자열 옆의 복사 버튼을 눌러 복사하고, VS Code에서 `0_llm-api\.env`를 열어 `GEMINI_API_KEY=` 뒤에 붙여넣는다

| 상황 | 화면에서 보이는 것 | 할 일 |
| --- | --- | --- |
| 구글 계정으로 AI Studio를 처음 쓴다 | 약관 동의 후 키가 하나 있는 목록 | 그 키를 복사한다 |
| 예전에 Google Cloud를 써 본 계정이다 | 키가 없는 빈 목록 | **Create API key**로 새 프로젝트와 키를 만든다 |
| 이전 과정에서 키를 이미 만들었다 | 기존 키가 있는 목록 | 그 키를 그대로 써도 된다 |

> **주의:** 반드시 각자 본인 계정으로 발급받는다. 무료 한도는 API 키가 아니라 **프로젝트 단위**로 걸리기 때문에, 여러 명이 같은 프로젝트의 키를 쓰면 한도가 금방 소진된다.

### 5-2. OpenAI 키 — 강사가 배포 (유료)

OpenAI API는 무료 티어가 없고 결제수단을 등록해야 키가 동작하므로, 실습에서는 강사가 사용량 상한을 건 키를 실습 시간에 나눠준다. 받은 키를 `.env`의 `OPENAI_API_KEY=` 뒤에 붙여넣는다.

### 5-3. 완성된 `.env`

```
GEMINI_API_KEY=본인이_발급받은_키
OPENAI_API_KEY=강사가_알려준_키
```

`=` 앞뒤에 공백을 넣지 않고, 키를 따옴표로 감싸지 않는다. 저장은 `Ctrl+S`로 한다.

---

## 6. 키 취급 수칙

| 수칙 | 이유 |
| --- | --- |
| `.env`를 커밋하지 않는다 | `0_llm-api`의 `.gitignore`에 이미 들어 있다. `db-dev`를 git으로 관리한다면 `git status`에 `.env`가 보이지 않는지 확인하고, 보이면 즉시 강사에게 알린다 |
| 노트북 셀에 키를 직접 쓰지 않는다 | 코드에 키를 쓰면 노트북을 공유할 때 키가 같이 나간다. 반드시 `os.getenv()`로 읽는다 |
| 키 값을 `print()` 하지 않는다 | 노트북은 실행 결과를 파일에 저장하므로, 출력에 한 번 찍힌 키는 파일을 공유할 때 딸려 나간다. 확인이 필요하면 존재 여부와 길이만 본다 |
| 강사 제공 OpenAI 키는 실습에만 쓴다 | 실습 종료 후 폐기되는 유료 키라 사용량이 곧 비용이다. 외부에 공유하지 않는다 |

---

## 7. 동작 확인

VS Code 탐색기에서 `0_llm-api` 폴더를 오른쪽 클릭 → **New File...** 로 `check_setup.py`를 만들고 아래 내용을 붙여넣어 저장한다. `.env`와 같은 `0_llm-api` 폴더여야 `load_dotenv()`가 `.env`를 찾는다.

```python
# check_setup.py
import os

from dotenv import load_dotenv

load_dotenv()

ok = True

for name in ("GEMINI_API_KEY", "OPENAI_API_KEY"):
    value = os.getenv(name)
    if value:
        # 키 값 자체는 출력하지 않는다 — 길이와 앞 4글자만 확인
        print(f"OK   {name}: {value[:4]}... (길이 {len(value)})")
    else:
        print(f"FAIL {name}: .env에 값이 없다")
        ok = False

try:
    from google import genai  # noqa: F401
    from openai import OpenAI  # noqa: F401

    print("OK   패키지 import (google-genai, openai)")
except ImportError as e:
    print(f"FAIL 패키지 import: {e}")
    ok = False

print("\n환경 구성 완료!" if ok else "\n위 FAIL 항목을 해결한 뒤 다시 실행한다.")
```

| 줄 | 의미 |
| --- | --- |
| `load_dotenv()` | 이 파일이 있는 폴더부터 상위로 올라가며 `.env`를 찾아 환경 변수로 등록한다 |
| `os.getenv(name)` | 환경 변수 값을 읽는다. 없으면 `None` |
| `value[:4]`, `len(value)` | 키 전체 대신 앞 4글자와 길이만 보여준다 |
| `from google import genai` | Gemini SDK(`google-genai` 패키지)가 설치됐는지 확인한다 |
| `from openai import OpenAI` | OpenAI SDK가 설치됐는지 확인한다 |

5절의 터미널(프롬프트가 `PS ...\db-dev\0_llm-api>`)에서 실행한다.

```powershell
uv run python check_setup.py
```

기대 출력:

```
OK   GEMINI_API_KEY: AIza... (길이 39)
OK   OPENAI_API_KEY: sk-p... (길이 164)
OK   패키지 import (google-genai, openai)

환경 구성 완료!
```

키 형식에 따라 앞 4글자와 길이는 위와 다를 수 있다. 최근 발급된 Gemini 키는 `AQ.A`처럼 시작하기도 한다. 줄이 `OK`로 시작하면 된다.

> **참고:** `OPENAI_API_KEY`는 강사에게 받은 뒤에 넣는다. 받기 전에는 `GEMINI_API_KEY`와 패키지 import 두 줄만 `OK`여도 된다.

노트북 05에서 서버를 띄울 때도 같은 위치에서 실행한다. `app.py`가 `0_llm-api`에 있기 때문이다.

```powershell
uv run uvicorn app:app --reload
```

`Uvicorn running on http://127.0.0.1:8000`이 나오면 브라우저에서 http://127.0.0.1:8000/docs 를 연다. Swagger UI에 `GET /health`와 `POST /ask`가 보이면 서버가 뜬 것이다. 서버는 터미널에서 `Ctrl+C`로 끈다. 지금은 확인만 하고, 서버 실습은 노트북 05에서 한다.

---

## 8. 최종 확인 체크리스트

| 확인 항목 | 어디서 / 무엇을 실행 | 기대 결과 |
| --- | --- | --- |
| uv | 새 터미널에서 `uv --version` | 버전이 한 줄 나온다 |
| 실습 폴더 위치 | 탐색기에서 `<작업 폴더>\db-dev`를 연다 | `0_llm-api` 폴더가 있다 |
| 가상환경 | `db-dev\0_llm-api`에서 `dir` | `.venv` 폴더가 있다 |
| 패키지 | `db-dev\0_llm-api`에서 `uv run python -c "import google.genai, openai, pandas, fastapi; print('패키지 준비 완료')"` | `패키지 준비 완료` |
| 노트북 커널 | VS Code로 `db-dev`를 열고 `0_llm-api\notebooks\01_first_call.ipynb`를 연다 | 우측 상단 커널 표시가 `.venv (Python 3.11.x)` |
| 키 파일 | `db-dev\0_llm-api`에서 `dir .env` | `.env` 파일이 보인다 (`.env.txt`가 아니다) |
| 전체 확인 | `db-dev\0_llm-api`에서 `uv run python check_setup.py` | `OK   GEMINI_API_KEY`, `OK   패키지 import` 두 줄 |

---

## 9. 정리

| 한 것 | 결과물 |
| --- | --- |
| 폴더 만들기 | `<작업 폴더>\db-dev` |
| 실습 폴더 넣기 | `<작업 폴더>\db-dev\0_llm-api` |
| 가상환경 만들기 | `0_llm-api\.venv` (`uv sync`, Python 3.11) |
| 노트북 커널 연결 | VS Code로 `db-dev`를 열고 커널 = `0_llm-api\.venv` |
| 키 준비 | `0_llm-api\.env`에 `GEMINI_API_KEY` (OpenAI 키는 실습 당일) |

이후 실습 폴더도 `db-dev`에 넣고, 그 폴더에서 `uv sync`를 실행한 뒤 그 폴더의 `.venv`를 커널로 고른다.

다음 문서: `[배포용] 1_생성형 AI 개념과 모델 비교.md`

---

## 10. 자주 나는 오류와 해결

### uv·가상환경

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `uv` 용어가 ... 인식되지 않습니다 | uv가 설치되지 않았거나, 설치 직후 창을 새로 열지 않았다 | PowerShell 창을 새로 연다. 그래도 같으면 「uv 설치와 활용 실습」의 실습 1대로 설치한다 |
| `No pyproject.toml found in current directory or any parent directory` | `0_llm-api` 바깥(`db-dev` 등)에서 `uv sync`를 실행했다 | `cd <작업 폴더>\db-dev\0_llm-api` 후 다시 실행한다 |
| `error: Failed to spawn: uvicorn` 다음 줄에 `program not found` | `db-dev`에서 `uv run uvicorn ...`을 실행했다. `db-dev`에는 `pyproject.toml`이 없어 uv가 가상환경을 찾지 못한다 | `cd 0_llm-api` 후 다시 실행한다 |
| `No module named pip` | uv가 만든 `.venv`에는 `pip`가 없다 | `pip install` 대신 `uv add 패키지`를 쓴다 |
| 계속 설치 오류가 나거나 환경이 꼬였다 | `.venv`가 어중간하게 남았다 | `0_llm-api\.venv` 폴더를 통째로 지우고 `uv sync`를 다시 실행한다. `uv.lock`이 있어 같은 환경이 다시 만들어진다 |
| `이 시스템에서 스크립트를 실행할 수 없으므로 ...Activate.ps1 파일을 로드할 수 없습니다` | 3절의 venv 방식에서 PowerShell이 `.ps1` 스크립트 실행을 막고 있다 | `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`를 한 번 실행하고(확인 질문에 `Y`) 다시 활성화한다 |

실행 정책 명령의 각 부분은 다음과 같다.

| 명령 부분 | 뜻 |
| --- | --- |
| `-ExecutionPolicy RemoteSigned` | 내 컴퓨터에서 만든 스크립트는 실행하고, 인터넷에서 받은 스크립트는 서명이 있을 때만 실행한다 |
| `-Scope CurrentUser` | 지금 로그인한 계정에만 적용한다. 관리자 권한이 필요 없고, 한 번 설정하면 유지된다 |

### 노트북·키

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| 노트북에서 `ModuleNotFoundError: No module named 'google'` | 노트북 커널이 `0_llm-api\.venv`가 아니다 | 4절 절차대로 커널을 다시 고른다. 헷갈리면 경로 직접 지정으로 `db-dev\0_llm-api\.venv\Scripts\python.exe`를 고른다 |
| 셀 실행 시 `Running cells with ... requires the ipykernel package` 창이 뜬다 | 고른 커널이 `0_llm-api\.venv`가 아니다. 이 폴더의 `.venv`에는 `ipykernel`이 이미 들어 있다 | 창의 **Install**을 누르지 말고 4절 절차대로 커널을 다시 고른다 |
| `FAIL GEMINI_API_KEY: .env에 값이 없다` | `.env`가 `db-dev\0_llm-api` 바로 아래에 없거나, 파일명이 `.env.txt`로 저장됐다 | 탐색기 **보기 → 표시 → 파일 확장명**을 켜고 위치와 이름을 확인한다 |
| `.env`의 키를 고쳤는데도 `401` 인증 오류가 계속 난다 | 커널이 이미 떠 있으면 메모리에 옛 키가 남아 있다 | 노트북 상단 툴바에서 **Restart**를 눌러 커널을 재시작하고 0번 준비 셀부터 다시 실행한다 |
| `429 RESOURCE_EXHAUSTED` | Gemini 무료 한도(분당 요청 수)를 넘겼다 | 1분 기다렸다 다시 실행한다. 노트북 02에서 자세히 다룬다. 내 한도는 https://aistudio.google.com/rate-limit 에서 확인한다 |
| `404 ... is no longer available` | 교재에 적힌 모델을 내 프로젝트에서 쓸 수 없다 | 노트북 01의 "쓸 수 있는 모델 확인하기" 셀을 실행해 동작하는 모델을 찾아 `MODEL`에 넣는다 |

> **주의:** 키를 바꿨는데 증상이 그대로면 커널 재시작부터 한다. `.env`는 파일이라서, 이미 실행 중인 커널의 메모리에 남은 옛 값까지 바꾸지 못한다. 실습 노트북은 `load_dotenv(override=True)`로 되어 있어 재시작하면 새 키가 반영된다.

---

## 부록

### 용어 사전

| 용어 | 한 줄 정의 |
| --- | --- |
| `db-dev` | LLM API부터 데이터베이스·채팅 서비스·Streamlit까지의 실습 폴더를 모아 두는 폴더 |
| 커널 (kernel) | 노트북 셀의 코드를 실제로 실행하는 파이썬 프로세스 |
| API 키 | 제공자가 호출한 사람을 식별하고 과금하기 위해 발급하는 비밀 문자열 |
| `.env` | 환경 변수를 담아두는 파일. 키를 코드와 분리하는 데 쓴다 |
| `load_dotenv()` | `.env`를 찾아 읽어 환경 변수로 등록하는 함수 (`python-dotenv` 패키지) |
| 무료 한도 | 무료로 쓸 수 있는 요청 수·토큰 수의 상한. 프로젝트 단위로 걸린다 |

#### 이전 문서 용어 복습

| 용어 | 한 줄 정의 |
| --- | --- |
| uv | 파이썬 설치, 가상환경 생성, 패키지 설치와 기록을 한 도구로 하는 프로젝트 관리 도구 |
| 가상환경 (`.venv`) | 프로젝트 폴더 안에 파이썬과 패키지를 따로 담아두는 폴더 |
| `pyproject.toml` | 프로젝트 이름, 파이썬 하한 버전, 필요한 패키지 목록을 적은 파일 |
| `uv.lock` | 실제로 설치된 패키지의 정확한 버전을 적은 파일 |
| `.python-version` | 이 폴더에서 쓸 파이썬 버전을 고정하는 파일 |
| `uv sync` | `uv.lock` 그대로 `.venv`를 만들어 채우는 명령 |
| `uv run` | 가상환경을 켜지 않고 명령 하나를 `.venv`의 파이썬으로 실행하는 명령 |
| `requirements.txt` | 설치할 패키지와 버전을 한 줄씩 적은 파일 |
| `uvicorn` | FastAPI 앱을 실제로 띄우는 서버 프로그램 |
| `.gitignore` | git이 추적하지 않을 파일 목록 |

### 명령어·주소 요약

| 용도 | 명령·주소 |
| --- | --- |
| uv 설치 확인 | `uv --version` |
| 폴더 만들기 | `cd <작업 폴더>` → `mkdir db-dev` |
| 가상환경 만들기 | `cd <작업 폴더>\db-dev\0_llm-api` → `uv sync` |
| 패키지 확인 | `uv run python -c "import google.genai, openai, pandas, fastapi; print('패키지 준비 완료')"` |
| 가상환경 다시 만들기 | `.venv` 폴더 삭제 후 `uv sync` |
| uv 없이 가상환경 만들기 | `python -m venv .venv` → `.venv\Scripts\Activate.ps1` → `pip install -r requirements.txt` |
| 스크립트 실행 허용 (한 번만) | `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` |
| `.env` 만들기 | `cd 0_llm-api` → `copy .env.example .env` |
| 환경 동작 확인 | `uv run python check_setup.py` (`db-dev\0_llm-api`에서) |
| FastAPI 서버 실행 (노트북 05) | `uv run uvicorn app:app --reload` (`db-dev\0_llm-api`에서) |
| Swagger UI | http://127.0.0.1:8000/docs |
| Gemini 키 발급 | https://aistudio.google.com/apikey |
| Gemini 무료 한도 확인 | https://aistudio.google.com/rate-limit |

#llm-api #uv #가상환경 #db-dev #gemini #openai #api-key
