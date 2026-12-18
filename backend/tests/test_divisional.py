"""Varga rules checked against the worked examples in Rao, section 6.2.

Expected signs come from those examples, or from applying the stated rule
when the book gives the rule without a separate summary line.
"""

from __future__ import annotations

import pytest

from app.divisional import all_vargas, get_varga
from app.divisional.base import SIGNS

# Twenty divisions have a published sign map. The other forty stay unverified.
CALCULATED = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 16, 20, 24, 27, 30, 40, 45, 60}
CLASSICAL = CALCULATED - {5, 6, 8, 11}


def at(sign: str, degree: float, minutes: float = 0, seconds: float = 0) -> float:
    return SIGNS.index(sign) * 30 + degree + minutes / 60 + seconds / 3600


def sign_of(division: int, longitude: float) -> str:
    placement = get_varga(division).placement(longitude)
    assert placement is not None
    return placement.sign_name


@pytest.mark.parametrize(
    ("division", "longitude", "expected"),
    [
        (3, at("Gemini", 3), "Gemini"),
        (3, at("Gemini", 19), "Libra"),
        (3, at("Gemini", 21), "Aquarius"),
        (4, at("Taurus", 3), "Taurus"),
        (4, at("Taurus", 14), "Leo"),
        (4, at("Taurus", 23), "Aquarius"),
        (6, at("Gemini", 11), "Gemini"),
        (6, at("Scorpio", 19), "Capricorn"),
        (7, at("Gemini", 10), "Leo"),
        (7, at("Virgo", 19), "Cancer"),
        (8, at("Gemini", 10), "Libra"),
        (8, at("Scorpio", 19), "Taurus"),
        (9, at("Gemini", 11), "Capricorn"),
        (9, at("Scorpio", 19), "Sagittarius"),
        (10, at("Gemini", 10), "Virgo"),
        (10, at("Scorpio", 19), "Capricorn"),
        (11, at("Gemini", 11), "Gemini"),
        (11, at("Scorpio", 19), "Pisces"),
        (12, at("Gemini", 11), "Libra"),
        (12, at("Scorpio", 19), "Gemini"),
        (16, at("Gemini", 11), "Taurus"),
        (16, at("Scorpio", 19), "Gemini"),
        (20, at("Gemini", 11), "Pisces"),
        (20, at("Scorpio", 19), "Sagittarius"),
        (24, at("Gemini", 11), "Aries"),
        (24, at("Scorpio", 19), "Libra"),
        # The printed summary says Leo. Inclusive counting makes the 10th from
        # Libra Cancer, and the same example's Scorpio calculation uses inclusive
        # counting. Cancer is the sign the stated rule produces.
        (27, at("Gemini", 11), "Cancer"),
        (27, at("Scorpio", 19), "Gemini"),
        (40, at("Gemini", 11), "Gemini"),
        (40, at("Scorpio", 19), "Scorpio"),
        (45, at("Gemini", 11), "Aries"),
        (45, at("Scorpio", 19), "Sagittarius"),
        (60, at("Scorpio", 12, 58), "Sagittarius"),
    ],
)
def test_rao_worked_examples(division: int, longitude: float, expected: str) -> None:
    assert sign_of(division, longitude) == expected


def test_jupiter_at_29_sagittarius_49_matches_the_shodasavarga_example() -> None:
    """Example 27: Jupiter at 29°49' Sagittarius.

    The printed D3 abbreviation in that list is Libra. The drekkana rule in
    section 6.2.3 puts the last 10 degrees in the 9th sign, and the 9th from
    Sagittarius is Leo. Leo also leaves the amsabala count in the example
    unchanged, because neither Libra nor Leo is Cancer, Sagittarius or Pisces.
    """
    longitude = at("Sagittarius", 29, 49)
    expected = {
        1: "Sagittarius",
        2: "Cancer",
        3: "Leo",
        4: "Virgo",
        7: "Gemini",
        9: "Sagittarius",
        10: "Virgo",
        12: "Scorpio",
        16: "Pisces",
        20: "Pisces",
        24: "Cancer",
        27: "Gemini",
        30: "Libra",
        40: "Cancer",
        45: "Leo",
        60: "Scorpio",
    }
    for division, sign in expected.items():
        assert sign_of(division, longitude) == sign


def test_hora_uses_only_cancer_and_leo() -> None:
    assert sign_of(2, at("Aries", 10)) == "Leo"
    assert sign_of(2, at("Aries", 20)) == "Cancer"
    assert sign_of(2, at("Taurus", 10)) == "Cancer"
    assert sign_of(2, at("Taurus", 20)) == "Leo"


@pytest.mark.parametrize(
    ("longitude", "expected"),
    [
        (at("Aries", 0), "Aries"),
        (at("Aries", 4, 59), "Aries"),
        (at("Aries", 5), "Aquarius"),
        (at("Aries", 10), "Sagittarius"),
        (at("Aries", 18), "Gemini"),
        (at("Aries", 25), "Libra"),
        (at("Taurus", 0), "Taurus"),
        (at("Taurus", 5), "Virgo"),
        (at("Taurus", 12), "Pisces"),
        (at("Taurus", 20), "Capricorn"),
        (at("Taurus", 25), "Scorpio"),
    ],
)
def test_trimshamsha_is_the_unequal_parasara_map(longitude: float, expected: str) -> None:
    assert sign_of(30, longitude) == expected


def test_navamsha_and_saptavimshamsha_do_not_share_element_starts() -> None:
    # 0° Scorpio is water. D9 starts at Cancer. D27 starts at Capricorn.
    scorpio = at("Scorpio", 0)
    assert sign_of(9, scorpio) == "Cancer"
    assert sign_of(27, scorpio) == "Capricorn"


def test_d60_moves_at_every_half_degree_and_does_not_reverse_even_signs() -> None:
    assert sign_of(60, 0.0) == "Aries"
    assert sign_of(60, 0.49) == "Aries"
    assert sign_of(60, 0.5) == "Taurus"
    # Taurus is even. Forward counting leaves 0° Taurus in Taurus and
    # the next half-degree in Gemini. A reversed even-sign rule would not.
    assert sign_of(60, at("Taurus", 0)) == "Taurus"
    assert sign_of(60, at("Taurus", 0.5)) == "Gemini"


def test_every_division_is_registered_once_and_unverified_charts_have_no_positions() -> None:
    specs = all_vargas()
    assert [spec.number for spec in specs] == list(range(1, 61))
    calculated = {spec.number for spec in specs if spec.calculates_positions}
    assert calculated == CALCULATED
    for spec in specs:
        if spec.number in CLASSICAL:
            assert spec.verification_status == "classical"
        elif spec.number in CALCULATED:
            assert spec.verification_status == "documented"
        else:
            assert spec.verification_status == "unverified"
            assert spec.placement(123.456) is None
            assert "withheld" in spec.algorithm.lower() or "not calculated" in spec.algorithm.lower()
