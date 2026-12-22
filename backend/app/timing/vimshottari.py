"""Vimshottari periods from the Moon's nakshatra.

Phaladeepika, chapter 19, counts the stars from Krittika. The nine lords
and their spans are the Sun 6, Moon 10, Mars 7, Rahu 18, Jupiter 16,
Saturn 19, Mercury 17, Ketu 7 and Venus 20. The balance at birth is the
unelapsed part of that nakshatra, taken from the Moon's longitude as on
page 176. Antardasha length is mahadasha years times antardasha years,
divided by 120, as in chapter 21.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from app.divisional.base import normalize_longitude
from app.engine.nakshatra import nakshatra_and_pada

ORDER: tuple[str, ...] = (
    "sun",
    "moon",
    "mars",
    "rahu",
    "jupiter",
    "saturn",
    "mercury",
    "ketu",
    "venus",
)
YEARS: dict[str, int] = {
    "sun": 6,
    "moon": 10,
    "mars": 7,
    "rahu": 18,
    "jupiter": 16,
    "saturn": 19,
    "mercury": 17,
    "ketu": 7,
    "venus": 20,
}
TOTAL_YEARS = 120
NAKSHATRA_DEGREES = 40 / 3
# Phaladeepika 19.4 takes the Udu year as the Sun's return to its natal place.
# Calendar dates use this mean solar-year length.
YEAR_DAYS = 365.2425


@dataclass(frozen=True)
class Span:
    lord: str
    start: datetime
    end: datetime

    @property
    def years(self) -> float:
        return (self.end - self.start).total_seconds() / 86400 / YEAR_DAYS


def lord_of_nakshatra(index: int) -> str:
    return ORDER[(index - 2) % 9]


def nakshatra_offset(moon_longitude: float) -> tuple[int, float]:
    longitude = normalize_longitude(moon_longitude)
    index, _pada = nakshatra_and_pada(longitude)
    offset = longitude - index * NAKSHATRA_DEGREES
    if offset < 0:
        offset += 360
    if offset >= NAKSHATRA_DEGREES:
        offset = 0.0
    return index, offset


def balance_years(moon_longitude: float) -> tuple[str, float, float]:
    """Return the opening lord, years already elapsed, and years still left."""
    index, offset = nakshatra_offset(moon_longitude)
    lord = lord_of_nakshatra(index)
    elapsed = (offset / NAKSHATRA_DEGREES) * YEARS[lord]
    return lord, elapsed, YEARS[lord] - elapsed


def full_mahadashas(birth: datetime, moon_longitude: float, horizon_years: float = 120) -> tuple[Span, ...]:
    lord, elapsed, _remaining = balance_years(moon_longitude)
    cursor = birth - years_delta(elapsed)
    limit = birth + years_delta(horizon_years)
    start = ORDER.index(lord)
    spans: list[Span] = []
    step = 0
    while cursor < limit:
        current = ORDER[(start + step) % 9]
        end = cursor + years_delta(YEARS[current])
        spans.append(Span(current, cursor, end))
        cursor = end
        step += 1
    return tuple(spans)


def mahadashas_from_birth(birth: datetime, moon_longitude: float) -> tuple[Span, ...]:
    clipped: list[Span] = []
    for span in full_mahadashas(birth, moon_longitude):
        if span.end <= birth:
            continue
        start = span.start if span.start > birth else birth
        clipped.append(Span(span.lord, start, span.end))
    return tuple(clipped)


def antardashas(span: Span) -> tuple[Span, ...]:
    start = ORDER.index(span.lord)
    cursor = span.start
    pieces: list[Span] = []
    for step in range(9):
        lord = ORDER[(start + step) % 9]
        length = YEARS[span.lord] * YEARS[lord] / TOTAL_YEARS
        end = cursor + years_delta(length)
        if step == 8 or end > span.end:
            end = span.end
        pieces.append(Span(lord, cursor, end))
        cursor = end
        if cursor >= span.end:
            break
    return tuple(pieces)


def active(spans: tuple[Span, ...], moment: datetime) -> Span | None:
    for span in spans:
        if span.start <= moment < span.end:
            return span
    return None


def format_years(value: float, language: str = "en") -> str:
    whole = int(value)
    months_float = (value - whole) * 12
    months = int(months_float)
    days = int(round((months_float - months) * 30))
    if days == 30:
        months += 1
        days = 0
    if months == 12:
        whole += 1
        months = 0
    if language == "hi":
        return f"{whole} वर्ष {months} माह {days} दिन"
    return f"{whole}y {months}m {days}d"


def years_delta(value: float) -> timedelta:
    return timedelta(days=value * YEAR_DAYS)
