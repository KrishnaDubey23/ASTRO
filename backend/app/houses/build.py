"""Read each house through its lord, occupants, aspects and paired houses."""

from __future__ import annotations

from app.divisional.base import SIGNS
from app.models.schemas import (
    ChartHouses,
    HouseAspect,
    HouseCombination,
    HouseRelation,
    KundliResponse,
    LordLink,
)
from app.reading.tables import CLASSICAL_GRAHAS, SIGN_LORDS, dignity
from app.relations.tables import ASPECT_HOUSES, SPECIAL_ASPECTS, natural_relation

RULE = (
    "Each house is the whole-sign house from the lagna. "
    "The lord is the Parashari lord of that sign. "
    "Occupants are the classical grahas in that sign. "
    "Aspects are Parashari graha drishti counted by sign onto the house. "
    "A house combination is present when the two lords are conjunct, "
    "aspect each other, exchange signs, or one lord occupies the other house."
)

PAIRS: tuple[tuple[int, int], ...] = (
    (1, 5),
    (1, 9),
    (1, 10),
    (2, 11),
    (4, 5),
    (4, 9),
    (5, 9),
    (5, 10),
    (9, 10),
    (4, 10),
    (6, 8),
    (6, 12),
    (8, 12),
)


def build_houses(chart: KundliResponse) -> ChartHouses:
    by_id = {row.id: row for row in chart.planets if row.id in CLASSICAL_GRAHAS}
    lagna = chart.ascendant.sign_index
    houses: list[HouseRelation] = []
    for house in range(1, 13):
        sign_index = (lagna + house - 1) % 12
        lord = SIGN_LORDS[sign_index]
        lord_row = by_id[lord]
        occupants = [
            key
            for key in CLASSICAL_GRAHAS
            if by_id[key].sign_index == sign_index
        ]
        aspected_by = _aspects_on_sign(sign_index, by_id)
        links = []
        for other in CLASSICAL_GRAHAS:
            if other == lord:
                continue
            links.append(
                LordLink(
                    planet=other,
                    conjunct=by_id[other].sign_index == lord_row.sign_index,
                    aspects=_aspects_sign(lord, lord_row.sign_index, by_id[other].sign_index),
                    aspected_by=_aspects_sign(other, by_id[other].sign_index, lord_row.sign_index),
                    natural=natural_relation(lord, other),
                )
            )
        houses.append(
            HouseRelation(
                house=house,
                sign=SIGNS[sign_index],
                sign_index=sign_index,
                lord=lord,
                occupants=occupants,
                aspected_by=aspected_by,
                lord_sign=lord_row.sign,
                lord_house=lord_row.whole_sign_house,
                lord_dignity=dignity(lord, lord_row.sign_index),
                lord_links=links,
                combinations=[],
            )
        )
    combinations = _combinations(houses, by_id)
    by_house = {item.house: item for item in houses}
    for combo in combinations:
        for house in combo.houses:
            by_house[house].combinations.append(combo)
    return ChartHouses(rule=RULE, houses=houses, combinations=combinations)


def _aspects_on_sign(sign_index: int, by_id: dict) -> list[HouseAspect]:
    hits: list[HouseAspect] = []
    for planet, row in by_id.items():
        distance = ((sign_index - row.sign_index) % 12) + 1
        if distance == 1:
            continue
        if distance not in ASPECT_HOUSES[planet]:
            continue
        kind = "special" if distance in SPECIAL_ASPECTS.get(planet, ()) else "seventh"
        hits.append(HouseAspect(planet=planet, house_from=distance, kind=kind))
    return hits


def _aspects_sign(planet: str, from_sign: int, target_sign: int) -> bool:
    distance = ((target_sign - from_sign) % 12) + 1
    return distance in ASPECT_HOUSES[planet]


def _combinations(houses: list[HouseRelation], by_id: dict) -> list[HouseCombination]:
    by_house = {item.house: item for item in houses}
    found: list[HouseCombination] = []
    for first, second in PAIRS:
        left = by_house[first]
        right = by_house[second]
        lord_a = left.lord
        lord_b = right.lord
        if lord_a == lord_b:
            found.append(
                HouseCombination(
                    houses=[first, second],
                    kind="shared_lord",
                    detail=f"{lord_a} owns houses {first} and {second}",
                )
            )
            continue
        row_a = by_id[lord_a]
        row_b = by_id[lord_b]
        if row_a.sign_index == row_b.sign_index:
            found.append(
                HouseCombination(
                    houses=[first, second],
                    kind="conjunction",
                    detail=f"{lord_a} and {lord_b} share {row_a.sign}",
                )
            )
        mutual = _aspects_sign(lord_a, row_a.sign_index, row_b.sign_index) and _aspects_sign(
            lord_b, row_b.sign_index, row_a.sign_index
        )
        if mutual:
            found.append(
                HouseCombination(
                    houses=[first, second],
                    kind="mutual_aspect",
                    detail=f"{lord_a} and {lord_b} aspect each other",
                )
            )
        elif _aspects_sign(lord_a, row_a.sign_index, row_b.sign_index) or _aspects_sign(
            lord_b, row_b.sign_index, row_a.sign_index
        ):
            found.append(
                HouseCombination(
                    houses=[first, second],
                    kind="aspect",
                    detail=f"{lord_a} and {lord_b} are linked by aspect",
                )
            )
        exchange = row_a.whole_sign_house == second and row_b.whole_sign_house == first
        if exchange:
            found.append(
                HouseCombination(
                    houses=[first, second],
                    kind="exchange",
                    detail=f"{lord_a} is in house {second} and {lord_b} is in house {first}",
                )
            )
        elif row_a.whole_sign_house == second:
            found.append(
                HouseCombination(
                    houses=[first, second],
                    kind="occupation",
                    detail=f"{lord_a}, lord of {first}, occupies house {second}",
                )
            )
        elif row_b.whole_sign_house == first:
            found.append(
                HouseCombination(
                    houses=[first, second],
                    kind="occupation",
                    detail=f"{lord_b}, lord of {second}, occupies house {first}",
                )
            )
    return found
