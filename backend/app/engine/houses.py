"""House placement.

Whole-sign houses follow the sidereal sign, which is the Vedic chart convention.
Other house systems use the sidereal cusps returned by Swiss Ephemeris.
Divisional charts stay on whole-sign houses from their own ascendant.
"""

from __future__ import annotations

from app.divisional.base import normalize_longitude, sign_and_degree


def whole_sign_house(body_sign: int, lagna_sign: int) -> int:
    return (body_sign - lagna_sign) % 12 + 1


def house_from_cusps(longitude: float, cusps: tuple[float, ...]) -> int:
    if len(cusps) != 12:
        raise ValueError("A house table needs 12 cusps.")
    longitude = normalize_longitude(longitude)
    for index in range(12):
        start = normalize_longitude(cusps[index])
        end = normalize_longitude(cusps[(index + 1) % 12])
        span = (end - start) % 360.0
        if span == 0:
            continue
        travelled = (longitude - start) % 360.0
        if travelled < span:
            return index + 1
    raise ValueError("The longitude did not fall between the house cusps.")


def sign_of(longitude: float) -> int:
    sign, _degree = sign_and_degree(longitude)
    return sign
