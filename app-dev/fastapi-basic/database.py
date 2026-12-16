import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import Lock

DATA_FILE = Path(__file__).with_name("books_data.json")

DEFAULT_BOOKS = [
    {"id": 1, "title": "파이썬 입문", "author": "김철수", "year": 2021},
    {"id": 2, "title": "FastAPI 실전", "author": "이영희", "year": 2023},
    {"id": 3, "title": "파이썬 웹개발", "author": "김철수", "year": 2022},
    {"id": 4, "title": "데이터 분석 기초", "author": "박민수", "year": 2020},
    {"id": 5, "title": "FastAPI로 배우는 백엔드", "author": "이영희", "year": 2024},
]
books = [dict(book, tags=[], publisher=None) for book in DEFAULT_BOOKS]
record_lock = Lock()


def load_books() -> None:
    with record_lock:
        try:
            stored = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except FileNotFoundError:
            stored = [dict(book, tags=[], publisher=None) for book in DEFAULT_BOOKS]
            save_books(stored)

        if not isinstance(stored, list):
            raise ValueError("books_data.json에는 도서 배열이 있어야 합니다.")
        books[:] = stored


def save_books(records: list[dict]) -> None:
    """저장을 마친 파일로 교체한 뒤에 메모리의 목록을 갱신합니다."""
    file = NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=DATA_FILE.parent,
        prefix=f".{DATA_FILE.name}.",
        suffix=".tmp",
        delete=False,
    )
    temporary = Path(file.name)
    try:
        with file:
            json.dump(records, file, ensure_ascii=False, indent=2)
            file.write("\n")
        temporary.replace(DATA_FILE)
    finally:
        temporary.unlink(missing_ok=True)
    books[:] = records
