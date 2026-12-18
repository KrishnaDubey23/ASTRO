"""D5 Panchamsha.

Five fixed destinations, different for odd and even signs.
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


_ODD = (0, 10, 8, 2, 6)  # Aries, Aquarius, Sagittarius, Gemini, Libra
_EVEN = (1, 5, 11, 9, 7)  # Taurus, Virgo, Pisces, Capricorn, Scorpio


def _place(longitude: float) -> Placement:
    sign, degree = sign_and_degree(longitude)
    part = part_index(degree, 5)
    table = _ODD if is_odd_sign(sign) else _EVEN
    return Placement(
        sign_index=table[part],
        degree_in_sign=proportional_degree(degree, part, 5),
        part_index=part,
        part_count=5,
    )


VARGA = VargaSpec(
    number=5,
    name="Panchamsha",
    verification_status="documented",
    source="P.V.R. Narasimha Rao, section 6.2.5.",
    algorithm=(
        "Five parts of 6 degrees. Odd signs map, in order, to Aries, Aquarius, "
        "Sagittarius, Gemini and Libra. Even signs map to Taurus, Virgo, Pisces, "
        "Capricorn and Scorpio. The parts are not counted as five consecutive signs."
    ),
    classical_subject="Fame, authority and power.",
    notes="Included by Rao with the other calculation rules. It is outside the sixteen shodasavargas.",
    place=_place,
)
