import time
from datetime import date

import httpx
from fastapi import APIRouter, HTTPException, Query, status
from pydantic import ValidationError

from external_api import (
    ExternalResponseError,
    fetch_books,
    fetch_books_multi,
    fetch_weather,
    fetch_weather_raw,
    load_fallback_books,
)
from routers.books import create_book
from schemas import BookCreate, BookResponse, ErrorResponse, ExternalBook, WeatherResponse

router = APIRouter()
EXTERNAL_ERRORS = {
    502: {"model": ErrorResponse, "description": "외부 API 오류"},
    504: {"model": ErrorResponse, "description": "외부 API 응답 지연"},
}
INVALID = {"model": ErrorResponse, "description": "입력값 검증 실패"}


def external_http_error(error: Exception) -> HTTPException:
    if isinstance(error, httpx.TimeoutException):
        return HTTPException(status_code=504, detail="외부 API 응답이 지연됩니다")
    if isinstance(error, httpx.HTTPStatusError):
        return HTTPException(status_code=502, detail="외부 API가 오류를 반환했습니다")
    if isinstance(error, ExternalResponseError):
        return HTTPException(status_code=502, detail=str(error))
    return HTTPException(status_code=502, detail="외부 API에 연결할 수 없습니다")


@router.get("/weather/raw", tags=["외부 연동"], summary="날씨 원본 응답 조회", deprecated=True,
    responses=EXTERNAL_ERRORS,
)
async def weather_raw():
    """
    외부 날씨 API의 원본 응답을 반환합니다.

    외부 API 응답이 지연되면 504를, 그 밖의 처리 대상 외부 API 오류에는 502를 반환합니다.
    """
    try:
        return await fetch_weather_raw()
    except (httpx.HTTPError, ExternalResponseError) as exc:
        raise external_http_error(exc) from None


@router.get("/weather", response_model=WeatherResponse, tags=["외부 연동"], summary="좌표별 날씨 조회",
    responses={**EXTERNAL_ERRORS, 422: INVALID},
)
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


@router.get("/books/external", response_model=list[ExternalBook], tags=["외부 연동"], summary="외부 도서 검색",
    responses={**EXTERNAL_ERRORS, 422: INVALID},
)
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


@router.get("/books/external/multi", tags=["외부 연동", "응답 지연"], summary="외부 도서 다중 검색",
    responses=EXTERNAL_ERRORS,
)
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


@router.post("/books/from-external", response_model=BookResponse, status_code=status.HTTP_201_CREATED, tags=["도서"], summary="외부 도서 등록",
          responses={409: {"model": ErrorResponse, "description": "이미 등록된 제목입니다"}, 422: INVALID})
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
