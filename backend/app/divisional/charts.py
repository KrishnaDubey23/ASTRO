"""Turn sidereal longitudes into divisional-chart payloads.

Nakshatra and retrograde status belong to the birth longitude. A varga
changes the sign, not those astronomical facts. Degrees inside a higher
varga are a proportional scale across that one part, except in D1.
"""

from __future__ import annotations

from app.divisional import all_vargas
from app.divisional.base import SIGN_ABBR, SIGNS
from app.engine.format import format_degree_in_sign

BODY_ORDER: tuple[str, ...] = (
    "lagna",
    "sun",
    "moon",
    "mars",
    "mercury",
    "jupiter",
    "venus",
    "saturn",
    "rahu",
    "ketu",
    "uranus",
    "neptune",
    "pluto",
)

ABBREVIATIONS: dict[str, str] = {
    "lagna": "Lg",
    "sun": "Su",
    "moon": "Mo",
    "mars": "Ma",
    "mercury": "Me",
    "jupiter": "Ju",
    "venus": "Ve",
    "saturn": "Sa",
    "rahu": "Ra",
    "ketu": "Ke",
    "uranus": "Ur",
    "neptune": "Ne",
    "pluto": "Pl",
}

NAMES: dict[str, str] = {
    "lagna": "Ascendant",
    "sun": "Sun",
    "moon": "Moon",
    "mars": "Mars",
    "mercury": "Mercury",
    "jupiter": "Jupiter",
    "venus": "Venus",
    "saturn": "Saturn",
    "rahu": "Rahu",
    "ketu": "Ketu",
    "uranus": "Uranus",
    "neptune": "Neptune",
    "pluto": "Pluto",
}


def _house(body_sign: int, lagna_sign: int) -> int:
    return (body_sign - lagna_sign) % 12 + 1


def build_divisional_charts(
    longitudes: dict[str, float],
    retrograde: dict[str, bool | None],
    nakshatra: dict[str, str | None],
    pada: dict[str, int | None],
) -> list[dict]:
    missing = [key for key in BODY_ORDER if key not in longitudes]
    if missing:
        raise ValueError(f"Divisional charts need longitudes for: {', '.join(missing)}")

    charts: list[dict] = []
    for spec in all_vargas():
        base = {
            "division": spec.number,
            "name": spec.name,
            "verification_status": spec.verification_status,
            "positions_calculated": spec.calculates_positions,
            "source": spec.source,
            "algorithm": spec.algorithm,
            "notes": spec.notes,
            "classical_subject": spec.classical_subject,
        }
        if not spec.calculates_positions:
            charts.append({**base, "lagna_sign": None, "lagna_sign_index": None, "bodies": None})
            continue

        placements = {key: spec.placement(longitudes[key]) for key in BODY_ORDER}
        lagna = placements["lagna"]
        if lagna is None:
            raise RuntimeError(f"D{spec.number} did not place the ascendant.")
        degree_kind = "sidereal" if spec.number == 1 else "proportional"
        bodies = []
        for key in BODY_ORDER:
            placement = placements[key]
            if placement is None:
                raise RuntimeError(f"D{spec.number} did not place {key}.")
            bodies.append(
                {
                    "id": key,
                    "name": NAMES[key],
                    "abbreviation": ABBREVIATIONS[key],
                    "longitude": longitudes[key],
                    "sign_index": placement.sign_index,
                    "sign": SIGNS[placement.sign_index],
                    "sign_abbr": SIGN_ABBR[placement.sign_index],
                    "degree_in_sign": placement.degree_in_sign,
                    "degree_dms": format_degree_in_sign(placement.degree_in_sign),
                    "degree_kind": degree_kind,
                    "part": placement.part_index + 1,
                    "part_count": placement.part_count,
                    "house": _house(placement.sign_index, lagna.sign_index),
                    "retrograde": retrograde.get(key),
                    "sidereal_nakshatra": nakshatra.get(key),
                    "sidereal_pada": pada.get(key),
                }
            )
        charts.append(
            {
                **base,
                "lagna_sign": SIGNS[lagna.sign_index],
                "lagna_sign_index": lagna.sign_index,
                "bodies": bodies,
            }
        )
    return charts
