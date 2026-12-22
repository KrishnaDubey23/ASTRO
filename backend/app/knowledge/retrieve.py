"""Match a calculated placement to passages that name the same facts."""

from __future__ import annotations

from dataclasses import dataclass

from app.knowledge.chunk import Passage
from app.knowledge.normalize import NAKSHATRA_ALIASES, PLANET_ALIASES, SIGN_ALIASES, fold
from app.knowledge.placements import _sign_patterns, house_phrases
from app.knowledge.store import load_index


@dataclass(frozen=True)
class PlacementQuery:
    planet: str
    sign_index: int | None = None
    house: int | None = None
    nakshatra_index: int | None = None
    dignity: str | None = None
    partner: str | None = None


@dataclass(frozen=True)
class MatchedPassage:
    book: str
    page: int
    language: str
    text: str
    match: str
    score: int


def knowledge_status() -> dict:
    index = load_index()
    return {
        "ready": index.ready,
        "passage_count": len(index.passages),
        "books": list(index.books),
        "built_at": index.built_at,
    }


def page_passage(book_id: str, page: int, limit: int = 320, needle: str | None = None) -> str | None:
    """Return a short excerpt from one book page, preferring the rule text."""
    index = load_index()
    matches = [passage for passage in index.passages if passage.book_id == book_id and passage.page == page]
    if not matches:
        return None
    chosen = matches[0]
    tokens = (needle.lower(),) if needle else ("dasa", "antar", "transit", "krittika", "vedha", "chandra")
    for passage in matches:
        folded = passage.text.lower()
        if any(token in folded for token in tokens if token):
            chosen = passage
            break
    text = chosen.text.strip()
    if needle:
        position = text.lower().find(needle.lower())
        if position >= 0:
            start = max(0, position - 40)
            text = text[start : start + limit].strip()
            if start > 0:
                text = "… " + text
            if start + limit < len(chosen.text):
                text = text + " …"
            return text
    if len(text) <= limit:
        return text
    return text[:limit].rstrip() + " …"


def search_passages(needles: list[str], limit: int = 2) -> list[MatchedPassage]:
    """Find short excerpts that contain the asked terms."""
    index = load_index()
    if not index.ready:
        return []
    folded_needles = []
    for needle in needles:
        folded = fold(needle)
        if len(folded) >= 4 and folded not in folded_needles:
            folded_needles.append(folded)
    if not folded_needles:
        return []
    scored: list[tuple[int, Passage, str]] = []
    for passage in index.passages:
        folded = fold(passage.text)
        hits = [needle for needle in folded_needles if needle in folded]
        if not hits:
            continue
        score = len(hits) * 5
        if passage.heading:
            score += 3
        if 80 <= len(passage.text) <= 500:
            score += 1
        scored.append((score, passage, hits[0]))
    scored.sort(key=lambda item: (-item[0], item[1].page, item[1].id))
    chosen: list[MatchedPassage] = []
    seen: set[str] = set()
    for score, passage, label in scored:
        fingerprint = passage.text[:140]
        if fingerprint in seen:
            continue
        seen.add(fingerprint)
        chosen.append(
            MatchedPassage(
                book=passage.book,
                page=passage.page,
                language=passage.language,
                text=_clip(passage.text, label, 240),
                match=label,
                score=score,
            )
        )
        if len(chosen) >= limit:
            break
    return chosen


def _clip(text: str, needle: str, limit: int) -> str:
    folded = fold(text)
    position = folded.find(needle) if needle else 0
    if position < 0:
        position = 0
    start = max(0, position - 30)
    snippet = text[start : start + limit].strip()
    if start > 0:
        snippet = "… " + snippet
    if start + limit < len(text):
        snippet = snippet + " …"
    return snippet


def match_placement(query: PlacementQuery, limit: int = 2) -> list[MatchedPassage]:
    index = load_index()
    if not index.ready:
        return []
    keys = _query_keys(query)
    scored: list[tuple[int, Passage, str]] = []
    seen_ids: set[str] = set()
    for key in keys:
        for passage in index.by_placement.get(key, ()):
            if passage.id in seen_ids:
                continue
            seen_ids.add(passage.id)
            score = 10
            if passage.heading:
                score += 4
            if query.sign_index is not None:
                folded = fold(passage.text[:220])
                if any(pattern.search(folded) for pattern in _sign_patterns(query.planet, query.sign_index)):
                    score += 5
            if query.dignity and query.dignity in passage.dignities:
                score += 2
            if 90 <= len(passage.text) <= 480:
                score += 1
            scored.append((score, passage, key.replace("|", " + ")))
    scored.sort(key=lambda item: (-item[0], item[1].page, item[1].id))
    chosen: list[MatchedPassage] = []
    seen_books: set[str] = set()
    seen_text: set[str] = set()
    for score, passage, label in scored:
        fingerprint = passage.text[:160]
        if fingerprint in seen_text:
            continue
        if passage.book_id in seen_books and len(chosen) >= 1:
            continue
        chosen.append(
            MatchedPassage(
                book=passage.book,
                page=passage.page,
                language=passage.language,
                text=_excerpt(passage.text, query),
                match=label,
                score=score,
            )
        )
        seen_books.add(passage.book_id)
        seen_text.add(fingerprint)
        if len(chosen) >= limit:
            break
    return chosen


def _excerpt(text: str, query: PlacementQuery, radius: int = 280) -> str:
    folded = fold(text)
    position = -1
    if query.sign_index is not None:
        for pattern in _sign_patterns(query.planet, query.sign_index):
            match = pattern.search(folded)
            if match and (position < 0 or match.start() < position):
                position = match.start()
        if query.partner:
            for pattern in _sign_patterns(query.partner, query.sign_index):
                match = pattern.search(folded)
                if match and (position < 0 or match.start() < position):
                    position = match.start()
    if position < 0:
        needles: list[str] = []
        needles.extend(PLANET_ALIASES.get(query.planet, ()))
        if query.sign_index is not None:
            needles.extend(SIGN_ALIASES[query.sign_index])
        if query.house is not None:
            needles.extend(house_phrases(query.house))
        if query.nakshatra_index is not None:
            needles.extend(NAKSHATRA_ALIASES[query.nakshatra_index])
        for needle in needles:
            found = folded.find(needle)
            if found >= 0 and (position < 0 or found < position):
                position = found
    if position < 0:
        return text[: radius * 2]
    start = max(0, position - 40)
    end = min(len(text), position + radius)
    snippet = text[start:end].strip()
    if start > 0:
        snippet = "… " + snippet
    if end < len(text):
        snippet = snippet + " …"
    return snippet


def _query_keys(query: PlacementQuery) -> list[str]:
    if query.partner:
        first, second = sorted((query.planet, query.partner))
        keys = []
        if query.sign_index is not None:
            keys.append(f"{first}|{second}|sign:{query.sign_index}")
        return keys
    keys: list[str] = []
    if query.sign_index is not None:
        keys.append(f"{query.planet}|sign:{query.sign_index}")
    if query.house is not None and query.planet != "lagna":
        keys.append(f"{query.planet}|house:{query.house}")
    if query.nakshatra_index is not None and query.planet != "lagna":
        keys.append(f"{query.planet}|nak:{query.nakshatra_index}")
    return keys
