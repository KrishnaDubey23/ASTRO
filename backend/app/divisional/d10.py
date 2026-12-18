"""D10 Dashamsha.

Odd signs count from themselves. Even signs count from the 9th.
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
    return sign if is_odd_sign(sign) else (sign + 8) % 12


def _place(longitude: float) -> Placement:
    return equal_from_start(longitude, 10, _start, step=1)


VARGA = VargaSpec(
    number=10,
    name="Dashamsha",
    verification_status="classical",
    source="P.V.R. Narasimha Rao, section 6.2.10, example 17.",
    algorithm=(
        "Ten parts of 3 degrees. An odd sign is counted from itself. "
        "An even sign is counted from the 9th sign."
    ),
    classical_subject="Career, activity and public achievement.",
    place=_place,
)
