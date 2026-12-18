"""D7 Saptamsha.

Odd signs count from themselves. Even signs count from the 7th.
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
    return sign if is_odd_sign(sign) else (sign + 6) % 12


def _place(longitude: float) -> Placement:
    return equal_from_start(longitude, 7, _start, step=1)


VARGA = VargaSpec(
    number=7,
    name="Saptamsha",
    verification_status="classical",
    source="P.V.R. Narasimha Rao, section 6.2.7, example 14.",
    algorithm=(
        "Seven equal parts of 4 degrees 17 minutes 8.57 seconds. "
        "An odd sign is counted from itself. An even sign is counted from the 7th sign."
    ),
    classical_subject="Children and grandchildren.",
    place=_place,
)
