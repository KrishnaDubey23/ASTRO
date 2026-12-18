"""D9 Navamsha.

Fire from Aries, earth from Capricorn, air from Libra, water from Cancer.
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


# element(): 0 fire, 1 earth, 2 air, 3 water.
_START = (0, 9, 6, 3)


def _place(longitude: float) -> Placement:
    return equal_from_start(longitude, 9, lambda sign: _START[element(sign)], step=1)


VARGA = VargaSpec(
    number=9,
    name="Navamsha",
    verification_status="classical",
    source="P.V.R. Narasimha Rao, section 6.2.9, example 16.",
    algorithm=(
        "Nine parts of 3 degrees 20 minutes. Fire signs start at Aries, "
        "earth signs at Capricorn, air signs at Libra, and water signs at Cancer."
    ),
    classical_subject="Marriage, spouse, dharma and the inner self.",
    place=_place,
)
