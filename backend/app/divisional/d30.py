"""D30 Trimshamsha.

Unequal Parasara portions. This is not an equal 1 degree division.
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


# (start degree, end degree, destination sign). The end belongs to the next portion.
_ODD = (
    (0.0, 5.0, 0),
    (5.0, 10.0, 10),
    (10.0, 18.0, 8),
    (18.0, 25.0, 2),
    (25.0, 30.0, 6),
)
_EVEN = (
    (0.0, 5.0, 1),
    (5.0, 12.0, 5),
    (12.0, 20.0, 11),
    (20.0, 25.0, 9),
    (25.0, 30.0, 7),
)


def _place(longitude: float) -> Placement:
    sign, degree = sign_and_degree(longitude)
    bands = _ODD if is_odd_sign(sign) else _EVEN
    for part, (start, end, varga_sign) in enumerate(bands):
        if degree < end or end == 30.0:
            width = end - start
            travelled = min(max(degree - start, 0.0), width)
            scaled = travelled / width * 30.0
            return Placement(
                sign_index=varga_sign,
                degree_in_sign=min(scaled, 29.999999),
                part_index=part,
                part_count=5,
            )
    raise RuntimeError("Trimshamsha degree was outside 0-30.")


VARGA = VargaSpec(
    number=30,
    name="Trimshamsha",
    verification_status="classical",
    source="P.V.R. Narasimha Rao, section 6.2.17. Unequal Parasara trimshamsha.",
    algorithm=(
        "Not an equal division. Odd signs: 0-5 Aries, 5-10 Aquarius, 10-18 Sagittarius, "
        "18-25 Gemini, 25-30 Libra. Even signs: 0-5 Taurus, 5-12 Virgo, 12-20 Pisces, "
        "20-25 Capricorn, 25-30 Scorpio. A degree on a boundary belongs to the later portion."
    ),
    classical_subject="Evils, punishment and sub-conscious patterns.",
    notes="An equal 1 degree trimshamsha is a different chart and is not calculated.",
    place=_place,
)
