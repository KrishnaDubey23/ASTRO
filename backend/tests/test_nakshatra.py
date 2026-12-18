"""Nakshatra and pada boundaries. 13°20' per nakshatra, 3°20' per pada."""

from __future__ import annotations

import pytest

from app.engine.nakshatra import NAKSHATRAS, nakshatra_name


def degrees(deg: int, minutes: int = 0, seconds: int = 0) -> float:
    return deg + minutes / 60 + seconds / 3600


@pytest.mark.parametrize(
    ("longitude", "name", "pada"),
    [
        (0.0, "Ashwini", 1),
        (degrees(3, 19, 59), "Ashwini", 1),
        (degrees(3, 20), "Ashwini", 2),
        (degrees(10, 0), "Ashwini", 4),
        (degrees(13, 19, 59), "Ashwini", 4),
        (degrees(13, 20), "Bharani", 1),
        (degrees(26, 40), "Krittika", 1),
        (degrees(359, 59, 59), "Revati", 4),
        (360.0, "Ashwini", 1),
    ],
)
def test_nakshatra_boundaries(longitude: float, name: str, pada: int) -> None:
    assert nakshatra_name(longitude) == (name, pada)


def test_there_are_twenty_seven_nakshatras() -> None:
    assert len(NAKSHATRAS) == 27
    assert len(set(NAKSHATRAS)) == 27
