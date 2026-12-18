"""D12 Dwadashamsha.

Twelve parts counted from the occupied sign.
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


def _place(longitude: float) -> Placement:
    return equal_from_start(longitude, 12, lambda sign: sign, step=1)


VARGA = VargaSpec(
    number=12,
    name="Dwadashamsha",
    verification_status="classical",
    source="P.V.R. Narasimha Rao, section 6.2.12, example 19.",
    algorithm="Twelve parts of 2 degrees 30 minutes, counted from the occupied sign.",
    classical_subject="Parents and their blood relatives.",
    place=_place,
)
