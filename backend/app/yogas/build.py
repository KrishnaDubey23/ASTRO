"""Identify the defined classical yogas from D1, and from D9 where noted."""

from __future__ import annotations

from app.knowledge.retrieve import search_passages
from app.models.schemas import (
    ChartYogas,
    KundliResponse,
    ReadingSource,
    YogaCondition,
    YogaFinding,
)
from app.reading.tables import (
    CLASSICAL_GRAHAS,
    DEBILITATION,
    EXALTATION,
    OWN_SIGNS,
    SIGN_LORDS,
)
from app.relations.tables import ASPECT_HOUSES, NATURAL_BENEFICS, natural_relation
from app.yogas.sources import NEEDLES, SOURCES

RULE = (
    "Each yoga is checked against the classical condition named in its source. "
    "A yoga is formed when those conditions are met. "
    "It is weakened when a required supporting condition fails, "
    "cancelled when a named cancellation applies, "
    "and modified when a further classical factor changes the reading. "
    "D1 is the chart used for these yogas. D9 is noted for Neecha Bhanga. "
    "Withheld divisions are not used."
)

KENDRA = {1, 4, 7, 10}
DUSTHANA = {6, 8, 12}
MAHAPURUSHA = (
    ("ruchaka", "mars", "Ruchaka"),
    ("bhadra", "mercury", "Bhadra"),
    ("hamsa", "jupiter", "Hamsa"),
    ("malavya", "venus", "Malavya"),
    ("sasa", "saturn", "Sasa"),
)
COMBUST_DIRECT = {"moon": 12.0, "mars": 17.0, "mercury": 14.0, "jupiter": 11.0, "venus": 10.0, "saturn": 16.0}
COMBUST_RETRO = {"mars": 8.0, "mercury": 12.0, "jupiter": 11.0, "venus": 8.0, "saturn": 16.0}
UPACHAYA_FROM_MOON = {3, 6, 10, 11}


def build_yogas(chart: KundliResponse) -> ChartYogas:
    by_id = {row.id: row for row in chart.planets if row.id in CLASSICAL_GRAHAS}
    yogas: list[YogaFinding] = []
    yogas.extend(_mahapurusha(chart, by_id))
    yogas.append(_gaja_kesari(chart, by_id))
    yogas.append(_budha_aditya(by_id))
    yogas.extend(_dhana(chart, by_id))
    yogas.extend(_raja(chart, by_id))
    yogas.extend(_viparita(chart, by_id))
    yogas.append(_neecha_bhanga(chart, by_id))
    yogas.extend(_parivartana(chart, by_id))
    yogas.append(_kemadruma(chart, by_id))
    return ChartYogas(rule=RULE, yogas=yogas)


def _mahapurusha(chart: KundliResponse, by_id: dict) -> list[YogaFinding]:
    findings = []
    moon_sign = by_id["moon"].sign_index
    for key, planet, name in MAHAPURUSHA:
        row = by_id[planet]
        own_or_exalted = row.sign_index in OWN_SIGNS[planet] or row.sign_index == EXALTATION[planet]
        kendra_lagna = row.whole_sign_house in KENDRA
        house_from_moon = ((row.sign_index - moon_sign) % 12) + 1
        kendra_moon = house_from_moon in KENDRA
        combust = _combust(planet, row, by_id["sun"])
        conditions = [
            _cond("own_or_exalted", own_or_exalted, f"{planet} in {row.sign}"),
            _cond("kendra", kendra_lagna or kendra_moon, f"house {row.whole_sign_house} from lagna, {house_from_moon} from Moon"),
        ]
        fulfilled = own_or_exalted and (kendra_lagna or kendra_moon)
        modifiers = []
        status = "absent"
        if fulfilled:
            status = "formed"
            if combust:
                status = "weakened"
                modifiers.append(f"{planet} is combust")
            if not kendra_lagna and kendra_moon:
                status = "modified" if status == "formed" else status
                modifiers.append("the kendra is counted from the Moon")
            if kendra_lagna:
                modifiers.append("Phaladeepika also counts this yoga from the Moon")
        findings.append(
            _finding(key, name, "pancha_mahapurusha", conditions, fulfilled, status, modifiers, 1)
        )
    return findings


def _gaja_kesari(chart: KundliResponse, by_id: dict) -> YogaFinding:
    jupiter = by_id["jupiter"]
    moon = by_id["moon"]
    from_lagna = jupiter.whole_sign_house in KENDRA
    from_moon = (((jupiter.sign_index - moon.sign_index) % 12) + 1) in KENDRA
    angular = from_lagna or from_moon
    helpers = [
        key
        for key in NATURAL_BENEFICS
        if key != "jupiter"
        and (
            by_id[key].sign_index == jupiter.sign_index
            or _aspects(key, by_id[key].sign_index, jupiter.sign_index)
        )
    ]
    debilitated = jupiter.sign_index == DEBILITATION["jupiter"]
    combust = _combust("jupiter", jupiter, by_id["sun"])
    enemy = natural_relation("jupiter", SIGN_LORDS[jupiter.sign_index]) == "enemy"
    conditions = [
        _cond("jupiter_kendra", angular, f"Jupiter house {jupiter.whole_sign_house} from lagna"),
        _cond("benefic_link", bool(helpers), ", ".join(helpers) if helpers else "no other benefic joins or aspects Jupiter"),
        _cond("not_debilitated", not debilitated, jupiter.sign),
        _cond("not_combust", not combust, "combust" if combust else "not combust"),
        _cond("not_enemy_sign", not enemy, jupiter.sign),
    ]
    fulfilled = all(item.met for item in conditions)
    modifiers = []
    status = "absent"
    if angular and not fulfilled:
        status = "weakened"
        modifiers.append("Jupiter is in a kendra, and a supporting condition of verses 3-4 is missing")
    elif fulfilled:
        status = "formed"
        if from_moon and not from_lagna:
            status = "modified"
            modifiers.append("the kendra is counted from the Moon")
    return _finding("gaja_kesari", "Gaja Kesari", "gaja_kesari", conditions, fulfilled, status, modifiers, 1)


def _budha_aditya(by_id: dict) -> YogaFinding:
    sun = by_id["sun"]
    mercury = by_id["mercury"]
    together = sun.sign_index == mercury.sign_index
    combust = _combust("mercury", mercury, sun)
    conditions = [
        _cond("sun_mercury_together", together, f"Sun in {sun.sign}, Mercury in {mercury.sign}"),
    ]
    modifiers = []
    status = "absent"
    fulfilled = together
    if together:
        status = "formed"
        modifiers.append(f"the conjunction falls in house {sun.whole_sign_house}")
        if combust:
            status = "modified"
            modifiers.append("Mercury is combust")
        if mercury.sign_index == DEBILITATION["mercury"] or sun.sign_index == DEBILITATION["sun"]:
            status = "weakened"
            modifiers.append("Saravali withholds the kendra result when either planet is debilitated")
    return _finding("budha_aditya", "Budha-Aditya", "budha_aditya", conditions, fulfilled, status, modifiers, 1)


def _dhana(chart: KundliResponse, by_id: dict) -> list[YogaFinding]:
    moon = by_id["moon"]
    benefics = []
    for key in ("mercury", "jupiter", "venus"):
        house = ((by_id[key].sign_index - moon.sign_index) % 12) + 1
        if house in UPACHAYA_FROM_MOON:
            benefics.append(f"{key} in {house} from Moon")
    count = len(benefics)
    conditions = [
        _cond("benefics_in_upachaya", count > 0, "; ".join(benefics) if benefics else "no benefic in 3, 6, 10 or 11 from the Moon"),
    ]
    status = "absent"
    fulfilled = count > 0
    modifiers = []
    if count == 3:
        status = "formed"
        modifiers.append("three benefics: BPHS reads full wealth")
    elif count == 2:
        status = "modified"
        modifiers.append("two benefics: BPHS reads medium wealth")
    elif count == 1:
        status = "weakened"
        modifiers.append("one benefic: BPHS reads negligible wealth")
    upachaya = _finding("dhana_upachaya", "Dhana Yoga", "dhana", conditions, fulfilled, status, modifiers, 1)

    lord2 = _lord(chart, 2)
    lord11 = _lord(chart, 11)
    linked, detail, kind = _lords_linked(lord2, lord11, by_id)
    exchange = by_id[lord2].whole_sign_house == 11 and by_id[lord11].whole_sign_house == 2
    occupation = by_id[lord2].whole_sign_house == 11 or by_id[lord11].whole_sign_house == 2
    conditions2 = [
        _cond("lords_linked", linked, detail),
        _cond("exchange_or_occupation", exchange or occupation, f"{lord2} in house {by_id[lord2].whole_sign_house}, {lord11} in house {by_id[lord11].whole_sign_house}"),
    ]
    fulfilled2 = linked or exchange or occupation
    status2 = "formed" if exchange else ("modified" if fulfilled2 else "absent")
    modifiers2 = []
    if exchange:
        modifiers2.append("Phaladeepika names the 2nd-11th exchange among the Maha yogas")
    elif kind == "aspect":
        status2 = "modified"
        modifiers2.append("the lords are linked by a one-way aspect")
    pair = _finding("dhana_2_11", "Dhana Yoga, 2nd and 11th", "dhana", conditions2, fulfilled2, status2, modifiers2, 1)
    return [upachaya, pair]


def _raja(chart: KundliResponse, by_id: dict) -> list[YogaFinding]:
    lord5 = _lord(chart, 5)
    lord9 = _lord(chart, 9)
    linked, detail, kind = _lords_linked(lord5, lord9, by_id)
    mutual = kind in {"conjunction", "mutual_aspect", "exchange", "shared_lord"}
    conditions = [
        _cond("fifth_ninth_linked", mutual or kind == "aspect", detail),
        _cond("mutual_or_conjunct", mutual, detail),
    ]
    fulfilled = mutual
    status = "formed" if mutual else ("modified" if kind == "aspect" else "absent")
    modifiers = ["the lords meet by a one-way aspect"] if kind == "aspect" else []
    five_nine = _finding("raja_5_9", "Raja Yoga, 5th and 9th lords", "raja", conditions, fulfilled, status, modifiers, 1)

    pairs = ((4, 5), (4, 9), (10, 5), (10, 9), (1, 5), (1, 9))
    hits = []
    weak_hits = []
    for first, second in pairs:
        a = _lord(chart, first)
        b = _lord(chart, second)
        linked, detail, kind = _lords_linked(a, b, by_id)
        if kind in {"conjunction", "mutual_aspect", "exchange", "shared_lord"}:
            hits.append(f"{first}-{second}: {detail}")
        elif kind == "aspect":
            weak_hits.append(f"{first}-{second}: {detail}")
    conditions = [
        _cond("kendra_trikona_joined", bool(hits), "; ".join(hits) if hits else "no kendra lord joins a trikona lord"),
    ]
    fulfilled = bool(hits)
    status = "formed" if hits else ("modified" if weak_hits else "absent")
    modifiers = [f"one-way aspect: {item}" for item in weak_hits]
    kendra = _finding(
        "raja_kendra_trikona",
        "Raja Yoga, kendra and trikona lords",
        "raja",
        conditions,
        fulfilled,
        status,
        modifiers,
        1,
    )

    lord10 = _lord(chart, 10)
    linked, detail, kind = _lords_linked(lord9, lord10, by_id)
    mutual = kind in {"conjunction", "mutual_aspect", "exchange", "shared_lord"}
    conditions = [_cond("ninth_tenth_joined", mutual or kind == "aspect", detail)]
    fulfilled = mutual
    status = "formed" if mutual else ("modified" if kind == "aspect" else "absent")
    modifiers = ["the 9th and 10th lords meet by a one-way aspect"] if kind == "aspect" else []
    nine_ten = _finding("raja_9_10", "Raja Yoga, 9th and 10th lords", "raja", conditions, fulfilled, status, modifiers, 1)
    return [five_nine, kendra, nine_ten]


def _viparita(chart: KundliResponse, by_id: dict) -> list[YogaFinding]:
    lord6 = _lord(chart, 6)
    lord8 = _lord(chart, 8)
    lord12 = _lord(chart, 12)
    house6 = by_id[lord6].whole_sign_house
    house8 = by_id[lord8].whole_sign_house
    house12 = by_id[lord12].whole_sign_house
    harsha_lords = house6 == 6 and house8 == 6 and house12 == 6
    harsha_own = house6 == 6
    malefic6 = _dusthana_aspected_by_malefic(chart, 6, by_id)
    conditions = [
        _cond("dusthana_lords_in_sixth", harsha_lords, f"6th lord in {house6}, 8th lord in {house8}, 12th lord in {house12}"),
        _cond("sixth_lord_in_sixth", harsha_own, f"6th lord in house {house6}"),
        _cond("malefic_on_sixth", malefic6, "a malefic occupies or aspects the 6th" if malefic6 else "no malefic occupies or aspects the 6th"),
    ]
    fulfilled = harsha_lords or harsha_own or malefic6
    status = "formed" if harsha_lords else ("modified" if fulfilled else "absent")
    modifiers = []
    if harsha_own and not harsha_lords:
        modifiers.append("verse 63 asks for the 6th, 8th and 12th lords in the 6th; the 6th lord alone is in the 6th")
    if malefic6 and not harsha_lords:
        modifiers.append("verse 57 also forms this yoga when the 6th is joined or aspected by a malefic")
    harsha = _finding("harsha", "Harsha Yoga", "viparita", conditions, fulfilled, status, modifiers, 1)

    sarala_own = house8 == 8
    malefic8 = _dusthana_aspected_by_malefic(chart, 8, by_id)
    conditions = [
        _cond("eighth_lord_in_eighth", sarala_own, f"8th lord in house {house8}"),
        _cond("malefic_on_eighth", malefic8, "a malefic occupies or aspects the 8th" if malefic8 else "no malefic occupies or aspects the 8th"),
    ]
    fulfilled = sarala_own or malefic8
    status = "formed" if sarala_own else ("modified" if malefic8 else "absent")
    modifiers = ["verse 57 also forms Sarala when the 8th is joined or aspected by a malefic"] if malefic8 and not sarala_own else []
    sarala = _finding("sarala", "Sarala Yoga", "viparita", conditions, fulfilled, status, modifiers, 1)

    vimala_own = house12 == 12
    malefic12 = _dusthana_aspected_by_malefic(chart, 12, by_id)
    conditions = [
        _cond("twelfth_lord_in_twelfth", vimala_own, f"12th lord in house {house12}"),
        _cond("malefic_on_twelfth", malefic12, "a malefic occupies or aspects the 12th" if malefic12 else "no malefic occupies or aspects the 12th"),
    ]
    fulfilled = vimala_own or malefic12
    status = "formed" if vimala_own else ("modified" if malefic12 else "absent")
    modifiers = ["verse 57 also forms Vimala when the 12th is joined or aspected by a malefic"] if malefic12 and not vimala_own else []
    vimala = _finding("vimala", "Vimala Yoga", "viparita", conditions, fulfilled, status, modifiers, 1)

    in_dusthana = house6 in DUSTHANA and house8 in DUSTHANA and house12 in DUSTHANA
    other_lords = {_lord(chart, house) for house in range(1, 13) if house not in DUSTHANA}
    related = []
    for lord in (lord6, lord8, lord12):
        for other in other_lords:
            if other == lord:
                continue
            linked, detail, kind = _lords_linked(lord, other, by_id)
            if linked:
                related.append(detail)
    conditions = [
        _cond("dusthana_lords_in_dusthana", in_dusthana, f"6th lord in {house6}, 8th lord in {house8}, 12th lord in {house12}"),
        _cond("unrelated_to_other_lords", not related, "; ".join(related) if related else "no link to the other house lords"),
    ]
    fulfilled = in_dusthana and not related
    status = "formed" if fulfilled else ("weakened" if in_dusthana else "absent")
    modifiers = ["a dusthana lord is linked to another house lord"] if in_dusthana and related else []
    viparita = _finding("viparita_raja", "Viparita Raja Yoga", "viparita", conditions, fulfilled, status, modifiers, 1)
    return [harsha, sarala, vimala, viparita]


def _neecha_bhanga(chart: KundliResponse, by_id: dict) -> YogaFinding:
    moon_sign = by_id["moon"].sign_index
    debilitated = [
        key
        for key in EXALTATION
        if by_id[key].sign_index == DEBILITATION[key]
    ]
    cancelled = []
    remaining = []
    for key in debilitated:
        reasons = _cancellation(key, chart, by_id, moon_sign)
        if reasons:
            cancelled.append(f"{key}: {', '.join(reasons)}")
        else:
            remaining.append(key)
    conditions = [
        _cond("a_planet_is_debilitated", bool(debilitated), ", ".join(debilitated) if debilitated else "no graha is debilitated"),
        _cond("debilitation_cancelled", bool(cancelled) and not remaining, "; ".join(cancelled) if cancelled else "no cancellation"),
    ]
    fulfilled = bool(cancelled)
    status = "absent"
    modifiers = []
    if cancelled and remaining:
        status = "modified"
        modifiers.append("still debilitated: " + ", ".join(remaining))
    elif cancelled:
        status = "formed"
    elif debilitated:
        status = "absent"
        modifiers.append("debilitation is present and none of the five cancellations applies")
    d9 = next((item for item in chart.divisional_charts if item.division == 9 and item.positions_calculated), None)
    if d9 and d9.bodies:
        for key in debilitated:
            body = next((item for item in d9.bodies if item.id == key), None)
            if body and body.sign_index == DEBILITATION[key]:
                modifiers.append(f"{key} is also debilitated in D9")
            elif body and body.sign_index == EXALTATION[key]:
                modifiers.append(f"{key} is exalted in D9")
    return _finding("neecha_bhanga", "Neecha Bhanga Raja Yoga", "neecha_bhanga", conditions, fulfilled, status, modifiers, 9)


def _parivartana(chart: KundliResponse, by_id: dict) -> list[YogaFinding]:
    findings = []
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
        first_house = by_id[pair[0]].whole_sign_house
        second_house = by_id[pair[1]].whole_sign_house
        houses = {first_house, second_house}
        if houses & DUSTHANA:
            kind = "Dainya"
        elif 3 in houses:
            kind = "Khala"
        else:
            kind = "Maha"
        conditions = [
            _cond("mutual_exchange", True, f"{pair[0]} in house {first_house}, {pair[1]} in house {second_house}"),
        ]
        modifiers = [f"{kind} exchange"]
        status = "formed" if kind == "Maha" else "modified"
        findings.append(
            _finding(
                f"parivartana_{pair[0]}_{pair[1]}",
                f"Parivartana, {pair[0]} and {pair[1]}",
                "parivartana",
                conditions,
                True,
                status,
                modifiers,
                1,
                source_key="parivartana",
            )
        )
    if not findings:
        findings.append(
            _finding(
                "parivartana",
                "Parivartana Yoga",
                "parivartana",
                [_cond("mutual_exchange", False, "no two sign lords occupy each other's signs")],
                False,
                "absent",
                [],
                1,
            )
        )
    return findings


def _kemadruma(chart: KundliResponse, by_id: dict) -> YogaFinding:
    moon = by_id["moon"]
    companions = [
        key
        for key in CLASSICAL_GRAHAS
        if key not in {"moon", "sun"} and by_id[key].sign_index == moon.sign_index
    ]
    second = ((moon.sign_index + 1) % 12)
    twelfth = ((moon.sign_index - 1) % 12)
    beside = [
        key
        for key in CLASSICAL_GRAHAS
        if key not in {"moon", "sun"} and by_id[key].sign_index in {second, twelfth}
    ]
    kendra_lagna = [
        key
        for key in CLASSICAL_GRAHAS
        if key != "sun" and by_id[key].whole_sign_house in KENDRA
    ]
    isolated = not companions and not beside
    empty_kendra = not kendra_lagna
    conditions = [
        _cond("no_planet_with_moon", not companions, ", ".join(companions) if companions else "Moon is alone, Sun excluded"),
        _cond("no_planet_second_or_twelfth", not beside, ", ".join(beside) if beside else "2nd and 12th from Moon are empty of the counted grahas"),
        _cond("no_planet_in_lagna_kendra", empty_kendra, ", ".join(kendra_lagna) if kendra_lagna else "no counted graha in a kendra from lagna"),
    ]
    formed = isolated and empty_kendra
    status = "absent"
    modifiers = []
    fulfilled = formed
    if isolated and not empty_kendra:
        status = "cancelled"
        fulfilled = False
        modifiers.append("a counted graha occupies a kendra from the lagna")
    elif formed:
        status = "formed"
        if by_id["sun"].sign_index in {moon.sign_index, second, twelfth}:
            modifiers.append("the Sun is beside or with the Moon; BPHS excludes the Sun from this count")
    return _finding("kemadruma", "Kemadruma Yoga", "kemadruma", conditions, fulfilled, status, modifiers, 1)


def _cancellation(planet: str, chart: KundliResponse, by_id: dict, moon_sign: int) -> list[str]:
    row = by_id[planet]
    depression_lord = SIGN_LORDS[row.sign_index]
    exalt_lord = SIGN_LORDS[EXALTATION[planet]]
    reasons = []
    for label, other in (("depression lord", depression_lord), ("exaltation lord", exalt_lord)):
        if other not in by_id:
            continue
        house = by_id[other].whole_sign_house
        from_moon = ((by_id[other].sign_index - moon_sign) % 12) + 1
        if house in KENDRA or from_moon in KENDRA:
            reasons.append(f"{label} {other} in kendra")
    if depression_lord in by_id and exalt_lord in by_id:
        gap = ((by_id[depression_lord].sign_index - by_id[exalt_lord].sign_index) % 12) + 1
        if gap in KENDRA:
            reasons.append("depression lord and exaltation lord are in mutual kendras")
    if depression_lord in by_id and _aspects(depression_lord, by_id[depression_lord].sign_index, row.sign_index):
        reasons.append(f"aspected by depression lord {depression_lord}")
    from_moon = ((row.sign_index - moon_sign) % 12) + 1
    if row.whole_sign_house in KENDRA or from_moon in KENDRA:
        reasons.append("the debilitated planet is itself in a kendra")
    return reasons


def _lords_linked(first: str, second: str, by_id: dict) -> tuple[bool, str, str]:
    if first == second:
        return True, f"{first} owns both houses", "shared_lord"
    a = by_id[first]
    b = by_id[second]
    if a.sign_index == b.sign_index:
        return True, f"{first} and {second} share {a.sign}", "conjunction"
    if SIGN_LORDS[a.sign_index] == second and SIGN_LORDS[b.sign_index] == first:
        return True, f"{first} and {second} exchange signs", "exchange"
    mutual = _aspects(first, a.sign_index, b.sign_index) and _aspects(second, b.sign_index, a.sign_index)
    if mutual:
        return True, f"{first} and {second} aspect each other", "mutual_aspect"
    if _aspects(first, a.sign_index, b.sign_index) or _aspects(second, b.sign_index, a.sign_index):
        return True, f"{first} and {second} are linked by aspect", "aspect"
    return False, f"{first} in {a.sign}, {second} in {b.sign}", "none"


def _lord(chart: KundliResponse, house: int) -> str:
    sign = (chart.ascendant.sign_index + house - 1) % 12
    return SIGN_LORDS[sign]


def _aspects(planet: str, from_sign: int, target_sign: int) -> bool:
    distance = ((target_sign - from_sign) % 12) + 1
    return distance in ASPECT_HOUSES[planet]


def _combust(planet: str, row, sun) -> bool:
    if planet not in COMBUST_DIRECT:
        return False
    orb = COMBUST_RETRO.get(planet, COMBUST_DIRECT[planet]) if row.retrograde else COMBUST_DIRECT[planet]
    return _separation(row.longitude, sun.longitude) <= orb


def _separation(first: float, second: float) -> float:
    delta = abs(first - second) % 360
    return min(delta, 360 - delta)


def _dusthana_aspected_by_malefic(chart: KundliResponse, house: int, by_id: dict) -> bool:
    sign = (chart.ascendant.sign_index + house - 1) % 12
    malefics = {"sun", "mars", "saturn", "rahu", "ketu"}
    for key in malefics:
        row = by_id[key]
        if row.sign_index == sign or _aspects(key, row.sign_index, sign):
            return True
    return False


def _cond(key: str, met: bool, detail: str) -> YogaCondition:
    return YogaCondition(key=key, met=met, detail=detail)


def _finding(
    key: str,
    name: str,
    family: str,
    conditions: list[YogaCondition],
    fulfilled: bool,
    status: str,
    modifiers: list[str],
    division: int,
    source_key: str | None = None,
) -> YogaFinding:
    source = SOURCES[source_key or key]
    return YogaFinding(
        id=key,
        name=name,
        family=family,
        conditions=conditions,
        fulfilled=fulfilled,
        status=status,
        modifiers=modifiers,
        division=division,
        source=source,
        excerpt=_excerpt(source_key or key),
    )


def _excerpt(key: str) -> ReadingSource | None:
    needles = list(NEEDLES.get(key, ()))
    if not needles:
        return None
    matches = search_passages(needles, limit=3)
    if not matches:
        return None
    hit = matches[0]
    return ReadingSource(book=hit.book, page=hit.page, language=hit.language, match=hit.match, text=hit.text)
