"""Life, year and day lines for one calculated chart."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from app.engine.ephemeris import AYANAMSHAS, get_ephemeris
from app.engine.houses import sign_of
from app.engine.nakshatra import NAKSHATRAS, nakshatra_and_pada
from app.knowledge.retrieve import page_passage
from app.models.schemas import KundliResponse, ReadingFactor, ReadingLine, ReadingSource
from app.reading.i18n import dignity_text, nakshatra_name, planet_name, sign_name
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
    house_from_moon,
    transit_mark,
)
from app.timing.vimshottari import (
    YEARS,
    active,
    antardashas,
    balance_years,
    format_years,
    Span,
    full_mahadashas,
    mahadashas_from_birth,
)

_BOOK = "Phaladeepika"
_GRAHAS = ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu")
_MARK_HI = {
    "auspicious": "शुभ",
    "inauspicious": "अशुभ",
    "obstructed": "वेध से बाधित",
}


@dataclass(frozen=True)
class TimingFacts:
    as_of: datetime
    opening_lord: str
    elapsed: float
    remaining: float
    mahadasha: Span | None
    antardasha: Span | None
    houses: dict[str, int]
    marks: dict[str, str]


def timing_facts(chart: KundliResponse, moment: datetime | None = None) -> TimingFacts:
    as_of = _as_of(chart, moment)
    moon = next(row for row in chart.planets if row.id == "moon")
    birth = datetime.fromisoformat(chart.calculation.utc_datetime.replace("Z", "+00:00"))
    lord, elapsed, remaining = balance_years(moon.longitude)
    spans = full_mahadashas(birth, moon.longitude)
    maha = active(spans, as_of)
    antar = active(antardashas(maha), as_of) if maha else None
    houses = _houses(_sky(chart, as_of), moon.sign_index)
    marks = {key: transit_mark(key, houses[key], houses) for key in _GRAHAS}
    return TimingFacts(as_of, lord, elapsed, remaining, maha, antar, houses, marks)


def timing_lines(chart: KundliResponse, language: str, moment: datetime | None = None) -> list[ReadingLine]:
    as_of = _as_of(chart, moment)
    moon = next(row for row in chart.planets if row.id == "moon")
    birth = datetime.fromisoformat(chart.calculation.utc_datetime.replace("Z", "+00:00"))
    sky = _sky(chart, as_of)
    return [
        _life_line(language, birth, moon),
        _year_line(chart, language, birth, moon, as_of, sky),
        _day_line(language, moon, as_of, sky),
    ]


def _life_line(language: str, birth: datetime, moon) -> ReadingLine:
    index, _pada = nakshatra_and_pada(moon.longitude)
    lord, elapsed, remaining = balance_years(moon.longitude)
    spans = mahadashas_from_birth(birth, moon.longitude)
    sequence = "; ".join(
        (
            f"{planet_name(span.lord, span.lord.title(), language)} "
            f"{span.start.date().isoformat()}–{span.end.date().isoformat()} "
            f"({format_years(span.years, language)})"
        )
        for span in spans
    )
    hindi = language == "hi"
    lord_name = planet_name(lord, lord.title(), language)
    nak = nakshatra_name(NAKSHATRAS[index], language)
    text = (
        (
            f"जीवन काल चंद्र के नक्षत्र {nak} से शुरू होता है। "
            f"फलदीपिका अध्याय 19 के अनुसार इसका स्वामी {lord_name} है, {YEARS[lord]} वर्ष। "
            f"जन्म पर {format_years(elapsed, language)} बीत चुका है और {format_years(remaining, language)} शेष है। "
            f"जन्म के बाद का क्रम: {sequence}।"
        )
        if hindi
        else (
            f"The life periods start from the Moon's nakshatra {nak}. "
            f"Phaladeepika chapter 19 gives its lord as {lord_name}, {YEARS[lord]} years. "
            f"At birth {format_years(elapsed)} has elapsed and {format_years(remaining)} remains. "
            f"The sequence from birth is: {sequence}."
        )
    )
    return ReadingLine(
        id="life",
        title="जीवन काल" if hindi else "Life periods",
        text=text,
        method=[
            "Phaladeepika chapter 19 counts nakshatras from Krittika: Sun 6, Moon 10, Mars 7, Rahu 18, Jupiter 16, Saturn 19, Mercury 17, Ketu 7, Venus 20.",
            "The balance at birth is the unelapsed fraction of the Moon's nakshatra multiplied by that lord's years, as in the longitude example on page 176.",
            "The Udu year is taken as the Sun's return to its natal place. Calendar dates use 365.2425 days for that year.",
            "A different Moon nakshatra starts a different lord and a different balance.",
        ]
        if not hindi
        else [
            "फलदीपिका अध्याय 19 नक्षत्रों को कृत्तिका से गिनता है: सूर्य 6, चंद्र 10, मंगल 7, राहु 18, गुरु 16, शनि 19, बुध 17, केतु 7, शुक्र 20।",
            "जन्म पर शेष दशा चंद्र के नक्षत्र के शेष भाग को उस स्वामी के वर्षों से गुणा करके आती है, पृष्ठ 176 के देशांतर उदाहरण के अनुसार।",
            "उड़ु वर्ष सूर्य के जन्म स्थान पर लौटने से माना जाता है। तिथियों के लिए 365.2425 दिन लिए गए हैं।",
            "भिन्न चंद्र नक्षत्र भिन्न स्वामी और भिन्न शेष देता है।",
        ],
        factors=[
            ReadingFactor(label="Nakshatra", value=nak),
            ReadingFactor(label="Opening lord", value=lord_name),
            ReadingFactor(label="Elapsed", value=format_years(elapsed, language)),
            ReadingFactor(label="Balance", value=format_years(remaining, language)),
            ReadingFactor(label="Rule", value="Phaladeepika 19.2–19.4"),
        ],
        sources=_sources(("phaladeepika", 174, "Krittika"), ("phaladeepika", 176, "Pushyami")),
    )


def _year_line(chart: KundliResponse, language: str, birth: datetime, moon, as_of: datetime, sky: dict[str, float]) -> ReadingLine:
    spans = full_mahadashas(birth, moon.longitude)
    maha = active(spans, as_of)
    antar = active(antardashas(maha), as_of) if maha else None
    hindi = language == "hi"
    houses = _houses(sky, moon.sign_index)
    if maha is None or antar is None:
        text = (
            "यह तिथि विंशोत्तरी के 120 वर्षों के बाहर है, इसलिए इस वर्ष का दशा-स्वामी नहीं लिखा गया।"
            if hindi
            else "This date is outside the 120-year Vimshottari span, so no year lord is stated."
        )
        factors = [ReadingFactor(label="Date", value=as_of.date().isoformat())]
    else:
        maha_name = planet_name(maha.lord, maha.lord.title(), language)
        antar_name = planet_name(antar.lord, antar.lord.title(), language)
        jupiter_house = houses["jupiter"]
        saturn_house = houses["saturn"]
        jupiter_mark = transit_mark("jupiter", jupiter_house, houses)
        saturn_mark = transit_mark("saturn", saturn_house, houses)
        jupiter_effect = (JUPITER_HOUSE_HI if hindi else JUPITER_HOUSE)[jupiter_house - 1]
        saturn_effect = (SATURN_HOUSE_HI if hindi else SATURN_HOUSE)[saturn_house - 1]
        disposition = _disposition(maha.lord, chart, language)
        jupiter_label = _mark(jupiter_mark, hindi)
        saturn_label = _mark(saturn_mark, hindi)
        text = (
            (
                f"{as_of.date().isoformat()} को महादशा {maha_name} है, "
                f"{maha.start.date().isoformat()} से {maha.end.date().isoformat()} तक। "
                f"अन्तर्दशा {antar_name} है, {antar.start.date().isoformat()} से {antar.end.date().isoformat()} तक। "
                f"{disposition} "
                f"गुरु जन्म चंद्र से भाव {jupiter_house} में है ({jupiter_label}): {jupiter_effect}। "
                f"शनि भाव {saturn_house} में है ({saturn_label}): {saturn_effect}।"
            )
            if hindi
            else (
                f"On {as_of.date().isoformat()} the mahadasha is {maha_name}, "
                f"{maha.start.date().isoformat()} to {maha.end.date().isoformat()}. "
                f"The antardasha is {antar_name}, {antar.start.date().isoformat()} to {antar.end.date().isoformat()}. "
                f"{disposition} "
                f"Jupiter is in house {jupiter_house} from the natal Moon ({jupiter_label}): {jupiter_effect}. "
                f"Saturn is in house {saturn_house} ({saturn_label}): {saturn_effect}."
            )
        )
        factors = [
            ReadingFactor(label="Mahadasha", value=f"{maha_name}, {maha.start.date().isoformat()} to {maha.end.date().isoformat()}"),
            ReadingFactor(label="Antardasha", value=f"{antar_name}, {antar.start.date().isoformat()} to {antar.end.date().isoformat()}"),
            ReadingFactor(label="Jupiter from Moon", value=f"house {jupiter_house}, {jupiter_mark}"),
            ReadingFactor(label="Saturn from Moon", value=f"house {saturn_house}, {saturn_mark}"),
        ]
    return ReadingLine(
        id="year",
        title="यह वर्ष" if hindi else "This year",
        text=text,
        method=[
            "The year is the Vimshottari mahadasha and antardasha in force on the reading date.",
            "The first antardasha is the mahadasha lord, then the same nine-lord order. Length is mahadasha years times antardasha years, divided by 120.",
            "The opening mahadasha is measured from its full start, including the part already elapsed at birth.",
            "Jupiter and Saturn are counted from the natal Moon. Chapter 26 gives the house effect, the favourable houses, and Jupiter's Vedha houses.",
        ]
        if not hindi
        else [
            "वर्ष उस तिथि पर चल रही विंशोत्तरी महादशा और अन्तर्दशा है।",
            "पहली अन्तर्दशा महादशा स्वामी की होती है, फिर वही नौ स्वामियों का क्रम। अवधि महादशा वर्ष गुणा अन्तर्दशा वर्ष, भाग 120।",
            "पहली महादशा उसके पूरे आरम्भ से मापी जाती है, जन्म से पहले बीते भाग सहित।",
            "गुरु और शनि जन्म चंद्र से गिने जाते हैं। अध्याय 26 भाव फल, शुभ भाव और गुरु के वेध भाव देता है।",
        ],
        factors=factors,
        sources=_sources(
            ("phaladeepika", 176, "solar year"),
            ("phaladeepika", 196, "antar dasa"),
            ("phaladeepika", 246, "Moon's Lagna"),
            ("phaladeepika", 250, "Jupiter"),
            ("phaladeepika", 251, "Saturn"),
        ),
    )


def _day_line(language: str, moon, as_of: datetime, sky: dict[str, float]) -> ReadingLine:
    hindi = language == "hi"
    houses = _houses(sky, moon.sign_index)
    bits: list[str] = []
    factors: list[ReadingFactor] = []
    for key in _GRAHAS:
        house = houses[key]
        name = planet_name(key, key.title(), language)
        mark = transit_mark(key, house, houses)
        label = _mark(mark, hindi)
        detail = ""
        if key == "sun":
            detail = f" — {(SUN_HOUSE_HI if hindi else SUN_HOUSE)[house - 1]}"
        elif key == "moon":
            detail = f" — {(MOON_HOUSE_HI if hindi else MOON_HOUSE)[house - 1]}"
        bits.append(f"{name} {house} ({label}){detail}")
        factors.append(ReadingFactor(label=name, value=f"house {house}, {mark}"))
    joined = "; ".join(bits)
    moon_sign = sign_name(moon.sign_index, moon.sign, language)
    text = (
        f"{as_of.date().isoformat()} के गोचर जन्म चंद्र ({moon_sign}) से गिने गए हैं। {joined}।"
        if hindi
        else f"Transits on {as_of.date().isoformat()} are counted from the natal Moon in {moon_sign}. {joined}."
    )
    return ReadingLine(
        id="day",
        title="यह दिन" if hindi else "This day",
        text=text,
        method=[
            "Today's sidereal longitudes come from the same ephemeris as the birth chart.",
            "Each house is counted from the natal Moon, which Phaladeepika chapter 26 calls Chandra lagna.",
            "A house is marked auspicious only when chapter 26 names it for that graha.",
            "Vedha is applied for the Sun, Moon, Mars, Saturn and Jupiter, with the exceptions named for the Sun, the Moon and Saturn.",
            "The Sun and Moon sentences are the house effects in that chapter.",
        ]
        if not hindi
        else [
            "आज के निरयण देशांतर जन्म कुंडली वाले उसी पंचांग से आते हैं।",
            "प्रत्येक भाव जन्म चंद्र से गिना जाता है, जिसे फलदीपिका अध्याय 26 चंद्र लग्न कहता है।",
            "भाव तभी शुभ माना जाता है जब अध्याय 26 उस ग्रह के लिए उसे नाम देता है।",
            "वेध सूर्य, चंद्र, मंगल, शनि और गुरु पर लगाया जाता है, सूर्य, चंद्र और शनि के बताए अपवाद सहित।",
            "सूर्य और चंद्र के वाक्य उसी अध्याय के भाव फल हैं।",
        ],
        factors=factors,
        sources=_sources(
            ("phaladeepika", 246, "Moon's Lagna"),
            ("phaladeepika", 247, "Vedha"),
            ("phaladeepika", 248, "Moon's transit"),
        ),
    )


def _disposition(lord: str, chart: KundliResponse, language: str) -> str:
    row = next(item for item in chart.planets if item.id == lord)
    name = planet_name(lord, lord.title(), language)
    sign = sign_name(row.sign_index, row.sign, language)
    state = None if lord in {"rahu", "ketu"} else dignity(lord, row.sign_index)
    display_state = dignity_text(state, language)
    if language == "hi":
        dignity_bit = f", बल {display_state}" if display_state else ""
        return (
            f"दशा स्वामी {name} जन्म में {sign} राशि, भाव {row.house} में है{dignity_bit}। "
            "फलदीपिका अध्याय 19 दशा फल को ग्रह की शुभ या अशुभ स्थिति पर निर्भर मानता है।"
        )
    dignity_bit = f", {display_state}" if display_state else ""
    return (
        f"The dasa lord {name} is natal in {sign}, house {row.house}{dignity_bit}. "
        "Phaladeepika chapter 19 reads the dasa according to whether that planet is well or badly placed."
    )


def _houses(sky: dict[str, float], moon_sign: int) -> dict[str, int]:
    return {key: house_from_moon(sign_of(sky[key]), moon_sign) for key in _GRAHAS}


def _sky(chart: KundliResponse, as_of: datetime) -> dict[str, float]:
    ephemeris = get_ephemeris()
    mode = AYANAMSHAS[chart.calculation.ayanamsha_key][0]
    julian = ephemeris.julian_day_ut(as_of.astimezone(timezone.utc))
    positions = ephemeris.positions(julian, mode, chart.calculation.node_type)
    return {item.key: item.sidereal_longitude for item in positions}


def _as_of(chart: KundliResponse, moment: datetime | None) -> datetime:
    if moment is not None:
        if moment.tzinfo is None:
            return moment.replace(tzinfo=timezone.utc)
        return moment
    return datetime.now(ZoneInfo(chart.birth.timezone))


def _mark(mark: str, hindi: bool) -> str:
    return _MARK_HI[mark] if hindi else mark


def _sources(*pages: tuple[str, int, str]) -> list[ReadingSource]:
    sources: list[ReadingSource] = []
    for book_id, page, needle in pages:
        text = page_passage(book_id, page, needle=needle)
        sources.append(
            ReadingSource(
                book=_BOOK,
                page=page,
                language="en",
                match=f"{book_id} p.{page}",
                text=text or f"{_BOOK}, p. {page}.",
            )
        )
    return sources
