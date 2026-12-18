"""Nakshatra and pada from a sidereal longitude.

Twenty-seven nakshatras of 13°20', each with four padas of 3°20'.
A boundary belongs to the nakshatra or pada that begins there.
"""

from __future__ import annotations

from app.divisional.base import normalize_longitude

NAKSHATRAS: tuple[str, ...] = (
    "Ashwini",
    "Bharani",
    "Krittika",
    "Rohini",
    "Mrigashira",
    "Ardra",
    "Punarvasu",
    "Pushya",
    "Ashlesha",
    "Magha",
    "Purva Phalguni",
    "Uttara Phalguni",
    "Hasta",
    "Chitra",
    "Swati",
    "Vishakha",
    "Anuradha",
    "Jyeshtha",
    "Mula",
    "Purva Ashadha",
    "Uttara Ashadha",
    "Shravana",
    "Dhanishta",
    "Shatabhisha",
    "Purva Bhadrapada",
    "Uttara Bhadrapada",
    "Revati",
)

_MICRO = 1_000_000
_NAK_ARCSEC = 48_000  # 13°20'
_PADA_ARCSEC = 12_000  # 3°20'
_CIRCLE_ARCSEC = 1_296_000


def nakshatra_and_pada(longitude: float) -> tuple[int, int]:
    """Return a zero-based nakshatra index and a pada in 1..4."""
    micro = int(round(normalize_longitude(longitude) * 3600 * _MICRO))
    full = _CIRCLE_ARCSEC * _MICRO
    if micro >= full:
        micro = 0
    nak_size = _NAK_ARCSEC * _MICRO
    pada_size = _PADA_ARCSEC * _MICRO
    index = micro // nak_size
    if index > 26:
        index = 26
    offset = micro - index * nak_size
    pada = offset // pada_size + 1
    if pada > 4:
        pada = 4
    return int(index), int(pada)


def nakshatra_name(longitude: float) -> tuple[str, int]:
    index, pada = nakshatra_and_pada(longitude)
    return NAKSHATRAS[index], pada
