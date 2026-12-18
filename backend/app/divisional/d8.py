"""D8 Ashtamsha.

Movable signs from Aries, fixed from Sagittarius, dual from Leo.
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


# modality(): 0 movable, 1 fixed, 2 dual.
_START = (0, 8, 4)


def _place(longitude: float) -> Placement:
    return equal_from_start(longitude, 8, lambda sign: _START[modality(sign)], step=1)


VARGA = VargaSpec(
    number=8,
    name="Ashtamsha",
    verification_status="documented",
    source="P.V.R. Narasimha Rao, section 6.2.8, example 15. The step-by-step sentences are followed.",
    algorithm=(
        "Eight parts of 3 degrees 45 minutes. Movable signs start at Aries, "
        "fixed signs at Sagittarius, and dual signs at Leo."
    ),
    classical_subject="Sudden trouble and litigation.",
    notes=(
        "Rao says other versions of D8 exist. Example 15 starts dual Gemini at Leo "
        "and fixed Scorpio at Sagittarius, which is the rule implemented here."
    ),
    place=_place,
)
