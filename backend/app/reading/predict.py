"""Turn the calculated reading into the predictions an astrology app shows.

Each card names the houses, grahas, dasha and varga it used. Withheld
divisional charts stay out of the prediction.
"""

from __future__ import annotations

from app.divisional.base import SIGNS
from app.models.schemas import KundliResponse, Prediction, ReadingLine, ReadingSource
from app.reading.i18n import dignity_text, house_label, nakshatra_name, planet_name, sign_label, sign_name
from app.reading.tables import CLASSICAL_GRAHAS, SIGN_LORDS, dignity
from app.timing.gochara import (
    JUPITER_HOUSE,
    JUPITER_HOUSE_HI,
    MOON_HOUSE,
    MOON_HOUSE_HI,
    SATURN_HOUSE,
    SATURN_HOUSE_HI,
    SUN_HOUSE,
    SUN_HOUSE_HI,
)
from app.timing.periods import timing_facts
from app.timing.vimshottari import format_years

_AREAS: tuple[dict, ...] = (
    {
        "id": "career",
        "house": 10,
        "karaka": "sun",
        "division": 10,
        "en": "Career",
        "hi": "कर्म",
        "en_subject": "the 10th house, its lord, the Sun and the dashamsha",
        "hi_subject": "दशम भाव, उसके स्वामी, सूर्य और दशमांश",
    },
    {
        "id": "marriage",
        "house": 7,
        "karaka": "venus",
        "division": 9,
        "en": "Marriage",
        "hi": "विवाह",
        "en_subject": "the 7th house, its lord, Venus and the navamsha",
        "hi_subject": "सप्तम भाव, उसके स्वामी, शुक्र और नवमांश",
    },
    {
        "id": "wealth",
        "house": 2,
        "karaka": "jupiter",
        "division": 2,
        "en": "Wealth",
        "hi": "धन",
        "en_subject": "the 2nd house, its lord, Jupiter and the hora chart",
        "hi_subject": "द्वितीय भाव, उसके स्वामी, गुरु और होरा",
    },
    {
        "id": "children",
        "house": 5,
        "karaka": "jupiter",
        "division": 7,
        "en": "Children",
        "hi": "संतान",
        "en_subject": "the 5th house, its lord, Jupiter and the saptamsha",
        "hi_subject": "पंचम भाव, उसके स्वामी, गुरु और सप्तमांश",
    },
    {
        "id": "health",
        "house": 6,
        "karaka": "mars",
        "division": 6,
        "en": "Health",
        "hi": "स्वास्थ्य",
        "en_subject": "the 6th house, its lord, Mars and the shashthamsha",
        "hi_subject": "षष्ठ भाव, उसके स्वामी, मंगल और षष्ठांश",
    },
    {
        "id": "home",
        "house": 4,
        "karaka": "moon",
        "division": 4,
        "en": "Home",
        "hi": "घर",
        "en_subject": "the 4th house, its lord, the Moon and the chaturthamsha",
        "hi_subject": "चतुर्थ भाव, उसके स्वामी, चंद्र और चतुर्थांश",
    },
    {
        "id": "learning",
        "house": 5,
        "karaka": "mercury",
        "division": 24,
        "en": "Learning",
        "hi": "विद्या",
        "en_subject": "the 5th house, its lord, Mercury and the chaturvimshamsha",
        "hi_subject": "पंचम भाव, उसके स्वामी, बुध और चतुर्विंशांश",
    },
)


def build_predictions(
    chart: KundliResponse,
    language: str = "en",
    as_of=None,
    lines: list[ReadingLine] | None = None,
) -> list[Prediction]:
    language = "hi" if language == "hi" else "en"
    facts = timing_facts(chart, as_of)
    by_id = {row.id: row for row in chart.planets}
    by_line = {line.id: line for line in lines or []}
    cards = [
        _nature(chart, language, by_line),
        _period(chart, facts, language, by_line),
        _year(chart, facts, language, by_line),
        _today(chart, facts, language, by_line),
    ]
    for area in _AREAS:
        cards.append(_area(chart, facts, area, language, by_id, by_line))
    return cards


def _nature(chart: KundliResponse, language: str, by_line: dict[str, ReadingLine]) -> Prediction:
    hindi = language == "hi"
    lagna = chart.ascendant
    moon = next(row for row in chart.planets if row.id == "moon")
    lord_key = SIGN_LORDS[lagna.sign_index]
    lord = next(row for row in chart.planets if row.id == lord_key)
    lagna_sign = sign_name(lagna.sign_index, lagna.sign, language)
    moon_sign = sign_name(moon.sign_index, moon.sign, language)
    lord_sign = sign_name(lord.sign_index, lord.sign, language)
    lord_name = planet_name(lord_key, lord.name, language)
    moon_nak = nakshatra_name(moon.nakshatra, language)
    lagna_nak = nakshatra_name(lagna.nakshatra, language)
    if hindi:
        text = (
            f"स्वभाव लग्न {lagna_sign}, {lagna_nak} पद {lagna.pada}, से पढ़ा जाता है। "
            f"यह राशि {sign_label(lagna.sign_index, language)} देती है। "
            f"लग्नेश {lord_name} जन्म में {lord_sign}, भाव {lord.house} में हैं, "
            f"इसलिए जीवन की दिशा {house_label(lord.house, language)} से चलती है। "
            f"चंद्र {moon_sign} में, {moon_nak} पद {moon.pada}, भाव {moon.house} में हैं। "
            f"मन {sign_label(moon.sign_index, language)} और {house_label(moon.house, language)} की ओर झुकता है।"
        )
        title = "स्वभाव"
    else:
        text = (
            f"The nature of this chart is read from a {lagna_sign} ascendant, {lagna_nak} pada {lagna.pada}. "
            f"That rising sign gives {sign_label(lagna.sign_index, language)}. "
            f"The ascendant lord {lord_name} is natal in {lord_sign}, house {lord.house}, "
            f"so the direction of life runs through {house_label(lord.house, language)}. "
            f"The Moon in {moon_sign}, {moon_nak} pada {moon.pada}, house {moon.house}, "
            f"sets the mind toward {sign_label(moon.sign_index, language)}, "
            f"and toward {house_label(moon.house, language)}."
        )
        title = "Nature"
    text = f"{text}{_yoga_sentence(chart, language, families={'pancha_mahapurusha', 'gaja_kesari', 'budha_aditya', 'kemadruma', 'neecha_bhanga', 'parivartana'})}"
    return Prediction(
        id="nature",
        title=title,
        text=text,
        basis=[lagna_sign, lord_name, moon_nak],
        sources=_sources_for(("lagna", "moon", lord_key), by_line),
    )


def _period(chart: KundliResponse, facts, language: str, by_line: dict[str, ReadingLine]) -> Prediction:
    hindi = language == "hi"
    if facts.mahadasha is None or facts.antardasha is None:
        text = (
            "यह तिथि विंशोत्तरी के 120 वर्षों के बाहर है, इसलिए वर्तमान दशा फल नहीं लिखा गया।"
            if hindi
            else "This date sits outside the 120-year Vimshottari span, so the current period is left unstated."
        )
        return Prediction(id="period", title="अभी" if hindi else "Current period", text=text, basis=[], sources=[])
    maha_name = planet_name(facts.mahadasha.lord, facts.mahadasha.lord.title(), language)
    antar_name = planet_name(facts.antardasha.lord, facts.antardasha.lord.title(), language)
    opening = planet_name(facts.opening_lord, facts.opening_lord.title(), language)
    moon = next(row for row in chart.planets if row.id == "moon")
    nak = nakshatra_name(moon.nakshatra, language)
    maha_place = _placed(chart, facts.mahadasha.lord, language)
    antar_place = _placed(chart, facts.antardasha.lord, language)
    elapsed = format_years(facts.elapsed, language)
    balance = format_years(facts.remaining, language)
    if hindi:
        text = (
            f"जीवन की दशा चंद्र नक्षत्र {nak} से खुलती है। आरम्भिक स्वामी {opening} हैं, "
            f"जन्म पर {elapsed} बीत चुका था और {balance} शेष था। "
            f"अभी महादशा {maha_name} है, {facts.mahadasha.start.date().isoformat()} से {facts.mahadasha.end.date().isoformat()} तक। "
            f"{maha_place} फलदीपिका इस दशा का फल स्वामी की जन्म स्थिति से पढ़ती है। "
            f"अन्तर्दशा {antar_name} है, {facts.antardasha.start.date().isoformat()} से {facts.antardasha.end.date().isoformat()} तक। "
            f"{antar_place}"
        )
        title = "वर्तमान दशा"
    else:
        text = (
            f"The life periods open from the Moon's nakshatra {nak}. The opening lord is {opening}. "
            f"At birth {elapsed} of that period had passed and {balance} remained. "
            f"The period in force is the {maha_name} mahadasha, "
            f"{facts.mahadasha.start.date().isoformat()} to {facts.mahadasha.end.date().isoformat()}. "
            f"{maha_place} Phaladeepika reads this period from the lord's condition at birth. "
            f"The antardasha is {antar_name}, "
            f"{facts.antardasha.start.date().isoformat()} to {facts.antardasha.end.date().isoformat()}. "
            f"{antar_place}"
        )
        title = "Current period"
    return Prediction(
        id="period",
        title=title,
        text=text,
        basis=[maha_name, antar_name, nak],
        sources=_sources_for(("life", "year", facts.mahadasha.lord), by_line),
    )


def _year(chart: KundliResponse, facts, language: str, by_line: dict[str, ReadingLine]) -> Prediction:
    hindi = language == "hi"
    if facts.mahadasha is None or facts.antardasha is None:
        text = (
            "इस वर्ष का दशा फल नहीं लिखा गया।"
            if hindi
            else "The year prediction is left unstated because no dasha lord is in force."
        )
        return Prediction(id="year", title="यह वर्ष" if hindi else "This year", text=text, basis=[], sources=[])
    maha_name = planet_name(facts.mahadasha.lord, facts.mahadasha.lord.title(), language)
    antar_name = planet_name(facts.antardasha.lord, facts.antardasha.lord.title(), language)
    jupiter = _transit_sentence("jupiter", facts.houses["jupiter"], facts.marks["jupiter"], language)
    saturn = _transit_sentence("saturn", facts.houses["saturn"], facts.marks["saturn"], language)
    if hindi:
        text = (
            f"इस वर्ष का फल महादशा {maha_name} और अन्तर्दशा {antar_name} में पढ़ा जाता है। "
            f"जन्म चंद्र से {jupiter} {saturn}"
        )
        title = "यह वर्ष"
    else:
        text = (
            f"This year's result is read inside the {maha_name} mahadasha and the {antar_name} antardasha. "
            f"Counted from the natal Moon, {jupiter} {saturn}"
        )
        title = "This year"
    return Prediction(
        id="year",
        title=title,
        text=text,
        basis=[maha_name, antar_name, f"Jupiter {facts.houses['jupiter']}", f"Saturn {facts.houses['saturn']}"],
        sources=_sources_for(("year",), by_line),
    )


def _today(chart: KundliResponse, facts, language: str, by_line: dict[str, ReadingLine]) -> Prediction:
    hindi = language == "hi"
    moon = next(row for row in chart.planets if row.id == "moon")
    moon_sign = sign_name(moon.sign_index, moon.sign, language)
    favourable = [planet_name(key, key.title(), language) for key, mark in facts.marks.items() if mark == "auspicious"]
    obstructed = [planet_name(key, key.title(), language) for key, mark in facts.marks.items() if mark == "obstructed"]
    sun_effect = (SUN_HOUSE_HI if hindi else SUN_HOUSE)[facts.houses["sun"] - 1]
    moon_effect = (MOON_HOUSE_HI if hindi else MOON_HOUSE)[facts.houses["moon"] - 1]
    favourable_text = _join(favourable, hindi)
    obstructed_text = _join(obstructed, hindi)
    if hindi:
        favourable_bit = (
            f"शुभ भाव में {favourable_text} हैं।"
            if favourable
            else "आज अध्याय 26 का कोई शुभ गोचर नहीं है।"
        )
        obstructed_bit = f" वेध {obstructed_text} पर है।" if obstructed else ""
        text = (
            f"आज का फल जन्म चंद्र, {moon_sign}, से गिना जाता है। {favourable_bit}{obstructed_bit} "
            f"सूर्य भाव {facts.houses['sun']} में है: {sun_effect}। "
            f"चंद्र भाव {facts.houses['moon']} में है: {moon_effect}।"
        )
        title = "आज"
    else:
        favourable_bit = (
            f"A favourable house holds {favourable_text}."
            if favourable
            else "No graha named in chapter 26 is in a favourable house today."
        )
        obstructed_bit = f" Vedha obstructs {obstructed_text}." if obstructed else ""
        text = (
            f"Today's result is counted from the natal Moon in {moon_sign}. {favourable_bit}{obstructed_bit} "
            f"The Sun is in house {facts.houses['sun']}: {sun_effect}. "
            f"The Moon is in house {facts.houses['moon']}: {moon_effect}."
        )
        title = "Today"
    return Prediction(
        id="today",
        title=title,
        text=text,
        basis=[moon_sign, f"Sun {facts.houses['sun']}", f"Moon {facts.houses['moon']}"],
        sources=_sources_for(("day",), by_line),
    )


def _area(chart, facts, area: dict, language: str, by_id: dict, by_line: dict[str, ReadingLine]) -> Prediction:
    hindi = language == "hi"
    house = area["house"]
    sign_index = (chart.ascendant.sign_index + house - 1) % 12
    house_sign = sign_name(sign_index, SIGNS[sign_index], language)
    lord_key = SIGN_LORDS[sign_index]
    occupants = [
        row for row in chart.planets if row.house == house and row.id in CLASSICAL_GRAHAS
    ]
    occupant_names = _join([planet_name(row.id, row.name, language) for row in occupants], hindi)
    lord_sentence = _placed(chart, lord_key, language)
    karaka_sentence = _placed(chart, area["karaka"], language)
    varga = _varga_sentence(chart, area["division"], language)
    period_lord = facts.mahadasha.lord if facts.mahadasha else None
    period_bit = ""
    if period_lord:
        period_name = planet_name(period_lord, period_lord.title(), language)
        period_house = by_id[period_lord].house
        touches = period_lord == lord_key or period_lord == area["karaka"] or any(row.id == period_lord for row in occupants)
        if hindi:
            touch = "इस क्षेत्र को सीधे छूती है" if touches else "अपने जन्म भाव से इस क्षेत्र को प्रभावित करती है"
            period_bit = f" वर्तमान {period_name} महादशा भाव {period_house} में है और {touch}।"
        else:
            touch = "touches this area directly" if touches else "bears on this area from that house"
            period_bit = f" The current {period_name} mahadasha sits in house {period_house} and {touch}."
    subject = area["hi_subject"] if hindi else area["en_subject"]
    lead = {
        "career": "Career is predicted from",
        "marriage": "Marriage is predicted from",
        "wealth": "Wealth is predicted from",
        "children": "Children are predicted from",
        "health": "Health is predicted from",
        "home": "Home life is predicted from",
        "learning": "Learning is predicted from",
    }[area["id"]]
    if hindi:
        held = f"भाव {house} ({house_sign}) में {occupant_names} हैं।" if occupants else f"भाव {house} ({house_sign}) खाली है।"
        text = (
            f"{area['hi']} का फल {subject} से पढ़ा जाता है। {held} "
            f"भावेश: {lord_sentence} कारक: {karaka_sentence} {varga}"
            f"{_link_sentence(chart, lord_key, area['karaka'], language)}"
            f"{_house_sentence(chart, house, language)}{_yoga_sentence(chart, language, houses={house})}{period_bit}"
        )
        title = area["hi"]
    else:
        held = (
            f"House {house} ({house_sign}) holds {occupant_names}."
            if occupants
            else f"House {house} ({house_sign}) is empty of classical grahas."
        )
        text = (
            f"{lead} {subject}. {held} "
            f"The house lord: {lord_sentence} The karaka: {karaka_sentence} {varga}"
            f"{_link_sentence(chart, lord_key, area['karaka'], language)}"
            f"{_house_sentence(chart, house, language)}{_yoga_sentence(chart, language, houses={house})}{period_bit}"
        )
        title = area["en"]
    return Prediction(
        id=area["id"],
        title=title,
        text=text,
        basis=[f"House {house}", planet_name(lord_key, lord_key.title(), language), f"D{area['division']}"],
        sources=_sources_for((area["karaka"], lord_key, f"d{area['division']}"), by_line),
    )


def _link_sentence(chart: KundliResponse, lord_key: str, karaka: str, language: str) -> str:
    if chart.relations is None:
        return ""
    by_planet = {item.planet: item for item in chart.relations.grahas}
    keys = [lord_key] if lord_key == karaka else [lord_key, karaka]
    bits = [_one_link(by_planet.get(key), language) for key in keys]
    spoken = " ".join(bit for bit in bits if bit)
    return f" {spoken}" if spoken else ""


def _one_link(relation, language: str) -> str:
    if relation is None:
        return ""
    name = planet_name(relation.planet, relation.planet.title(), language)
    dispositor = planet_name(relation.dispositor, relation.dispositor.title(), language)
    conjunct = [planet_name(key, key.title(), language) for key in relation.conjunct]
    aspected = [planet_name(key, key.title(), language) for key in relation.aspected_by]
    if language == "hi":
        status = {
            "yogakaraka": "योगकारक",
            "benefic": "शुभ",
            "malefic": "अशुभ",
            "neutral": "सम",
        }.get(relation.functional, relation.functional)
        parts = [f"{name} का स्वामी {dispositor} हैं"]
        if conjunct:
            parts.append(_join(conjunct, True) + " के साथ हैं")
        if aspected:
            parts.append(_join(aspected, True) + " की दृष्टि में हैं")
        parts.append(f"इस लग्न के लिए {status}")
        return "। ".join(parts) + "।"
    parts = [f"{name} is disposed by {dispositor}"]
    if conjunct:
        parts.append("shares its sign with " + " and ".join(conjunct))
    if aspected:
        parts.append("receives the aspect of " + " and ".join(aspected))
    parts.append(f"and is a functional {relation.functional} for this lagna")
    return ", ".join(parts) + "."


def _placed(chart: KundliResponse, key: str, language: str) -> str:
    row = next(item for item in chart.planets if item.id == key)
    name = planet_name(key, row.name, language)
    sign = sign_name(row.sign_index, row.sign, language)
    raw = None if key in {"rahu", "ketu"} else dignity(key, row.sign_index)
    state = dignity_text(raw, language) if raw in {"exalted", "debilitated", "own sign"} else None
    if language == "hi":
        dignity_bit = f", बल {state}" if state else ""
        return f"{name} जन्म में {sign}, भाव {row.house} में हैं{dignity_bit}।"
    dignity_bit = f", {state}" if state else ""
    return f"{name} is natal in {sign}, house {row.house}{dignity_bit}."


def _varga_sentence(chart: KundliResponse, division: int, language: str) -> str:
    item = next((chart_item for chart_item in chart.divisional_charts if chart_item.division == division), None)
    if item is None or not item.positions_calculated:
        return (
            f"D{division} की स्थितियाँ रोकी गई हैं, इसलिए यह फल जन्म कुंडली से लिखा गया है।"
            if language == "hi"
            else f"The D{division} positions are withheld, so this prediction stays with the birth chart."
        )
    moon = next((body for body in item.bodies or [] if body.id == "moon"), None)
    lagna = sign_name(item.lagna_sign_index, item.lagna_sign or "", language) if item.lagna_sign_index is not None else item.lagna_sign
    moon_bit = ""
    if moon:
        moon_sign = sign_name(moon.sign_index, moon.sign, language)
        moon_bit = (
            f" उसमें चंद्र {moon_sign}, भाव {moon.house} में हैं।"
            if language == "hi"
            else f" In that chart the Moon is in {moon_sign}, house {moon.house}."
        )
    if language == "hi":
        return f"D{division} का लग्न {lagna} है।{moon_bit}"
    return f"The D{division} ascendant is {lagna}.{moon_bit}"


def _transit_sentence(planet: str, house: int, mark: str, language: str) -> str:
    hindi = language == "hi"
    name = planet_name(planet, planet.title(), language)
    effects = {
        "jupiter": JUPITER_HOUSE_HI if hindi else JUPITER_HOUSE,
        "saturn": SATURN_HOUSE_HI if hindi else SATURN_HOUSE,
    }[planet]
    effect = effects[house - 1]
    label = {
        "auspicious": "शुभ" if hindi else "favourable",
        "inauspicious": "अशुभ" if hindi else "outside the favourable houses",
        "obstructed": "वेध से बाधित" if hindi else "favourable but obstructed by Vedha",
    }.get(mark, mark)
    if hindi:
        return f"{name} भाव {house} में हैं, {label}: {effect}।"
    return f"{name} is in house {house}, {label}: {effect}."


def _house_sentence(chart: KundliResponse, house: int, language: str) -> str:
    if chart.houses is None:
        return ""
    row = next((item for item in chart.houses.houses if item.house == house), None)
    if row is None:
        return ""
    hindi = language == "hi"
    lord = planet_name(row.lord, row.lord.title(), language)
    aspects = [planet_name(hit.planet, hit.planet.title(), language) for hit in row.aspected_by]
    combos = [item for item in row.combinations if item.kind in {"conjunction", "mutual_aspect", "exchange", "occupation", "shared_lord"}]
    if hindi:
        aspect_bit = f" इस भाव पर {', '.join(aspects)} की दृष्टि है।" if aspects else " इस भाव पर किसी शास्त्रीय ग्रह की दृष्टि नहीं है।"
        combo_bit = ""
        if combos:
            combo_bit = " भाव सम्बन्ध: " + "; ".join(f"{item.houses[0]}-{item.houses[1]}" for item in combos) + "।"
        return f" भावेश {lord} भाव {row.lord_house} में हैं।{aspect_bit}{combo_bit}"
    aspect_bit = (
        f" {', '.join(aspects)} aspect this house."
        if aspects
        else " No classical graha aspects this house."
    )
    combo_bit = ""
    if combos:
        combo_bit = " House links: " + "; ".join(f"{item.houses[0]}-{item.houses[1]} {item.kind}" for item in combos) + "."
    return f" The lord {lord} occupies house {row.lord_house}.{aspect_bit}{combo_bit}"


_AREA_FAMILIES = {
    2: {"dhana"},
    5: {"raja"},
    6: {"viparita"},
    10: {"raja"},
    11: {"dhana"},
}


def _yoga_sentence(
    chart: KundliResponse,
    language: str,
    families: set[str] | None = None,
    houses: set[int] | None = None,
) -> str:
    if chart.yogas is None:
        return ""
    wanted = set(families or ())
    if houses:
        for house in houses:
            wanted |= _AREA_FAMILIES.get(house, set())
    formed = [
        item
        for item in chart.yogas.yogas
        if item.family in wanted and item.status in {"formed", "modified", "weakened", "cancelled"}
    ]
    if not formed:
        return ""
    hindi = language == "hi"
    names = [f"{item.name} ({item.status})" for item in formed[:4]]
    if hindi:
        return " योग: " + "; ".join(names) + "।"
    return " Yogas read here: " + "; ".join(names) + "."


def _sources_for(keys: tuple[str, ...], by_line: dict[str, ReadingLine]) -> list[ReadingSource]:
    chosen: list[ReadingSource] = []
    seen: set[tuple[str, int]] = set()
    for key in keys:
        line = by_line.get(key)
        if line is None:
            continue
        for source in line.sources[:1]:
            marker = (source.book, source.page)
            if marker in seen:
                continue
            seen.add(marker)
            chosen.append(source)
            if len(chosen) == 2:
                return chosen
    return chosen


def _join(names: list[str], hindi: bool) -> str:
    if not names:
        return "कोई नहीं" if hindi else "none"
    if len(names) == 1:
        return names[0]
    return ", ".join(names[:-1]) + (" और " if hindi else " and ") + names[-1]
