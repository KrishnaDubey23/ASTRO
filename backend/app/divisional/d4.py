"""D4 Chaturthamsa.

Four parts mapped to the 1st, 4th, 7th and 10th signs.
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
    return equal_from_start(longitude, 4, lambda sign: sign, step=3)


VARGA = VargaSpec(
    number=4,
    name="Chaturthamsa",
    verification_status="classical",
    source="P.V.R. Narasimha Rao, section 6.2.4, example 12.",
    algorithm=(
        "Four parts of 7 degrees 30 minutes, counted as the 1st, 4th, 7th and "
        "10th signs from the occupied sign."
    ),
    classical_subject="Residence, property and fortune.",
    place=_place,
)
