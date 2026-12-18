"""D27 Saptavimshamsha.

Fire from Aries, earth from Cancer, air from Libra, water from Capricorn.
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


# These starts are not the navamsha starts. Earth and water are swapped relative to D9.
_START = (0, 3, 6, 9)


def _place(longitude: float) -> Placement:
    return equal_from_start(longitude, 27, lambda sign: _START[element(sign)], step=1)


VARGA = VargaSpec(
    number=27,
    name="Saptavimshamsha",
    verification_status="classical",
    source="P.V.R. Narasimha Rao, section 6.2.16, example 23. Also called Bhamsha or Nakshatramsha.",
    algorithm=(
        "Twenty-seven parts of 1 degree 6 minutes 40 seconds. Fire signs start "
        "at Aries, earth signs at Cancer, air signs at Libra, and water signs at Capricorn."
    ),
    classical_subject="Strengths, weaknesses and inherent nature.",
    notes="D27 does not reuse the D9 element starts. Water starts at Capricorn here, and at Cancer in navamsha.",
    place=_place,
)
