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
    BookSource(
        "rao_integrated",
        "vedic-astrology-an-integrated-approach2.pdf",
        "Vedic Astrology: An Integrated Approach",
        "Rao Integrated",
    ),
    BookSource(
        "rao_lessons",
        "book1-for-CD.pdf",
        "Lessons on Vedic Astrology, Vol. 1",
        "Rao Lessons",
    ),
    BookSource(
        "charak_elements",
        "jyotish_elements-of-vedic-astrology_k-s-charak-1.pdf",
        "Elements of Vedic Astrology, Volumes 1 and 2",
        "Charak I-II",
    ),
    BookSource(
        "charak_scan",
        "Elements of Vedic Astrology - Dr. K S Charak_text.pdf",
        "Elements of Vedic Astrology, K.S. Charak",
        "Charak",
    ),
    BookSource(
        "rath_intro",
        "Introduction-to-Vedic-Astrology-Sanjay-Rath.pdf",
        "Introduction to Vedic Astrology",
        "Sanjay Rath",
    ),
    BookSource(
        "bepin_fundamentals",
        "Bepin Behari_Fundamentals of Vedic Astrology.pdf",
        "Fundamentals of Vedic Astrology",
        "Bepin Behari",
    ),
    BookSource(
        "four_trines",
        "jyotish_four-trines-in-vedic-astrology-1.pdf",
        "Four Trines in Vedic Astrology",
        "Four Trines",
    ),
    BookSource(
        "kp_nakshatra",
        "k-p-basics-of-nakshatra-padhathi.pdf",
        "Basics of Nakshatra Padhathi",
        "KP Nakshatra",
    ),
    BookSource(
        "nakshatra_chintamani",
        "ebharati-pdf-1620985353Naksatra-Chintamani-Chandrakant-Bhatt-R.pdf",
        "Nakshatra Chintamani",
        "Chintamani",
    ),
    BookSource(
        "wisdom_nakshatras",
        "wisdom_of_nakshatras.pdf",
        "Wisdom of Nakshatras",
        "Wisdom of Nakshatras",
    ),
    BookSource(
        "vasudev_astrology",
        "Astrology-e-book-compressed.pdf",
        "The Origin, Meaning and Purpose of Astrology",
        "Vasudev",
    ),
    BookSource(
        "vedanta_astrology",
        "Astrology and its connection with Vedanta.pdf",
        "Astrology and its Connection with Vedanta",
        "Vedanta",
    ),
    BookSource(
        "navamsa_paper",
        "paperpdf-1617346019.pdf",
        "Importance of Navamsa in Astrology",
        "Navamsa paper",
    ),
    BookSource(
        "nakshatra_van",
        "Nakshtra_Van_English.pdf",
        "Nakshatra Van",
        "Nakshatra Van",
    ),
    BookSource(
        "hindu_astronomy",
        "196174216674_10154227977481675.pdf",
        "Popular Hindu Astronomy",
        "Hindu Astronomy",
    ),
    BookSource(
        "nakshatra_jyotish",
        "Nakshatra Jyotish.pdf",
        "Nakshatra Jyotish",
        "Nakshatra Jyotish",
    ),
    BookSource(
        "nakshatra_maheshwari",
        "NMPB.pdf",
        "Nakshatra Maheshwari",
        "Maheshwari",
    ),
)


def book_path(book: BookSource) -> Path:
    return BOOKS_DIR / book.filename
