from fastapi import APIRouter, HTTPException, Response, status

from database import books, record_lock, save_books
from schemas import BookCreate, BookResponse, BookUpdate, ErrorResponse, ReviewCreate, ReviewResponse

router = APIRouter(tags=["도서"])
NOT_FOUND = {"model": ErrorResponse, "description": "도서를 찾을 수 없습니다"}
INVALID = {"model": ErrorResponse, "description": "입력값 검증 실패"}
CONFLICT = {"model": ErrorResponse, "description": "이미 등록된 제목입니다"}

# 등록과 가져오기가 ID 발급과 중복 검사를 공유합니다.
reviews: list[dict] = []


def get_book_or_404(book_id: int) -> dict:
    """ID로 도서를 찾고, 없으면 404를 반환합니다."""
    for book in books:
        if book["id"] == book_id:
            return book
    raise HTTPException(status_code=404, detail="도서를 찾을 수 없습니다")


# 경로 파라미터(Path Parameter)
@router.get("/books", response_model=list[BookResponse], summary="도서 목록 조회")
def list_books():
    """
    등록된 도서 목록을 반환합니다.

    명시적 오류 상태 코드는 없습니다.
    """
    return books.copy()


@router.post("/books", response_model=BookResponse, status_code=status.HTTP_201_CREATED,
          summary="도서 등록", response_description="등록된 도서 정보",
          responses={409: CONFLICT, 422: INVALID})
def create_book(book: BookCreate):
    """
    새 도서를 등록합니다.

    - **book**: 등록할 도서 정보. 제목은 1~100자이고 발행 연도는 1900~2100입니다.

    같은 제목이 이미 등록되어 있으면 409를 반환합니다.
    """
    with record_lock:
        if any(existing["title"] == book.title for existing in books):
            raise HTTPException(status_code=409, detail="이미 등록된 제목입니다")
        new_id = max(max((existing["id"] for existing in books), default=0),
                     max((review["book_id"] for review in reviews), default=0)) + 1
        new_book = {"id": new_id, **book.model_dump()}
        save_books([*books, new_book])
    return new_book


# 쿼리 파라미터(Query Parameter)
@router.get("/books/search", summary="도서 제목 검색")
def search_books(keyword: str = ""):
    """
    제목에 검색어가 포함된 도서를 조회합니다.

    - **keyword**: 제목에서 찾을 문자열이며, 빈 문자열이면 전체 도서를 반환합니다.

    명시적 오류 상태 코드는 없습니다.
    """
    if not keyword:
        return books.copy()
    return [b for b in books if keyword in b["title"]]
    # 컴프리헨션 코드 풀어보기
    # result = []
    # for b in books:
    #     if keyword in b['title']:
    #         result.append(b)


@router.get("/books/filter", summary="도서 목록 필터링 및 정렬")
def filter_books(author: str = "", sort: str = ""):
    """
    등록된 도서를 저자로 필터링하고 발행 연도로 정렬할 수 있습니다.

    - **author**: 도서의 저자와 정확히 일치시킬 이름이며, 빈 문자열이면 전체 저자를 대상으로 합니다.
    - **sort**: `year`이면 발행 연도 오름차순으로 정렬합니다.

    명시적 오류 상태 코드는 없습니다.
    """
    result = books.copy()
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


@router.get("/books/page", summary="도서 목록 페이지 조회",
            responses={422: INVALID})
def page_books(skip: int = 0, limit: int = 2):
    """
    등록된 도서 목록에서 지정한 구간을 반환합니다.

    - **skip**: 목록을 자르기 시작할 위치이며, 기본값은 0입니다.
    - **limit**: `skip`에 더해 목록을 자를 끝 위치를 정하는 값이며, 기본값은 2입니다.

    명시적 오류 상태 코드는 없습니다.
    """
    return books[skip: skip + limit]


@router.get("/books/{book_id:int}", response_model=BookResponse, summary="도서 단건 조회",
         responses={404: NOT_FOUND})
def read_book(book_id: int):
    """
    ID로 등록된 도서 한 권을 조회합니다.

    - **book_id**: 조회할 도서의 ID.

    해당 ID의 도서가 없으면 404를 반환합니다.
    """
    with record_lock:
        return get_book_or_404(book_id)


@router.put(
    "/books/{book_id:int}",
    response_model=BookResponse,
    summary="도서 전체 수정",
    responses={404: NOT_FOUND, 422: INVALID},
)
def update_book(book_id: int, book: BookCreate):
    """도서 전체를 교체합니다. 생략한 선택 필드는 기본값으로 채웁니다.

    - **book_id**: 수정할 도서의 ID.
    - **book**: 저장할 전체 도서 정보.

    도서가 없으면 404, 입력 검증에 실패하면 422를 반환합니다.
    """
    with record_lock:
        index = books.index(get_book_or_404(book_id))
        updated = {"id": book_id, **book.model_dump()}
        records = books.copy()
        records[index] = updated
        save_books(records)
    return updated


@router.patch(
    "/books/{book_id:int}",
    response_model=BookResponse,
    summary="도서 부분 수정",
    responses={404: NOT_FOUND, 422: INVALID},
)
def patch_book(book_id: int, patch: BookUpdate):
    """보낸 필드만 수정합니다. 출판사에 null을 보내면 출판사 정보를 지웁니다.

    - **book_id**: 수정할 도서의 ID.
    - **patch**: 변경할 필드와 값.

    도서가 없으면 404, 입력 검증에 실패하면 422를 반환합니다.
    """
    changes = patch.model_dump(exclude_unset=True)
    with record_lock:
        current = get_book_or_404(book_id)
        if not changes:
            return current
        index = books.index(current)
        updated = {**current, **changes}
        records = books.copy()
        records[index] = updated
        save_books(records)
    return updated


@router.delete(
    "/books/{book_id:int}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    summary="도서 삭제",
    responses={404: NOT_FOUND},
)
def delete_book(book_id: int):
    """도서를 삭제합니다.

    - **book_id**: 삭제할 도서의 ID.

    성공하면 본문 없이 204, 해당 도서가 없으면 404를 반환합니다.
    """
    with record_lock:
        record = get_book_or_404(book_id)
        records = books.copy()
        records.remove(record)
        save_books(records)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/reviews", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED,  summary="도서 리뷰 등록",
          responses={404: NOT_FOUND, 422: INVALID})
def create_review(review: ReviewCreate):
    """
    등록된 도서에 새 리뷰를 추가합니다.

    - **review**: 도서 ID와 평점 등이 들어 있는 등록용 리뷰 정보.

    리뷰가 가리키는 도서가 없으면 404를 반환합니다.
    """
    with record_lock:
        get_book_or_404(review.book_id)
        new_id = max((existing["id"] for existing in reviews), default=0) + 1
        new_review = {"id": new_id, **review.model_dump()}
        reviews.append(new_review)
    return new_review


@router.get("/books/{book_id:int}/reviews", response_model=list[ReviewResponse], summary="도서 리뷰 목록 조회",
         responses={404: NOT_FOUND})
def list_reviews(book_id: int):
    """
    지정한 도서의 리뷰 목록을 반환합니다.

    - **book_id**: 리뷰를 조회할 도서의 ID.

    해당 ID의 도서가 없으면 404를 반환합니다.
    """
    with record_lock:
        get_book_or_404(book_id)
        return [review for review in reviews if review["book_id"] == book_id]
