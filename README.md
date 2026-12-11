<h1 align="center">📚 FastAPI 도서 API 실습</h1>
<p align="center">도서 조회와 검색 API를 만들며 FastAPI의 경로·쿼리 파라미터를 익히는 실습 프로젝트</p>

---

## 빠른 시작

Python과 Git이 설치된 환경에서 아래 명령을 PowerShell로 실행합니다.

**1. 저장소 복제 및 가상환경 준비**

```powershell
git clone https://github.com/juno-log/fastAPI.git
cd fastAPI
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install "fastapi[standard]"
```

**2. 개발 서버 실행**

```powershell
cd 01-fastapi-basic
..\.venv\Scripts\python.exe -m fastapi dev main.py
```

> [!TIP]
> 앱은 `static/` 폴더를 상대 경로로 읽습니다. 서버는 `01-fastapi-basic` 폴더에서 실행하세요.

**3. 브라우저에서 확인**

| 화면 | 할 수 있는 일 |
| --- | --- |
| [Swagger UI](http://127.0.0.1:8000/docs) | API 요청을 보내고 응답 확인 |
| [서버 상태 확인](http://127.0.0.1:8000/static/01-status.html) | 서버가 동작하는지 확인 |
| [도서 검색](http://127.0.0.1:8000/static/04-search.html) | 제목에 포함된 단어로 책 검색 |

## API 한눈에 보기

모든 요청은 `GET`입니다. 도서 예제는 `main.py`의 파이썬 리스트에 담겨 있습니다.

| 기능 | 경로 | 예시 |
| --- | --- | --- |
| 목록 | `/books` | 전체 도서 조회 |
| 상세 | `/books/{book_id}` | `/books/1`로 ID가 1인 도서 조회 |
| 검색 | `/books/search` | `?keyword=파이썬`으로 제목 검색 |
| 필터·정렬 | `/books/filter` | `?author=김철수&sort=year`로 저자 필터링 및 출판 연도 오름차순 정렬 |
| 페이지 나누기 | `/books/page` | `?skip=2&limit=2`로 두 권을 건너뛰고 최대 두 권 조회 |

기본 경로 `/`는 시작 메시지, `/health`는 서버 상태, `/info`는 API 이름과 버전을 반환합니다.

> [!NOTE]
> 현재 코드에는 상세 조회 경로가 `{book_id : int}`로 적혀 있습니다. 상세 조회를 실습하려면 데코레이터를 `@app.get("/books/{book_id:int}")`로 수정하세요. 그러면 숫자 ID만 이 경로에 매칭되고, `/books/search`는 검색 라우트로 연결됩니다.

## HTTPX 기초 실습

[3-0. HTTPX 기초 학습 자료](14_fastapi/3-0_httpx%20기초.md)를 따라 외부 서버에 요청을 보내고, 응답을 읽고, 오류를 처리하는 연습입니다.

저장소 루트에서 준비합니다. 기존 가상환경에 HTTPX가 설치돼 있다면 설치 명령은 건너뛰어도 됩니다.

```powershell
.\.venv\Scripts\python.exe -m pip install httpx
cd httpx-basic
```

| 실습 | PowerShell 실행 명령 | 확인할 내용 |
| --- | --- | --- |
| [동기 요청](httpx-basic/01_sync_first.py) | `..\.venv\Scripts\python.exe 01_sync_first.py` | 쿼리 파라미터, 상태 코드, 현재 기온 |
| [응답 읽기](httpx-basic/02_response.py) | `..\.venv\Scripts\python.exe 02_response.py` | 헤더, 본문, JSON, 실제 요청 URL |
| [비동기 요청](httpx-basic/03_async_first.py) | `..\.venv\Scripts\python.exe 03_async_first.py` | `AsyncClient`와 `await` |
| [동시 요청](httpx-basic/04_compare.py) | `..\.venv\Scripts\python.exe 04_compare.py` | 순차 요청과 `asyncio.gather`의 실행 시간 비교 |
| [오류 처리](httpx-basic/05_errors.py) | `..\.venv\Scripts\python.exe 05_errors.py` | 타임아웃, HTTP 상태 오류, 연결 실패 구분 |

> [!NOTE]
> 예제는 Open-Meteo와 httpbin에 직접 요청하므로 인터넷 연결이 필요합니다. `raise_for_status()`를 호출하면 404 같은 HTTP 오류 응답을 예외로 처리할 수 있습니다.

## 저장소 둘러보기

- [도서 API 코드](01-fastapi-basic/main.py) · 라우트와 예제 도서 데이터
- [브라우저 실습 화면](01-fastapi-basic/static/) · 상태 확인, 목록, 상세, 검색, 필터, 페이지 나누기
- [FastAPI 학습 자료](14_fastapi/) · 가상환경, 첫 API 서버, 요청 검증, 외부 API 연동, 테스트, CRUD
