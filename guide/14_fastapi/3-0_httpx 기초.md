# httpx 기초 — 외부 서버에 요청 보내기

> [!warning] 이용 조건
> 본 교육자료는 수강생 개인의 학습 목적에 한하여 이용할 수 있으며, 외부 AI 서비스에 업로드하거나 동영상을 포함한 2차 콘텐츠로 제작·재배포하는 행위를 금지합니다. 예외적 이용은 출처 표기, 비상업적 사용, 강사의 사전 동의를 모두 충족하는 경우에 한하여 허용됩니다.

|항목|내용|
|---|---|
|과정|FastAPI 입문 — 「비동기와 외부 API 연동」 선행 자료|
|주제|httpx로 외부 서버에 요청 보내기, 동기와 비동기, 동시 요청, 오류 처리|
|실습 형태|FastAPI 없이 **파이썬 파일 5개**를 직접 실행|
|선수 조건|「요청 데이터와 검증」 완료, 가상환경(venv) 활성화 가능|
|사용 외부 API|Open-Meteo(날씨, 키 불필요) / httpbin.org(테스트 전용)|

**이 문서를 먼저 하는 이유**

「비동기와 외부 API 연동」에서는 배울 것이 두 가지입니다. **httpx로 외부 서버를 호출하는 법**과 **그것을 FastAPI 안에 넣는 법**입니다. 두 개를 한꺼번에 하면 오류가 났을 때 어느 쪽 문제인지 구분이 안 됩니다.

그래서 이 문서에서는 FastAPI를 쓰지 않습니다. 파이썬 파일을 직접 실행해서 httpx만 익힙니다. 서버도, 브라우저도, `/docs`도 없습니다. 터미널에서 `python 파일이름.py`를 치면 결과가 바로 나옵니다.

| 구분 | 이 문서 | 「비동기와 외부 API 연동」 |
| --- | --- | --- |
| 실행 방법 | `python 01_sync_first.py` | `fastapi dev main.py` |
| 결과 확인 | 터미널 출력 | 브라우저 `/docs` |
| httpx를 쓰는 위치 | 파일 맨 위에서 바로 | FastAPI 엔드포인트 함수 안에서 |
| 배우는 것 | **httpx 자체** | httpx를 **FastAPI에 넣는 법** |

---

## 0. 시작 전 체크리스트

- [ ] 터미널에서 `python --version` 실행 시 3.11 이상이 출력된다
- [ ] 가상환경이 활성화되어 프롬프트 앞에 `(.venv)`가 보인다
- [ ] `pip show httpx` 실행 시 `Name: httpx`가 출력된다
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

### httpx 설치 확인

`httpx`는 「첫 API 서버 만들기」에서 설치한 `fastapi[standard]`에 **이미 포함**되어 있습니다. 확인만 합니다.

```bash
pip show httpx
```

`Name: httpx`와 `Version: 0.28.1`(또는 그 이상)이 출력되면 정상입니다.

아무것도 안 나오면 둘 중 하나입니다. 가상환경이 활성화되지 않았거나, 정말 설치가 안 된 것입니다. 프롬프트 앞에 `(.venv)`가 보이는지 먼저 확인하고, 보이는데도 안 나오면 아래로 설치합니다.

```bash
pip install "httpx[cli]"
```

> **주의 — 따옴표를 빼지 마세요**
> `pip install httpx[cli]`처럼 따옴표 없이 쓰면 PowerShell이 대괄호를 **와일드카드 문자**로 해석해 설치가 실패하거나 엉뚱하게 동작합니다. 대괄호가 들어가는 패키지 이름은 **항상 큰따옴표로 감쌉니다.**

`[cli]`는 무엇인가 하면, 9절에서 쓸 **터미널 명령 도구**를 같이 설치하라는 표시입니다. 이런 추가 항목을 **extras(엑스트라)** 라고 부릅니다.

### 완료 후 폴더 구조

실습이 끝나면 아래 모양이 됩니다. 지금은 `httpx-basic` 폴더만 만들어 두면 됩니다.

```
app-dev/
├── .venv/                  ← 가상환경 (「첫 API 서버 만들기」에서 만든 것)
├── 01-fastapi-basic/       ← 이전 문서 결과물 (이 문서에서는 건드리지 않음)
└── httpx-basic/            ← 이 문서에서 새로 만드는 폴더
    ├── 01_sync_first.py    실습 1
    ├── 02_response.py      실습 2
    ├── 03_async_first.py   실습 3
    ├── 04_compare.py       실습 4 (확장)
    └── 05_errors.py        실습 5 (확장)
```

폴더를 만드는 명령입니다.

```bash
mkdir httpx-basic
cd httpx-basic
```

---

## 1. httpx란 무엇인가

**httpx**는 파이썬에서 **다른 서버에 HTTP 요청을 보내는** 라이브러리입니다.

지금까지 여러분이 만든 FastAPI 서버는 요청을 **받는** 쪽이었습니다. 브라우저가 요청을 보내고 서버가 응답했습니다. httpx는 반대입니다. **내 코드가 요청을 보내는** 쪽이 됩니다.

```
지금까지 (FastAPI)      [브라우저] --요청--> [내 서버]
이 문서 (httpx)         [내 코드] --요청--> [외부 서버]
```

「비동기와 외부 API 연동」에서는 이 둘이 합쳐집니다. 브라우저가 내 서버에 요청하면, 내 서버가 다시 외부 서버에 요청합니다.

```
다음 문서               [브라우저] --> [내 서버] --> [외부 서버]
                                      FastAPI      httpx
```

### 1-1. requests와의 관계

파이썬에서 HTTP 요청 하면 오래도록 `requests`가 표준이었습니다. httpx는 그 사용법을 거의 그대로 물려받았습니다.

```python
# requests
import requests
response = requests.get("https://example.com")
print(response.status_code)

# httpx — 이름만 바뀌었습니다
import httpx
response = httpx.get("https://example.com")
print(response.status_code)
```

그러면 왜 httpx를 쓰는가. **`requests`는 비동기를 지원하지 않기 때문입니다.**

| 라이브러리 | 동기 | 비동기 | 비고 |
| --- | --- | --- | --- |
| `requests` | 지원 | **미지원** | 비동기가 필요하면 다른 라이브러리를 새로 배워야 함 |
| `aiohttp` | 미지원 | 지원 | 동기 작업에는 못 씀 |
| **`httpx`** | **지원** | **지원** | 같은 방식으로 둘 다 처리 |

FastAPI는 비동기 프레임워크입니다. `async def`로 만든 엔드포인트 안에서 `requests`를 쓰면 **비동기의 이점이 전부 사라집니다.** 그래서 FastAPI 공식 문서도 httpx를 씁니다. `fastapi[standard]`에 httpx가 처음부터 들어 있는 이유이기도 합니다.

### 1-2. 핵심 특징

| 특징 | 의미 |
| --- | --- |
| 동기·비동기 모두 지원 | `Client`를 `AsyncClient`로 바꾸고 `async`/`await`만 붙이면 전환됨 |
| `requests`와 유사한 사용법 | 기존 코드를 옮기기 쉬움 |
| HTTP/2 지원 | 최신 통신 규격 사용 가능 (7절) |
| 타입 힌팅 지원 | 편집기 자동 완성이 잘 동작함 |
| CLI 제공 | 파이썬 파일을 만들지 않고 터미널에서 바로 요청 (9절) |

---

## 2. 동기 클라이언트 기본

### 2-1. 가장 짧은 형태

```python
import httpx

response = httpx.get("https://example.com")
print(response.status_code)
```

`httpx.get()`은 요청을 보내고 **응답이 올 때까지 기다렸다가** 결과를 돌려줍니다. 이렇게 기다리는 방식을 **동기(synchronous)** 라고 합니다.

### 2-2. 쿼리 파라미터 전달

주소 뒤에 `?`로 붙이는 값들을 **쿼리 파라미터**라고 합니다. 문자열로 직접 이어 붙일 수도 있지만, `params`에 딕셔너리로 넘기는 것이 안전합니다.

```python
# 권장하지 않는 방법 — 값에 공백이나 한글이 들어가면 깨집니다
httpx.get("https://api.open-meteo.com/v1/forecast?latitude=37.5665&longitude=126.978")

# 권장 방법 — httpx가 알아서 주소로 조립합니다
httpx.get("https://api.open-meteo.com/v1/forecast",
          params={"latitude": 37.5665, "longitude": 126.978})
```

`params`로 넘긴 딕셔너리가 실제로 어떤 주소가 되는지는 `response.request.url`로 확인할 수 있습니다. 실습 2에서 직접 봅니다.

### 2-3. Client 객체 사용

요청을 **여러 번** 보낼 때는 `httpx.Client`를 씁니다.

```python
with httpx.Client(timeout=10.0) as client:
    response1 = client.get("https://example.com")
    response2 = client.get("https://example.com/about")
```

`httpx.get()`은 요청 한 번마다 연결을 새로 만들고 끊습니다. `Client`는 연결을 **재사용**하기 때문에 여러 번 요청할 때 더 빠릅니다. 이 재사용 방식을 **커넥션 풀링(connection pooling)** 이라고 합니다.

`with` 구문을 쓰는 이유는 블록이 끝날 때 연결을 **자동으로 정리**하기 때문입니다. `with` 없이 쓰면 직접 `client.close()`를 불러야 합니다.

---

## 3. 응답 객체 다루기

`httpx.get()`이 돌려주는 것을 **응답 객체(Response)** 라고 합니다. 여기서 필요한 값을 꺼내 씁니다.

| 속성·메서드                  | 돌려주는 것                  | 예시 값                       |
| ----------------------- | ----------------------- | -------------------------- |
| `response.status_code`  | HTTP 상태 코드 (정수)         | `200`, `404`               |
| `response.json()`       | 응답 본문을 파이썬 딕셔너리·리스트로 변환 | `{"current": {...}}`       |
| `response.text`         | 응답 본문을 문자열 그대로          | `'{"latitude":37.55,...'`  |
| `response.content`      | 응답 본문을 바이트로             | `b'{"latitude":...'`       |
| `response.headers`      | 응답 헤더                   | `application/json`         |
| `response.http_version` | 사용된 HTTP 버전             | `HTTP/1.1`, `HTTP/2`       |
| `response.request.url`  | **실제로 나간** 요청 주소        | `...?latitude=37.5665&...` |

> **참고 — `json()`은 메서드, 나머지는 속성입니다**
> `response.status_code`에는 괄호가 없고 `response.json()`에는 괄호가 있습니다. 괄호를 빠뜨리면 값 대신 함수 자체가 출력되어 `<bound method ...>` 같은 알 수 없는 결과가 나옵니다. 가장 흔한 실수입니다.

`response.request.url`은 디버깅에 특히 유용합니다. 외부 API가 예상과 다른 응답을 줄 때, **내가 보낸 주소가 정말 의도한 주소였는지**를 눈으로 확인할 수 있습니다.

---

## 4. 비동기 클라이언트

### 4-1. 왜 비동기인가

외부 서버에 요청을 보내면 응답이 올 때까지 시간이 걸립니다. 수백 밀리초에서 수 초입니다. 이 시간 동안 내 프로그램은 **아무것도 하지 않고 기다립니다.**

요청이 하나면 상관없습니다. 그런데 세 개를 보내야 한다면, 동기 방식은 이렇게 됩니다.

```
동기:    [요청1 대기 1초][요청2 대기 1초][요청3 대기 1초]   총 3초
비동기:  [요청1 대기 1초]
         [요청2 대기 1초]   동시에 진행                     총 1초
         [요청3 대기 1초]
```

기다리는 시간이 겹치기 때문에 훨씬 빠릅니다. 실습 4에서 직접 시간을 재봅니다.

### 4-2. 세 가지 키워드

비동기 코드에는 낯선 키워드가 세 개 나옵니다. 역할이 각각 다릅니다.

```python
import asyncio
import httpx


async def main():                                   # (1) async def
    async with httpx.AsyncClient() as client:       # (2) async with
        response = await client.get("https://example.com")   # (3) await
    print(response.status_code)


asyncio.run(main())                                 # (4) 실행
```

| 키워드 | 붙이는 위치 | 역할 |
| --- | --- | --- |
| `async def` | 함수 정의 앞 | "이 함수는 중간에 멈췄다가 다시 이어질 수 있다"는 표시 |
| `async with` | `AsyncClient`를 열 때 | 비동기용 정리 작업이 필요하므로 `with`가 아닌 `async with` |
| `await` | 시간이 걸리는 호출 앞 | "여기서 기다리는 동안 다른 일을 해도 된다"는 표시 |
| `asyncio.run()` | 최상위에서 한 번 | `async def` 함수를 실제로 실행시킴 |

> **가장 많이 틀리는 부분 — `await`를 빠뜨리기**
> `response = client.get(url)`처럼 `await`를 빼면 오류가 나지 않습니다. 대신 `response`에 응답이 아니라 **코루틴 객체**가 들어갑니다. 그다음 `response.status_code`에서 `AttributeError: 'coroutine' object has no attribute 'status_code'`가 납니다.
> 오류 메시지에 **`coroutine`이라는 단어가 보이면 `await`를 빠뜨린 것**입니다.

### 4-3. 동기 코드를 비동기로 바꾸기

바뀌는 부분은 네 군데뿐입니다.

```python
# 동기
import httpx

def main():
    with httpx.Client() as client:
        response = client.get(url)
    print(response.status_code)

main()
```

```python
# 비동기 — 바뀐 곳만 보면 됩니다
import asyncio
import httpx

async def main():                                 # def -> async def
    async with httpx.AsyncClient() as client:     # with -> async with, Client -> AsyncClient
        response = await client.get(url)          # await 추가
    print(response.status_code)

asyncio.run(main())                               # main() -> asyncio.run(main())
```

---

## 5. 동시에 여러 요청 보내기

`await`를 줄줄이 쓰면 **비동기로 써도 동시에 처리되지 않습니다.**

```python
# 이건 비동기 문법이지만 실제로는 하나씩 순서대로 기다립니다
async with httpx.AsyncClient() as client:
    r1 = await client.get(url1)   # 끝날 때까지 기다림
    r2 = await client.get(url2)   # 그다음 시작
    r3 = await client.get(url3)   # 그다음 시작
```

동시에 보내려면 `asyncio.gather()`로 묶어야 합니다.

```python
async with httpx.AsyncClient() as client:
    r1, r2, r3 = await asyncio.gather(
        client.get(url1),
        client.get(url2),
        client.get(url3),
    )
```

`gather`는 "모아서 한꺼번에"라는 뜻입니다. 넘긴 작업들을 전부 시작시킨 뒤 **전부 끝날 때까지** 기다리고, 결과를 **넘긴 순서대로** 리스트로 돌려줍니다.

개수가 정해져 있지 않다면 `*`를 써서 펼칩니다.

```python
urls = [url1, url2, url3]

async with httpx.AsyncClient() as client:
    responses = await asyncio.gather(*(client.get(url) for url in urls))
```

| 쓰는 법 | 결과 |
| --- | --- |
| `await` 를 한 줄씩 나열 | 순서대로 하나씩 — 시간이 **합산**됨 |
| `asyncio.gather(...)` | 동시에 전부 — **가장 오래 걸리는 것 하나**의 시간 |

---

## 6. 타임아웃과 오류 처리

외부 서버는 **내 통제 밖**입니다. 느려질 수도, 죽을 수도, 주소가 바뀔 수도 있습니다. 아무 처리도 안 하면 내 프로그램이 같이 죽습니다.

### 6-1. 타임아웃

```python
httpx.get("https://example.com", timeout=10.0)        # 요청 하나에만 적용
httpx.Client(timeout=10.0)                            # 이 Client의 모든 요청에 적용
```

단위는 **초**입니다. `timeout=10.0`은 "10초 안에 응답이 없으면 포기한다"는 뜻입니다.

> **주의 — httpx의 기본 타임아웃은 5초입니다**
> `requests`는 기본값이 **무제한**이라 서버가 응답하지 않으면 프로그램이 영원히 멈춥니다. httpx는 5초라 그런 일은 없지만, 느린 API를 부를 때는 5초로 부족할 수 있습니다. **항상 명시적으로 적어 주는 습관**을 들이세요.

### 6-2. 예외 종류

| 예외 | 언제 발생하는가 | 대응 |
| --- | --- | --- |
| `httpx.TimeoutException` | 제한 시간 안에 응답이 안 옴 | 잠시 후 재시도, 또는 대체 데이터 |
| `httpx.ConnectError` | 서버에 연결 자체가 안 됨 (주소 오타, 네트워크 끊김) | 주소 확인 |
| `httpx.HTTPStatusError` | 응답은 왔는데 404·500 등 실패 상태 | 상태 코드별 처리 |
| `httpx.RequestError` | 위 모두의 **부모** — 요청 단계의 모든 오류 | 한꺼번에 잡을 때 |

### 6-3. 상태 코드는 예외가 아닙니다

여기서 헷갈리기 쉽습니다. **404가 와도 httpx는 예외를 던지지 않습니다.** 요청은 성공했고 서버가 "그런 건 없다"고 정상적으로 답한 것이기 때문입니다.

```python
response = httpx.get("https://httpbin.org/status/404")
print(response.status_code)      # 404 — 여기서 예외가 나지 않음
```

실패 상태를 예외로 바꾸고 싶으면 `raise_for_status()`를 직접 불러야 합니다.

```python
response = httpx.get("https://httpbin.org/status/404")
response.raise_for_status()      # 여기서 HTTPStatusError 발생
```

| 코드 | 결과 |
| --- | --- |
| `response.status_code` 만 확인 | 예외 없음. `if response.status_code == 200:` 으로 직접 분기 |
| `response.raise_for_status()` | 400~599면 `HTTPStatusError` 발생 |

---

## 7. HTTP/2

HTTP/2는 HTTP/1.1의 다음 버전입니다. 가장 큰 차이는 **하나의 연결로 여러 요청을 동시에** 주고받을 수 있다는 점입니다(멀티플렉싱). 헤더도 압축해서 보냅니다.

httpx에서 쓰려면 두 가지가 필요합니다.

```bash
pip install "httpx[http2]"
```

```python
with httpx.Client(http2=True) as client:
    response = client.get("https://www.google.com")
    print(response.http_version)      # HTTP/2
```

`http2=True`는 "가능하면 HTTP/2로 하자"는 **제안**입니다. 상대 서버가 지원하지 않으면 조용히 HTTP/1.1로 통신합니다. 오류는 나지 않습니다.

> **참고:** 실제로 확인해 보면 서버마다 다릅니다. `google.com`은 `HTTP/2`로 응답하고, `api.open-meteo.com`은 `HTTP/1.1`로 응답합니다. 어느 쪽인지는 `response.http_version`으로 확인할 수 있습니다.

「비동기와 외부 API 연동」 실습에서는 HTTP/2가 필요하지 않습니다. **이런 것이 있다는 정도만 알고 넘어가면 됩니다.**

---

## 8. 프록시 — 개념만

**프록시(proxy)** 는 "대리인"이라는 뜻입니다. 요청이 목적지에 바로 가지 않고 **중간에 한 번 거쳐 가는** 구조를 말합니다.

같은 "프록시"라는 이름을 쓰지만 **방향이 반대인 두 종류**가 있습니다. 이 둘을 섞으면 계속 헷갈리므로 여기서 확실히 갈라 둡니다.

```
포워드 프록시 — 내가 프록시를 "쓴다" (요청을 보내는 쪽에 붙음)

    [내 코드] ──> [프록시] ──> [외부 API]
                  나가는 요청을 대신 보내 줌

    쓰는 이유: 회사 네트워크 통제, 요청 내용 확인·디버깅


리버스 프록시 — 서비스가 프록시를 "세운다" (요청을 받는 쪽에 붙음)

    [브라우저] ──> [nginx] ──> [FastAPI]
                   들어오는 요청을 받아 뒤로 넘김

    쓰는 이유: 여러 서버에 부하 분산, HTTPS 처리, 정적 파일 서빙
```

| 구분 | 포워드 프록시 | 리버스 프록시 |
| --- | --- | --- |
| 어디에 붙는가 | 요청을 **보내는** 쪽 | 요청을 **받는** 쪽 |
| 누가 설정하는가 | 요청을 보내는 사람(나) | 서비스를 운영하는 사람 |
| 클라이언트가 아는가 | **안다** (내가 직접 지정함) | **모른다** (그냥 주소로 접속할 뿐) |
| 예시 | 회사 방화벽, mitmproxy | nginx, AWS ALB |

코드로 보면 차이는 이 두 줄입니다.

```python
httpx.get("https://example.com")                                  # 직접 연결
httpx.get("https://example.com", proxy="http://localhost:8080")   # 프록시 경유
```

> **주의 — 인터넷에서 찾은 예제 대부분이 지금은 동작하지 않습니다**
> 예전 httpx는 `proxies={"http://": ...}`처럼 **딕셔너리를 받는 복수형** `proxies`를 썼습니다. 이 인자는 **httpx 0.28.0(2024년 11월)에서 완전히 제거**되었습니다. 지금 그대로 쓰면 아래 오류가 납니다.
> ```
> TypeError: Client.__init__() got an unexpected keyword argument 'proxies'
> ```
> 현재 문법은 **문자열 하나를 받는 단수형 `proxy`** 입니다.

이 문서에서는 여기까지 다룹니다. 프록시를 실제로 띄우는 실습은 하지 않습니다. **리버스 프록시는 이후 Docker·nginx 차시에서 직접 세워 봅니다.** 그때 이 과정에서 만든 FastAPI 서버가 nginx 뒤에 붙습니다.

---

## 9. httpx CLI

파이썬 파일을 만들지 않고 **터미널에서 바로** 요청을 보낼 수 있습니다. API가 어떤 응답을 주는지 빠르게 확인할 때 편합니다.

`[cli]`를 넣어 설치한 경우에만 쓸 수 있습니다(0절 참고).

```bash
# GET 요청 (메서드를 안 쓰면 GET입니다)
httpx https://api.open-meteo.com/v1/forecast -p latitude 37.5665 -p longitude 126.978 -p current temperature_2m

# 메서드 지정
httpx https://httpbin.org/post -m POST

# 폼 데이터 보내기
httpx https://httpbin.org/post -d hello world

# HTTP/2 사용
httpx https://www.google.com --http2
```

| 옵션 | 의미 |
| --- | --- |
| `-m`, `--method` | 요청 메서드 (`GET`, `POST`, `PUT`, `DELETE` 등). 생략하면 `GET` |
| `-p`, `--params` | 쿼리 파라미터. `-p 이름 값` 형태로 **띄어쓰기**로 구분 |
| `-d`, `--data` | 폼 데이터 |
| `-j`, `--json` | JSON 본문 |
| `--http2` | HTTP/2로 요청 |

> **주의 — 메서드를 앞에 쓰면 안 됩니다**
> `httpx GET https://example.com`처럼 쓰는 예제를 많이 볼 수 있는데, 현재 httpx CLI에서는 **오류가 납니다.**
> ```
> Usage: httpx [OPTIONS] URL
> Error: Got unexpected extra argument (https://example.com)
> ```
> 올바른 순서는 **주소가 먼저, 옵션이 나중**입니다. `httpx https://example.com -m GET`

---

## 10. 실습

### 실습 구성

실습은 **기본**과 **확장**으로 나뉩니다. 제목 앞의 `[기본]`, `[확장]`으로 구분합니다.

|구분|실습|안내|
|---|---|---|
|기본|실습 1~3|모두 진행합니다|
|확장|실습 4~5|기본 실습을 끝내고 시간이 남을 때 합니다. 같은 내용을 「비동기와 외부 API 연동」 실습 7~8에서 FastAPI 안에서 다시 다룹니다|

> **참고:** 확장 실습을 하지 않아도 「비동기와 외부 API 연동」을 진행할 수 있습니다.


기본 실습은 파일 3개, 확장 실습까지 하면 파일 5개를 만듭니다. 전부 `httpx-basic` 폴더 안에 만들고, 터미널에서 `python 파일이름.py`로 실행합니다.

> **실행 위치 주의**
> 반드시 `httpx-basic` 폴더 **안에서** 실행하세요. 프롬프트가 `(.venv) ...\app-dev\httpx-basic>` 처럼 보여야 합니다.
> 한 단계 위에서 실행하면 `python: can't open file ... No such file or directory` 오류가 납니다.

### [기본] 실습 1. 첫 동기 요청

**목표** — httpx로 외부 서버에서 서울의 현재 기온을 가져옵니다.

**요구사항**

- 파일 이름은 `01_sync_first.py`
- Open-Meteo의 `https://api.open-meteo.com/v1/forecast` 를 호출
- 좌표는 서울(위도 `37.5665`, 경도 `126.9780`), 항목은 `current=temperature_2m`
- 상태 코드, 실제로 나간 주소, 현재 기온을 출력
- 타임아웃 10초

**힌트**

- 쿼리 파라미터는 주소에 직접 붙이지 말고 `params=` 에 딕셔너리로 넘깁니다
- 응답을 딕셔너리로 바꾸려면 `response.json()`
- 기온은 `data["current"]["temperature_2m"]` 에 들어 있습니다
- 단위는 `data["current_units"]["temperature_2m"]` 에 따로 들어 있습니다

**결과 코드**

```python
import httpx

url = "https://api.open-meteo.com/v1/forecast"
params = {
    "latitude": 37.5665,
    "longitude": 126.9780,
    "current": "temperature_2m",
}

response = httpx.get(url, params=params, timeout=10.0)

print("상태 코드:", response.status_code)
print("실제로 나간 주소:", response.request.url)

data = response.json()
print("현재 기온:", data["current"]["temperature_2m"], data["current_units"]["temperature_2m"])
```

**확인**

터미널에서 `python 01_sync_first.py` 를 실행합니다. 아래 세 줄이 나옵니다.

```
상태 코드: 200
실제로 나간 주소: https://api.open-meteo.com/v1/forecast?latitude=37.5665&longitude=126.978&current=temperature_2m
현재 기온: 23.6 °C
```

- `상태 코드`가 `200`이면 성공입니다
- 기온 숫자는 **실행하는 시각에 따라 달라집니다.** `23.6`이 아니어도 정상입니다
- 두 번째 줄에서 확인할 것: 코드에는 `126.9780`이라고 썼는데 주소에는 **`126.978`**로 나옵니다. 파이썬이 숫자 `126.9780`을 읽는 순간 의미 없는 끝자리 `0`을 버리기 때문입니다. 오류가 아닙니다

### [기본] 실습 2. 응답 객체 뜯어보기

**목표** — 응답 객체에서 어떤 값을 꺼낼 수 있는지 전부 확인합니다.

**요구사항**

- 파일 이름은 `02_response.py`
- 실습 1과 같은 주소·파라미터로 요청
- `status_code` / `http_version` / `headers` / `text` / `json()` / `request.url` 을 순서대로 출력
- `text`는 너무 기니까 앞 60자만 출력

**힌트**

- 특정 헤더 하나만 보려면 `response.headers["content-type"]`
- 문자열 앞 60자는 `response.text[:60]`
- `json()`이 무엇을 돌려주는지 보려면 `type(response.json())`

**결과 코드**

```python
import httpx

response = httpx.get("https://api.open-meteo.com/v1/forecast",
                     params={"latitude": 37.5665, "longitude": 126.9780,
                             "current": "temperature_2m"},
                     timeout=10.0)

print("1) status_code :", response.status_code)
print("2) http_version:", response.http_version)
print("3) headers     :", response.headers["content-type"])
print("4) text 앞 60자 :", response.text[:60])
print("5) json() 타입  :", type(response.json()))
print("6) request.url :", response.request.url)
```

**확인**

`python 02_response.py` 를 실행하면 여섯 줄이 나옵니다.

```
1) status_code : 200
2) http_version: HTTP/1.1
3) headers     : application/json; charset=utf-8
4) text 앞 60자 : {"latitude":37.55,"longitude":127.0,"generationtime_ms":0.03
5) json() 타입  : <class 'dict'>
6) request.url : https://api.open-meteo.com/v1/forecast?latitude=37.5665&longitude=126.978&current=temperature_2m
```

확인할 점입니다.

| 줄 | 무엇을 보는가 |
| --- | --- |
| 2 | `HTTP/2`가 아니라 `HTTP/1.1`입니다. 이 서버는 HTTP/2를 쓰지 않습니다 |
| 3 | `application/json`이므로 `.json()`을 쓸 수 있습니다. `text/html`이면 못 씁니다 |
| 4 | `text`는 **문자열**입니다. 맨 앞에 따옴표 없이 `{`로 시작하는 글자들일 뿐입니다 |
| 5 | `json()`은 그 문자열을 **딕셔너리(`dict`)** 로 바꿔 줍니다. 그래서 `data["current"]`가 됩니다 |
| 6 | 내가 보낸 좌표는 `37.5665`인데 4번 줄의 응답에는 `37.55`로 나옵니다. Open-Meteo가 가장 가까운 격자점으로 맞춘 것이며 오류가 아닙니다 |

### [기본] 실습 3. 비동기로 바꾸기

**목표** — 실습 1과 똑같이 동작하는 코드를 비동기 방식으로 다시 씁니다.

**요구사항**

- 파일 이름은 `03_async_first.py`
- `async def main()` 함수를 만들고 그 안에서 요청
- `httpx.AsyncClient`를 `async with`로 사용
- 상태 코드와 현재 기온을 출력
- 파일 맨 아래에서 `asyncio.run(main())`으로 실행

**힌트**

- `import asyncio`가 추가로 필요합니다
- `client.get(...)` 앞에 `await`를 빠뜨리지 마세요
- `print`는 `async with` 블록 밖으로 빼도 됩니다. 응답 객체는 연결이 닫혀도 남아 있습니다

**결과 코드**

```python
import asyncio
import httpx


async def main():
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(
            "https://api.open-meteo.com/v1/forecast",
            params={"latitude": 37.5665, "longitude": 126.9780,
                    "current": "temperature_2m"},
        )
    print("상태 코드:", response.status_code)
    print("현재 기온:", response.json()["current"]["temperature_2m"])


asyncio.run(main())
```

**확인**

`python 03_async_first.py` 를 실행하면 두 줄이 나옵니다.

```
상태 코드: 200
현재 기온: 23.6
```

실습 1과 **결과가 같습니다.** 요청이 하나뿐이면 비동기로 바꿔도 빨라지지 않습니다. 차이는 다음 실습에서 나타납니다.

일부러 틀려 보는 것도 해 보세요. `await`를 지우고 실행하면 아래 오류가 납니다. 「비동기와 외부 API 연동」에서 반드시 한 번은 만나게 될 오류입니다.

```
AttributeError: 'coroutine' object has no attribute 'status_code'
```

### [확장] 실습 4. 동기와 비동기 시간 비교

**목표** — 같은 요청 3개를 동기와 비동기로 각각 보내 걸린 시간을 비교합니다.

**요구사항**

- 파일 이름은 `04_compare.py`
- `https://httpbin.org/delay/1` 을 3번 호출 (이 주소는 **일부러 1초 늦게** 응답합니다)
- 동기 방식으로 3번, 비동기 방식으로 3번 보내고 각각 걸린 시간을 초 단위로 출력
- 비동기는 `asyncio.gather`로 동시에 보낼 것
- 타임아웃은 넉넉히 30초

**힌트**

- 시간 측정은 `import time` 후 `start = time.time()` … `time.time() - start`
- 소수점 둘째 자리까지 출력하려면 `f"{seconds:.2f}초"`
- `gather`에 요청을 펼쳐 넣으려면 `asyncio.gather(*(client.get(url) for url in URLS))`

**결과 코드**

```python
import asyncio
import time
import httpx

URLS = [
    "https://httpbin.org/delay/1",
    "https://httpbin.org/delay/1",
    "https://httpbin.org/delay/1",
]


def run_sync():
    start = time.time()
    with httpx.Client(timeout=30.0) as client:
        codes = [client.get(url).status_code for url in URLS]
    return codes, time.time() - start


async def run_async():
    start = time.time()
    async with httpx.AsyncClient(timeout=30.0) as client:
        responses = await asyncio.gather(*(client.get(url) for url in URLS))
    return [r.status_code for r in responses], time.time() - start


codes, seconds = run_sync()
print(f"동기   {codes}  {seconds:.2f}초")

codes, seconds = asyncio.run(run_async())
print(f"비동기 {codes}  {seconds:.2f}초")
```

**확인**

`python 04_compare.py` 를 실행합니다. 전체가 끝나기까지 7초 정도 걸리니 기다리세요.

```
동기   [200, 200, 200]  4.91초
비동기 [200, 200, 200]  2.22초
```

- 상태 코드는 양쪽 모두 `[200, 200, 200]` 입니다. **결과는 같고 시간만 다릅니다**
- 초는 네트워크 상태에 따라 달라집니다. 숫자가 정확히 같을 필요는 없습니다
- **확인할 것은 비동기가 동기보다 확실히 짧다는 점**입니다. 동기는 1초씩 세 번을 더하므로 3초 이상, 비동기는 세 개가 겹치므로 1초 몇 초대가 나옵니다
- 비동기가 딱 1초가 아닌 이유는 연결을 맺는 시간이 따로 들기 때문입니다

> **참고:** 숫자가 반대로 나오거나 둘이 비슷하다면 `asyncio.gather`를 쓰지 않고 `await`를 한 줄씩 나열했을 가능성이 큽니다. 5절을 다시 보세요.

### [확장] 실습 5. 오류 처리

**목표** — 외부 서버가 실패하는 세 가지 상황을 만들고, 프로그램이 죽지 않게 처리합니다.

**요구사항**

- 파일 이름은 `05_errors.py`
- 세 가지 상황을 순서대로 만들 것
    1. **타임아웃** — `https://httpbin.org/delay/5` 에 `timeout=1.0`
    2. **상태 코드 오류** — `https://httpbin.org/status/404` 에 `raise_for_status()`
    3. **연결 실패** — 존재하지 않는 도메인
- 세 가지 모두 `try` / `except`로 잡고 안내 문구를 출력
- 마지막에 프로그램이 정상적으로 끝났다는 문구 출력

**힌트**

- 각각 `httpx.TimeoutException`, `httpx.HTTPStatusError`, `httpx.ConnectError`
- 404는 예외가 **자동으로 나지 않습니다.** `raise_for_status()`를 직접 불러야 합니다
- 잡은 예외에서 상태 코드를 꺼내려면 `error.response.status_code`

**결과 코드**

```python
import httpx

# 1) 타임아웃 - 5초 걸리는 주소에 1초 제한을 건다
try:
    httpx.get("https://httpbin.org/delay/5", timeout=1.0)
except httpx.TimeoutException:
    print("1) 시간 초과: 외부 서버가 제때 응답하지 않았습니다")

# 2) 상태 코드 오류 - 404를 예외로 바꾼다
try:
    response = httpx.get("https://httpbin.org/status/404", timeout=10.0)
    response.raise_for_status()
except httpx.HTTPStatusError as error:
    print("2) 응답은 왔지만 실패:", error.response.status_code)

# 3) 연결 실패 - 없는 주소
try:
    httpx.get("https://this-domain-does-not-exist-12345.com", timeout=5.0)
except httpx.ConnectError:
    print("3) 연결 실패: 주소를 찾을 수 없습니다")

print("세 가지 모두 프로그램이 죽지 않고 넘어갔습니다")
```

**확인**

`python 05_errors.py` 를 실행하면 네 줄이 나옵니다.

```
1) 시간 초과: 외부 서버가 제때 응답하지 않았습니다
2) 응답은 왔지만 실패: 404
3) 연결 실패: 주소를 찾을 수 없습니다
세 가지 모두 프로그램이 죽지 않고 넘어갔습니다
```

- 마지막 줄이 나오는 것이 핵심입니다. 예외를 잡지 않았다면 첫 번째에서 프로그램이 멈추고 빨간 오류가 출력됩니다
- 2번에서 확인할 것: `raise_for_status()` 줄을 지우고 실행하면 **아무 일도 일어나지 않습니다.** 404는 저절로 예외가 되지 않는다는 뜻입니다

---

## 11. 최종 확인 체크리스트

`httpx-basic` 폴더에서 아래를 순서대로 실행하고 결과를 확인합니다. `(확장)` 줄은 확장 실습을 한 경우에만 확인합니다.

| 실행 명령 | 기대 결과 |
| --- | --- |
| `python 01_sync_first.py` | `상태 코드: 200` 과 기온이 출력된다 |
| `python 02_response.py` | 6줄이 출력되고 5번 줄이 `<class 'dict'>` 이다 |
| `python 03_async_first.py` | `상태 코드: 200` 과 기온이 출력된다 |
| `python 04_compare.py` (확장) | 비동기 시간이 동기 시간보다 **짧다** |
| `python 05_errors.py` (확장) | 4줄이 출력되고 마지막 줄까지 도달한다 |
| `httpx https://api.open-meteo.com/v1/forecast -p latitude 37.5 -p longitude 127 -p current temperature_2m` | `HTTP/1.1 200 OK` 로 시작하는 응답이 출력된다 |

개념 확인입니다. 답이 바로 안 나오면 해당 절로 돌아가세요.

- [ ] `httpx.Client`와 `httpx.AsyncClient`의 차이를 한 문장으로 말할 수 있다 (4절)
- [ ] `await`를 빠뜨렸을 때 나는 오류 메시지를 안다 (4-2절)
- [ ] `await` 세 줄과 `asyncio.gather` 한 줄의 차이를 안다 (5절)
- [ ] 404가 왔을 때 예외가 나는지 안 나는지 안다 (6-3절)
- [ ] 포워드 프록시와 리버스 프록시의 방향 차이를 그림으로 그릴 수 있다 (8절)

---

## 12. 정리

이 문서에서 한 것입니다.

| 항목 | 내용 |
| --- | --- |
| httpx의 위치 | 요청을 **받는** FastAPI와 달리, 요청을 **보내는** 쪽 |
| 동기 | `httpx.get()`, `httpx.Client` — 응답이 올 때까지 기다림 |
| 비동기 | `httpx.AsyncClient` + `async def` / `async with` / `await` |
| 동시 요청 | `asyncio.gather()` — 기다리는 시간이 겹쳐 빨라짐 |
| 오류 처리 | 타임아웃·연결 실패·상태 코드 세 가지를 구분해서 처리 |
| 프록시 | 방향으로 구분. 실습은 이후 nginx 차시에서 |

**「비동기와 외부 API 연동」에서 이어지는 것**

이 문서에서 배운 것이 「비동기와 외부 API 연동」에서 이렇게 쓰입니다.

| 이 문서에서 배운 것 | 「비동기와 외부 API 연동」에서 |
| --- | --- |
| `async with httpx.AsyncClient()` | FastAPI 엔드포인트 함수 **안에서** 똑같이 사용 |
| `params=` 딕셔너리 | Google Books 검색어를 넘길 때 사용 |
| `response.json()` | 외부 응답을 내 앱의 도서 형식으로 **매핑** |
| `timeout=` | `.env` 파일로 빼서 설정값으로 관리 |
| `try` / `except` | 외부 API가 죽었을 때 **대체 데이터(폴백)** 로 넘김 |
| `asyncio.gather()` | 여러 검색어를 동시에 조회 |

「비동기와 외부 API 연동」에서는 이 코드들이 `external_api.py`라는 파일로 따로 분리됩니다. 이 문서에서 만든 파일들과 모양이 크게 다르지 않습니다.

---

## 13. 자주 나는 오류와 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'httpx'` | 가상환경이 활성화되지 않았거나 설치 안 됨 | 프롬프트에 `(.venv)` 확인 후 `pip install "httpx[cli]"` |
| `AttributeError: 'coroutine' object has no attribute 'status_code'` | `await`를 빠뜨림 | `client.get(...)` 앞에 `await` 추가 |
| `SyntaxError: 'await' outside function` | 일반 `def` 함수 안에서 `await` 사용 | 함수 정의를 `async def`로 변경 |
| `RuntimeWarning: coroutine 'main' was never awaited` | `main()`을 그냥 호출함 | `asyncio.run(main())`으로 실행 |
| `TypeError: 'coroutine' object does not support the context manager protocol` | `AsyncClient`를 `with`로 열었음 | `async with`로 변경 |
| `httpx.ConnectError` | 주소 오타, 인터넷 끊김, 방화벽 | 주소를 브라우저에 붙여 넣어 열리는지 확인 |
| `httpx.ReadTimeout` | 제한 시간 안에 응답이 안 옴 | `timeout` 값을 늘리거나 재시도 |
| `TypeError: Client.__init__() got an unexpected keyword argument 'proxies'` | 0.28.0에서 제거된 옛 인자 사용 | `proxies={...}` → `proxy="..."` |
| `python: can't open file '01_sync_first.py'` | 실행 위치가 `httpx-basic` 폴더 밖 | `cd httpx-basic` 후 다시 실행 |
| `httpx` 명령이 없다고 나옴 | `[cli]` 없이 설치됨 | `pip install "httpx[cli]"` 재실행 |
| `Error: Got unexpected extra argument` (CLI) | `httpx GET <주소>` 순서로 씀 | `httpx <주소> -m GET` 순서로 변경 |
| `<bound method Response.json of ...>` 출력 | `response.json` 에 괄호를 빠뜨림 | `response.json()` 으로 수정 |

### 문제가 안 풀릴 때

1. 프롬프트 앞에 `(.venv)`가 있는지 본다
2. `httpx-basic` 폴더 안에서 실행 중인지 본다 (`cd` 로 확인)
3. 오류 메시지의 **마지막 줄**을 읽는다. 파일 이름과 줄 번호가 같이 나온다
4. 오류에 `coroutine`이 보이면 `await` 또는 `async` 문제다

---

## 부록

### 용어 사전

| 용어 | 한 줄 정의 |
| --- | --- |
| **HTTP 클라이언트** | 다른 서버에 요청을 보내는 프로그램 또는 라이브러리 |
| **동기 (Synchronous)** | 앞 작업이 끝나야 다음 작업을 시작하는 방식 |
| **비동기 (Asynchronous)** | 기다리는 동안 다른 작업을 처리하는 방식 |
| **코루틴 (Coroutine)** | `async def`로 만든 함수를 호출했을 때 나오는 "아직 실행되지 않은 작업" |
| **`await`** | 코루틴을 실제로 실행하고 결과를 꺼내는 키워드 |
| **`asyncio.run()`** | 최상위에서 비동기 함수를 실행시키는 함수 |
| **`asyncio.gather()`** | 여러 코루틴을 동시에 실행하고 결과를 순서대로 모으는 함수 |
| **커넥션 풀링** | 연결을 재사용해 속도를 높이는 방식. `Client`가 해 줌 |
| **쿼리 파라미터** | 주소의 `?` 뒤에 오는 `이름=값` 쌍 |
| **타임아웃** | 응답을 기다릴 최대 시간. 넘으면 포기 |
| **상태 코드** | 요청 결과를 나타내는 세 자리 숫자 (`200` 성공, `404` 없음, `500` 서버 오류) |
| **`raise_for_status()`** | 실패 상태 코드를 예외로 바꿔 주는 메서드 |
| **extras** | 패키지 설치 시 대괄호로 지정하는 추가 구성. `httpx[cli]`의 `cli` |
| **HTTP/2** | 하나의 연결로 여러 요청을 동시에 처리하는 HTTP 규격 |
| **포워드 프록시** | 요청을 보내는 쪽에 붙어 나가는 요청을 대신 전달하는 중계 서버 |
| **리버스 프록시** | 요청을 받는 쪽에 붙어 들어오는 요청을 뒤쪽 서버로 넘기는 중계 서버 |

#### 이전 문서 용어 복습

| 용어 | 한 줄 정의 |
| --- | --- |
| **API** | 프로그램끼리 데이터를 주고받는 약속된 창구 |
| **엔드포인트** | 요청을 받는 개별 주소 (`/books`, `/health` 등) |
| **JSON** | 데이터를 주고받는 텍스트 형식. 파이썬 딕셔너리와 모양이 비슷함 |
| **가상환경 (venv)** | 프로젝트별로 패키지를 따로 관리하는 격리 공간 |

### 명령어·주소 요약

|용도|명령·주소|
|---|---|
|가상환경 활성화 (PowerShell)|`.venv\Scripts\Activate.ps1`|
|httpx 설치 여부와 버전 확인|`pip show httpx`|
|CLI 도구를 포함해 httpx 설치|`pip install "httpx[cli]"`|
|HTTP/2 지원을 포함해 설치|`pip install "httpx[http2]"`|
|폴더 만들기|`mkdir httpx-basic`|
|폴더 안으로 이동|`cd httpx-basic`|
|파이썬 파일 실행|`python 01_sync_first.py`|
|터미널에서 GET 요청|`httpx <주소>`|
|메서드를 지정해 요청|`httpx <주소> -m POST`|
|쿼리 파라미터를 붙여 요청|`httpx <주소> -p 이름 값`|
|날씨 조회. 키 불필요. 「비동기와 외부 API 연동」에서도 사용|`https://api.open-meteo.com/v1/forecast`|
|1초 뒤에 응답. 비동기 효과 측정용|`https://httpbin.org/delay/1`|
|5초 뒤에 응답. 타임아웃 실험용|`https://httpbin.org/delay/5`|
|항상 404를 돌려줌. 오류 처리 실험용|`https://httpbin.org/status/404`|
|POST 요청을 그대로 되돌려 줌|`https://httpbin.org/post`|

> **참고:** `httpbin.org`는 테스트 전용 공개 서버입니다. 가끔 느리거나 응답하지 않을 수 있습니다. 실습 4·5가 계속 실패하면 잠시 후 다시 시도하세요.

---

#fastapi #httpx #비동기 #async #외부API #배포용
