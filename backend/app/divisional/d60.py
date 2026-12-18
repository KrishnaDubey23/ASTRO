"""D60 Shashtiamsha.

Sixty parts of 30 arcminutes, counted forward from the occupied sign.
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
    return equal_from_start(longitude, 60, lambda sign: sign, step=1)


VARGA = VargaSpec(
    number=60,
    name="Shashtiamsha",
    verification_status="classical",
    source=(
        "P.V.R. Narasimha Rao, section 6.2.20, example 26. "
        "12°58' Scorpio, an even sign, is counted forward to Sagittarius."
    ),
    algorithm=(
        "Sixty parts of 30 arcminutes. Each part moves one sign forward from the "
        "occupied sign, in both odd and even signs. The part number is "
        "floor(degrees in the sign times 2) plus one."
    ),
    classical_subject="Past karma and matters read from the finest shodasavarga.",
    notes=(
        "Brihat Parashara Hora Shastra 6.40 reverses the shashtiamsha lords in even "
        "signs. That reversal is not applied to the sign sequence: the published "
        "numerical example counts an even sign forward. Deity names are omitted. "
        "The ascendant changes its shashtiamsha about every two minutes of clock time."
    ),
    place=_place,
)
