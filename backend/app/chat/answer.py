"""Answer a chart question in an astrologer's voice.

The reading lines stay on the reading panel. The chat uses the same
calculated facts and book matches, then speaks them as an answer.
"""

from __future__ import annotations

import re
from datetime import datetime

from app.chat.glossary import matching_terms
from app.knowledge.normalize import find_houses, find_nakshatras, find_planets, find_signs
from app.knowledge.retrieve import PlacementQuery, knowledge_status, match_nakshatra, match_placement, search_passages
from app.models.schemas import ChatReply, KundliResponse, PlanetRow, ReadingLine, ReadingSource
from app.houses import build_houses
from app.reading.build import build_reading
from app.yogas import build_yogas
from app.reading.i18n import dignity_text, house_label, nakshatra_name, planet_name, role_text, sign_label, sign_name
from app.engine.nakshatra import NAKSHATRAS
from app.reading.tables import dignity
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

_LIFE = ("life", "lifetime", "whole life", "dasha", "dasa", "mahadasha", "vimshottari", "जीवन", "दशा", "महादशा", "विंशोत्तरी")
_YEAR = ("this year", "year", "antardasha", "antar dasa", "वर्ष", "अन्तर्दशा", "अंतर्दशा", "साल")
_DAY = ("today", "this day", "tomorrow", "transit", "gochara", "gochar", "आज", "दिन", "गोचर")
_TOPICS: tuple[tuple[tuple[str, ...], str], ...] = (
    (("marriage", "spouse", "wife", "husband", "wedding", "विवाह", "जीवनसाथी", "पत्नी", "पति"), "marriage"),
    (("career", "job", "profession", "करियर", "नौकरी"), "career"),
    (("child", "children", "संतान"), "children"),
    (("health", "disease", "illness", "स्वास्थ्य", "रोग"), "health"),
    (("money", "wealth", "finance", "धन", "पैसा"), "money"),
)
_PREDICTION = ("will i", "when will", "predict", "guarantee", "die", "death", "कब होगा", "मर", "भविष्य")
_MARK = {
    "auspicious": ("favourable", "शुभ"),
    "inauspicious": ("not favourable", "अशुभ"),
    "obstructed": ("favourable but obstructed by Vedha", "शुभ, पर वेध से बाधित"),
}


def answer_chart(
    chart: KundliResponse,
    question: str,
    language: str = "en",
    as_of: datetime | None = None,
) -> ChatReply:
    language = "hi" if language == "hi" else "en"
    hindi = language == "hi"
    if chart.houses is None:
        chart.houses = build_houses(chart)
    if chart.yogas is None:
        chart.yogas = build_yogas(chart)
    reading = build_reading(chart, language, as_of=as_of)
    by_id = {line.id: line for line in reading.lines}
    folded = question.lower()
    by_planet = {row.id: row for row in chart.planets}

    paragraphs: list[str] = []
    sources: list[ReadingSource] = []
    used: set[str] = set()

    glossary = matching_terms(question)
    if glossary and not _personal(folded, question):
        paragraphs.append(_term_answer(glossary[0], chart, language))
        sources.extend(_sources(by_id.get("moon")))
        if not sources:
            sources.extend(_book_sources(chart, question))

    if _hits(folded, _LIFE) or _bare_life(folded):
        paragraphs.append(_life_answer(by_id.get("life"), by_id.get("year"), language))
        sources.extend(_sources(by_id.get("life")))
        used.add("life")
    if _hits(folded, _YEAR):
        paragraphs.append(_year_answer(chart, by_id.get("year"), language))
        sources.extend(_sources(by_id.get("year")))
        used.add("year")
    if _hits(folded, _DAY):
        paragraphs.append(_day_answer(chart, by_id.get("day"), language))
        sources.extend(_sources(by_id.get("day")))
        used.add("day")

    planets = [key for key in find_planets(question) if key != "lagna" or "lagna" in folded or "ascendant" in folded or "लग्न" in question]
    if "lagna" in find_planets(question) and "lagna" not in planets:
        planets.append("lagna")
    for key in planets:
        row = chart.ascendant if key == "lagna" else by_planet.get(key)
        if row is None or key in used:
            continue
        paragraphs.append(_planet_answer(key, row, language, _sources(by_id.get(key))))
        sources.extend(_sources(by_id.get(key)))
        used.add(key)

    for sign_index in find_signs(question):
        holders = [chart.ascendant, *chart.planets]
        named = [
            row
            for row in holders
            if row.sign_index == sign_index and row.id not in {"uranus", "neptune", "pluto"} and row.id not in used
        ]
        if named:
            paragraphs.append(_sign_answer(sign_index, named, language))
            for row in named[:2]:
                sources.extend(_sources(by_id.get(row.id)))
                used.add(row.id)

    for house in _houses_in(question):
        paragraphs.append(_house_answer(chart, house, language))
        used.add(f"house-{house}")

    if _hits(folded, ("yoga", "yogas", "योग")):
        paragraphs.append(_yoga_answer(chart, language))
        if chart.yogas is not None:
            for item in chart.yogas.yogas:
                if item.excerpt is not None:
                    sources.append(item.excerpt)
        used.add("yoga")

    for words, topic in _TOPICS:
        if _hits(folded, words) and topic not in used:
            paragraphs.append(_topic_answer(chart, topic, by_id, language))
            sources.extend(_topic_sources(topic, by_id))
            used.add(topic)

    asks_own_nakshatra = any(
        phrase in folded or phrase in question
        for phrase in ("my nakshatra", "moon nakshatra", "birth star", "मेरा नक्षत्र", "चंद्र नक्षत्र", "जन्म नक्षत्र")
    )
    if (find_nakshatras(question) or asks_own_nakshatra) and "moon" not in used:
        paragraphs.append(_planet_answer("moon", by_planet["moon"], language, _sources(by_id.get("moon"))))
        sources.extend(_sources(by_id.get("moon")))
        used.add("moon")
        if chart.ascendant.nakshatra and chart.ascendant.nakshatra.lower() in folded:
            paragraphs.append(_planet_answer("lagna", chart.ascendant, language, _sources(by_id.get("lagna"))))
            sources.extend(_sources(by_id.get("lagna")))

    if not paragraphs:
        status = knowledge_status()
        text = (
            "मैं इस प्रश्न को इस कुंडली की स्थापना या किसी दर्ज शब्द से नहीं जोड़ सका। चंद्र, दशा, यह वर्ष, आज, कोई भाव, विवाह, कर्म, या नक्षत्र पूछें।"
            if hindi
            else "I cannot tie that question to a placement in this chart or to a term this desk uses. Ask about the Moon, the dasha, this year, today, a house, marriage, career, or a nakshatra."
        )
        if not status["ready"]:
            text += " " + (
                "पुस्तक सूची अभी नहीं बनी है।"
                if hindi
                else "The book index is not built yet."
            )
        return ChatReply(answer=text, sources=[], grounded=False)

    if _hits(folded, _PREDICTION):
        paragraphs.append(
            "यह पारंपरिक पाठ है। तिथि और निश्चित फल यहाँ नहीं दिए जाते।"
            if hindi
            else "This is a traditional reading. Dates and promised outcomes stay outside this answer."
        )
    else:
        paragraphs.append(
            "यह इसी कुंडली और नामित नियम का पारंपरिक पाठ है।"
            if hindi
            else "This is a traditional reading of this chart and the named rule."
        )

    sources.extend(_asked_book_sources(chart, question))
    return ChatReply(answer="\n\n".join(paragraphs), sources=_unique(sources)[:12], grounded=True)


def _personal(folded: str, question: str) -> bool:
    return bool(
        find_planets(question)
        or find_signs(question)
        or find_nakshatras(question)
        or _houses_in(question)
        or _hits(folded, _LIFE + _YEAR + _DAY)
        or any(_hits(folded, words) for words, _topic in _TOPICS)
        or _bare_life(folded)
        or any(
            phrase in folded or phrase in question
            for phrase in ("my nakshatra", "moon nakshatra", "birth star", "मेरा नक्षत्र", "चंद्र नक्षत्र", "जन्म नक्षत्र")
        )
    )


def _term_answer(term: tuple[str, str], chart: KundliResponse, language: str) -> str:
    hindi = language == "hi"
    moon = next(row for row in chart.planets if row.id == "moon")
    meaning = term[1] if hindi else term[0]
    if hindi:
        return (
            f"{meaning} आपकी कुंडली में चंद्र {sign_name(moon.sign_index, moon.sign, language)} में, "
            f"{nakshatra_name(moon.nakshatra, language)} पद {moon.pada} पर है, इसलिए यही नक्षत्र आपकी दशा का आरम्भ बताता है।"
        )
    return (
        f"{meaning} In your chart the Moon is in {moon.sign}, {moon.nakshatra} pada {moon.pada}, "
        "so that is the nakshatra I use when I open the dasha sequence."
    )


def _life_answer(life: ReadingLine | None, year: ReadingLine | None, language: str) -> str:
    hindi = language == "hi"
    if life is None:
        return "जीवन दशा इस कुंडली पर नहीं बन सकी।" if hindi else "The life periods could not be read from this chart."
    facts = {item.label: item.value for item in life.factors}
    nak = facts.get("Nakshatra", "")
    lord = facts.get("Opening lord", "")
    elapsed = facts.get("Elapsed", "")
    balance = facts.get("Balance", "")
    current = ""
    if year is not None:
        year_facts = {item.label: item.value for item in year.factors}
        maha = year_facts.get("Mahadasha", "")
        antar = year_facts.get("Antardasha", "")
        if maha and antar:
            current = (
                f" आज की तिथि पर महादशा {maha} है, और अन्तर्दशा {antar} है।"
                if hindi
                else f" On the reading date the mahadasha is {maha}, and the antardasha is {antar}."
            )
    if hindi:
        return (
            f"मैं जीवन काल चंद्र के नक्षत्र {nak} से खोलता हूँ। फलदीपिका अध्याय 19 इसका स्वामी {lord} बताता है। "
            f"जन्म पर {elapsed} बीत चुका था और {balance} शेष था।{current} "
            "यह दशा का पारंपरिक क्रम है।"
        )
    return (
        f"I open the life periods from the Moon's nakshatra, {nak}. Phaladeepika chapter 19 gives {lord} as its lord. "
        f"At birth {elapsed} of that period had already passed, and {balance} remained.{current} "
        "That is the traditional dasha sequence for this Moon."
    )


def _year_answer(chart: KundliResponse, year: ReadingLine | None, language: str) -> str:
    hindi = language == "hi"
    if year is None:
        return "इस वर्ष की दशा नहीं पढ़ी जा सकी।" if hindi else "The year period could not be read."
    facts = {item.label: item.value for item in year.factors}
    if "Mahadasha" not in facts:
        return (
            "यह तिथि विंशोत्तरी के 120 वर्षों के बाहर है, इसलिए इस वर्ष का दशा-स्वामी नहीं बताया गया।"
            if hindi
            else "This date sits outside the 120-year Vimshottari span, so I leave the year lord unstated."
        )
    maha = facts["Mahadasha"]
    antar = facts.get("Antardasha", "")
    lord_key = _lord_key(maha)
    lord = next((row for row in chart.planets if row.id == lord_key), None)
    placement = _placement_clause(lord_key, lord, language) if lord else ""
    jupiter = _transit_clause("jupiter", facts.get("Jupiter from Moon", ""), language)
    saturn = _transit_clause("saturn", facts.get("Saturn from Moon", ""), language)
    if hindi:
        return (
            f"इस वर्ष मैं महादशा {maha} और अन्तर्दशा {antar} देखता हूँ। {placement} "
            f"फलदीपिका दशा फल को स्वामी की जन्म स्थिति से पढ़ती है। {jupiter} {saturn}"
        )
    return (
        f"For this year I look at the mahadasha of {maha}, with the antardasha of {antar}. {placement} "
        f"Phaladeepika reads a dasha according to how its lord is placed at birth. {jupiter} {saturn}"
    )


def _day_answer(chart: KundliResponse, day: ReadingLine | None, language: str) -> str:
    hindi = language == "hi"
    moon = next(row for row in chart.planets if row.id == "moon")
    if day is None:
        return "आज के गोचर नहीं पढ़े जा सके।" if hindi else "Today's transits could not be read."
    favourable: list[str] = []
    difficult: list[str] = []
    obstructed: list[str] = []
    sun_house = moon_house = 0
    for factor in day.factors:
        house, mark = _parse_transit(factor.value)
        if factor.label.lower().startswith("sun") or factor.label == "सूर्य":
            sun_house = house
        if factor.label.lower().startswith("moon") or factor.label == "चंद्र":
            moon_house = house
        if mark == "auspicious":
            favourable.append(factor.label)
        elif mark == "obstructed":
            obstructed.append(factor.label)
        else:
            difficult.append(factor.label)
    moon_sign = sign_name(moon.sign_index, moon.sign, language)
    sun_note = ""
    moon_note = ""
    if sun_house:
        effect = (SUN_HOUSE_HI if hindi else SUN_HOUSE)[sun_house - 1]
        sun_note = (
            f" सूर्य जन्म चंद्र से भाव {sun_house} में है: {effect}।"
            if hindi
            else f" The Sun is in house {sun_house} from the natal Moon: {effect}."
        )
    if moon_house:
        effect = (MOON_HOUSE_HI if hindi else MOON_HOUSE)[moon_house - 1]
        moon_note = (
            f" चंद्र स्वयं भाव {moon_house} में है: {effect}।"
            if hindi
            else f" The Moon itself is in house {moon_house} from its natal sign: {effect}."
        )
    if hindi:
        favourable_bit = (
            f"शुभ भाव में {_join(favourable, hindi)} हैं।"
            if favourable
            else "आज कोई ग्रह अध्याय 26 के शुभ भाव में नहीं है।"
        )
        difficult_bit = f" {_join(difficult, hindi)} शुभ भाव से बाहर हैं।" if difficult else ""
        obstructed_bit = f" {_join(obstructed, hindi)} वेध से बाधित हैं।" if obstructed else ""
        return (
            f"आज के गोचर मैं जन्म चंद्र, {moon_sign}, से गिनता हूँ, जैसा फलदीपिका अध्याय 26 कहता है। "
            f"{favourable_bit}{difficult_bit}{obstructed_bit}"
            f"{sun_note}{moon_note}"
        )
    favourable_bit = (
        f"In a favourable house I see {_join(favourable, hindi)}."
        if favourable
        else "No graha is in a favourable house named by that chapter today."
    )
    difficult_bit = f" Outside those houses: {_join(difficult, hindi)}." if difficult else ""
    obstructed_bit = f" Vedha obstructs {_join(obstructed, hindi)}." if obstructed else ""
    return (
        f"For today I count the transits from the natal Moon in {moon_sign}, as Phaladeepika chapter 26 directs. "
        f"{favourable_bit}{difficult_bit}{obstructed_bit}"
        f"{sun_note}{moon_note}"
    )


def _planet_answer(key: str, row: PlanetRow, language: str, sources: list[ReadingSource]) -> str:
    hindi = language == "hi"
    name = _spoken_name(key, row, language)
    sign = sign_name(row.sign_index, row.sign, language)
    nak = nakshatra_name(row.nakshatra, language)
    role = role_text(key, language)
    sign_meaning = sign_label(row.sign_index, language)
    house_meaning = house_label(row.house, language)
    state = None if key in {"lagna", "rahu", "ketu"} else dignity_text(dignity(key, row.sign_index), language)
    motion = ""
    if row.retrograde is True:
        motion = " यह वक्री है।" if hindi else " It is retrograde."
    elif row.retrograde is False:
        motion = " यह मार्गी है।" if hindi else " It is direct."
    dignity_bit = ""
    if state:
        dignity_bit = f" बल: {state}।" if hindi else f" Its dignity is {state}."
    book_bit = _book_sentence(sources, hindi)
    if hindi:
        return (
            f"आपकी कुंडली में {name} {sign} राशि में है, {nak} पद {row.pada}, भाव {row.house}। "
            f"मैं {name} को {role} के लिए पढ़ता हूँ। {sign} यहाँ {sign_meaning} लाती है, और भाव {row.house} {house_meaning} से जुड़ता है।"
            f"{dignity_bit}{motion}{book_bit}"
        )
    return (
        f"In this chart {name} is in {sign}, {nak} pada {row.pada}, house {row.house}. "
        f"I read {name} for {role}. {sign} gives this a tone of {sign_meaning}, and house {row.house} places it with {house_meaning}."
        f"{dignity_bit}{motion}{book_bit}"
    )


def _sign_answer(sign_index: int, rows: list[PlanetRow], language: str) -> str:
    hindi = language == "hi"
    sign = sign_name(sign_index, rows[0].sign, language)
    names = _join([planet_name(row.id, "Ascendant" if row.id == "lagna" else row.name, language) for row in rows], hindi)
    meaning = sign_label(sign_index, language)
    if hindi:
        return f"{sign} में {names} हैं। इस राशि को {meaning} के लिए पढ़ा जाता है।"
    return f"In {sign} I see {names}. I read that sign for {meaning}."


def _house_answer(chart: KundliResponse, house: int, language: str) -> str:
    hindi = language == "hi"
    rows = [row for row in chart.planets if row.house == house and row.id not in {"uranus", "neptune", "pluto"}]
    names = _join([planet_name(row.id, "Ascendant" if row.id == "lagna" else row.name, language) for row in rows], hindi)
    meaning = house_label(house, language)
    extra = _house_links(chart, house, language)
    if hindi:
        held = f"इसमें {names} हैं।" if rows else "इसमें कोई शास्त्रीय ग्रह नहीं है।"
        return f"भाव {house} को मैं {meaning} के लिए पढ़ता हूँ। {held}{extra}"
    held = f"It holds {names}." if rows else "No classical graha occupies it."
    return f"I read house {house} for {meaning}. {held}{extra}"


def _house_links(chart: KundliResponse, house: int, language: str) -> str:
    if chart.houses is None:
        return ""
    row = next((item for item in chart.houses.houses if item.house == house), None)
    if row is None:
        return ""
    hindi = language == "hi"
    lord = planet_name(row.lord, row.lord.title(), language)
    aspects = [planet_name(hit.planet, hit.planet.title(), language) for hit in row.aspected_by]
    combos = [f"{item.houses[0]}-{item.houses[1]}" for item in row.combinations]
    if hindi:
        aspect_bit = f" दृष्टि: {', '.join(aspects)}।" if aspects else " इस भाव पर दृष्टि नहीं है।"
        combo_bit = f" जुड़े भाव: {', '.join(combos)}।" if combos else ""
        return f" भावेश {lord} भाव {row.lord_house} में हैं।{aspect_bit}{combo_bit}"
    aspect_bit = f" Aspects on it: {', '.join(aspects)}." if aspects else " No classical graha aspects it."
    combo_bit = f" Linked houses: {', '.join(combos)}." if combos else ""
    return f" Its lord {lord} is in house {row.lord_house}.{aspect_bit}{combo_bit}"


def _yoga_answer(chart: KundliResponse, language: str) -> str:
    hindi = language == "hi"
    if chart.yogas is None:
        return "इस कुंडली के योग अभी नहीं पढ़े गए।" if hindi else "The yogas of this chart have not been read yet."
    formed = [item for item in chart.yogas.yogas if item.status in {"formed", "modified", "weakened", "cancelled"}]
    if not formed:
        return (
            "इस कुंडली में जाँचे गए योगों की शर्तें पूरी नहीं हुईं।"
            if hindi
            else "None of the checked yogas has its classical conditions fulfilled in this chart."
        )
    bits = []
    for item in formed:
        source = item.source.reference
        if hindi:
            bits.append(f"{item.name} {item.status} है। स्रोत: {source}।")
        else:
            bits.append(f"{item.name} is {item.status}. Source: {source}.")
    return " ".join(bits)


def _topic_answer(chart: KundliResponse, topic: str, by_id: dict[str, ReadingLine], language: str) -> str:
    hindi = language == "hi"
    by_planet = {row.id: row for row in chart.planets}
    if topic == "marriage":
        seventh = _house_answer(chart, 7, language)
        venus = _planet_answer("venus", by_planet["venus"], language, [])
        navamsha = _division_sentence(chart, 9, language)
        lead = "विवाह के लिए मैं सप्तम भाव, शुक्र और नवमांश देखता हूँ।" if hindi else "For marriage I look at the 7th house, Venus, and the navamsha."
        return f"{lead} {seventh} {venus} {navamsha}"
    if topic == "career":
        tenth = _house_answer(chart, 10, language)
        sun = _planet_answer("sun", by_planet["sun"], language, [])
        dashamsha = _division_sentence(chart, 10, language)
        lead = "कर्म के लिए मैं दशम भाव, सूर्य और दशमांश देखता हूँ।" if hindi else "For career I look at the 10th house, the Sun, and the dashamsha."
        return f"{lead} {tenth} {sun} {dashamsha}"
    if topic == "children":
        fifth = _house_answer(chart, 5, language)
        jupiter = _planet_answer("jupiter", by_planet["jupiter"], language, [])
        saptamsha = _division_sentence(chart, 7, language)
        lead = "संतान के लिए मैं पंचम भाव, गुरु और सप्तमांश देखता हूँ।" if hindi else "For children I look at the 5th house, Jupiter, and the saptamsha."
        return f"{lead} {fifth} {jupiter} {saptamsha}"
    if topic == "health":
        sixth = _house_answer(chart, 6, language)
        lead = "स्वास्थ्य के लिए मैं षष्ठ भाव देखता हूँ।" if hindi else "For health I look at the 6th house."
        extra = _division_sentence(chart, 6, language)
        return f"{lead} {sixth} {extra}"
    second = _house_answer(chart, 2, language)
    eleventh = _house_answer(chart, 11, language)
    hora = _division_sentence(chart, 2, language)
    lead = "धन के लिए मैं द्वितीय और एकादश भाव, तथा होरा देखता हूँ।" if hindi else "For wealth I look at the 2nd and 11th houses, and the hora chart."
    return f"{lead} {second} {eleventh} {hora}"


def _division_sentence(chart: KundliResponse, division: int, language: str) -> str:
    hindi = language == "hi"
    item = next((chart_item for chart_item in chart.divisional_charts if chart_item.division == division), None)
    if item is None or not item.positions_calculated:
        return (
            f"D{division} की स्थितियाँ रोकी गई हैं, इसलिए मैं उसे नहीं पढ़ता।"
            if hindi
            else f"The positions of D{division} are withheld, so I do not read that chart."
        )
    moon = next((body for body in item.bodies or [] if body.id == "moon"), None)
    moon_bit = ""
    if moon:
        moon_bit = (
            f" उस कुंडली में चंद्र {sign_name(moon.sign_index, moon.sign, language)} में, भाव {moon.house} में है।"
            if hindi
            else f" In that chart the Moon is in {moon.sign}, house {moon.house}."
        )
    if hindi:
        return f"D{division} का लग्न {item.lagna_sign} है।{moon_bit}"
    return f"The D{division} ascendant is {item.lagna_sign}.{moon_bit}"


def _placement_clause(key: str, row: PlanetRow, language: str) -> str:
    name = planet_name(key, row.name, language)
    sign = sign_name(row.sign_index, row.sign, language)
    state = None if key in {"rahu", "ketu"} else dignity_text(dignity(key, row.sign_index), language)
    if language == "hi":
        dignity_bit = f", बल {state}" if state else ""
        return f"जन्म में {name} {sign} राशि, भाव {row.house} में है{dignity_bit}।"
    dignity_bit = f", {state}" if state else ""
    return f"At birth {name} is in {sign}, house {row.house}{dignity_bit}."


def _transit_clause(planet: str, value: str, language: str) -> str:
    house, mark = _parse_transit(value)
    if not house:
        return ""
    name = planet_name(planet, planet.title(), language)
    label = _MARK.get(mark, (mark, mark))[1 if language == "hi" else 0]
    effects = {
        "jupiter": JUPITER_HOUSE_HI if language == "hi" else JUPITER_HOUSE,
        "saturn": SATURN_HOUSE_HI if language == "hi" else SATURN_HOUSE,
    }[planet]
    effect = effects[house - 1]
    if language == "hi":
        return f"{name} जन्म चंद्र से भाव {house} में है, {label}: {effect}।"
    return f"{name} is in house {house} from the natal Moon, {label}: {effect}."


def _book_sentence(sources: list[ReadingSource], hindi: bool) -> str:
    if not sources:
        return ""
    cites = ", ".join(f"{source.book}, p. {source.page}" for source in sources[:2])
    if hindi:
        return f" इस स्थापना पर मैं {cites} का अंश देखता हूँ।"
    return f" For this placement I also consult {cites}."


def _parse_transit(value: str) -> tuple[int, str]:
    match = re.search(r"house\s+(\d+),\s+(\w+)", value)
    if not match:
        return 0, ""
    return int(match.group(1)), match.group(2)


def _spoken_name(key: str, row: PlanetRow, language: str) -> str:
    name = planet_name(key, "Ascendant" if key == "lagna" else row.name, language)
    if language == "hi":
        return name
    if key == "lagna":
        return "the ascendant"
    if key in {"sun", "moon"}:
        return f"the {name}"
    return name


def _lord_key(value: str) -> str:
    first = value.split(",", 1)[0].strip().lower()
    aliases = {
        "sun": "sun",
        "सूर्य": "sun",
        "moon": "moon",
        "चंद्र": "moon",
        "mars": "mars",
        "मंगल": "mars",
        "mercury": "mercury",
        "बुध": "mercury",
        "jupiter": "jupiter",
        "गुरु": "jupiter",
        "venus": "venus",
        "शुक्र": "venus",
        "saturn": "saturn",
        "शनि": "saturn",
        "rahu": "rahu",
        "राहु": "rahu",
        "ketu": "ketu",
        "केतु": "ketu",
    }
    return aliases.get(first, first)


def _join(names: list[str], hindi: bool) -> str:
    if not names:
        return "कोई नहीं" if hindi else "none"
    if len(names) == 1:
        return names[0]
    return ", ".join(names[:-1]) + (" और " if hindi else " and ") + names[-1]


def _hits(text: str, words: tuple[str, ...]) -> bool:
    return any(word in text for word in words)


def _bare_life(text: str) -> bool:
    return bool(re.search(r"\b(my|this) life\b", text))


def _houses_in(question: str) -> list[int]:
    found = list(find_houses(question))
    for match in re.finditer(r"\b(\d{1,2})(?:st|nd|rd|th)?\b", question.lower()):
        house = int(match.group(1))
        if 1 <= house <= 12 and house not in found and re.search(rf"\b{house}(?:st|nd|rd|th)?\s*(house|bhava|भाव)", question.lower()):
            found.append(house)
    return found


def _sources(line: ReadingLine | None) -> list[ReadingSource]:
    if line is None:
        return []
    return list(line.sources[:6])


def _topic_sources(topic: str, by_id: dict[str, ReadingLine]) -> list[ReadingSource]:
    keys = {
        "marriage": ("venus", "d9"),
        "career": ("sun", "d10"),
        "children": ("jupiter", "d7"),
        "health": ("d6",),
        "money": ("d2",),
    }[topic]
    sources: list[ReadingSource] = []
    for key in keys:
        sources.extend(_sources(by_id.get(key)))
    return sources


def _book_sources(chart: KundliResponse, question: str) -> list[ReadingSource]:
    sources = _asked_book_sources(chart, question)
    if sources:
        return sources
    needles = []
    folded = question.lower()
    for word, needle in (("nakshatra", "nakshatra"), ("नक्षत्र", "nakshatra"), ("dasha", "dasa"), ("dasa", "dasa"), ("transit", "transit"), ("गोचर", "transit")):
        if word in folded:
            needles.append(needle)
    for item in search_passages(needles, limit=1):
        sources.append(ReadingSource(book=item.book, page=item.page, language=item.language, match=item.match, text=item.text))
    return sources


def _asked_book_sources(chart: KundliResponse, question: str) -> list[ReadingSource]:
    """Attach passages that name the placement asked about in this chart."""
    sources: list[ReadingSource] = []
    by_planet = {row.id: row for row in chart.planets}
    asked_planets = [key for key in find_planets(question) if key != "lagna" or "lagna" in question.lower() or "ascendant" in question.lower() or "लग्न" in question]
    if "lagna" in find_planets(question) and "lagna" not in asked_planets:
        asked_planets.append("lagna")
    for key in asked_planets:
        row = chart.ascendant if key == "lagna" else by_planet.get(key)
        if row is None:
            continue
        sources.extend(_placement_sources(key, row))
    asked_signs = set(find_signs(question))
    if asked_signs:
        for row in (chart.ascendant, *chart.planets):
            if row.sign_index in asked_signs and row.id not in {"uranus", "neptune", "pluto"}:
                sources.extend(_placement_sources(row.id, row))
    asked_houses = set(_houses_in(question))
    if asked_houses:
        for row in chart.planets:
            if row.house in asked_houses and row.id not in {"uranus", "neptune", "pluto"}:
                sources.extend(_placement_sources(row.id, row))
        if chart.houses is not None:
            for house in asked_houses:
                house_row = next((item for item in chart.houses.houses if item.house == house), None)
                if house_row is None:
                    continue
                lord_row = by_planet.get(house_row.lord)
                if lord_row is not None:
                    sources.extend(_placement_sources(house_row.lord, lord_row))
    asked_naks = set(find_nakshatras(question))
    if asked_naks:
        for row in (chart.ascendant, *chart.planets):
            nak_index = _nakshatra_index(row.nakshatra)
            if nak_index in asked_naks and row.id not in {"uranus", "neptune", "pluto"}:
                sources.extend(_placement_sources(row.id, row))
        for nak_index in asked_naks:
            for item in match_nakshatra(nak_index):
                sources.append(
                    ReadingSource(book=item.book, page=item.page, language=item.language, match=item.match, text=item.text)
                )
    folded = question.lower()
    topic_planets = []
    if any(word in folded or word in question for word in ("marriage", "spouse", "wife", "husband", "विवाह", "पत्नी", "पति")):
        topic_planets.append("venus")
    if any(word in folded or word in question for word in ("career", "job", "profession", "करियर", "नौकरी")):
        topic_planets.extend(("sun", "saturn"))
    if any(word in folded or word in question for word in ("child", "children", "संतान")):
        topic_planets.append("jupiter")
    if any(word in folded or word in question for word in ("money", "wealth", "finance", "धन", "पैसा")):
        topic_planets.append("jupiter")
    for key in topic_planets:
        row = by_planet.get(key)
        if row is not None:
            sources.extend(_placement_sources(key, row))
    return sources


def _nakshatra_index(name: str) -> int | None:
    try:
        return NAKSHATRAS.index(name)
    except ValueError:
        return None


def _placement_sources(planet: str, row: PlanetRow) -> list[ReadingSource]:
    matches = match_placement(
        PlacementQuery(
            planet=planet,
            sign_index=row.sign_index,
            house=row.house,
            nakshatra_index=_nakshatra_index(row.nakshatra),
        ),
    )
    return [
        ReadingSource(book=item.book, page=item.page, language=item.language, match=item.match, text=item.text)
        for item in matches
    ]


def _unique(sources: list[ReadingSource]) -> list[ReadingSource]:
    seen: set[tuple[str, int]] = set()
    chosen: list[ReadingSource] = []
    for source in sources:
        key = (source.book, source.page)
        if key in seen:
            continue
        seen.add(key)
        chosen.append(source)
    return chosen
