"""D44 Chaturchatvarimshamsha.

Unverified. No established Parashari sign map is implemented for this division.
"""

from __future__ import annotations

from app.divisional.base import VargaSpec

VARGA = VargaSpec(
    number=44,
    name='Chaturchatvarimshamsha',
    verification_status="unverified",
    source=(
        "Checked against Brihat Parashara Hora Shastra chapter 6 and "
        "P.V.R. Narasimha Rao, Vedic Astrology: An Integrated Approach, section 6.2. "
        "Neither source gives a sign map for this division."
    ),
    algorithm='No sign-mapping for D44 is stated in the shodasavarga of Brihat Parashara Hora Shastra or in the twenty divisional calculations published by P.V.R. Narasimha Rao (Vedic Astrology: An Integrated Approach, section 6.2). Positions are withheld. A generic count from the occupied sign is not applied, because that formula is not a documented rule for this varga.',
    classical_subject=None,
    notes="Shown in the catalogue so the gap is visible. Not a calculated chart.",
    place=None,
)
