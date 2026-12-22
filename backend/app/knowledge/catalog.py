"""The local classical books that can be ingested.

The files stay in `Books/`. Extracted passages stay in `backend/data/knowledge`.
Neither folder is part of the calculation source.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
BOOKS_DIR = REPO_ROOT / "Books"


@dataclass(frozen=True)
class BookSource:
    id: str
    filename: str
    title: str
    short_title: str


BOOKS: tuple[BookSource, ...] = (
    BookSource(
        "bphs_1",
        "Maharishi_Parashara_-_Brihat_Parasara_Hora_Sastra_(Vol._1).pdf",
        "Brihat Parasara Hora Sastra, Vol. 1",
        "BPHS I",
    ),
    BookSource(
        "brihat_jataka",
        "Varaha_Mihira_-_Brihat_Jataka.pdf",
        "Brihat Jataka",
        "Brihat Jataka",
    ),
    BookSource(
        "phaladeepika",
        "Mantreswara_s__Phaladeeplka_.pdf",
        "Phaladeepika",
        "Phaladeepika",
    ),
    BookSource(
        "jataka_parijata_1",
        "jataka-parijata-vol-1.pdf",
        "Jataka Parijata, Vol. 1",
        "Jataka Parijata I",
    ),
    BookSource(
        "saravali_scan",
        "saravaliofkalyan01kalyuoft.pdf",
        "Saravali of Kalyana Varma",
        "Saravali",
    ),
    BookSource(
        "saravali_2",
        "Saravali+-+R+Santhanam+-+Vol-2.pdf",
        "Saravali, Vol. 2",
        "Saravali II",
    ),
)


def book_path(book: BookSource) -> Path:
    return BOOKS_DIR / book.filename
