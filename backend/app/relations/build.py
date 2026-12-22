"""Link the nine grahas by conjunction, aspect, lordship and friendship."""

from __future__ import annotations

from app.models.schemas import (
    AspectHit,
    ChartRelations,
    FriendshipLink,
    GrahaRelation,
    KundliResponse,
    Parivartana,
)
from app.reading.tables import CLASSICAL_GRAHAS, SIGN_LORDS
from app.relations.tables import (
    ASPECT_HOUSES,
    MALEFIC_HOUSES,
    MARAKA_HOUSES,
    NATURAL_BENEFICS,
    SPECIAL_ASPECTS,
    YOGA_KENDRA,
    YOGA_TRIKONA,
    natural_relation,
)

RULE = (
    "Conjunctions use the shared D1 sign. Aspects are Parashari graha drishti "
    "counted by sign: every graha aspects the 7th, Mars the 4th and 8th, "
    "Jupiter the 5th and 9th, and Saturn the 3rd and 10th. "
    "A mutual aspect is present when each graha aspects the other. "
    "The dispositor is the lord of the occupied sign. "
    "Parivartana is a mutual exchange of signs between two sign lords. "
    "Natural friendship is the directional table of the seven grahas. "
    "Functional status follows the houses owned from the lagna."
)


def build_relations(chart: KundliResponse) -> ChartRelations:
    by_id = {row.id: row for row in chart.planets if row.id in CLASSICAL_GRAHAS}
    lagna = chart.ascendant.sign_index
    owned = _houses_owned(lagna)
    grahas: list[GrahaRelation] = []
    for key in CLASSICAL_GRAHAS:
        row = by_id[key]
        conjunct = [
            other
            for other in CLASSICAL_GRAHAS
            if other != key and by_id[other].sign_index == row.sign_index
        ]
        aspects = _aspects_from(key, row.sign_index, by_id)
        aspected_by = [
            other
            for other in CLASSICAL_GRAHAS
            if other != key and _aspects_sign(other, by_id[other].sign_index, row.sign_index)
        ]
        mutual = [
            other
            for other in aspected_by
            if any(hit.target == other for hit in aspects)
        ]
        dispositor = SIGN_LORDS[row.sign_index]
        houses = owned.get(key, [])
        status, yogakaraka, maraka, kendradhipati = _functional(key, houses)
        friendships = []
        for other in CLASSICAL_GRAHAS:
            if other == key:
                continue
            relation = natural_relation(key, other)
            if relation is None:
                continue
            friendships.append(FriendshipLink(planet=other, relation=relation))
        grahas.append(
            GrahaRelation(
                planet=key,
                sign_index=row.sign_index,
                sign=row.sign,
                house=row.whole_sign_house,
                conjunct=conjunct,
                aspects=aspects,
                aspected_by=aspected_by,
                mutual_aspects=mutual,
                dispositor=dispositor,
                dispositor_chain=_chain(key, by_id),
                dispositor_relation=natural_relation(key, dispositor),
                houses_owned=houses,
                functional=status,
                yogakaraka=yogakaraka,
                maraka=maraka,
                kendradhipati=kendradhipati,
                friendships=friendships,
            )
        )
    return ChartRelations(rule=RULE, grahas=grahas, exchanges=_exchanges(by_id))


def _aspects_from(planet: str, sign_index: int, by_id: dict) -> list[AspectHit]:
    hits: list[AspectHit] = []
    for house in ASPECT_HOUSES[planet]:
        target_sign = (sign_index + house - 1) % 12
        kind = "special" if house in SPECIAL_ASPECTS.get(planet, ()) else "seventh"
        for other, row in by_id.items():
            if other == planet:
                continue
            if row.sign_index == target_sign:
                hits.append(AspectHit(target=other, house_from=house, kind=kind, target_sign=row.sign))
    return hits


def _aspects_sign(planet: str, from_sign: int, target_sign: int) -> bool:
    distance = ((target_sign - from_sign) % 12) + 1
    return distance in ASPECT_HOUSES[planet]


def _chain(planet: str, by_id: dict) -> list[str]:
    chain = [planet]
    seen = {planet}
    current = planet
    while True:
        lord = SIGN_LORDS[by_id[current].sign_index]
        chain.append(lord)
        if lord in seen or by_id[lord].sign_index in _own_signs(lord):
            break
        seen.add(lord)
        current = lord
        if len(chain) > 8:
            break
    return chain


def _own_signs(planet: str) -> set[int]:
    return {index for index, lord in enumerate(SIGN_LORDS) if lord == planet}


def _houses_owned(lagna_sign: int) -> dict[str, list[int]]:
    owned: dict[str, list[int]] = {key: [] for key in CLASSICAL_GRAHAS}
    for house in range(1, 13):
        sign = (lagna_sign + house - 1) % 12
        owned[SIGN_LORDS[sign]].append(house)
    return owned


def _functional(planet: str, houses: list[int]) -> tuple[str, bool, bool, bool]:
    owned = set(houses)
    yogakaraka = bool(owned & YOGA_KENDRA) and bool(owned & YOGA_TRIKONA)
    maraka = bool(owned & MARAKA_HOUSES)
    kendradhipati = planet in NATURAL_BENEFICS and bool(owned & {4, 7, 10}) and not bool(owned & YOGA_TRIKONA) and 1 not in owned
    if yogakaraka:
        return "yogakaraka", True, maraka, False
    if 1 in owned or owned & {5, 9}:
        return "benefic", False, maraka, kendradhipati
    if owned & MALEFIC_HOUSES:
        return "malefic", False, maraka, kendradhipati
    return "neutral", False, maraka, kendradhipati


def _exchanges(by_id: dict) -> list[Parivartana]:
    found: list[Parivartana] = []
    seen: set[tuple[str, str]] = set()
    for key, row in by_id.items():
        lord = SIGN_LORDS[row.sign_index]
        if lord == key or lord not in by_id:
            continue
        other = by_id[lord]
        if SIGN_LORDS[other.sign_index] != key:
            continue
        pair = tuple(sorted((key, lord)))
        if pair in seen:
            continue
        seen.add(pair)
        found.append(
            Parivartana(
                first=pair[0],
                second=pair[1],
                first_house=by_id[pair[0]].whole_sign_house,
                second_house=by_id[pair[1]].whole_sign_house,
                first_sign=by_id[pair[0]].sign,
                second_sign=by_id[pair[1]].sign,
            )
        )
    return found
