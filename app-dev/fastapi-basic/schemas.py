from datetime import date
from typing import Any

from pydantic import BaseModel, Field, field_validator


class Publisher(BaseModel):
    name: str = Field(description="출판사 이름", examples=["한빛미디어"])
    city: str = Field(default="서울", description="출판사 소재 도시", examples=["서울"])


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100,
                       description="도서 제목", examples=["처음 시작하는 FastAPI"])
    author: str = Field(
        min_length=1, max_length=50, description="도서 저자", examples=["빌 루바노빅"]
    )
    year: int = Field(ge=1900, le=2100,
                      description="출판 연도", examples=[2024])
    tags: list[str] = Field(
        default_factory=list, description="도서 태그", examples=[["파이썬", "웹 개발"]]
    )
    publisher: Publisher | None = Field(
        default=None,
        description="출판사 정보",
        examples=[{"name": "한빛미디어", "city": "서울"}],
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "title": "처음 시작하는 FastAPI",
                    "author": "빌 루바노빅",
                    "year": 2024,
                    "tags": ["파이썬", "웹 개발"],
                    "publisher": {"name": "한빛미디어", "city": "서울"},
                }
            ]
        }
    }
    @field_validator("title", mode="before")
    @classmethod
    def strip_title(cls, value):
        if isinstance(value, str):
            value = value.strip()
            if not value:
                raise ValueError("제목은 공백일 수 없습니다")
        return value

    @field_validator("year")
    @classmethod
    def check_not_future(cls, value: int) -> int:
        current_year = date.today().year
        if value > current_year:
            raise ValueError(f"출판연도는 {current_year}년보다 클 수 없습니다")
        return value

    @field_validator("tags")
    @classmethod
    def remove_duplicate_tags(cls, value: list[str]) -> list[str]:
        return list(dict.fromkeys(value))


class BookUpdate(BookCreate):
    title: str | None = Field(default=None, min_length=1, max_length=100, description="수정할 도서 제목")
    author: str | None = Field(default=None, min_length=1, max_length=50, description="수정할 도서 저자")
    year: int | None = Field(default=None, ge=1900, le=2100, description="수정할 출판 연도")
    tags: list[str] | None = Field(default=None, description="교체할 도서 태그")
    publisher: Publisher | None = Field(default=None, description="교체할 출판사 정보")

    @field_validator("title", "author", "year", "tags", mode="before")
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError("이 필드는 null로 비울 수 없습니다")
        return value


class BookResponse(BookCreate):
    id: int = Field(description="도서 ID", examples=[42])


class WeatherResponse(BaseModel):
    latitude: float = Field(description="조회 지점 위도", examples=[37.5665])
    longitude: float = Field(description="조회 지점 경도", examples=[126.978])
    temperature: float = Field(description="현재 기온(섭씨)", examples=[18.5])
    time: str = Field(description="기온 관측 시각", examples=["2024-10-15T14:00"])

#google books 도서검색
class ExternalBook(BaseModel):
    title: str = Field(description="도서 제목", examples=["파이썬으로 시작하는 데이터 분석"])
    authors: list[str] = Field(
        default_factory=list, description="도서 저자 목록", examples=[["김민서", "이준호"]]
    )
    published_date: str = Field(
        default="", description="도서 출판일", examples=["2024-03-15"]
    )


class ReviewCreate(BaseModel):
    book_id: int = Field(description="리뷰 대상 도서 ID", examples=[42])
    rating: int = Field(ge=1, le=5, description="도서 평점", examples=[5])
    comment: str = Field(
        min_length=1,
        max_length=200,
        description="리뷰 내용",
        examples=["실습 예제가 단계별로 나와 있어 따라 하기 쉬웠어요."],
    )


class ReviewResponse(ReviewCreate):
    id: int = Field(description="리뷰 ID", examples=[7])

class ErrorResponse(BaseModel):
    status: int = Field(description="HTTP 상태 코드", examples=[404])
    code: str = Field(description="오류 코드", examples=["NOT_FOUND"])
    message: str = Field(description="오류 메시지", examples=["도서를 찾을 수 없습니다"])
    detail: Any = Field(default=None, description="추가 오류 정보")
