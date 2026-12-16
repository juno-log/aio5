<h1 align="center">📚 FastAPI 도서 API 실습</h1>
<p align="center">FastAPI로 도서 CRUD, 외부 API 연동, Swagger 문서화와 Postman 테스트를 실습하는 프로젝트</p>

---

## 빠른 시작

Python과 Git이 설치된 환경에서 PowerShell로 실행합니다. 이미 저장소를 복제했다면 `aio5\app-dev` 폴더로 이동한 뒤 가상환경을 준비하세요.

```powershell
git clone https://github.com/juno-log/aio5.git
cd aio5\app-dev
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r .\fastapi-basic\requirements.txt
cd fastapi-basic
python -m fastapi dev main.py
```

| 화면 | 할 수 있는 일 |
| --- | --- |
| [Swagger UI](http://127.0.0.1:8000/docs) | 요청을 보내고 응답 확인 |
| [ReDoc](http://127.0.0.1:8000/redoc) | API 설명과 요청·응답 형식 확인 |
| [서버 상태 확인](http://127.0.0.1:8000/static/01-status.html) | 서버가 동작하는지 확인 |
| [도서 검색](http://127.0.0.1:8000/static/04-search.html) | 제목에 포함된 단어로 도서 검색 |

외부 API 실습에는 인터넷 연결이 필요합니다. Google Books API 키나 요청 제한 시간을 설정하려면 `fastapi-basic`에서 `Copy-Item .env.example .env`를 실행한 뒤 `.env`의 `GOOGLE_BOOKS_API_KEY`와 `EXTERNAL_TIMEOUT`을 설정하세요. 키는 로컬 `.env`에 보관하세요.

## API 한눈에 보기

| 메서드와 경로 | 기능 |
| --- | --- |
| `GET /`, `GET /health`, `GET /info` | 기본 메시지, 서버 상태, API 이름과 버전 조회 |
| `GET /books`, `GET /books/{book_id}` | 도서 목록과 단건 조회 |
| `GET /books/search?keyword=파이썬` | 제목에 검색어가 포함된 도서 조회 |
| `GET /books/filter?author=김철수&sort=year` | 저자로 필터링하고 발행 연도순으로 정렬 |
| `GET /books/page?skip=2&limit=2` | 앞의 두 권을 건너뛰고 최대 두 권 조회 |
| `POST /books` | 도서 등록. 성공 시 `201`, 중복 제목이면 `409` |
| `PUT /books/{book_id}` | 도서 정보 전체 교체 |
| `PATCH /books/{book_id}` | 요청에 포함한 필드만 수정 |
| `DELETE /books/{book_id}` | 도서 삭제. 성공 시 응답 본문 없이 `204` |
| `POST /reviews`, `GET /books/{book_id}/reviews` | 도서 리뷰 등록과 조회 |
| `GET /weather`, `GET /weather/raw` | 좌표별 날씨와 외부 API 원본 응답 조회 |
| `GET /books/external`, `GET /books/external/multi` | Google Books 단일·다중 검색 |
| `POST /books/from-external` | 외부 검색 결과를 로컬 도서로 등록 |

### 데이터 저장과 API 문서

- 서버를 처음 시작하면 기본 도서 목록이 `fastapi-basic/books_data.json`에 저장됩니다. 도서 등록·수정·삭제 시 [database.py](fastapi-basic/database.py)가 임시 파일에 전체 목록을 쓴 뒤 기존 JSON을 교체합니다. 서버를 다시 켜면 저장된 도서를 불러옵니다. 리뷰는 메모리에 저장됩니다.
- [main.py](fastapi-basic/main.py)는 [시스템 라우터](fastapi-basic/routers/system.py), [도서 라우터](fastapi-basic/routers/books.py), [외부 연동 라우터](fastapi-basic/routers/external.py)를 연결합니다. 공통 오류 응답은 `status`, `code`, `message`, `detail` 필드를 사용합니다. 대표 코드로 `404 NOT_FOUND`, `409 CONFLICT`, `422 VALIDATION_ERROR`가 있습니다.
- `/weather/raw`는 API 문서에 사용 중단으로 표시됩니다. `/slow-async`와 `/slow-block`은 Swagger UI에서 숨겨져 있고 주소로 직접 호출할 수 있습니다. `/books/external/multi`는 문서에서 `응답 지연` 태그로도 확인할 수 있습니다.

## Postman 실습

### 1. 설치하고 API 가져오기

로컬 FastAPI 서버를 실행한 뒤 [Postman 데스크톱 앱](https://www.postman.com/downloads/)을 엽니다. 웹 앱에서 로컬 서버에 접속하려면 Desktop Agent가 필요합니다.

- **현재 API 명세로 실습 시작** · 브라우저에서 [OpenAPI JSON](http://127.0.0.1:8000/openapi.json)을 열고 전체를 복사합니다. Postman의 **Import**에 JSON을 붙여 넣고 컬렉션으로 가져옵니다. 요청 이름, 설명, 본문 예시를 열어 FastAPI에서 작성한 문서 정보가 어떻게 반영됐는지 확인합니다.
- **저장된 테스트 실행** · **Import**에서 [book-api.postman_collection.json](fastapi-basic/book-api.postman_collection.json)을 선택합니다. **도서 관리 API** 컬렉션에 요청과 테스트 스크립트가 들어 있습니다.

### 2. 서버 주소 설정하기

요청 주소에 `{{baseUrl}}`을 사용하세요. 저장된 컬렉션에는 `baseUrl` 기본값이 `http://127.0.0.1:8000`으로 들어 있습니다. 환경 변수 실습을 하려면 **Environments**에서 `local` 환경을 만든 뒤 `baseUrl`을 같은 주소로 설정하고, 오른쪽 위에서 `local`을 선택합니다. `GET {{baseUrl}}/health`에 **Send**를 눌러 `200 OK`와 `{"status": "ok"}`가 돌아오는지 확인합니다.

### 3. 테스트 스크립트와 일괄 실행

**Scripts → Pre-request**는 요청이 전송되기 전에 실행됩니다. **Scripts → Post-response**에서는 `pm.test`로 응답을 검증하고, 실행 결과를 **Test Results**에서 확인할 수 있습니다. Postman 버전에 따라 응답 검증 탭이 **Tests**로 표시될 수 있습니다.

| 요청 | 확인할 결과 |
| --- | --- |
| `GET /health` | `200`과 `status: "ok"` |
| `GET /books` | `200`, 응답 본문이 배열, 응답 시간 2초 미만 |
| `GET /books/999` | 로컬에 해당 ID가 없을 때 `404`와 응답의 `code: "NOT_FOUND"` |
| `POST /books` | `201`과 숫자 `id`. Pre-request에서 `randomTitle`을 생성하고 요청 본문의 제목에 `{{randomTitle}}`을 사용 |

컬렉션 메뉴에서 **Run collection**을 열고 확인할 요청을 선택합니다. 위 기본 테스트부터 실행해 **Passed**와 **Failed**를 확인합니다. 학습용 대기 요청이 목록에 있는 경우에는 일반 테스트 실행에서 제외합니다. 실패를 확인하는 연습으로 `GET /health`의 기대값을 잠시 `fine`으로 변경해 상태 값 검증이 실패하는지 보고, 다시 `ok`로 되돌려 통과를 확인할 수 있습니다.

### 4. 입력 검증과 등록 후 조회

Collection Runner에서 **심화 - 문서화와 테스트** 폴더를 다음 순서로 실행합니다.

| 순서 | 컬렉션 요청 | 확인할 결과 |
| --- | --- | --- |
| 1 | 도서 등록 — 제목 검증 실패 | `POST /books`에 제목을 빈 문자열로 보냅니다. `422`와 `detail`에 `body.title`이 있는지 확인합니다. |
| 2 | 도서 등록 — 연속 시나리오 | `POST /books`의 제목에 `{{$guid}}`를 사용합니다. `201` 응답의 ID와 제목을 `createdBookId`, `createdBookTitle`에 저장합니다. |
| 3 | 등록한 도서 조회 — ID와 제목 확인 | `GET /books/{{createdBookId}}`가 `200`을 반환하고, 응답의 ID와 제목이 등록 결과와 일치하는지 확인합니다. |

연속 시나리오는 등록 요청을 보내기 전에 이전 ID와 제목을 지웁니다. 등록에 실패하면 Runner에서 조회로 넘어가지 않습니다. 성공한 등록 요청은 로컬 도서 목록에 테스트 데이터를 추가합니다.

### 5. 컬렉션 내보내기

컬렉션 메뉴의 **Export**에서 **Collection v2.1** JSON을 선택합니다. 요청이나 검증 스크립트를 바꿨다면 `app-dev/fastapi-basic/book-api.postman_collection.json`을 갱신해 저장소에 보관합니다.

| 문제가 생겼을 때 | 확인할 항목 |
| --- | --- |
| `Could not send request` 또는 `ECONNREFUSED` | 개발 서버가 켜져 있는지, 선택한 환경의 `baseUrl`이 서버 주소와 같은지 확인 |
| 등록 요청이 `409`를 반환함 | 요청마다 제목이 달라지는지 Pre-request와 본문 변수를 확인 |
| 등록 후 조회가 실패함 | 앞선 등록이 `201`을 반환했는지, `createdBookId`가 저장됐는지 확인 |

## HTTPX 기초 실습

외부 서버에 요청을 보내고 응답을 읽고 오류를 처리하는 연습입니다. 위 빠른 시작에서 설치한 `httpx`를 사용합니다. 새 PowerShell에서는 `aio5/app-dev`에서 가상환경을 활성화한 뒤 실습 폴더로 이동하세요. 같은 터미널에서 이미 활성화했다면 폴더 이동부터 하면 됩니다.

```powershell
.\.venv\Scripts\Activate.ps1
cd httpx-basic
```

| 실습 | PowerShell 실행 명령 | 확인할 내용 |
| --- | --- | --- |
| [동기 요청](httpx-basic/01_sync_first.py) | `python 01_sync_first.py` | 쿼리 파라미터, 상태 코드, 현재 기온 |
| [응답 읽기](httpx-basic/02_response.py) | `python 02_response.py` | 헤더, 본문, JSON, 실제 요청 URL |
| [비동기 요청](httpx-basic/03_async_first.py) | `python 03_async_first.py` | `AsyncClient`와 `await` |
| [동시 요청](httpx-basic/04_compare.py) | `python 04_compare.py` | 순차 요청과 `asyncio.gather`의 실행 시간 비교 |
| [오류 처리](httpx-basic/05_errors.py) | `python 05_errors.py` | 타임아웃, HTTP 상태 오류, 연결 실패 구분 |

> [!NOTE]
> 예제는 Open-Meteo와 httpbin에 직접 요청하므로 인터넷 연결이 필요합니다. `raise_for_status()`를 호출하면 404 같은 HTTP 오류 응답을 예외로 처리할 수 있습니다.

## 저장소 둘러보기

- [FastAPI 실습 코드](fastapi-basic/) · 앱 설정, 데이터 모델, 라우터, 데이터 저장
- [브라우저 실습 화면](fastapi-basic/static/) · 상태 확인, 조회, 등록, 외부 연동
- [API 문서화 규칙](fastapi-basic/문서화-규칙.md) · 엔드포인트 설명과 문서 작성 기준
