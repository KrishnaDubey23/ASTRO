"""D2 Hora.

Parasara hora. Odd signs: Sun then Moon. Even signs: Moon then Sun.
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


# Sun's hora is Leo. Moon's hora is Cancer.
_ODD = (4, 3)
_EVEN = (3, 4)


def _place(longitude: float) -> Placement:
    sign, degree = sign_and_degree(longitude)
    part = part_index(degree, 2)
    table = _ODD if is_odd_sign(sign) else _EVEN
    return Placement(
        sign_index=table[part],
        degree_in_sign=proportional_degree(degree, part, 2),
        part_index=part,
        part_count=2,
    )


VARGA = VargaSpec(
    number=2,
    name="Hora",
    verification_status="classical",
    source="P.V.R. Narasimha Rao, section 6.2.2. The worked Jupiter example at 29°49' Sagittarius falls in Moon's hora, Cancer.",
    algorithm=(
        "Each sign is split at 15 degrees. In an odd sign the first half is Leo "
        "(Sun) and the second half is Cancer (Moon). In an even sign the halves "
        "are reversed. Other hora schemes are not used."
    ),
    classical_subject="Wealth and money.",
    notes="Only Cancer and Leo occur in this Parasara hora.",
    place=_place,
)
