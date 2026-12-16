from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from database import load_books
from routers import books, external, system
from schemas import ErrorResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


@asynccontextmanager
async def lifespan(_app: FastAPI):
    load_books()
    yield


tags_metadata = [
    {"name": "도서", "description": "도서 등록, 조회, 검색, 수정, 삭제"},
    {"name": "외부 연동", "description": "Google Books와 날씨 API 연동"},
    {"name": "응답 지연", "description": "대기 시간이 있거나 여러 외부 요청을 보내는 API"},
    {"name": "시스템", "description": "서버 상태 확인"},
]

app = FastAPI(
    openapi_tags=tags_metadata,
    title="도서 관리 API",
    description="도서를 등록·조회·수정·삭제하고 외부 검색으로 정보를 가져오는 API",
    version="1.0.0",
    contact={"name": "홍길동", "email": "hong@example.com"},
    lifespan=lifespan,
)
app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")

CODE_BY_STATUS = {
    400: "BAD_REQUEST",
    404: "NOT_FOUND",
    409: "CONFLICT",
    422: "VALIDATION_ERROR",
    502: "BAD_GATEWAY",
    504: "GATEWAY_TIMEOUT",
}


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(_request: Request, exc: StarletteHTTPException):
    detail = exc.detail
    body = ErrorResponse(
        status=exc.status_code,
        code=CODE_BY_STATUS.get(exc.status_code, "ERROR"),
        message=detail if isinstance(detail, str) else "입력값이 올바르지 않습니다",
        detail=None if isinstance(detail, str) else detail,
    )
    return JSONResponse(jsonable_encoder(body), status_code=exc.status_code, headers=exc.headers)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_request: Request, exc: RequestValidationError):
    details = [{name: error[name] for name in ("type", "loc", "msg")} for error in exc.errors()]
    body = ErrorResponse(
        status=422,
        code="VALIDATION_ERROR",
        message="입력값이 올바르지 않습니다",
        detail=details,
    )
    return JSONResponse(jsonable_encoder(body), status_code=422)


app.include_router(system.router)
app.include_router(external.router)
app.include_router(books.router)
