"""D16 Shodashamsha.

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
    return equal_from_start(longitude, 16, lambda sign: _START[modality(sign)], step=1)


VARGA = VargaSpec(
    number=16,
    name="Shodashamsha",
    verification_status="classical",
    source="P.V.R. Narasimha Rao, section 6.2.13, example 20.",
    algorithm=(
        "Sixteen parts of 1 degree 52 minutes 30 seconds. Movable signs start "
        "at Aries, fixed signs at Leo, and dual signs at Sagittarius."
    ),
    classical_subject="Vehicles, comforts and discomforts.",
    place=_place,
)
