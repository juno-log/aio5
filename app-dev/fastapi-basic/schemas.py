from datetime import date

from pydantic import BaseModel, Field, field_validator


class Publisher(BaseModel):
    name: str
    city: str = "서울"


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    author: str = Field(min_length=1, max_length=50)
    year: int = Field(ge=1900, le=2100)
    tags: list[str] = Field(default_factory=list)
    publisher: Publisher | None = None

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


class BookResponse(BookCreate):
    id: int


class WeatherResponse(BaseModel):
    latitude: float
    longitude: float
    temperature: float
    time: str

#google books 도서검색
class ExternalBook(BaseModel):
    title: str
    authors: list[str] = Field(default_factory=list)
    published_date: str = ""


class ReviewCreate(BaseModel):
    book_id: int
    rating: int = Field(ge=1, le=5)
    comment: str = Field(min_length=1, max_length=200)


class ReviewResponse(ReviewCreate):
    id: int
