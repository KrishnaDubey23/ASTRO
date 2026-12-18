"""D40 Khavedamsha.

Odd signs from Aries. Even signs from Libra.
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
    return equal_from_start(longitude, 40, _start, step=1)


VARGA = VargaSpec(
    number=40,
    name="Khavedamsha",
    verification_status="classical",
    source="P.V.R. Narasimha Rao, section 6.2.18, example 24.",
    algorithm=(
        "Forty parts of 45 arcminutes. Odd signs are counted from Aries. "
        "Even signs are counted from Libra."
    ),
    classical_subject="Auspicious and inauspicious events.",
    place=_place,
)
