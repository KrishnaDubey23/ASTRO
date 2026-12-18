"""D6 Shashthamsha.

Six parts from Aries in odd signs and from Libra in even signs.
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
    return 0 if is_odd_sign(sign) else 6


def _place(longitude: float) -> Placement:
    return equal_from_start(longitude, 6, _start, step=1)


VARGA = VargaSpec(
    number=6,
    name="Shashthamsha",
    verification_status="documented",
    source="P.V.R. Narasimha Rao, section 6.2.6, example 13.",
    algorithm=(
        "Six parts of 5 degrees. Counting starts from Aries when the sign is odd "
        "and from Libra when the sign is even."
    ),
    classical_subject="Health troubles.",
    notes="Outside the sixteen shodasavargas. The rule above is the one used in example 13.",
    place=_place,
)
