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

@app.get("/", tags=["시스템"])
def read_root():
    return {"message": "FastAPI 첫 서버"}


@app.get("/health", tags=["시스템"])
def health():
    # print("hello")
    return {"status": "ok"}


@app.get("/info", tags=["시스템"])
def info():
    return {"name": "도서 관리 API", "version": "0.1.0"}

# 경로 파라미터(Path Parameter)
@app.get("/books",response_model=list[BookResponse], tags=["도서"])
def list_books():
    return books

@app.get("/books/{book_id:int}", response_model=BookResponse, tags=["도서"])
def read_book(book_id: int):
    for book in books:
        if book["id"] == book_id:
            return book
    raise HTTPException(status_code=404, detail="도서를 찾을 수 없습니다")

# 쿼리 파라미터(Query Parameter)
@app.get("/books/search", tags=["도서"])
def search_books(keyword: str = ""):
    if not keyword:
        return books
    return [b for b in books if keyword in b["title"]]
    # 컴프리헨션 코드 풀어보기
    # result = []
    # for b in books:
    #     if keyword in b['title']:
    #         result.append(b)

@app.get("/books/filter", tags=["도서"])
def filter_books(author: str = "", sort: str = ""):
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


@app.get("/books/page", tags=["도서"])
def page_books(skip: int = 0, limit: int = 2):
    return books[skip: skip + limit]

# 등록과 가져오기가 ID 발급과 중복 검사를 공유합니다.
record_lock = Lock()
reviews = []


@app.post("/books", response_model=BookResponse, status_code=status.HTTP_201_CREATED, tags=["도서"])
def create_book(book: BookCreate):
    with record_lock:
        if any(existing["title"] == book.title for existing in books):
            raise HTTPException(status_code=409, detail="이미 등록된 제목입니다")
        new_id = max((existing["id"] for existing in books), default=0) + 1
        new_book = {"id": new_id, **book.model_dump()}
        books.append(new_book)
    return new_book


@app.post("/reviews", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED,  tags=["도서"])
def create_review(review: ReviewCreate):
    read_book(review.book_id)
    with record_lock:
        new_id = max((existing["id"] for existing in reviews), default=0) + 1
        new_review = {"id": new_id, **review.model_dump()}
        reviews.append(new_review)
    return new_review


@app.get("/books/{book_id:int}/reviews", response_model=list[ReviewResponse], tags=["도서"])
def list_reviews(book_id: int):
    read_book(book_id)
    return [review for review in reviews if review["book_id"] == book_id]


@app.get("/slow-async")
async def slow_async():
    await asyncio.sleep(3)
    return {"type": "async", "message": "3초 대기 완료"}


@app.get("/slow-block")
async def slow_block():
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


@app.get("/weather/raw", tags=["외부 연동"])
async def weather_raw():
    try:
        return await fetch_weather_raw()
    except (httpx.HTTPError, ExternalResponseError) as exc:
        raise external_http_error(exc) from None


@app.get("/weather", response_model=WeatherResponse, tags=["외부 연동"])
async def weather(
    latitude: float = Query(default=36.8, ge=-90, le=90),
    longitude: float = Query(default=127.1, ge=-180, le=180),
):
    try:
        return await fetch_weather(latitude, longitude)
    except (httpx.HTTPError, ExternalResponseError) as exc:
        raise external_http_error(exc) from None


@app.get("/books/external", response_model=list[ExternalBook], tags=["외부 연동"])
async def search_external_books(
    keyword: str = Query(min_length=1, pattern=r"\S"),
    limit: int = Query(default=5, ge=1, le=40),
    fallback: bool = False,
):
    try:
        return await fetch_books(keyword.strip(), limit)
    except (httpx.HTTPError, ExternalResponseError) as exc:
        if fallback:
            return load_fallback_books()[:limit]
        raise external_http_error(exc) from None


@app.get("/books/external/multi", tags=["외부 연동"])
async def search_multi(keywords: str = "python,fastapi,django"):
    words = [word.strip() for word in keywords.split(",") if word.strip()]
    start = time.perf_counter()
    try:
        results = await fetch_books_multi(words)
    except (httpx.HTTPError, ExternalResponseError) as exc:
        raise external_http_error(exc) from None
    return {"elapsed_seconds": round(time.perf_counter() - start, 2), "results": results}


@app.post("/books/from-external", response_model=BookResponse, status_code=status.HTTP_201_CREATED, tags=["외부 연동"])
def create_from_external(book: ExternalBook):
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
