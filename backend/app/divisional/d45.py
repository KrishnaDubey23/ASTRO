"""D45 Akshavedamsha.

Movable from Aries, fixed from Leo, dual from Sagittarius.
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


_START = (0, 4, 8)


def _place(longitude: float) -> Placement:
    return equal_from_start(longitude, 45, lambda sign: _START[modality(sign)], step=1)


VARGA = VargaSpec(
    number=45,
    name="Akshavedamsha",
    verification_status="classical",
    source="P.V.R. Narasimha Rao, section 6.2.19, example 25.",
    algorithm=(
        "Forty-five parts of 40 arcminutes. Movable signs start at Aries, "
        "fixed signs at Leo, and dual signs at Sagittarius."
    ),
    classical_subject="General matters, in Rao's reading of this varga.",
    place=_place,
)
