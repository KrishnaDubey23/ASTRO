"""D20 Vimshamsha.

Movable from Aries, fixed from Sagittarius, dual from Leo.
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


_START = (0, 8, 4)


def _place(longitude: float) -> Placement:
    return equal_from_start(longitude, 20, lambda sign: _START[modality(sign)], step=1)


VARGA = VargaSpec(
    number=20,
    name="Vimshamsha",
    verification_status="classical",
    source="P.V.R. Narasimha Rao, section 6.2.14, example 21.",
    algorithm=(
        "Twenty parts of 1 degree 30 minutes. Movable signs start at Aries, "
        "fixed signs at Sagittarius, and dual signs at Leo."
    ),
    classical_subject="Religious and spiritual practice.",
    place=_place,
)
