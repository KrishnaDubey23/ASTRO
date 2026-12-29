"""Split extracted pages into placement-tagged passages."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass

from app.knowledge.normalize import (
    find_dignities,
    find_houses,
    find_nakshatras,
    find_planets,
    find_signs,
    latin_ratio,
    text_is_readable,
)
from app.knowledge.placements import placement_keys

_VERSE = re.compile(r"(?m)(?=^\s*\d{1,3}(?:\s*[-–]\s*\d{1,3})?[\.\)]\s+)")
_HEADING = re.compile(
    r"(?i)\b(sun|moon|mars|mercury|jupiter|venus|saturn|rahu|ketu)\b.{0,24}\b("
    r"aries|taurus|gemini|cancer|leo|virgo|libra|scorpio|sagittarius|capricorn|"
    r"aquarius|pisces|mesha|in the \d{1,2}(?:st|nd|rd|th)|in \d{1,2}(?:st|nd|rd|th) house)"
)


@dataclass
class Passage:
    id: str
    book_id: str
    book: str
    page: int
    language: str
    text: str
    planets: tuple[str, ...]
    signs: tuple[int, ...]
    houses: tuple[int, ...]
    nakshatras: tuple[int, ...]
    dignities: tuple[str, ...]
    heading: bool
    placements: tuple[str, ...] = ()

    def to_json(self) -> dict:
        payload = asdict(self)
        payload["planets"] = list(self.planets)
        payload["signs"] = list(self.signs)
        payload["houses"] = list(self.houses)
        payload["nakshatras"] = list(self.nakshatras)
        payload["dignities"] = list(self.dignities)
        payload["placements"] = list(self.placements)
        return payload

    @classmethod
    def from_json(cls, payload: dict) -> "Passage":
        return cls(
            id=payload["id"],
            book_id=payload["book_id"],
            book=payload["book"],
            page=int(payload["page"]),
            language=payload["language"],
            text=payload["text"],
            planets=tuple(payload["planets"]),
            signs=tuple(payload["signs"]),
            houses=tuple(payload["houses"]),
            nakshatras=tuple(payload["nakshatras"]),
            dignities=tuple(payload["dignities"]),
            heading=bool(payload["heading"]),
            placements=tuple(payload.get("placements") or ()),
        )


def passages_from_page(book_id: str, book: str, page: int, text: str) -> list[Passage]:
    chunks = _split(text)
    passages: list[Passage] = []
    for index, chunk in enumerate(chunks, start=1):
        if not _usable(chunk):
            continue
        planets = find_planets(chunk)
        signs = find_signs(chunk)
        houses = find_houses(chunk)
        nakshatras = find_nakshatras(chunk)
        dignities = find_dignities(chunk)
        if not planets and not signs and not houses and not nakshatras:
            continue
        passages.append(
            Passage(
                id=f"{book_id}:{page}:{index}",
                book_id=book_id,
                book=book,
                page=page,
                language=_language(chunk),
                text=chunk,
                planets=planets,
                signs=signs,
                houses=houses,
                nakshatras=nakshatras,
                dignities=dignities,
                heading=bool(_HEADING.search(chunk[:180])),
                placements=placement_keys(chunk),
            )
        )
    return passages


def _split(text: str) -> list[str]:
    blocks: list[str] = []
    for raw in re.split(r"\n\s*\n", text):
        piece = re.sub(r"\s+", " ", raw).strip()
        if not piece:
            continue
        parts = [part.strip() for part in _VERSE.split(piece) if part.strip()]
        blocks.extend(parts or [piece])
    merged: list[str] = []
    for block in blocks:
        if merged and len(block) < 80:
            merged[-1] = f"{merged[-1]} {block}".strip()
        else:
            merged.append(block)
    return [_clip(block) for block in merged if block]


def _clip(text: str, limit: int = 900) -> str:
    if len(text) <= limit:
        return text
    cut = text[:limit]
    stop = max(cut.rfind(". "), cut.rfind("। "))
    if stop >= 180:
        return cut[: stop + 1].strip()
    return cut.strip()


def _usable(text: str) -> bool:
    if len(text) < 70:
        return False
    if text_is_readable(text):
        return True
    if latin_ratio(text) >= 0.55:
        return True
    return False


def _language(text: str) -> str:
    if re.search(r"[\u0900-\u097F]", text) and latin_ratio(text) < 0.4:
        return "hi"
    return "en"
