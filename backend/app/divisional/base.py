"""Divisional-chart primitives.

Sign indexes are 0 = Aries through 11 = Pisces. Longitudes are sidereal
degrees in [0, 360). These functions only map a longitude into a varga
sign. They do not compute planetary positions.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Literal


SIGNS: tuple[str, ...] = (
    "Aries",
    "Taurus",
    "Gemini",
    "Cancer",
    "Leo",
    "Virgo",
    "Libra",
    "Scorpio",
    "Sagittarius",
    "Capricorn",
    "Aquarius",
    "Pisces",
)

SIGN_ABBR: tuple[str, ...] = (
    "Ar",
    "Ta",
    "Ge",
    "Cn",
    "Le",
    "Vi",
    "Li",
    "Sc",
    "Sg",
    "Cp",
    "Aq",
    "Pi",
)

VerificationStatus = Literal["classical", "documented", "unverified"]

# Aries is movable/fire, and the zodiac then repeats every four signs.
MODALITY_MOVABLE = 0
MODALITY_FIXED = 1
MODALITY_DUAL = 2


def normalize_longitude(longitude: float) -> float:
    if not math.isfinite(longitude):
        raise ValueError("Longitude must be a finite number.")
    value = longitude % 360.0
    if value < 0:
        value += 360.0
    if value == 360.0:
        return 0.0
    return value


def sign_and_degree(longitude: float) -> tuple[int, float]:
    """Return (sign index, degrees within the sign)."""
    longitude = normalize_longitude(longitude)
    sign = int(longitude // 30.0)
    if sign > 11:
        sign = 11
    degree = longitude - sign * 30.0
    if degree >= 30.0:
        degree = 0.0
        sign = (sign + 1) % 12
    return sign, degree


def part_index(degree_in_sign: float, parts: int) -> int:
    """Index of an equal division. Boundaries belong to the following part.

    A tiny epsilon keeps a binary value that landed just below an exact
    boundary (for example 10.0 stored as 9.999999999999998) in the part a
    decimal boundary would occupy. The shift is 1e-9 degree, under a
    millionth of an arcsecond.
    """
    if parts < 1:
        raise ValueError("A varga must have at least one part.")
    if degree_in_sign <= 0:
        return 0
    if degree_in_sign >= 30:
        return parts - 1
    index = math.floor((degree_in_sign * parts) / 30.0 + 1e-9)
    if index < 0:
        return 0
    if index >= parts:
        return parts - 1
    return index


def count_from(start_sign: int, offset: int) -> int:
    """Sign reached by counting `offset` signs forward, inclusive of the start.

    offset 0 is the start sign itself, which is the first part.
    """
    return (start_sign + offset) % 12


def modality(sign: int) -> int:
    return sign % 3


def element(sign: int) -> int:
    """0 fire, 1 earth, 2 air, 3 water."""
    return sign % 4


def is_odd_sign(sign: int) -> bool:
    """Aries, Gemini, Leo, Libra, Sagittarius and Aquarius are the odd signs."""
    return sign % 2 == 0


@dataclass(frozen=True)
class Placement:
    sign_index: int
    degree_in_sign: float
    part_index: int
    part_count: int

    @property
    def sign_name(self) -> str:
        return SIGNS[self.sign_index]

    @property
    def sign_abbr(self) -> str:
        return SIGN_ABBR[self.sign_index]


@dataclass(frozen=True)
class VargaSpec:
    number: int
    name: str
    verification_status: VerificationStatus
    source: str
    algorithm: str
    classical_subject: str | None = None
    notes: str = ""
    place: Callable[[float], Placement | None] | None = None

    @property
    def calculates_positions(self) -> bool:
        return self.place is not None and self.verification_status != "unverified"

    def placement(self, longitude: float) -> Placement | None:
        if not self.calculates_positions or self.place is None:
            return None
        return self.place(longitude)


def proportional_degree(degree_in_sign: float, part: int, parts: int) -> float:
    """Map the position inside one equal part onto 0°–30° of the varga sign.

    Classical texts assign a sign, not a second longitude. The scaled degree
    is only a position inside that sign so a chart can show how far through
    the part the body has travelled.
    """
    span = 30.0 / parts
    travelled = degree_in_sign - part * span
    if span == 0:
        return 0.0
    scaled = travelled / span * 30.0
    if scaled < 0:
        return 0.0
    if scaled >= 30:
        return 29.999999
    return scaled


def equal_from_start(
    longitude: float,
    parts: int,
    start_of: Callable[[int], int],
    step: int = 1,
) -> Placement:
    sign, degree = sign_and_degree(longitude)
    part = part_index(degree, parts)
    varga_sign = count_from(start_of(sign), part * step)
    return Placement(
        sign_index=varga_sign,
        degree_in_sign=proportional_degree(degree, part, parts),
        part_index=part,
        part_count=parts,
    )
