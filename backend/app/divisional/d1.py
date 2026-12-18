"""D1 Rashi.

The rashi chart is the sidereal sign of the longitude itself.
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
    return equal_from_start(longitude, 1, lambda sign: sign, step=1)


VARGA = VargaSpec(
    number=1,
    name="Rashi",
    verification_status="classical",
    source="Sidereal longitude. P.V.R. Narasimha Rao, section 6.2.1.",
    algorithm=(
        "The sign is the 30 degree segment of the sidereal longitude. "
        "The degree inside the sign is the remainder, not a rescaled varga degree."
    ),
    classical_subject="Physical existence and the birth chart.",
    place=_place,
)
