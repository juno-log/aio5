import asyncio
import time
from datetime import date
from pathlib import Path
from threading import Lock

import httpx
from fastapi import FastAPI, HTTPException, Query, status
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError

from external_api import (
    ExternalResponseError,
    fetch_books,
    fetch_books_multi,
    fetch_weather,
    fetch_weather_raw,
    load_fallback_books,
)
from schemas import BookCreate, BookResponse, ExternalBook, ReviewCreate, ReviewResponse, WeatherResponse

tags_metadata = [
    {"name": "도서", "description": "도서 등록, 조회, 검색"},
    {"name": "외부 연동", "description": "Google Books와 날씨 API 연동"},
    {"name": "응답 지연", "description": "대기 시간이 있거나 여러 외부 요청을 보내는 API"},
    {"name": "시스템", "description": "서버 상태 확인"},
]

app = FastAPI(
     openapi_tags=tags_metadata,
     title="도서 관리 API",
     description="도서를 등록·조회하고 외부 검색으로 정보를 가져오는 API",
     version="1.0.0",
     contact={"name": "홍길동", "email": "hong@example.com"},
)

app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")

books = [
    {"id": 1, "title": "파이썬 입문", "author": "김철수", "year": 2021},
    {"id": 2, "title": "FastAPI 실전", "author": "이영희", "year": 2023},
    {"id": 3, "title": "파이썬 웹개발", "author": "김철수", "year": 2022},
    {"id": 4, "title": "데이터 분석 기초", "author": "박민수", "year": 2020},
    {"id": 5, "title": "FastAPI로 배우는 백엔드", "author": "이영희", "year": 2024},
]

@app.get("/", tags=["시스템"], summary="서버 기본 메시지 조회")
def read_root():
    """
    서버의 기본 메시지를 반환합니다.

    명시적 오류 상태 코드는 없습니다.
    """
    return {"message": "FastAPI 첫 서버"}


@app.get("/health", tags=["시스템"], summary="서버 상태 확인")
def health():
    """
    서버 상태를 `ok`로 반환합니다.

    명시적 오류 상태 코드는 없습니다.
    """
    # print("hello")
    return {"status": "ok"}


@app.get("/info", tags=["시스템"], summary="API 정보 조회")
def info():
    """
    API의 이름과 버전을 반환합니다.

    명시적 오류 상태 코드는 없습니다.
    """
    return {"name": "도서 관리 API", "version": "0.1.0"}

# 경로 파라미터(Path Parameter)
@app.get("/books",response_model=list[BookResponse], tags=["도서"], summary="도서 목록 조회")
def list_books():
    """
    등록된 도서 목록을 반환합니다.

    명시적 오류 상태 코드는 없습니다.
    """
    return books

@app.get("/books/{book_id:int}", response_model=BookResponse, tags=["도서"], summary="도서 단건 조회",
         responses={404: {"description": "도서를 찾을 수 없습니다"}})
def read_book(book_id: int):
    """
    ID로 등록된 도서 한 권을 조회합니다.

    - **book_id**: 조회할 도서의 ID.

    해당 ID의 도서가 없으면 404를 반환합니다.
    """
    for book in books:
        if book["id"] == book_id:
            return book
    raise HTTPException(status_code=404, detail="도서를 찾을 수 없습니다")

# 쿼리 파라미터(Query Parameter)
@app.get("/books/search", tags=["도서"], summary="도서 제목 검색")
def search_books(keyword: str = ""):
    """
    제목에 검색어가 포함된 도서를 조회합니다.

    - **keyword**: 제목에서 찾을 문자열이며, 빈 문자열이면 전체 도서를 반환합니다.

    명시적 오류 상태 코드는 없습니다.
    """
    if not keyword:
        return books
    return [b for b in books if keyword in b["title"]]
    # 컴프리헨션 코드 풀어보기
    # result = []
    # for b in books:
    #     if keyword in b['title']:
    #         result.append(b)

@app.get("/books/filter", tags=["도서"], summary="도서 목록 필터링 및 정렬")
def filter_books(author: str = "", sort: str = ""):
    """
    등록된 도서를 저자로 필터링하고 발행 연도로 정렬할 수 있습니다.

    - **author**: 도서의 저자와 정확히 일치시킬 이름이며, 빈 문자열이면 전체 저자를 대상으로 합니다.
    - **sort**: `year`이면 발행 연도 오름차순으로 정렬합니다.

    명시적 오류 상태 코드는 없습니다.
    """
    result = books
    if author:
        result = [b for b in result if b["author"] == author]
    if sort == "year":
        result = sorted(result, key=lambda b: b["year"])
        # 람다함수 풀어보기
        # def get_year(book):
        #     return book["year"]
        # result = sorted(result, key=get_year)
        # books의 여러 항목 중 year항목을 가져오기 위해 람다함수 사용해서 연도 리스트만 축출해서 key로 사용
    return result


@app.get("/books/page", tags=["도서"], summary="도서 목록 페이지 조회")
def page_books(skip: int = 0, limit: int = 2):
    """
    등록된 도서 목록에서 지정한 구간을 반환합니다.

    - **skip**: 목록을 자르기 시작할 위치이며, 기본값은 0입니다.
    - **limit**: `skip`에 더해 목록을 자를 끝 위치를 정하는 값이며, 기본값은 2입니다.

    명시적 오류 상태 코드는 없습니다.
    """
    return books[skip: skip + limit]

# 등록과 가져오기가 ID 발급과 중복 검사를 공유합니다.
record_lock = Lock()
reviews = []


@app.post("/books", response_model=BookResponse, status_code=status.HTTP_201_CREATED, 
          tags=["도서"], summary="도서 등록", response_description="등록된 도서 정보",
          responses={409: {"description": "이미 등록된 제목입니다"}})
def create_book(book: BookCreate):
    """
    새 도서를 등록합니다.

    - **book**: 등록할 도서 정보. 제목은 1~100자이고 발행 연도는 1900~2100입니다.

    같은 제목이 이미 등록되어 있으면 409를 반환합니다.
    """
    with record_lock:
        if any(existing["title"] == book.title for existing in books):
            raise HTTPException(status_code=409, detail="이미 등록된 제목입니다")
        new_id = max((existing["id"] for existing in books), default=0) + 1
        new_book = {"id": new_id, **book.model_dump()}
        books.append(new_book)
    return new_book


@app.post("/reviews", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED,  tags=["도서"], summary="도서 리뷰 등록",
          responses={404: {"description": "도서를 찾을 수 없습니다"}})
def create_review(review: ReviewCreate):
    """
    등록된 도서에 새 리뷰를 추가합니다.

    - **review**: 도서 ID와 평점 등이 들어 있는 등록용 리뷰 정보.

    리뷰가 가리키는 도서가 없으면 404를 반환합니다.
    """
    read_book(review.book_id)
    with record_lock:
        new_id = max((existing["id"] for existing in reviews), default=0) + 1
        new_review = {"id": new_id, **review.model_dump()}
        reviews.append(new_review)
    return new_review


@app.get("/books/{book_id:int}/reviews", response_model=list[ReviewResponse], tags=["도서"], summary="도서 리뷰 목록 조회",
         responses={404: {"description": "도서를 찾을 수 없습니다"}})
def list_reviews(book_id: int):
    """
    지정한 도서의 리뷰 목록을 반환합니다.

    - **book_id**: 리뷰를 조회할 도서의 ID.

    해당 ID의 도서가 없으면 404를 반환합니다.
    """
    read_book(book_id)
    return [review for review in reviews if review["book_id"] == book_id]


@app.get("/slow-async", tags=["학습용", "응답 지연"], summary="비동기 대기 실습", include_in_schema=False)
async def slow_async():
    """
    `asyncio.sleep`으로 3초간 기다린 뒤 완료 메시지를 반환합니다.

    명시적 오류 상태 코드는 없습니다.
    """
    await asyncio.sleep(3)
    return {"type": "async", "message": "3초 대기 완료"}


@app.get("/slow-block", tags=["학습용", "응답 지연"], summary="동기 대기 실습", include_in_schema=False)
async def slow_block():
    """
    `time.sleep`으로 이벤트 루프를 3초간 차단한 뒤 완료 메시지를 반환합니다.

    명시적 오류 상태 코드는 없습니다.
    """
    # 실습용: 이벤트 루프를 막는 동기 호출의 영향을 비교합니다.
    time.sleep(3)
    return {"type": "block", "message": "3초 대기 완료"}


def external_http_error(error: Exception) -> HTTPException:
    if isinstance(error, httpx.TimeoutException):
        return HTTPException(status_code=504, detail="외부 API 응답이 지연됩니다")
    if isinstance(error, httpx.HTTPStatusError):
        return HTTPException(status_code=502, detail="외부 API가 오류를 반환했습니다")
    if isinstance(error, ExternalResponseError):
        return HTTPException(status_code=502, detail=str(error))
    return HTTPException(status_code=502, detail="외부 API에 연결할 수 없습니다")


@app.get("/weather/raw", tags=["외부 연동"], summary="날씨 원본 응답 조회", deprecated=True)
async def weather_raw():
    """
    외부 날씨 API의 원본 응답을 반환합니다.

    외부 API 응답이 지연되면 504를, 그 밖의 처리 대상 외부 API 오류에는 502를 반환합니다.
    """
    try:
        return await fetch_weather_raw()
    except (httpx.HTTPError, ExternalResponseError) as exc:
        raise external_http_error(exc) from None


@app.get("/weather", response_model=WeatherResponse, tags=["외부 연동"], summary="좌표별 날씨 조회")
async def weather(
    latitude: float = Query(default=36.8, ge=-90, le=90),
    longitude: float = Query(default=127.1, ge=-180, le=180),
):
    """
    지정한 위도와 경도의 날씨를 조회합니다.

    - **latitude**: 조회할 위도이며, 범위는 -90~90이고 기본값은 36.8입니다.
    - **longitude**: 조회할 경도이며, 범위는 -180~180이고 기본값은 127.1입니다.

    외부 API 응답이 지연되면 504를, 그 밖의 처리 대상 외부 API 오류에는 502를 반환합니다.
    """
    try:
        return await fetch_weather(latitude, longitude)
    except (httpx.HTTPError, ExternalResponseError) as exc:
        raise external_http_error(exc) from None


@app.get("/books/external", response_model=list[ExternalBook], tags=["외부 연동"], summary="외부 도서 검색")
async def search_external_books(
    keyword: str = Query(min_length=1, pattern=r"\S"),
    limit: int = Query(default=5, ge=1, le=40),
    fallback: bool = False,
):
    """
    외부 도서 API에서 도서를 검색합니다.

    - **keyword**: 외부 API에 전달할 검색어로, 양끝 공백을 제거합니다.
    - **limit**: 조회할 최대 도서 수이며, 범위는 1~40이고 기본값은 5입니다.
    - **fallback**: `True`이면 처리 대상 외부 API 오류 발생 시 대체 도서 목록에서 최대 `limit`권을 반환합니다.

    대체 응답을 사용하지 않는 경우 외부 API 응답이 지연되면 504를, 그 밖의 처리 대상 외부 API 오류에는 502를 반환합니다.
    """
    try:
        return await fetch_books(keyword.strip(), limit)
    except (httpx.HTTPError, ExternalResponseError) as exc:
        if fallback:
            return load_fallback_books()[:limit]
        raise external_http_error(exc) from None


@app.get("/books/external/multi", tags=["외부 연동", "응답 지연"], summary="외부 도서 다중 검색")
async def search_multi(keywords: str = "python,fastapi,django"):
    """
    여러 검색어의 외부 도서 검색 결과와 소요 시간을 반환합니다.

    - **keywords**: 쉼표로 구분한 검색어로, 각 검색어의 양끝 공백을 제거하고 빈 항목은 건너뜁니다.

    외부 API 응답이 지연되면 504를, 그 밖의 처리 대상 외부 API 오류에는 502를 반환합니다.
    """
    words = [word.strip() for word in keywords.split(",") if word.strip()]
    start = time.perf_counter()
    try:
        results = await fetch_books_multi(words)
    except (httpx.HTTPError, ExternalResponseError) as exc:
        raise external_http_error(exc) from None
    return {"elapsed_seconds": round(time.perf_counter() - start, 2), "results": results}


@app.post("/books/from-external", response_model=BookResponse, status_code=status.HTTP_201_CREATED, tags=["도서"], summary="외부 도서 등록",
          responses={409: {"description": "이미 등록된 제목입니다"}})
def create_from_external(book: ExternalBook):
    """
    외부 도서 정보를 변환해 도서 목록에 등록합니다.

    - **book**: 등록할 외부 도서 정보.

    변환한 도서 정보가 등록 모델의 검증을 통과하지 못하면 422를, 같은 제목이 이미 등록되어 있으면 409를 반환합니다.
    """
    year_text = book.published_date[:4]
    year = int(year_text) if year_text.isascii() and year_text.isdigit() else 2000
    if not 1900 <= year <= min(date.today().year, 2100):
        year = 2000
    author = (book.authors[0].strip() if book.authors else "") or "미상"
    try:
        local_book = BookCreate(title=book.title, author=author, year=year, tags=["외부검색"])
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=exc.errors(include_context=False)) from None
    return create_book(local_book)
