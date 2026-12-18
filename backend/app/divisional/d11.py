"""D11 Rudramsha.

The start sign is the anti-zodiacal count from Aries matching the sign's number.
"""

from __future__ import annotations

from app.divisional.base import (
    Placement,
    VargaSpec,
    element,
    equal_from_start,
    is_odd_sign,
    modality,
    part_index,
    proportional_degree,
    sign_and_degree,
)


def _start(sign: int) -> int:
    # Gemini is the 3rd sign from Aries, so its count starts at the 3rd sign
    # anti-zodiacally from Aries, which is Aquarius. Scorpio, the 8th, starts at Virgo.
    count = sign + 1
    return (1 - count) % 12


def _place(longitude: float) -> Placement:
    return equal_from_start(longitude, 11, _start, step=1)


VARGA = VargaSpec(
    number=11,
    name="Rudramsha",
    verification_status="documented",
    source="P.V.R. Narasimha Rao, section 6.2.11, example 18.",
    algorithm=(
        "Eleven parts of 2 degrees 43 minutes 38.18 seconds. Count how far the "
        "sign is from Aries in zodiacal order, count the same number of signs "
        "backwards from Aries, and count the eleven parts forward from there."
    ),
    classical_subject="Death and destruction.",
    notes="Rao says another version of D11 exists. Example 18 is the rule used here.",
    place=_place,
)
