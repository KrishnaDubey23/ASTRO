"""D24 Chaturvimshamsha.

Odd signs from Leo. Even signs from Cancer.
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
    return 4 if is_odd_sign(sign) else 3


def _place(longitude: float) -> Placement:
    return equal_from_start(longitude, 24, _start, step=1)


VARGA = VargaSpec(
    number=24,
    name="Chaturvimshamsha",
    verification_status="classical",
    source="P.V.R. Narasimha Rao, section 6.2.15, example 22. Also called Siddhamsha.",
    algorithm=(
        "Twenty-four parts of 1 degree 15 minutes. Odd signs are counted from Leo. "
        "Even signs are counted from Cancer."
    ),
    classical_subject="Learning, knowledge and education.",
    place=_place,
)
