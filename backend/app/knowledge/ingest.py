"""Build the local knowledge index from the PDFs in Books/."""

from __future__ import annotations

from datetime import datetime, timezone

from app.knowledge.catalog import BOOKS, book_path
from app.knowledge.chunk import Passage, passages_from_page
from app.knowledge.extract import extract_pdf_pages
from app.knowledge.store import knowledge_dir, save_index


def ingest_books() -> dict:
    work_dir = knowledge_dir() / "work"
    work_dir.mkdir(parents=True, exist_ok=True)
    passages: list[Passage] = []
    books: list[dict] = []
    for book in BOOKS:
        path = book_path(book)
        record = {
            "id": book.id,
            "title": book.title,
            "file": book.filename,
            "present": path.is_file(),
            "pages": 0,
            "text_pages": 0,
            "ocr_pages": 0,
            "empty_pages": 0,
            "passages": 0,
        }
        if not path.is_file():
            books.append(record)
            print(f"missing {book.filename}")
            continue
        print(f"reading {book.title}")
        try:
            pages = extract_pdf_pages(path, work_dir)
        except Exception as exc:
            record["error"] = str(exc)
            books.append(record)
            print(f"  failed {exc}")
            continue
        record["pages"] = len(pages)
        book_passages: list[Passage] = []
        for page_number, text, method in pages:
            if method == "text":
                record["text_pages"] += 1
            elif method == "ocr":
                record["ocr_pages"] += 1
            else:
                record["empty_pages"] += 1
            if text:
                book_passages.extend(passages_from_page(book.id, book.short_title, page_number, text))
        record["passages"] = len(book_passages)
        passages.extend(book_passages)
        books.append(record)
        print(
            f"  pages={record['pages']} text={record['text_pages']} "
            f"ocr={record['ocr_pages']} passages={record['passages']}"
        )
    manifest = {
        "built_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "passage_count": len(passages),
        "books": books,
    }
    save_index(passages, manifest)
    print(f"wrote {len(passages)} passages")
    return manifest


def main() -> None:
    ingest_books()


if __name__ == "__main__":
    main()
