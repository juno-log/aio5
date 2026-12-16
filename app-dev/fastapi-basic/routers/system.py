import asyncio
import time

from fastapi import APIRouter

router = APIRouter()


@router.get("/", tags=["시스템"], summary="서버 기본 메시지 조회")
def read_root():
    """
    서버의 기본 메시지를 반환합니다.

    명시적 오류 상태 코드는 없습니다.
    """
    return {"message": "FastAPI 첫 서버"}


@router.get("/health", tags=["시스템"], summary="서버 상태 확인")
def health():
    """
    서버 상태를 `ok`로 반환합니다.

    명시적 오류 상태 코드는 없습니다.
    """
    # print("hello")
    return {"status": "ok"}


@router.get("/info", tags=["시스템"], summary="API 정보 조회")
def info():
    """
    API의 이름과 버전을 반환합니다.

    명시적 오류 상태 코드는 없습니다.
    """
    return {"name": "도서 관리 API", "version": "0.1.0"}


@router.get("/slow-async", tags=["학습용", "응답 지연"], summary="비동기 대기 실습", include_in_schema=False)
async def slow_async():
    """
    `asyncio.sleep`으로 3초간 기다린 뒤 완료 메시지를 반환합니다.

    명시적 오류 상태 코드는 없습니다.
    """
    await asyncio.sleep(3)
    return {"type": "async", "message": "3초 대기 완료"}


@router.get("/slow-block", tags=["학습용", "응답 지연"], summary="동기 대기 실습", include_in_schema=False)
async def slow_block():
    """
    `time.sleep`으로 이벤트 루프를 3초간 차단한 뒤 완료 메시지를 반환합니다.

    명시적 오류 상태 코드는 없습니다.
    """
    # 실습용: 이벤트 루프를 막는 동기 호출의 영향을 비교합니다.
    time.sleep(3)
    return {"type": "block", "message": "3초 대기 완료"}
