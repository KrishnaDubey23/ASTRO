"""D3 Drekkana.

Parashari drekkana: the sign, then the 5th, then the 9th.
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
    return equal_from_start(longitude, 3, lambda sign: sign, step=4)


VARGA = VargaSpec(
    number=3,
    name="Drekkana",
    verification_status="classical",
    source="P.V.R. Narasimha Rao, section 6.2.3, example 11.",
    algorithm=(
        "Three parts of 10 degrees. The first part stays in the sign, the second "
        "goes to the 5th sign, and the third goes to the 9th sign. "
        "Sequential parivritti drekkana is not used."
    ),
    classical_subject="Brothers and sisters.",
    place=_place,
)
