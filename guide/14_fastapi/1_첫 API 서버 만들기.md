	# FastAPI 입문 — 첫 API 서버 만들기

> [!warning] 이용 조건
> 본 교육자료는 수강생 개인의 학습 목적에 한하여 이용할 수 있으며, 외부 AI 서비스에 업로드하거나 동영상을 포함한 2차 콘텐츠로 제작·재배포하는 행위를 금지합니다. 예외적 이용은 출처 표기, 비상업적 사용, 강사의 사전 동의를 모두 충족하는 경우에 한하여 허용됩니다.

|항목|내용|
|---|---|
|과정|FastAPI 입문 (5단계 중 1단계)|
|주제|API·백엔드 개념, 첫 서버 실행, HTTP 메서드와 라우팅|
|예제 앱|도서 관리 API (5단계에 걸쳐 완성)|
|선수 조건|「가상환경 구축」 완료 (Python 3.11 이상, `app-dev\.venv`)|

---

## 0. 시작 전 체크리스트

실습을 시작하기 전에 아래 항목을 확인합니다. 하나라도 안 되면 [9. 자주 나는 오류](#9-자주-나는-오류와-해결)를 먼저 보세요.

- [ ] 터미널에서 `python --version` 실행 시 3.11 이상이 출력된다
- [ ] 작업 폴더에 가상환경(`.venv`)이 만들어져 있다. 없으면 「가상환경 구축」을 먼저 끝낸다
- [ ] 가상환경이 **활성화**되어 프롬프트 앞에 `(.venv)`가 보인다
- [ ] 코드 편집기(VS Code 등)로 작업 폴더를 열어 두었다

### 가상환경 활성화 명령

```bash
# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# Windows (명령 프롬프트 cmd)
.venv\Scripts\activate.bat

# macOS / Linux
source .venv/bin/activate
```

활성화되면 프롬프트가 이렇게 바뀝니다.

```
(.venv) ...\app-dev>
```

### 완료 후 폴더 구조

실습이 끝나면 아래 모양이 됩니다. 지금은 `01-fastapi-basic` 폴더만 만들어 두면 됩니다.

```
app-dev/
├── .venv/                  ← 가상환경
└── 01-fastapi-basic/
    ├── main.py             ← 이 문서에서 작성할 API 서버
    └── static/             ← 6-0에서 만드는 폴더 (기본, 비어 있어도 됨)
        ├── index.html      ← 아래 html 파일은 모두 확장 실습에서 만듦
        ├── 01-status.html
        ├── 02-list.html
        ├── 03-detail.html
        ├── 04-search.html
        ├── 05-filter.html
        └── 06-page.html
```

---

## 1. 개념 이해 — API와 백엔드

### API와 백엔드란

- **API (Application Programming Interface)**
  프로그램끼리 데이터를 주고받는 **규칙**입니다. 웹에서는 클라이언트(브라우저·앱)가 서버에 **요청(Request)** 을 보내고, 서버가 **응답(Response)** 을 돌려주는 형태입니다.
- **백엔드(Backend)**
  요청을 받아 처리하고 데이터를 관리해 응답을 만드는 **서버 쪽 프로그램**입니다. 이 과정에서 만들 대상이 바로 이것입니다.
- **HTTP 흐름**
  클라이언트가 특정 주소(URL)로 요청을 보내면, 서버가 그 주소에 연결된 함수를 실행하고 결과를 응답으로 반환합니다.

```
클라이언트 → (HTTP 요청: 주소 + 메서드 + 데이터) → 서버
서버 → (HTTP 응답: 상태 코드 + 데이터) → 클라이언트
```

### 직접 확인해 보기 — 남이 만든 API 호출하기

설명만으로는 감이 오지 않으니, **이미 세상에 공개된 API를 브라우저로 직접 호출**해 봅니다.
우리가 만들 서버도 이것과 똑같은 방식으로 동작합니다.

#### Open-Meteo란

**Open-Meteo** 는 전 세계 날씨 정보를 무료로 제공하는 공개 API입니다.

| 항목        | 내용                                       |
| --------- | ---------------------------------------- |
| 하는 일      | 위도·경도를 주면 그 지점의 날씨 데이터를 JSON으로 돌려줌       |
| 주소        | `https://api.open-meteo.com/v1/forecast` |
| **회원가입**  | **필요 없음**                                |
| **API 키** | **필요 없음** (실습에 바로 쓸 수 있는 이유)             |
| 비용        | 비상업적 이용 무료                               |
| 응답 형식     | JSON                                     |

> **참고:** 대부분의 공개 API는 **API 키**(사용자 식별용 문자열)를 요구합니다.
> Open-Meteo는 키 없이 쓸 수 있어 첫 실습에 적합합니다. 키가 필요한 API는 「비동기와 외부 API 연동」에서 다룹니다.

#### 브라우저 주소창으로 API 테스트하기

브라우저 주소창에 주소를 입력하는 것이 곧 **`GET` 요청을 보내는 것** 입니다.
아래 주소를 복사해 브라우저 주소창에 붙여 넣고 Enter를 누릅니다.

```
https://api.open-meteo.com/v1/forecast?latitude=36.8&longitude=127.1&current=temperature_2m,relative_humidity_2m&timezone=Asia/Seoul
```

이런 JSON이 화면에 나옵니다. (값은 호출 시점에 따라 다릅니다.)

```json
{
  "latitude": 36.8,
  "longitude": 127.125,
  "timezone": "Asia/Seoul",
  "elevation": 42.0,
  "current_units": {
    "time": "iso8601",
    "temperature_2m": "°C",
    "relative_humidity_2m": "%"
  },
  "current": {
    "time": "2026-08-04T09:00",
    "temperature_2m": 28.9,
    "relative_humidity_2m": 83
  }
}
```

지금 일어난 일이 앞의 그림 그대로입니다.

```
내 브라우저 → (GET 요청: api.open-meteo.com/v1/forecast?위도&경도&항목) → Open-Meteo 서버
내 브라우저 ←              (응답: 200 + JSON 날씨 데이터)              ← Open-Meteo 서버
```

> **참고:** JSON이 한 줄로 빽빽하게 보이면 크롬 주소창 아래 `Pretty-print` 체크박스를 켜세요.
> Firefox는 자동으로 보기 좋게 정리해 줍니다.

#### 주소를 뜯어보기 — 파라미터의 의미

물음표(`?`) 뒤부터가 **쿼리 파라미터** 입니다. `이름=값` 형태로 쓰고 `&`로 여러 개를 잇습니다.

```
https://api.open-meteo.com/v1/forecast ? latitude=36.8 & longitude=127.1 & current=temperature_2m
└──────────── 주소(엔드포인트) ────────┘ └─── 파라미터 1 ──┘ └─── 파라미터 2 ──┘ └──── 파라미터 3 ────┘
```

|파라미터|의미|설명|
|---|---|---|
|**`latitude`**|**위도**|적도(0)에서 남북으로 얼마나 떨어졌는지. 북쪽이 `+`, 남쪽이 `-`. 한국은 33~38 사이|
|**`longitude`**|**경도**|영국 그리니치(0)에서 동서로 얼마나 떨어졌는지. 동쪽이 `+`, 서쪽이 `-`. 한국은 126~130 사이|
|**`current`**|**지금 시각의 어떤 값을 받을지**|받고 싶은 항목 이름을 쉼표로 나열. 예: `temperature_2m`(기온), `relative_humidity_2m`(습도)|
|`timezone`|시간대|`Asia/Seoul`을 주면 한국 시간 기준으로 응답. 생략하면 UTC(한국보다 9시간 느림)|

위도·경도가 **위치를 지정하고**, `current`가 **무엇을 받을지 지정**합니다. 둘의 역할이 다릅니다.

주요 도시 좌표입니다. 값을 바꿔 가며 실행해 보세요.

|도시|`latitude`|`longitude`|
|---|---|---|
|천안|36.8|127.1|
|서울|37.57|126.98|
|부산|35.18|129.08|
|도쿄|35.68|139.69|
|뉴욕|40.71|-74.01|

`current`에 넣을 수 있는 항목의 예입니다.

|항목 이름|의미|
|---|---|
|`temperature_2m`|지상 2m 높이의 기온 (°C)|
|`relative_humidity_2m`|상대 습도 (%)|
|`wind_speed_10m`|지상 10m 높이의 풍속|
|`weather_code`|날씨 상태 코드 (0=맑음, 1~3=구름, 61~65=비 등)|

#### 직접 해 보기

1. 위 주소에서 `latitude`·`longitude`를 **서울**(37.57 / 126.98)로 바꿔 실행합니다. `current` 값이 달라지는지 봅니다.
2. `current=temperature_2m` 만 남기고 실행합니다. 응답에서 습도가 사라지는지 봅니다.
3. `current=temperature_2m,wind_speed_10m,weather_code` 로 항목을 늘려 실행합니다.
4. `&timezone=Asia/Seoul` 을 지우고 실행합니다. `current.time` 이 9시간 이전으로 바뀌는지 봅니다.
5. 일부러 `longitude` 를 `logitude` 로 잘못 적고 실행합니다. 좌표가 무시되는 것을 확인합니다.

> **주의:** 파라미터는 반드시 **`이름=값`** 형태입니다. `latitude:36.8`처럼 **콜론을 쓰면 값이 전달되지 않습니다.**
> 이름 철자도 정확해야 합니다. `logitude`처럼 틀리면 서버는 그 값을 그냥 무시하고 기본값으로 처리합니다.

**이 문서에서 만들 것도 이 구조입니다.** 주소를 정하고, 쿼리 파라미터를 받고, JSON을 돌려주는 서버입니다.
날씨 대신 **도서 목록**을 데이터로 씁니다.

### HTTP 요청과 응답의 구조

HTTP란: 클라이언트와 서버가 요청과 응답을 주고받을 때 쓰는 약속(프로토콜)입니다. 주소창에 Open-Meteo 주소를 넣고 Enter를 누르면 브라우저는 아래 **요청 메시지** 를 만들어 보내고, 서버는 **응답 메시지** 를 돌려줍니다. 두 메시지 모두 글자로 된 텍스트입니다.

요청 메시지 (브라우저 → Open-Meteo 서버)

```
GET /v1/forecast?latitude=36.8&longitude=127.1&current=temperature_2m&timezone=Asia/Seoul HTTP/1.1
Host: api.open-meteo.com
Accept: */*
User-Agent: Mozilla/5.0 ...

```

응답 메시지 (Open-Meteo 서버 → 브라우저)

```
HTTP/1.1 200 OK
Date: Sat, 05 Dec 2026 14:38:52 GMT
Content-Type: application/json; charset=utf-8

{"latitude":36.8,"longitude":127.125,"timezone":"Asia/Seoul", ... ,"current":{"time":"2026-12-05T23:30", ...}}
```

두 메시지는 같은 네 부분으로 이루어져 있습니다.

|부분|요청 메시지|응답 메시지|
|---|---|---|
|첫 줄|**요청 줄.** 메서드 + 경로(쿼리 포함) + HTTP 버전|**상태 줄.** HTTP 버전 + 상태 코드 + 이유 문구|
|헤더|요청의 부가 정보. 한 줄에 `이름: 값` 하나|응답의 부가 정보. 형식은 같음|
|빈 줄|헤더가 끝났다는 표시|같음|
|본문|보낼 데이터. `GET`은 비어 있음|돌려줄 데이터. 여기서는 날씨 JSON|

위 예에 나온 헤더의 뜻입니다.

|헤더|들어 있는 메시지|뜻|위 예의 값|
|---|---|---|---|
|`Host`|요청|요청을 받을 서버 이름|`api.open-meteo.com`|
|`Accept`|요청|받고 싶은 응답 형식. `*/*`는 아무 형식이나 받는다는 뜻|`*/*`|
|`User-Agent`|요청|요청을 보낸 프로그램(브라우저 종류와 버전)|`Mozilla/5.0 ...`|
|`Content-Type`|응답|본문의 형식. `charset=utf-8`은 글자를 UTF-8로 인코딩했다는 뜻|`application/json; charset=utf-8`|
|`Date`|응답|서버가 응답을 만든 시각 (GMT 기준)|`Sat, 05 Dec 2026 14:38:52 GMT`|

주소창에 넣은 URL은 요청 메시지 안에서 두 곳으로 나뉘어 들어갑니다.

```
https://  api.open-meteo.com  /v1/forecast  ?latitude=36.8&longitude=127.1&...
└ 스킴 ┘  └─── 호스트 ───┘  └── 경로 ──┘  └──────────── 쿼리 ────────────┘
          → Host 헤더로       → 요청 줄로     → 요청 줄로 (경로 뒤에 붙음)
```

|URL 부분|뜻|
|---|---|
|스킴 (`https://`)|어떤 방식으로 연결할지. `https`는 암호화한 HTTP|
|호스트 (`api.open-meteo.com`)|요청을 받을 서버. 요청 메시지의 `Host` 헤더가 됨|
|경로 (`/v1/forecast`)|서버 안에서 어떤 기능(엔드포인트)을 부를지|
|쿼리 (`?latitude=...`)|그 기능에 넘길 값. 경로 뒤에 붙어 요청 줄에 들어감|

`GET` 요청은 본문이 비어 있기 때문에 서버에 넘길 값을 쿼리에 담습니다. 도서 등록처럼 데이터 묶음을 보내는 `POST` 요청은 본문에 JSON을 담는데, 이 방식은 「요청 데이터와 검증」에서 다룹니다.

#### 브라우저가 하는 일

|순서|브라우저가 하는 일|위 예에서|
|---|---|---|
|1|주소를 해석해 요청을 받을 서버를 찾는다|`api.open-meteo.com`|
|2|요청 메시지를 만들어 보낸다|`GET /v1/forecast?... HTTP/1.1`|
|3|응답 메시지를 받는다|`200 OK`와 JSON 본문|
|4|`Content-Type`을 보고 본문을 처리한다|JSON이므로 글자를 그대로 화면에 표시한다|

본문이 HTML이면 4번에서 브라우저는 HTML을 해석해 화면을 그리고, 그 안의 자바스크립트를 실행합니다. 6절의 웹 실습 페이지가 이 방식으로 동작합니다. 브라우저가 HTML 페이지를 그린 뒤 페이지 안의 자바스크립트(`fetch`)가 우리 서버에 요청을 한 번 더 보내고, 받은 JSON을 화면에 채웁니다.

#### 직접 해 보기 — 개발자 도구로 메시지 보기

크롬이나 엣지 브라우저의 개발자 도구에서 위 메시지를 직접 봅니다.

1. 새 탭을 열고 `F12`를 누릅니다. 개발자 도구가 열립니다. 위쪽 탭에서 `Network`(한국어 화면에서는 `네트워크`)를 누릅니다.
2. 개발자 도구를 연 상태로 주소창에 앞의 Open-Meteo 주소를 넣고 Enter를 누릅니다.
3. Network 목록의 `Name` 열에 `forecast?latitude=...`로 시작하는 줄이 생깁니다. 그 줄을 누릅니다. `favicon.ico` 줄은 브라우저가 탭 아이콘을 요청한 것이므로 보지 않습니다.
4. 오른쪽 `Headers` 탭에서 아래 값을 찾습니다.

|`Headers` 탭의 구역|항목|나오는 값|
|---|---|---|
|`General`|`Request Method`|`GET`|
|`General`|`Status Code`|`200 OK`|
|`Response Headers`|`content-type`|`application/json; charset=utf-8`|
|`Request Headers`|`user-agent`|`Mozilla/5.0 ...`로 시작하는 브라우저 정보|

5. `Response` 탭을 누르면 응답 본문 JSON이 그대로 보입니다.
6. 주소의 `latitude=36.8`을 아래처럼 바꿔 Enter를 누르고, Network 목록에 새로 생긴 줄을 눌러 `Status Code`와 `Response` 탭을 봅니다.

|바꾼 주소|`Status Code`|`Response` 탭|
|---|---|---|
|`latitude=abc`|`400 Bad Request`|`{"error":true,"reason":"Invalid value: Cannot initialize Float from invalid String value abc"}`|
|경로를 `/v1/forecastt`로 (`t` 하나 더)|`404 Not Found`|`{"reason":"Not Found","error":true}`|

`400`은 요청 값이 잘못됐다는 뜻이고, `404`는 그런 주소가 없다는 뜻입니다. 잘못된 값에 어떤 코드를 쓸지는 서버마다 다릅니다. Open-Meteo는 `400`을 쓰고, FastAPI는 타입이 맞지 않는 값에 `422`를 씁니다 (3-2절).

> **참고:** 크롬은 HTTP/2로 통신하기 때문에 헤더 이름이 `content-type`처럼 소문자로 보입니다. 위 요청 메시지의 `Content-Type`과 같은 헤더입니다.
> Network 목록이 비어 있으면 개발자 도구를 연 상태에서 `F5`로 새로고침합니다.

### 왜 FastAPI인가 — 특징 세 가지

|특징|설명|
|---|---|
|**성능**|**ASGI** 기반으로 비동기 처리를 지원해 요청을 빠르게 처리합니다. 실제 서버 역할은 **Uvicorn(유비콘)**이 맡습니다. (자세한 설명은 2-5, 비동기는 「비동기와 외부 API 연동」)|
|**타입 기반 자동 검증**|파이썬 **타입 힌트(type hint)**를 그대로 활용해 입력 데이터를 자동 검증합니다. 잘못된 타입이 들어오면 FastAPI가 알아서 오류 응답을 만듭니다.|
|**자동 문서화**|코드를 작성하면 **Swagger UI** 문서가 자동 생성됩니다. 별도 문서를 손으로 쓰지 않아도 됩니다.|

### 이 문서의 목표

도서 관리 API의 첫 버전을 만듭니다. 서버를 띄우고, 도서 조회·검색용 엔드포인트를 만들어 자동 문서에서 직접 눌러 보고, 마지막에는 그 API를 사용하는 **웹페이지**까지 만들어 봅니다.

---

## 2. 첫 FastAPI 서버 실행

### 2-1. 설치

가상환경이 활성화된 상태에서 `01-fastapi-basic` 폴더로 이동한 뒤 설치합니다.

```bash
cd 01-fastapi-basic
pip install "fastapi[standard]"
```

> **참고:** 따옴표를 꼭 포함하세요. 따옴표가 없으면 셸에 따라 `[standard]` 부분이 무시됩니다.

### 2-2. 최소 코드 작성

`main.py` 파일을 만들고 아래를 입력합니다.

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "FastAPI 첫 서버"}
```

### 2-3. 서버 실행

같은 폴더에서 개발 서버를 실행합니다.

```bash
fastapi dev main.py
```

터미널에 아래와 비슷한 메시지가 나오면 성공입니다.

```
Server started at http://127.0.0.1:8000
Documentation at http://127.0.0.1:8000/docs
```

### 2-4. 브라우저에서 확인

| 주소                           | 확인할 내용                                |
| ---------------------------- | ------------------------------------- |
| `http://127.0.0.1:8000`      | JSON 응답 `{"message": "FastAPI 첫 서버"}` |
| `http://127.0.0.1:8000/docs` | 자동 생성된 **Swagger UI** 문서              |

- 서버 종료는 터미널에서 `Ctrl + C` 입니다.
- `fastapi dev`는 **자동 재시작** 기능이 있어, 코드를 저장하면 서버가 알아서 다시 뜹니다. 코드를 고칠 때마다 서버를 껐다 켤 필요가 없습니다.

### 2-5. 용어 정리 — `dev`, `run`, 그리고 Uvicorn

방금 입력한 `fastapi dev main.py`에서 `dev`가 무엇인지, 그리고 실제로 요청을 받아주는 프로그램이 무엇인지 정리합니다.

#### Uvicorn(유비콘) — 실제로 요청을 받는 서버

|용어|설명|
|---|---|
|**FastAPI**|**웹 프레임워크**입니다. "어떤 주소로 요청이 오면 어떤 함수를 실행할지"를 정의하는 **규칙과 도구 모음**일 뿐, 스스로 네트워크 요청을 받지는 못합니다.|
|**Uvicorn (유비콘)**|**ASGI 웹 서버**입니다. 실제로 8000번 포트를 열고 브라우저의 요청을 받아 FastAPI에 넘겨주고, FastAPI가 만든 응답을 브라우저로 돌려보냅니다.|
|**ASGI**|Asynchronous Server Gateway Interface. **웹 서버와 파이썬 앱이 대화하는 표준 규격**입니다. 비동기(async)를 지원하는 것이 특징이며, 예전 표준인 WSGI(Flask·Django에서 주로 사용)의 후속입니다.|

즉, 우리 실습에서 요청이 처리되는 흐름은 이렇습니다.

```
브라우저 → Uvicorn(유비콘, 실제 서버) → FastAPI(app) → 우리가 만든 함수
브라우저 ←         응답(JSON)         ←   FastAPI    ←        return
```

> **참고:** `pip install "fastapi[standard]"`에서 `[standard]` 부분이 **Uvicorn을 함께 설치**해 줍니다.
> 그래서 우리는 Uvicorn을 따로 설치하지 않았는데도 서버가 실행됩니다.

#### `dev`와 `run` — 개발용과 운영용

`fastapi` 명령 뒤에 붙는 `dev`와 `run`은 **어떤 목적으로 서버를 띄울지**를 정하는 하위 명령입니다. 둘 다 내부적으로는 Uvicorn을 실행합니다.

|구분|`fastapi dev main.py`|`fastapi run main.py`|
|---|---|---|
|목적|**개발용** (수업·실습)|**운영/배포용**|
|코드 수정 시 자동 재시작|**O** (저장하면 즉시 반영)|X (직접 재시작 필요)|
|접속 허용 범위|`127.0.0.1` — **내 컴퓨터에서만** 접속 가능|`0.0.0.0` — 같은 네트워크의 **다른 기기도** 접속 가능|
|기본 포트|`8000`|`8000`|
|속도·안정성|재시작 감시 때문에 조금 느림|더 가볍고 안정적|

**수업 중에는 항상 `fastapi dev`를 사용합니다.** `fastapi run`은 나중에 실제 서비스로 배포할 때 쓰는 명령이라는 것만 알아 두세요.

#### 참고: Uvicorn을 직접 실행하는 방법

인터넷 자료나 예전 강의에서는 아래 형태를 더 자주 보게 됩니다. `fastapi dev main.py`와 **거의 같은 동작**을 합니다.

```bash
uvicorn main:app --reload
```

|부분|의미|
|---|---|
|`uvicorn`|Uvicorn 서버 실행 명령|
|`main`|파일 이름 `main.py`에서 `.py`를 뗀 것|
|`app`|그 파일 안의 `app = FastAPI()` 변수 이름|
|`--reload`|코드가 바뀌면 자동 재시작 (= `dev`의 핵심 기능)|

> **참고:** `main:app`은 "`main.py` 파일 안의 `app` 객체를 실행하라"는 뜻입니다.
> 파일명을 `server.py`로 지었다면 `uvicorn server:app --reload`가 됩니다.
> **이 수업에서는 더 간단한 `fastapi dev main.py`를 사용합니다.**

### 2-6. 코드 해설

|코드|의미|
|---|---|
|`app = FastAPI()`|애플리케이션 객체를 만듭니다. 모든 엔드포인트는 이 `app`에 등록됩니다.|
|`@app.get("/")`|**데코레이터(decorator)**입니다. "`/` 주소로 들어온 **GET** 요청을 아래 함수가 처리한다"는 연결을 만듭니다.|
|`def read_root()`|실제로 실행되는 함수입니다. 반환한 딕셔너리는 자동으로 JSON 응답으로 변환됩니다.|

> **여기까지 되면 1차 성공입니다.** 브라우저에 JSON이 보이고 `/docs`가 열리는지 반드시 확인하고 다음으로 넘어가세요.

---

## 3. HTTP 메서드와 라우팅

### 3-1. HTTP 메서드

요청의 **의도**를 나타내는 것이 HTTP 메서드입니다.

|메서드|용도|도서 API 예시|
|---|---|---|
|`GET`|데이터 조회|도서 목록·단건 조회|
|`POST`|데이터 생성|새 도서 등록|
|`PUT` / `PATCH`|데이터 수정|도서 정보 수정|
|`DELETE`|데이터 삭제|도서 삭제|

이 문서에서는 `GET`에 집중하고, `POST` 이후는 「요청 데이터와 검증」부터 다룹니다.

### 3-2. 상태 코드

응답에는 결과를 나타내는 **상태 코드(status code)**가 함께 담깁니다. 자주 쓰는 것만 정리합니다.

| 코드    | 의미                |
| ----- | ----------------- |
| `200` | 요청 성공             |
| `201` | 생성 성공 (주로 `POST`) |
| `404` | 대상을 찾을 수 없음       |
| `422` | 입력 데이터 검증 실패      |

### 3-3. 경로 파라미터 (Path Parameter)

주소의 **일부**를 변수로 받는 방식입니다. 특정 도서 하나를 지정할 때 씁니다.

```python
@app.get("/books/{book_id}")
def read_book(book_id: int):
    return {"book_id": book_id}
```

- `/books/3` → 정상 처리
- `/books/abc` → FastAPI가 자동으로 `422` 오류 반환

**핵심:** 검증 코드 없이 `book_id: int` 타입 힌트만으로 FastAPI가 정수 변환과 `422` 응답을 처리합니다.

### 3-4. 쿼리 파라미터 (Query Parameter)

주소 뒤 `?key=value` 형태로 붙는 값입니다. 검색·필터·페이지네이션에 씁니다.

```python
@app.get("/books")
def search_books(keyword: str = "", limit: int = 10):
    return {"keyword": keyword, "limit": limit}
```

- `/books` → 기본값 사용 (`keyword=""`, `limit=10`)
- `/books?keyword=python&limit=5` → 값 전달

**규칙:** 기본값이 **있으면 선택 항목**, **없으면 필수 항목**이 됩니다.

### 3-5. REST 엔드포인트 설계 원칙

REST란: 서버가 다루는 데이터를 **자원(resource)** 으로 보고, 자원마다 주소를 붙인 뒤 그 자원에 할 일을 **HTTP 메서드** 로 나타내는 API 설계 방식입니다. Representational State Transfer의 줄임말이며, 이 방식을 따르는 API를 REST API라고 부릅니다.

|요소|뜻|도서 API에서|
|---|---|---|
|자원|다루는 대상|도서|
|주소 (URI)|자원을 가리키는 이름|`/books`(도서 전체), `/books/3`(3번 도서)|
|메서드|자원에 할 일|`GET` 조회, `POST` 등록, `DELETE` 삭제 등|
|표현|자원을 주고받을 때의 형식|JSON|

이 과정에서 만드는 도서 API의 핵심 엔드포인트입니다. 주소는 `/books`와 `/books/{book_id}` 두 가지이고, 할 일은 메서드로 구분합니다.

|메서드|주소|하는 일|만드는 문서|
|---|---|---|---|
|`GET`|`/books`|도서 목록 조회|이 문서 실습 2|
|`GET`|`/books/{book_id}`|도서 한 권 조회|이 문서 실습 3|
|`POST`|`/books`|도서 등록|「요청 데이터와 검증」|
|`PUT`|`/books/{book_id}`|도서 전체 수정|「CRUD 완성과 코드 정리」|
|`PATCH`|`/books/{book_id}`|도서 일부 수정|「CRUD 완성과 코드 정리」|
|`DELETE`|`/books/{book_id}`|도서 삭제|「CRUD 완성과 코드 정리」|

주소를 만들 때 지키는 규칙입니다.

|규칙|잘못된 예|올바른 예|
|---|---|---|
|동작은 메서드로 나타내고 주소에는 명사만 쓴다|`GET /getBooks`, `POST /books/delete/3`|`GET /books`, `DELETE /books/3`|
|자원 이름은 복수형으로 쓴다|`/book/3`|`/books/3`|
|소문자로 쓰고 단어는 하이픈으로 잇는다|`/BookList`, `/book_reviews`|`/books`, `/book-reviews`|
|자원 사이의 소속 관계는 경로 계층으로 쓴다|`/getReviewsOfBook/3`|`/books/3/reviews` (3번 도서의 리뷰)|
|거르기·정렬·나누기 조건은 쿼리 파라미터로 쓴다|`/books/author/김철수`|`/books?author=김철수`|

경로 파라미터와 쿼리 파라미터는 값의 역할로 고릅니다.

|값의 역할|넣는 곳|예|
|---|---|---|
|자원 하나를 가리킨다|경로 파라미터 (3-3절)|`/books/3`|
|목록을 거르거나 정렬하거나 나눈다|쿼리 파라미터 (3-4절)|`?author=김철수&sort=year`, `?skip=0&limit=2`|

> **참고:** 이 문서의 실습은 기능을 하나씩 나눠 보도록 `/books/search`, `/books/filter`, `/books/page`처럼 경로를 따로 둡니다.
> 실무 API는 `GET /books?keyword=파이썬&author=김철수&skip=0&limit=10`처럼 목록 주소 하나에 쿼리 파라미터를 모으는 경우가 많습니다.

REST API의 서버는 앞선 요청을 기억하지 않습니다. 이것을 **무상태(stateless)** 라고 합니다. 요청마다 필요한 값을 모두 담아 보내야 하므로, 실습 6의 페이지네이션에서 다음 쪽을 받을 때도 `skip`과 `limit`를 매번 다시 보냅니다.

앞에서 호출한 Open-Meteo 주소 `/v1/forecast`도 이 규칙을 따릅니다. `forecast`(예보)가 자원이고, 위치와 항목은 쿼리 파라미터로 넘깁니다. 앞의 `v1`은 API 버전입니다. 규칙을 크게 바꿀 때 `/v2`를 새로 열면 기존 사용자는 `/v1`을 계속 쓸 수 있습니다.

**확인 문제:** 왼쪽 요청을 REST 규칙에 맞게 고칩니다. 답은 오른쪽 열입니다.

|고칠 요청|REST 규칙에 맞춘 요청|
|---|---|
|`GET /getBook?id=3`|`GET /books/3`|
|`POST /createBook`|`POST /books`|
|`GET /books/3/delete`|`DELETE /books/3`|
|`GET /Book/search/파이썬`|`GET /books?keyword=파이썬` (이 문서 실습에서는 `GET /books/search?keyword=파이썬`)|

---

## 4. 실습 — API 만들기

앞에서 배운 `GET`, 경로 파라미터, 쿼리 파라미터만으로 진행합니다. 데이터 저장(POST)과 검증(Pydantic)은 「요청 데이터와 검증」에서 다루므로, 여기서는 **인메모리 데이터**를 미리 정의해 두고 조회 기능만 만듭니다.

### 실습 구성

실습은 **기본**과 **확장**으로 나뉩니다. 제목 앞의 `[기본]`, `[확장]`으로 구분합니다.

|구분|실습|안내|
|---|---|---|
|기본|실습 1~6, 6-0 정적 파일 제공 설정|모두 진행합니다. 다음 문서는 기본 실습을 끝낸 상태에서 이어집니다|
|확장|심화 실습 1~2, 웹 실습 0~6, 웹 실습 심화|기본 실습을 끝내고 시간이 남을 때 합니다|

> **참고:** 확장 실습을 하지 않아도 다음 문서를 진행할 수 있습니다. 대신 **6-0은 웹 실습을 하지 않더라도 반드시 합니다.** 다음 문서부터 `main.py`가 `static` 폴더를 사용하므로, 폴더가 없으면 서버가 `RuntimeError: Directory 'static' does not exist` 오류를 내고 켜지지 않습니다.

### Swagger UI 사용법 

아래 실습의 **확인** 항목에 나오는 "문서에서 실행한다"는 말은 **Swagger UI에서 엔드포인트를 직접 호출해 본다**는 뜻입니다. 절차는 항상 같습니다.

1. 서버가 켜져 있는지 확인합니다. (터미널에 `fastapi dev main.py` 실행 중)
2. 브라우저에서 `http://127.0.0.1:8000/docs` 를 엽니다.
3. 실행할 엔드포인트 줄(예: `GET /books`)을 **클릭해 펼칩니다.**
4. 오른쪽 위 **`Try it out`** 버튼을 누릅니다. 파라미터 입력칸이 **편집 가능한 상태** 로 바뀝니다.
5. 파라미터가 있으면 값을 입력합니다. (예: `book_id`에 `2`, `keyword`에 `파이썬`)
6. 파란색 **`Execute`** 버튼을 누릅니다.
7. 아래 **`Server response`** 영역에서 두 가지를 확인합니다.

|확인할 것|위치|예시|
|---|---|---|
|**`Code`**|응답 표 왼쪽 열|`200`, `404`, `422`|
|**`Response body`**|응답 표 오른쪽 아래|실제로 돌아온 JSON|

> **참고:** 코드를 고친 뒤에는 브라우저를 **새로고침(`F5`)** 해야 `/docs`에 반영됩니다.
> `fastapi dev`가 서버를 자동 재시작해도, 이미 열려 있는 문서 화면은 자동으로 갱신되지 않습니다.

> **참고:** `Execute`를 누르면 `Curl` 영역에 실제로 나간 요청 주소가 표시됩니다.
> 그 주소를 복사해 브라우저 주소창에 붙여 넣어도 같은 결과가 나옵니다. (`GET`인 경우)
> 앞에서 Open-Meteo를 호출했던 것과 똑같은 방식입니다.

### 공통 준비 데이터

`main.py` 상단(엔드포인트 위)에 붙입니다.

```python
books = [
    {"id": 1, "title": "파이썬 입문", "author": "김철수", "year": 2021},
    {"id": 2, "title": "FastAPI 실전", "author": "이영희", "year": 2023},
    {"id": 3, "title": "파이썬 웹개발", "author": "김철수", "year": 2022},
    {"id": 4, "title": "데이터 분석 기초", "author": "박민수", "year": 2020},
    {"id": 5, "title": "FastAPI로 배우는 백엔드", "author": "이영희", "year": 2024},
]
```

---

### [기본] 실습 1. 서버 상태·정보 엔드포인트

**목표:** 엔드포인트 추가와 반환 데이터 구성에 익숙해진다.

**요구사항**
- `GET /health` : `{"status": "ok"}`를 반환한다.
- `GET /info` : 앱 이름과 버전을 담은 딕셔너리를 반환한다. (값은 자유)

**결과 코드**

```python
@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/info")
def info():
    return {"name": "도서 관리 API", "version": "0.1.0"}
```

**확인:** `/docs`를 새로고침하면 `GET /health`와 `GET /info` 두 줄이 새로 나타난다. 각각 펼쳐 `Try it out` → `Execute`를 누르면 `Code`가 `200`이고 `Response body`에 위 딕셔너리가 그대로 보인다.

---

### [기본] 실습 2. 도서 전체 목록 조회

**목표:** 리스트 데이터를 그대로 응답으로 반환한다.

**요구사항**
- `GET /books` : `books` 전체를 반환한다.

**힌트:** 함수에서 `return books`.

**결과 코드**

```python
@app.get("/books")
def list_books():
    return books
```

**확인:** `/docs`에서 `GET /books`를 펼쳐 `Try it out` → `Execute`를 누른다. `Code`가 `200`이고 `Response body`에 도서 5권이 배열 `[ ... ]` 로 모두 나온다.

---

### [기본] 실습 3. 도서 단건 조회 (경로 파라미터)

**목표:** 경로 파라미터로 특정 자원을 지정한다.

**요구사항**
- `GET /books/{book_id}` : `book_id`와 일치하는 도서 하나를 반환한다.
- 일치하는 도서가 없으면 `{"error": "not found"}`를 반환한다. (정식 404 처리는 「요청 데이터와 검증」에서 다룸)

**결과 코드**

```python
@app.get("/books/{book_id}")
def read_book(book_id: int):
    for book in books:
        if book["id"] == book_id:
            return book
    return {"error": "not found"}
```

**확인:** `/docs`에서 `GET /books/{book_id}`를 펼쳐 `Try it out`을 누르고, `book_id` 칸에 값을 넣어 `Execute`한다.

|입력값|`Code`|`Response body`|
|---|---|---|
|`2`|`200`|`{"id": 2, "title": "FastAPI 실전", ...}` 1건|
|`99`|`200`|`{"error": "not found"}`|
|`abc`|`422`|`detail` 배열 (정수로 변환 실패)|

---

### [기본] 실습 4. 제목 검색 (쿼리 파라미터)

**목표:** 쿼리 파라미터로 목록을 필터링한다.

**요구사항**
- `GET /books/search?keyword=...` : 제목(`title`)에 `keyword`가 포함된 도서만 반환한다.
- `keyword`가 없으면 전체를 반환한다. (기본값 `""`)

**힌트:** `if keyword in book["title"]`로 걸러 새 리스트를 만든다.

**결과 코드**

```python
@app.get("/books/search")
def search_books(keyword: str = ""):
    if not keyword:
        return books
    return [b for b in books if keyword in b["title"]]
```

> **가장 많이 틀리는 부분 — 선언 순서**
> `/books/search`는 반드시 `/books/{book_id}`보다 **먼저** 선언해야 합니다.
> 순서가 반대면 `search`라는 문자열이 `{book_id}` 자리로 들어가 정수 변환에 실패해 `422` 오류가 납니다.
> 실습 5·6의 `/books/filter`, `/books/page`도 같은 이유로 `/books/{book_id}` **위**에 둡니다.
> 완성된 순서는 [5. 전체 완성 코드](#5-전체-완성-코드-mainpy)에서 확인하세요.

**확인:** `/docs`에서 `GET /books/search`를 펼쳐 `Try it out` → `keyword` 칸에 `파이썬` 입력 → `Execute`. `Code`가 `200`이고 `Response body`에 "파이썬 입문", "파이썬 웹개발" 2건이 나온다. `keyword`를 비우고 실행하면 5권 전체가 나온다.

---

### [기본] 실습 5. 저자 필터와 연도 정렬 (다중 쿼리 파라미터)

**목표:** 여러 쿼리 파라미터를 조합한다.

**요구사항**
- `GET /books/filter?author=...&sort=...`
  - `author`가 주어지면 해당 저자의 도서만 남긴다. 없으면 전체 대상.
  - `sort`가 `year`이면 출판연도 **오름차순**으로 정렬해 반환한다. 그 외 값이면 정렬하지 않는다.

**힌트:** 필터로 리스트를 만든 뒤 `sorted(결과, key=lambda b: b["year"])`.

**결과 코드**

```python
@app.get("/books/filter")
def filter_books(author: str = "", sort: str = ""):
    result = books
    if author:
        result = [b for b in result if b["author"] == author]
    if sort == "year":
        result = sorted(result, key=lambda b: b["year"])
    return result
```

**확인:** `/docs`에서 `GET /books/filter`를 펼쳐 `Try it out` → `author`에 `김철수`, `sort`에 `year` 입력 → `Execute`. `Code`가 `200`이고 `Response body`에 "파이썬 입문(2021)", "파이썬 웹개발(2022)" 순서로 2건이 나온다. `sort`를 비우면 원래 순서(2021, 2022)로, `author`도 비우면 5권 전체가 나온다.

---

### [기본] 실습 6. 페이지네이션

**목표:** 목록을 나눠서 반환한다.

**요구사항**
- `GET /books/page?skip=0&limit=2` : `skip`개를 건너뛰고 `limit`개만 반환한다.
- 기본값은 `skip=0`, `limit=2`.

**힌트:** 리스트 슬라이싱 `books[skip: skip + limit]`.

**결과 코드**

```python
@app.get("/books/page")
def page_books(skip: int = 0, limit: int = 2):
    return books[skip: skip + limit]
```

**확인:** `/docs`에서 `GET /books/page`를 펼쳐 `Try it out` → `skip`에 `2`, `limit`에 `2` 입력 → `Execute`. `Response body`에 3~4번째 도서("파이썬 웹개발", "데이터 분석 기초")만 나온다. `skip=0`이면 1~2번째, `skip=4`면 5번째 1건만 나온다.

---

### [확장] 심화 실습 1. 정렬 방향 선택

> **참고:** 심화 실습 1·2는 확장 실습입니다. 기본 실습 1~6을 끝내고 시간이 남을 때 합니다. 결과는 [5. 전체 완성 코드](#5-전체-완성-코드-mainpy)에 넣지 않았습니다.
> 「요청 데이터와 검증」은 전체 완성 코드에서 이어지므로 심화를 건너뛰어도 다음 문서를 진행할 수 있습니다. 그 문서의 전체 완성 코드를 붙여 넣으면 여기서 바꾼 두 함수는 기본 형태로 돌아갑니다.

**목표:** 기본값이 있는 쿼리 파라미터를 추가해, 값을 보내지 않는 기존 요청의 결과는 그대로 두면서 새 옵션을 연다.

**요구사항**
- 실습 5의 `GET /books/filter`에 `order` 쿼리 파라미터를 추가한다.
- `order`가 `desc`이면 출판연도 **내림차순**(큰 연도 먼저), 그 외 값이거나 보내지 않으면 **오름차순**으로 정렬한다.
- `order`는 `sort=year`일 때만 효과가 있다. 정렬하지 않으면 무시한다.
- 기존 주소 `/books/filter?author=김철수&sort=year`의 결과는 바뀌지 않아야 한다.

**힌트:** `sorted()`에는 `reverse` 인자가 있고, `reverse=True`이면 큰 값부터 정렬한다. `order == "desc"`는 그 자체가 `True` 또는 `False`인 값이라 `reverse=`에 바로 넣을 수 있다. 기본값을 `"asc"`로 두면 `order`를 보내지 않는 요청은 지금처럼 오름차순이 된다.

**결과 코드** (`main.py`의 `filter_books()`를 교체)

```python
@app.get("/books/filter")
def filter_books(author: str = "", sort: str = "", order: str = "asc"):
    result = books
    if author:
        result = [b for b in result if b["author"] == author]
    if sort == "year":
        result = sorted(result, key=lambda b: b["year"], reverse=(order == "desc"))
    return result
```

|부분|의미|
|---|---|
|`order: str = "asc"`|보내지 않으면 `"asc"`가 들어간다. 웹 실습 5의 `static/05-filter.html`은 `order`를 보내지 않으므로 화면 결과가 바뀌지 않는다|
|`reverse=(order == "desc")`|`order`가 정확히 `"desc"`일 때만 `True`가 되어 내림차순으로 정렬한다|

> **참고:** `/docs`에서 `GET /books/filter`를 펼쳐 `Try it out`을 누르면 `order` 칸에 기본값 `asc`가 **미리 들어 있습니다.** 내림차순을 보려면 그 값을 지우고 `desc`를 입력합니다.
> 칸을 비운 채 실행하면 `Curl` 영역의 주소에서 `order`가 빠지고, 서버는 기본값 `asc`를 씁니다.

**확인:** `/docs`를 새로고침하고 `GET /books/filter` → `Try it out`. 아래 값을 넣고 `Execute`한다. `Code`는 모두 `200`이다.

|`author`|`sort`|`order`|`Response body` 순서|
|---|---|---|---|
|`이영희`|`year`|`desc`|"FastAPI로 배우는 백엔드(2024)", "FastAPI 실전(2023)"|
|`이영희`|`year`|`asc`|"FastAPI 실전(2023)", "FastAPI로 배우는 백엔드(2024)"|
|`이영희`|`year`|(비움)|`asc`와 같다|
|(비움)|`year`|`desc`|5권 전체가 2024, 2023, 2022, 2021, 2020 순|
|`이영희`|(비움)|`desc`|원래 순서 2023, 2024. 정렬하지 않으므로 `order`는 무시된다|
|`이영희`|`year`|`DESC`|오름차순. 대문자 `DESC`는 `"desc"`와 같은 값이 아니다|

---

### [확장] 심화 실습 2. 대소문자 구분 없는 검색

**목표:** 두 값을 비교하기 전에 같은 형태로 맞추는 방법을 익힌다.

**요구사항**
- 실습 4의 `GET /books/search`가 영문 대소문자를 구분하지 않고 검색하게 한다.
- `fastapi`, `FASTAPI`, `FastAPI` 중 무엇을 넣어도 같은 결과가 나와야 한다.

**힌트:** 문자열의 `.lower()`는 영문 대문자를 소문자로 바꾼 **새 문자열**을 돌려준다. 검색어와 제목을 **둘 다** 소문자로 바꾼 뒤 비교한다. 한쪽만 바꾸면 비교 결과가 여전히 `False`다. 터미널에서 `python`을 실행하고 `>>>` 뒤에 아래 세 줄을 차례로 입력하면 차이가 보인다. 끝낼 때는 `exit()`를 입력한다.

```python
>>> "FastAPI 실전".lower()
'fastapi 실전'
>>> "fastapi" in "FastAPI 실전"
False
>>> "fastapi" in "FastAPI 실전".lower()
True
```

**결과 코드** (`main.py`의 `search_books()`를 교체)

```python
@app.get("/books/search")
def search_books(keyword: str = ""):
    if not keyword:
        return books
    kw = keyword.lower()
    return [b for b in books if kw in b["title"].lower()]
```

검색어는 도서마다 바뀌지 않으므로 반복문 밖에서 `kw`로 한 번 바꿔 둡니다. `b["title"].lower()`는 비교할 때 쓰고 버리는 값이므로 `books`에 저장된 제목과 응답의 제목은 원래 표기 그대로 나옵니다.

**확인:** `/docs`를 새로고침하고 `GET /books/search` → `Try it out` → `keyword`에 아래 값을 넣고 `Execute`한다. `Code`는 모두 `200`이다.

|`keyword`|바꾸기 전 (실습 4 코드)|바꾼 뒤|
|---|---|---|
|`fastapi`|`[]` (0건)|"FastAPI 실전", "FastAPI로 배우는 백엔드" 2건|
|`FASTAPI`|`[]` (0건)|같은 2건|
|`api`|`[]` (0건)|같은 2건|
|`FastAPI`|2건|같은 2건|
|`파이썬`|"파이썬 입문", "파이썬 웹개발" 2건|같은 2건. 한글에는 대소문자가 없어 결과가 같다|

> **참고:** 6절의 웹 실습 4(확장)를 이미 만들었다면 화면에서도 확인할 수 있습니다. 웹 실습 4의 검색 화면(`http://127.0.0.1:8000/static/04-search.html`)은 같은 엔드포인트를 부릅니다. 입력칸에 `fastapi`를 넣고 `검색` 버튼을 누르면 `FastAPI 실전 - 이영희`, `FastAPI로 배우는 백엔드 - 이영희` 두 줄이 나옵니다. 심화 실습 2를 적용하기 전에는 같은 입력에 아무것도 나오지 않습니다.

---

## 5. 전체 완성 코드 (main.py)

기본 실습(실습 1~6, 6-0)을 합친 최종 `main.py`입니다. 앞의 개념 예제와 겹치는 `/books` 정의는 이 버전으로 통합합니다.
`StaticFiles` 두 줄은 6-0에서 추가하는 코드입니다. 이 코드를 붙여 넣기 전에 `main.py`와 같은 위치에 `static` 폴더를 먼저 만듭니다.
리터럴 경로(`/books/search`, `/books/filter`, `/books/page`)가 `/books/{book_id}`보다 **위**에 있는 순서에 주의합니다.

```python
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

books = [
    {"id": 1, "title": "파이썬 입문", "author": "김철수", "year": 2021},
    {"id": 2, "title": "FastAPI 실전", "author": "이영희", "year": 2023},
    {"id": 3, "title": "파이썬 웹개발", "author": "김철수", "year": 2022},
    {"id": 4, "title": "데이터 분석 기초", "author": "박민수", "year": 2020},
    {"id": 5, "title": "FastAPI로 배우는 백엔드", "author": "이영희", "year": 2024},
]


@app.get("/")
def read_root():
    return {"message": "FastAPI 첫 서버"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/info")
def info():
    return {"name": "도서 관리 API", "version": "0.1.0"}


@app.get("/books")
def list_books():
    return books


# 리터럴 경로는 /books/{book_id}보다 먼저 선언한다
@app.get("/books/search")
def search_books(keyword: str = ""):
    if not keyword:
        return books
    return [b for b in books if keyword in b["title"]]


@app.get("/books/filter")
def filter_books(author: str = "", sort: str = ""):
    result = books
    if author:
        result = [b for b in result if b["author"] == author]
    if sort == "year":
        result = sorted(result, key=lambda b: b["year"])
    return result


@app.get("/books/page")
def page_books(skip: int = 0, limit: int = 2):
    return books[skip: skip + limit]


@app.get("/books/{book_id}")
def read_book(book_id: int):
    for book in books:
        if book["id"] == book_id:
            return book
    return {"error": "not found"}
```

---

## 6. 웹페이지에서 API 호출하기

앞에서 만든 API를 **브라우저 화면**에서 호출해 결과를 보여주는 정적 웹페이지를 만듭니다.
FastAPI가 정적 파일도 함께 제공하도록 설정하면, 웹페이지와 API가 **같은 주소**(`127.0.0.1:8000`)에서 동작해 별도 설정 없이 `fetch`로 호출할 수 있습니다.

> **주의:** 6-0은 **기본 실습**입니다. 웹 실습 0~6(확장)을 하지 않더라도 6-0은 반드시 끝내고 다음 문서로 넘어갑니다.

### [기본] 6-0. 정적 파일 제공 설정

`main.py` 상단에 아래 두 줄을 추가합니다.

```python
from fastapi.staticfiles import StaticFiles

app.mount("/static", StaticFiles(directory="static"), name="static")
```

> **주의:** `app.mount(...)`는 반드시 `app = FastAPI()` **아래**에 와야 합니다.

그다음 `main.py`와 **같은 위치**에 `static` 폴더를 만듭니다. VS Code 탐색기에서 `01-fastapi-basic` 폴더를 오른쪽 클릭 → `새 폴더` → `static`을 입력합니다.

**확인:** 서버를 켠 터미널에 `RuntimeError: Directory 'static' does not exist`가 나오지 않고 `Application startup complete.`가 나온다. 이 오류가 나오면 `static` 폴더가 `main.py`와 다른 위치에 만들어진 것입니다.

웹 실습(확장)에서 만드는 페이지는 이 `static` 폴더에 저장하고, 서버 실행 후 `http://127.0.0.1:8000/static/파일명.html`로 엽니다.

> **꼭 지켜야 할 점**
> HTML 파일을 탐색기에서 **더블클릭해 `file://`로 열거나**, 다른 포트의 Live Server로 열면
> 브라우저 보안 정책(CORS)에 막혀 호출이 **실패**합니다.
> 반드시 `http://127.0.0.1:8000/static/...` 주소로 여세요.

---

### [확장] 웹 실습 1. 서버 상태 표시 (실습 1 API 사용)

파일: `static/01-status.html` — 페이지가 열리면 `/health`와 `/info`를 자동으로 호출해 표시합니다.

```html
<!DOCTYPE html>
<html lang="ko">
<head><meta charset="utf-8"><title>서버 상태</title></head>
<body>
  <h1>서버 상태</h1>
  <p id="status">확인 중...</p>
  <p id="info"></p>

  <script>
    async function load() {
      const health = await (await fetch("/health")).json();
      const info = await (await fetch("/info")).json();
      document.getElementById("status").textContent = "상태: " + health.status;
      document.getElementById("info").textContent = info.name + " v" + info.version;
    }
    load();
  </script>
</body>
</html>
```

---

### [확장] 웹 실습 2. 도서 전체 목록 (실습 2 API 사용)

파일: `static/02-list.html` — 버튼을 누르면 `/books`를 호출해 목록을 그립니다.

```html
<!DOCTYPE html>
<html lang="ko">
<head><meta charset="utf-8"><title>도서 목록</title></head>
<body>
  <h1>도서 목록</h1>
  <button id="loadBtn">목록 불러오기</button>
  <ul id="result"></ul>

  <script>
    document.getElementById("loadBtn").addEventListener("click", async () => {
      const books = await (await fetch("/books")).json();
      const ul = document.getElementById("result");
      ul.innerHTML = "";
      for (const b of books) {
        const li = document.createElement("li");
        li.textContent = b.id + ". " + b.title + " - " + b.author + " (" + b.year + ")";
        ul.appendChild(li);
      }
    });
  </script>
</body>
</html>
```

---

### [확장] 웹 실습 3. 단건 조회 (실습 3 API 사용)

파일: `static/03-detail.html` — 번호를 입력하면 `/books/{book_id}`를 호출합니다.

```html
<!DOCTYPE html>
<html lang="ko">
<head><meta charset="utf-8"><title>도서 조회</title></head>
<body>
  <h1>도서 단건 조회</h1>
  <input id="bookId" type="number" placeholder="도서 번호">
  <button id="findBtn">조회</button>
  <p id="result"></p>

  <script>
    document.getElementById("findBtn").addEventListener("click", async () => {
      const id = document.getElementById("bookId").value;
      const book = await (await fetch("/books/" + id)).json();
      const p = document.getElementById("result");
      if (book.error) {
        p.textContent = "찾을 수 없습니다.";
      } else {
        p.textContent = book.title + " - " + book.author + " (" + book.year + ")";
      }
    });
  </script>
</body>
</html>
```

---

### [확장] 웹 실습 4. 제목 검색 (실습 4 API 사용)

파일: `static/04-search.html` — 키워드를 입력하면 `/books/search`를 호출합니다.

```html
<!DOCTYPE html>
<html lang="ko">
<head><meta charset="utf-8"><title>도서 검색</title></head>
<body>
  <h1>도서 검색</h1>
  <input id="keyword" type="text" placeholder="제목 키워드">
  <button id="searchBtn">검색</button>
  <ul id="result"></ul>

  <script>
    document.getElementById("searchBtn").addEventListener("click", async () => {
      const kw = document.getElementById("keyword").value;
      const books = await (await fetch("/books/search?keyword=" + encodeURIComponent(kw))).json();
      const ul = document.getElementById("result");
      ul.innerHTML = "";
      for (const b of books) {
        const li = document.createElement("li");
        li.textContent = b.title + " - " + b.author;
        ul.appendChild(li);
      }
    });
  </script>
</body>
</html>
```

> **참고:** `encodeURIComponent`는 한글이나 공백이 들어간 검색어를 주소에 안전하게 실어 보내기 위해 씁니다.

---

### [확장] 웹 실습 5. 저자 필터·정렬 (실습 5 API 사용)

파일: `static/05-filter.html` — 저자와 정렬 기준을 넘겨 `/books/filter`를 호출합니다.

```html
<!DOCTYPE html>
<html lang="ko">
<head><meta charset="utf-8"><title>도서 필터</title></head>
<body>
  <h1>저자 필터·정렬</h1>
  <input id="author" type="text" placeholder="저자 이름">
  <select id="sort">
    <option value="">정렬 안 함</option>
    <option value="year">연도순</option>
  </select>
  <button id="filterBtn">적용</button>
  <ul id="result"></ul>

  <script>
    document.getElementById("filterBtn").addEventListener("click", async () => {
      const author = document.getElementById("author").value;
      const sort = document.getElementById("sort").value;
      const url = "/books/filter?author=" + encodeURIComponent(author) + "&sort=" + sort;
      const books = await (await fetch(url)).json();
      const ul = document.getElementById("result");
      ul.innerHTML = "";
      for (const b of books) {
        const li = document.createElement("li");
        li.textContent = b.title + " - " + b.author + " (" + b.year + ")";
        ul.appendChild(li);
      }
    });
  </script>
</body>
</html>
```

---

### [확장] 웹 실습 6. 페이지네이션 (실습 6 API 사용)

파일: `static/06-page.html` — 이전·다음 버튼으로 `skip` 값을 바꿔 `/books/page`를 호출합니다.

```html
<!DOCTYPE html>
<html lang="ko">
<head><meta charset="utf-8"><title>페이지네이션</title></head>
<body>
  <h1>페이지네이션</h1>
  <button id="prevBtn">이전</button>
  <button id="nextBtn">다음</button>
  <ul id="result"></ul>

  <script>
    let skip = 0;
    const limit = 2;

    async function render() {
      if (skip < 0) skip = 0;
      const books = await (await fetch("/books/page?skip=" + skip + "&limit=" + limit)).json();
      const ul = document.getElementById("result");
      ul.innerHTML = "";
      for (const b of books) {
        const li = document.createElement("li");
        li.textContent = b.id + ". " + b.title;
        ul.appendChild(li);
      }
    }

    document.getElementById("prevBtn").addEventListener("click", () => { skip -= limit; render(); });
    document.getElementById("nextBtn").addEventListener("click", () => { skip += limit; render(); });
    render();
  </script>
</body>
</html>
```

---

### [확장] 웹 실습 0. 시작 페이지

여섯 페이지를 한곳에서 이동할 수 있는 목차 페이지입니다. 파일: `static/index.html`
서버 실행 후 `http://127.0.0.1:8000/static/index.html`로 엽니다.

```html
<!DOCTYPE html>
<html lang="ko">
<head><meta charset="utf-8"><title>도서 관리 API 실습</title></head>
<body>
  <h1>도서 관리 API 실습</h1>
  <ul>
    <li><a href="01-status.html">1. 서버 상태</a></li>
    <li><a href="02-list.html">2. 도서 목록</a></li>
    <li><a href="03-detail.html">3. 단건 조회</a></li>
    <li><a href="04-search.html">4. 제목 검색</a></li>
    <li><a href="05-filter.html">5. 저자 필터·정렬</a></li>
    <li><a href="06-page.html">6. 페이지네이션</a></li>
  </ul>
  <p><a href="/docs">API 자동 문서(Swagger UI) 열기</a></p>
</body>
</html>
```

---

### [확장] 웹 실습 심화

- 웹 실습 2에 각 도서 옆 "상세" 버튼을 만들어 웹 실습 3의 단건 조회와 연결한다.
- 웹 실습 6에서 다음 결과가 **비어 있으면** 다음 버튼을 비활성화한다.
- 검색 결과가 0건일 때 "검색 결과가 없습니다" 문구를 표시한다.

---

## 7. 최종 확인 체크리스트

수업이 끝나기 전에 **기본** 항목을 모두 확인하세요. **확장** 항목은 확장 실습을 한 경우에만 확인합니다.

**API (기본, Swagger UI `/docs`에서 확인)**

- [ ] `GET /` 가 `{"message": "FastAPI 첫 서버"}`를 반환한다
- [ ] `GET /health` 가 `{"status": "ok"}`를 반환한다
- [ ] `GET /info` 가 앱 이름과 버전을 반환한다
- [ ] `GET /books` 가 5권을 모두 반환한다
- [ ] `GET /books/2` 가 도서 1건을 반환한다
- [ ] `GET /books/99` 가 `{"error": "not found"}`를 반환한다
- [ ] `GET /books/abc` 가 `422` 오류를 반환한다
- [ ] `GET /books/search?keyword=파이썬` 이 2건을 반환한다
- [ ] `GET /books/filter?author=김철수&sort=year` 가 연도 오름차순 2건을 반환한다
- [ ] `GET /books/page?skip=2&limit=2` 가 3~4번째 도서를 반환한다
- [ ] `main.py`와 같은 위치에 `static` 폴더가 있고, 서버를 켜면 터미널에 `Application startup complete.`가 나온다 (6-0)

**HTTP 메시지 (기본, 브라우저 개발자 도구에서 확인)**

- [ ] 1절의 Open-Meteo 주소를 `F12` → `Network` 탭을 연 채로 열면, `forecast?latitude=...` 줄의 `Headers` 탭에 `Request Method` `GET`, `Status Code` `200 OK`, `content-type` `application/json; charset=utf-8`이 보인다
- [ ] 주소의 `latitude` 값을 `abc`로 바꾸면 `Status Code`가 `400 Bad Request`로 바뀐다

**웹페이지 (확장, `http://127.0.0.1:8000/static/...`에서 확인)**

- [ ] `01-status.html` — 페이지를 열자마자 상태와 앱 정보가 표시된다
- [ ] `02-list.html` — 버튼을 누르면 도서 5권이 목록으로 표시된다
- [ ] `03-detail.html` — 번호를 넣고 조회하면 해당 도서가 표시된다
- [ ] `04-search.html` — 키워드 검색 결과가 표시된다
- [ ] `05-filter.html` — 저자·정렬 적용 결과가 표시된다
- [ ] `06-page.html` — 이전·다음 버튼으로 페이지가 바뀐다

---

## 8. 정리

- API는 클라이언트의 요청을 서버가 받아 응답하는 구조이며, 우리는 그 서버(**백엔드**)를 만든다.
- FastAPI는 **타입 힌트 기반 자동 검증**과 **자동 문서화**를 제공한다.
- 엔드포인트는 **데코레이터**로 **메서드 + 경로**를 함수에 연결해 만든다.
- **경로 파라미터**는 자원 지정에, **쿼리 파라미터**는 검색·필터에 쓴다.
- 리터럴 경로는 경로 파라미터 경로보다 **먼저** 선언해야 한다.

이 문서에서 작성한 엔드포인트는 아직 데이터를 **실제로 저장하지 않습니다**.
「요청 데이터와 검증」에서는 **Pydantic**으로 요청 데이터를 검증하고 도서를 등록·조회하는 기능을 붙입니다.

---

## 9. 자주 나는 오류와 해결

|증상 / 오류 메시지|원인|해결|
|---|---|---|
|`fastapi: command not found` / `'fastapi'은(는) 내부 또는 외부 명령이 아닙니다`|가상환경이 활성화되지 않았거나 설치 안 됨|프롬프트에 `(.venv)` 확인 후 `pip install "fastapi[standard]"` 재실행|
|`ModuleNotFoundError: No module named 'fastapi'`|다른 파이썬 환경에서 실행 중|가상환경 재활성화, VS Code 우하단 인터프리터를 `.venv`로 변경|
|`Address already in use` / 포트 8000 사용 중|이전 서버가 아직 떠 있음|이전 터미널에서 `Ctrl + C`, 또는 `fastapi dev main.py --port 8001`로 실행|
|`/books/search` 호출 시 `422` 오류|`/books/{book_id}`가 위에 선언됨|리터럴 경로(`search`·`filter`·`page`)를 `{book_id}`보다 **위**로 이동|
|`/docs`에 새 엔드포인트가 안 보임|파일 저장 안 됨 / 서버 미재시작|파일 저장(`Ctrl + S`) 후 터미널에 재시작 로그 확인, 브라우저 새로고침(`Ctrl + F5`)|
|`RuntimeError: Directory 'static' does not exist`|`static` 폴더 없음 또는 위치 오류|`main.py`와 **같은 폴더**에 `static` 폴더 생성|
|웹페이지에서 데이터가 안 나옴 (콘솔에 CORS 오류)|`file://`로 열었거나 다른 포트로 접속|`http://127.0.0.1:8000/static/파일명.html`로 접속|
|웹페이지 버튼을 눌러도 반응 없음|`id` 오타 / 서버 미실행|브라우저 개발자 도구(`F12`) → Console 탭에서 오류 확인|
|한글이 `?`나 깨진 글자로 보임|HTML 인코딩 미지정|`<meta charset="utf-8">` 태그 확인, 파일을 UTF-8로 저장|
|`IndentationError`|들여쓰기 혼용(탭+스페이스)|스페이스 4칸으로 통일|
|개발자 도구 `Network` 목록이 비어 있음|요청을 보낸 뒤에 개발자 도구를 열었음|개발자 도구를 연 상태에서 `F5`로 새로고침|
|`uvicorn: command not found`|가상환경 미활성화 또는 Uvicorn 미설치|`pip install "fastapi[standard]"` 재실행 (Uvicorn이 함께 설치됨)|
|`uvicorn main:app` 실행 시 `Error loading ASGI app`|파일명 또는 변수명 불일치|`main:app`의 `main`은 **파일명**, `app`은 **`app = FastAPI()` 변수명**인지 확인|
|코드를 고쳐도 결과가 그대로임|`fastapi run`으로 실행 중 (자동 재시작 없음)|`Ctrl + C` 후 `fastapi dev main.py`로 다시 실행|

### 문제가 안 풀릴 때

1. 터미널에 찍힌 **빨간 오류 메시지의 마지막 줄**을 먼저 읽습니다. 대부분 원인이 그 줄에 있습니다.
2. 브라우저 문제는 `F12` → **Console** 탭을 확인합니다.
3. 그래도 안 되면 [5. 전체 완성 코드](#5-전체-완성-코드-mainpy)와 본인 코드를 한 줄씩 비교합니다.

---

## 부록

### 용어 사전

|용어|한 줄 정의|
|---|---|
|**API**|프로그램끼리 데이터를 주고받는 규칙|
|**백엔드**|요청을 받아 처리하고 응답을 만드는 서버 쪽 프로그램|
|**HTTP**|클라이언트와 서버가 요청·응답 메시지를 주고받는 약속(프로토콜)|
|**요청 줄**|요청 메시지의 첫 줄. 메서드 + 경로(쿼리 포함) + HTTP 버전|
|**상태 줄**|응답 메시지의 첫 줄. HTTP 버전 + 상태 코드 + 이유 문구 (`HTTP/1.1 200 OK`)|
|**헤더**|요청·응답의 부가 정보. 한 줄에 `이름: 값` 하나|
|**본문**|메시지에 실어 보내는 데이터. `GET` 요청은 비어 있음|
|**`Content-Type`**|본문의 형식을 알리는 헤더 (`application/json; charset=utf-8`)|
|**개발자 도구**|브라우저에 들어 있는 점검 도구. `F12`로 열고 `Network` 탭에서 요청·응답을 봄|
|**REST**|자원마다 주소를 붙이고 할 일을 HTTP 메서드로 나타내는 API 설계 방식|
|**자원 (resource)**|API가 다루는 대상. 도서 API에서는 도서|
|**무상태 (stateless)**|서버가 앞선 요청을 기억하지 않는 성질. 요청마다 필요한 값을 모두 보냄|
|**FastAPI**|파이썬 웹 **프레임워크**. 주소와 함수를 연결하는 규칙·도구 모음|
|**Uvicorn (유비콘)**|**ASGI 웹 서버**. 실제로 포트를 열고 요청을 받아 FastAPI에 전달|
|**ASGI**|웹 서버와 파이썬 앱이 대화하는 표준 규격 (비동기 지원, WSGI의 후속)|
|**`dev`**|`fastapi dev` — **개발용** 실행. 코드 저장 시 자동 재시작, 내 컴퓨터에서만 접속|
|**`run`**|`fastapi run` — **운영/배포용** 실행. 자동 재시작 없음, 외부 기기에서도 접속 가능|
|**`--reload`**|Uvicorn 옵션. 코드가 바뀌면 서버 자동 재시작 (`dev`의 핵심 기능)|
|**`main:app`**|"`main.py` 파일 안의 `app` 객체"를 가리키는 표기|
|**엔드포인트**|요청을 받는 하나의 주소 + 메서드 조합 (예: `GET /books`)|
|**데코레이터**|함수 위의 `@app.get(...)`. 주소와 함수를 연결하는 문법|
|**경로 파라미터**|주소의 일부를 변수로 받는 값 (`/books/{book_id}`)|
|**쿼리 파라미터**|주소 뒤 `?key=value`로 붙는 값 (`/books?keyword=python`)|
|**`reverse`**|`sorted()`의 인자. `True`이면 큰 값부터 정렬(내림차순)|
|**`.lower()`**|영문 대문자를 소문자로 바꾼 새 문자열을 돌려주는 문자열 메서드. 원래 문자열은 바뀌지 않음|
|**Swagger UI**|`/docs`에서 열리는 자동 생성 API 문서·테스트 화면|
|**CORS**|다른 출처(주소·포트)의 요청을 막는 브라우저 보안 정책|

### 명령어·주소 요약

|용도|명령·주소|
|---|---|
|가상환경 활성화 (Windows PowerShell)|`.venv\Scripts\Activate.ps1`|
|가상환경 활성화 (macOS/Linux)|`source .venv/bin/activate`|
|가상환경 비활성화|`deactivate`|
|FastAPI 설치|`pip install "fastapi[standard]"`|
|설치 확인|`pip list`|
|**개발** 서버 실행 (수업용, 자동 재시작 O)|`fastapi dev main.py`|
|**운영** 서버 실행 (배포용, 자동 재시작 X)|`fastapi run main.py`|
|Uvicorn 직접 실행 (예전 방식, `dev`와 동일)|`uvicorn main:app --reload`|
|포트 바꿔 실행|`fastapi dev main.py --port 8001`|
|서버 종료|`Ctrl + C`|
|루트 엔드포인트|`http://127.0.0.1:8000`|
|Swagger UI 자동 문서 (실습 확인용)|`http://127.0.0.1:8000/docs`|
|ReDoc 형식 문서|`http://127.0.0.1:8000/redoc`|
|웹 실습 시작 페이지|`http://127.0.0.1:8000/static/index.html`|

---

**다음 문서:** 「요청 데이터와 검증」

#FastAPI #Python #백엔드 #API #입문 #배포용 #GET #라우팅 #경로파라미터 #쿼리파라미터 #SwaggerUI #fetch #Uvicorn #ASGI
