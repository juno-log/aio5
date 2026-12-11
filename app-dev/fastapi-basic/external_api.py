import asyncio
import json
import os
from pathlib import Path

import httpx
from dotenv import load_dotenv

from schemas import ExternalBook, WeatherResponse

APP_DIR = Path(__file__).resolve().parent
load_dotenv(APP_DIR / ".env")
EXTERNAL_TIMEOUT = float(os.getenv("EXTERNAL_TIMEOUT", "5.0"))

WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
BOOKS_URL = "https://www.googleapis.com/books/v1/volumes"


class ExternalResponseError(Exception):
    pass


async def fetch_json(client: httpx.AsyncClient, url: str, params: dict) -> dict:
    response = await client.get(url, params=params)
    response.raise_for_status()
    try:
        data = response.json()
    except ValueError as exc:
        raise ExternalResponseError("외부 API가 유효한 JSON을 반환하지 않았습니다") from exc
    if not isinstance(data, dict):
        raise ExternalResponseError("외부 API 응답 형식이 올바르지 않습니다")
    return data


async def fetch_weather_raw(latitude: float = 36.8, longitude: float = 127.1) -> dict:
    async with httpx.AsyncClient(timeout=EXTERNAL_TIMEOUT) as client:
        return await fetch_json(client, WEATHER_URL, {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m",
        })


async def fetch_weather(latitude: float, longitude: float) -> WeatherResponse:
    data = await fetch_weather_raw(latitude, longitude)
    try:
        return WeatherResponse(
            latitude=data["latitude"],
            longitude=data["longitude"],
            temperature=data["current"]["temperature_2m"],
            time=data["current"]["time"],
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise ExternalResponseError("날씨 데이터 형식이 올바르지 않습니다") from exc


async def request_books(client: httpx.AsyncClient, keyword: str, limit: int) -> list[ExternalBook]:
    params = {"q": keyword, "maxResults": limit}
    api_key = os.getenv("GOOGLE_BOOKS_API_KEY")
    if api_key:
        params["key"] = api_key
    data = await fetch_json(client, BOOKS_URL, params)

    result = []
    try:
        for item in data.get("items") or []:
            info = item.get("volumeInfo") or {}
            result.append(ExternalBook(
                title=info.get("title") or "제목 없음",
                authors=info.get("authors") or [],
                published_date=info.get("publishedDate") or "",
            ))
    except (AttributeError, TypeError, ValueError) as exc:
        raise ExternalResponseError("도서 데이터 형식이 올바르지 않습니다") from exc
    return result


async def fetch_books(keyword: str, limit: int) -> list[ExternalBook]:
    async with httpx.AsyncClient(timeout=EXTERNAL_TIMEOUT) as client:
        return await request_books(client, keyword, limit)


def load_fallback_books() -> list[ExternalBook]:
    data = json.loads((APP_DIR / "sample_books.json").read_text(encoding="utf-8"))
    return [ExternalBook.model_validate(item) for item in data]


async def fetch_books_multi(keywords: list[str]) -> list[dict]:
    async with httpx.AsyncClient(timeout=EXTERNAL_TIMEOUT) as client:
        # Wait for every request before closing the shared client, even when one fails.
        results = await asyncio.gather(
            *(request_books(client, keyword, 3) for keyword in keywords),
            return_exceptions=True,
        )
    summaries = []
    for keyword, books in zip(keywords, results):
        if isinstance(books, BaseException):
            raise books
        summaries.append({"keyword": keyword, "titles": [book.title for book in books]})
    return summaries
