"""Build a reading from positions that were actually calculated.

A reading line names the planet, sign, degree, house, nakshatra and pada
that produced it. When the local book index is present, passages that name
the same graha and the same sign, house or nakshatra are attached. Unverified
divisional charts are listed and left unread. Outer planets are reported as
positions and are not given a Parashari role.
"""

from __future__ import annotations

from app.engine.nakshatra import NAKSHATRAS
from app.knowledge.catalog import BOOKS
from app.knowledge.retrieve import (
    PlacementQuery,
    knowledge_status,
    match_nakshatra,
    match_placement,
    match_sign,
    search_passages,
)
from app.models.schemas import (
    BookPlacementPassage,
    BookReading,
    ChartReading,
    KundliResponse,
    ReadingFactor,
    ReadingLine,
    ReadingSource,
)
from app.reading.predict import build_predictions
from app.reading.i18n import (
    dignity_text,
    house_label,
    nakshatra_name,
    planet_name,
    role_text,
    sign_label,
    sign_name,
)
from app.reading.tables import CLASSICAL_GRAHAS, SIGN_LORDS, dignity
from app.timing.periods import timing_lines

METHOD_EN = [
    "The birth time is converted to UTC with the timezone of the selected coordinates.",
    "Swiss Ephemeris gives the sidereal longitude of each graha and of the ascendant.",
    "The sign is the 30° slice of that longitude. The house is counted from the ascendant.",
    "Nakshatra and pada come from the same sidereal longitude, in steps of 13°20' and 3°20'.",
    "A divisional chart is read only when that division has a documented sign rule.",
    "The sentence for a placement joins the graha's traditional role, the sign label, the house label, and the dignity.",
    "A book passage is attached only when it names the same graha and the same sign, house or nakshatra. Each matching book is listed once.",
    "The same Moon sign is not treated as the same personality. Lagna, nakshatra, pada, house and the other grahas are separate facts.",
    "Life periods follow Phaladeepika chapter 19 from the Moon's nakshatra. The year is the mahadasha and antardasha in force, from chapter 21.",
    "The day and the slow transits of the year are counted from the natal Moon, using the houses named in Phaladeepika chapter 26.",
]

METHOD_HI = [
    "जन्म समय को चुने गए निर्देशांक के समय क्षेत्र से UTC में बदला जाता है।",
    "Swiss Ephemeris प्रत्येक ग्रह और लग्न का निरयण देशांतर देता है।",
    "राशि उस देशांतर का 30° भाग है। भाव लग्न से गिने जाते हैं।",
    "नक्षत्र और पद उसी निरयण देशांतर से आते हैं, 13°20' और 3°20' के क्रम में।",
    "वर्ग कुंडली तभी पढ़ी जाती है जब उस विभाग का राशि नियम दर्ज हो।",
    "स्थापना का वाक्य ग्रह की पारंपरिक भूमिका, राशि लेबल, भाव लेबल और बल को जोड़ता है।",
    "पुस्तक का अंश तभी जुड़ता है जब वह उसी ग्रह और उसी राशि, भाव या नक्षत्र का नाम ले। प्रत्येक मेल खाती पुस्तक एक बार दी जाती है।",
    "एक ही चंद्र राशि को एक ही व्यक्तित्व नहीं माना जाता। लग्न, नक्षत्र, पद, भाव और अन्य ग्रह अलग तथ्य हैं।",
    "जीवन काल फलदीपिका अध्याय 19 के अनुसार चंद्र नक्षत्र से आता है। वर्ष अध्याय 21 की चल रही महादशा और अन्तर्दशा है।",
    "दिन और वर्ष के मन्द गोचर जन्म चंद्र से गिने जाते हैं, फलदीपिका अध्याय 26 के भावों से।",
]


def build_reading(chart: KundliResponse, language: str = "en", as_of=None) -> ChartReading:
    language = "hi" if language == "hi" else "en"
    by_id = {row.id: row for row in chart.planets}
    lagna = chart.ascendant
    moon = by_id["moon"]
    sun = by_id["sun"]
    lord_key = SIGN_LORDS[lagna.sign_index]
    lord = by_id[lord_key]
    status = knowledge_status()

    if language == "hi":
        summary = (
            f"यह पाठ एक राशि से शुरू नहीं होता। "
            f"लग्न {sign_name(lagna.sign_index, lagna.sign, language)} {lagna.degree_dms}, "
            f"{nakshatra_name(lagna.nakshatra, language)} पद {lagna.pada} है। "
            f"चंद्र {sign_name(moon.sign_index, moon.sign, language)} में, "
            f"{nakshatra_name(moon.nakshatra, language)} पद {moon.pada}, भाव {moon.house} में है। "
            f"सूर्य {sign_name(sun.sign_index, sun.sign, language)} में, भाव {sun.house} में है। "
            f"लग्नेश {planet_name(lord_key, lord.name, language)} हैं, "
            f"{sign_name(lord.sign_index, lord.sign, language)} में, भाव {lord.house}। "
            f"एक ही चंद्र राशि वाला दूसरा व्यक्ति इनमें से हर स्थापना में भिन्न हो सकता है।"
        )
    else:
        summary = (
            f"This reading does not start from one zodiac sign. "
            f"The ascendant is {lagna.sign} {lagna.degree_dms}, {lagna.nakshatra} pada {lagna.pada}. "
            f"The Moon is in {moon.sign}, {moon.nakshatra} pada {moon.pada}, house {moon.house}. "
            f"The Sun is in {sun.sign}, house {sun.house}. "
            f"The ascendant lord is {lord.name}, placed in {lord.sign}, house {lord.house}. "
            f"Another person with the same Moon sign can differ in every one of those placements."
        )

    lagna_nak = NAKSHATRAS.index(lagna.nakshatra) if lagna.nakshatra in NAKSHATRAS else None
    lines: list[ReadingLine] = [
        _body_line(
            "lagna",
            "Ascendant",
            lagna.sign,
            lagna.sign_index,
            lagna.degree_dms,
            lagna.house,
            lagna.nakshatra,
            lagna_nak,
            lagna.pada,
            None,
            language,
            owned_houses=(),
        ),
        _nakshatra_line("lagna_nakshatra", lagna.nakshatra, lagna_nak, lagna.pada, "lagna", language),
    ]
    for key in CLASSICAL_GRAHAS:
        row = by_id[key]
        nak_index = NAKSHATRAS.index(row.nakshatra) if row.nakshatra in NAKSHATRAS else None
        lines.append(
            _body_line(
                key,
                row.name,
                row.sign,
                row.sign_index,
                row.degree_dms,
                row.house,
                row.nakshatra,
                nak_index,
                row.pada,
                row.retrograde,
                language,
                owned_houses=_owned_houses(key, lagna.sign_index),
            )
        )
        if key == "moon":
            lines.append(_nakshatra_line("moon_nakshatra", row.nakshatra, nak_index, row.pada, "moon", language))

    conjunction = _conjunction_line(chart, language)
    if conjunction is not None:
        lines.append(conjunction)

    moon_at = next(index for index, line in enumerate(lines) if line.id == "moon")
    lines[moon_at + 1 : moon_at + 1] = timing_lines(chart, language, as_of)

    withheld: list[int] = []
    for divisional in chart.divisional_charts:
        if not divisional.positions_calculated or not divisional.bodies:
            withheld.append(divisional.division)
            lines.append(
                ReadingLine(
                    id=f"d{divisional.division}",
                    title=f"D{divisional.division} {divisional.name}",
                    text=(
                        "कोई पाठ नहीं। इस विभाग के लिए कोई दर्ज राशि नियम नहीं मिला, इसलिए स्थितियाँ रोकी गई हैं।"
                        if language == "hi"
                        else (
                            "No reading. Positions are withheld because no documented sign rule "
                            "was found for this division."
                        )
                    ),
                    method=[
                        "A divisional reading is written only after that division's sign rule is documented.",
                        "No generic sign count was substituted, so there is no placement to read.",
                    ],
                    factors=[
                        ReadingFactor(label="Division", value=f"D{divisional.division}"),
                        ReadingFactor(label="Status", value="unverified"),
                    ],
                )
            )
            continue
        bodies = {body.id: body for body in divisional.bodies}
        varga_moon = bodies.get("moon")
        subject = divisional.classical_subject or "the subject recorded with this chart"
        moon_bit = (
            f" The Moon is in {varga_moon.sign}, house {varga_moon.house}."
            if varga_moon
            else ""
        )
        if language == "hi" and varga_moon:
            moon_bit = (
                f" चंद्र {sign_name(varga_moon.sign_index, varga_moon.sign, language)} में, "
                f"भाव {varga_moon.house} में है।"
            )
        lines.append(
            ReadingLine(
                id=f"d{divisional.division}",
                title=f"D{divisional.division} {divisional.name}",
                text=(
                    (
                        f"यह कुंडली पारंपरिक रूप से {subject} के लिए पढ़ी जाती है। "
                        f"वर्ग लग्न {divisional.lagna_sign} है।{moon_bit} "
                        "पाठ इन्हीं स्थापनाओं पर रुकता है। यह उन्हें दिनांकित घटना नहीं बनाता।"
                    )
                    if language == "hi"
                    else (
                        f"This chart is traditionally read for {subject} "
                        f"The divisional ascendant is {divisional.lagna_sign}.{moon_bit} "
                        "The reading stops at those placements. It does not turn them into a dated event."
                    )
                ),
                method=[
                    f"D{divisional.division} signs come from the documented rule stored with the chart.",
                    "Houses in a divisional chart are whole-sign houses from that chart's ascendant.",
                    "Nakshatra stays the birth nakshatra. It is not recomputed from the divisional degree.",
                    f"Traditional subject used as the label: {subject}",
                ],
                factors=[
                    ReadingFactor(label="Division", value=f"D{divisional.division} {divisional.name}"),
                    ReadingFactor(label="Ascendant", value=divisional.lagna_sign or "withheld"),
                    ReadingFactor(
                        label="Moon",
                        value=(
                            f"{varga_moon.sign}, house {varga_moon.house}"
                            if varga_moon
                            else "not placed"
                        ),
                    ),
                    ReadingFactor(label="Rule", value=divisional.verification_status),
                ],
                sources=_navamsa_sources() if divisional.division == 9 else [],
            )
        )

    lines.append(
        ReadingLine(
            id="outer",
            title="Uranus, Neptune and Pluto" if language == "en" else "अरुण, वरुण और यम",
            text=(
                "ये तीन गणना में हैं और कुंडली पर दिखते हैं। इस पाठ में उन्हें शास्त्रीय ग्रह भूमिका, भाव पाठ या बल नहीं दिया गया।"
                if language == "hi"
                else (
                    "These three are calculated and shown on the chart. "
                    "They are not given a classical graha role, house reading, or dignity in this reading."
                )
            ),
            method=[
                "Their sidereal longitudes come from the same ephemeris as the nine grahas.",
                "No Parashari personality rule was applied to them.",
            ],
            factors=[
                ReadingFactor(
                    label=row.name,
                    value=f"{row.sign} {row.degree_dms}, house {row.house}",
                )
                for row in chart.planets
                if row.id in {"uranus", "neptune", "pluto"}
            ],
        )
    )

    source_count = sum(len(line.sources) for line in lines)
    books_used = sorted({source.book for line in lines for source in line.sources})
    if language == "hi":
        if status["ready"]:
            summary += f" गणना की गई स्थापनाओं से {source_count} पुस्तक अंश मिलाए गए।"
        else:
            summary += " पुस्तक सूची अभी नहीं बनी है, इसलिए पाठ गणना की गई स्थापनाओं तक सीमित है।"
    else:
        if status["ready"]:
            summary += f" {source_count} book passages were matched to the calculated placements."
        else:
            summary += " The book index is not built yet, so the reading stays with the calculated placements."

    return ChartReading(
        language=language,
        summary=summary,
        method=METHOD_HI if language == "hi" else METHOD_EN,
        lines=lines,
        predictions=build_predictions(chart, language, as_of, lines),
        withheld_divisions=withheld,
        source_count=source_count,
        books_used=books_used,
        book_readings=_book_readings(lines),
        knowledge_ready=bool(status["ready"]),
    )


def _book_readings(lines: list[ReadingLine]) -> list[BookReading]:
    grouped: dict[str, list[BookPlacementPassage]] = {book.short_title: [] for book in BOOKS}
    titles = {book.short_title: book.title for book in BOOKS}
    seen: set[tuple[str, str, int, str]] = set()
    for line in lines:
        for source in line.sources:
            marker = (source.book, line.id, source.page, source.text)
            if marker in seen:
                continue
            seen.add(marker)
            grouped.setdefault(source.book, []).append(
                BookPlacementPassage(
                    placement_id=line.id,
                    placement=line.title,
                    page=source.page,
                    language=source.language,
                    match=source.match,
                    text=source.text,
                )
            )
            titles.setdefault(source.book, source.book)
    ordered = [book.short_title for book in BOOKS]
    extras = [name for name in grouped if name not in ordered]
    return [
        BookReading(book=name, title=titles.get(name, name), passages=grouped.get(name, []))
        for name in [*ordered, *extras]
    ]


def _body_line(
    key: str,
    name: str,
    sign: str,
    sign_index: int,
    degree: str,
    house: int,
    nakshatra: str,
    nakshatra_index: int | None,
    pada: int,
    retrograde: bool | None,
    language: str,
    owned_houses: tuple[int, ...] = (),
) -> ReadingLine:
    display_name = planet_name(key, name if key != "lagna" else "Ascendant", language)
    display_sign = sign_name(sign_index, sign, language)
    display_nak = nakshatra_name(nakshatra, language)
    role = role_text(key, language)
    dignity_label = None if key == "lagna" else dignity(key, sign_index)
    display_dignity = dignity_text(dignity_label, language)
    if language == "hi":
        motion = ""
        if retrograde is True:
            motion = " यह वक्री है।"
        elif retrograde is False:
            motion = " यह मार्गी है।"
        dignity_sentence = ""
        if display_dignity:
            dignity_sentence = f" बल: {display_dignity}।"
        elif key in {"rahu", "ketu"}:
            dignity_sentence = " बल नहीं दिया गया, क्योंकि प्रकाशित सारणियाँ सहमत नहीं हैं।"
        text = (
            f"{display_name} {display_sign} {degree} में, {display_nak} पद {pada}, भाव {house} में है। "
            f"इसे {role} के लिए पढ़ा जाता है। "
            f"{display_sign} को {sign_label(sign_index, language)} के लिए पढ़ा जाता है। "
            f"भाव {house} को {house_label(house, language)} के लिए पढ़ा जाता है।"
            f"{dignity_sentence}{motion}"
        )
    else:
        motion = ""
        if retrograde is True:
            motion = " It is retrograde."
        elif retrograde is False:
            motion = " It is direct."
        dignity_sentence = ""
        if dignity_label:
            dignity_sentence = f" Dignity: {dignity_label}."
        elif key in {"rahu", "ketu"}:
            dignity_sentence = " No dignity is assigned, because the published tables disagree."
        text = (
            f"{name} is in {sign} {degree}, {nakshatra} pada {pada}, house {house}. "
            f"It is read for {role}. "
            f"{sign} is read for {sign_label(sign_index, 'en')}. "
            f"House {house} is read for {house_label(house, 'en')}."
            f"{dignity_sentence}{motion}"
        )
    matched = list(
        match_placement(
            PlacementQuery(
                planet=key,
                sign_index=sign_index,
                house=house,
                nakshatra_index=nakshatra_index,
                dignity=dignity_label if dignity_label in {"exalted", "debilitated", "own sign"} else None,
                owned_houses=owned_houses,
            )
        )
    )
    if key in {"lagna", "moon"}:
        seen_books = {item.book for item in matched}
        for item in match_sign(sign_index):
            if item.book not in seen_books:
                matched.append(item)
                seen_books.add(item.book)
    sources = [
        ReadingSource(
            book=item.book,
            page=item.page,
            language=item.language,
            match=item.match,
            text=item.text,
        )
        for item in matched
    ]
    if sources:
        if language == "hi":
            text += " नीचे उसी स्थापना से जुड़े पुस्तक अंश दिए गए हैं।"
        else:
            text += " Book passages that name this same placement are listed below."
    factors = [
        ReadingFactor(label="Body", value=display_name),
        ReadingFactor(label="Sign", value=f"{display_sign} {degree}"),
        ReadingFactor(label="House", value=str(house)),
        ReadingFactor(label="Nakshatra", value=f"{display_nak}, pada {pada}"),
        ReadingFactor(label="Read for", value=role),
        ReadingFactor(label="Sign label", value=sign_label(sign_index, language)),
        ReadingFactor(label="House label", value=house_label(house, language)),
    ]
    if display_dignity:
        factors.append(ReadingFactor(label="Dignity", value=display_dignity))
    if retrograde is not None:
        factors.append(ReadingFactor(label="Motion", value="retrograde" if retrograde else "direct"))
    return ReadingLine(
        id=key,
        title=display_name,
        text=text,
        method=[
            "Sign, degree, nakshatra and pada come from the sidereal longitude.",
            "House is the house already stored on the planetary table.",
            "The role, sign label and house label are the traditional labels in the reading tables.",
            "Dignity uses exaltation, debilitation and own sign for the seven grahas only.",
            "A cited passage must name this graha and this sign, house or nakshatra.",
            "Each book that names this placement contributes its best matching passage.",
        ],
        factors=factors,
        sources=sources,
    )


def _navamsa_sources() -> list[ReadingSource]:
    chosen: list[ReadingSource] = []
    seen: set[str] = set()
    for item in search_passages(["navamsa", "navamsha", "navamsa lagna"], limit=40):
        if item.book in seen:
            continue
        seen.add(item.book)
        chosen.append(
            ReadingSource(
                book=item.book,
                page=item.page,
                language=item.language,
                match=item.match,
                text=item.text,
            )
        )
    return chosen


def _owned_houses(planet: str, lagna_sign: int) -> tuple[int, ...]:
    owned: list[int] = []
    for house in range(1, 13):
        sign_index = (lagna_sign + house - 1) % 12
        if SIGN_LORDS[sign_index] == planet:
            owned.append(house)
    return tuple(owned)


def _nakshatra_line(
    key: str,
    nakshatra: str,
    nak_index: int | None,
    pada: int,
    body: str,
    language: str,
) -> ReadingLine:
    display_nak = nakshatra_name(nakshatra, language)
    if language == "hi":
        title = "चंद्र नक्षत्र" if body == "moon" else "लग्न नक्षत्र"
        text = (
            f"{title} {display_nak} पद {pada} है। "
            "यह जन्म नक्षत्र गणना की गई देशांतर से आता है। "
            "पुस्तक अंश तभी जुड़ते हैं जब वे इसी नक्षत्र का नाम लेते हैं।"
        )
    else:
        title = "Moon nakshatra" if body == "moon" else "Lagna nakshatra"
        subject = "Moon" if body == "moon" else "ascendant"
        text = (
            f"The {subject} is in {nakshatra} pada {pada}. "
            "This birth star comes from the calculated sidereal longitude. "
            "Book passages are attached when they name this same nakshatra."
        )
    sources = []
    if nak_index is not None:
        sources = [
            ReadingSource(
                book=item.book,
                page=item.page,
                language=item.language,
                match=item.match,
                text=item.text,
            )
            for item in match_nakshatra(nak_index)
        ]
    return ReadingLine(
        id=key,
        title=title,
        text=text,
        method=[
            "Nakshatra and pada come from the sidereal longitude.",
            "A cited passage must name this same nakshatra.",
            "Each book that names this nakshatra contributes its best matching passage.",
        ],
        factors=[
            ReadingFactor(label="Nakshatra", value=f"{display_nak}, pada {pada}"),
            ReadingFactor(label="Body", value="Moon" if body == "moon" else "Ascendant"),
        ],
        sources=sources,
    )


def _conjunction_line(chart: KundliResponse, language: str) -> ReadingLine | None:
    groups: dict[int, list] = {}
    for row in chart.planets:
        if row.id in CLASSICAL_GRAHAS:
            groups.setdefault(row.sign_index, []).append(row)
    pairs = []
    sources: list[ReadingSource] = []
    for sign_index, rows in groups.items():
        if len(rows) < 2:
            continue
        names = ", ".join(planet_name(row.id, row.name, language) for row in rows)
        sign = sign_name(sign_index, rows[0].sign, language)
        pairs.append(f"{names} in {sign}" if language == "en" else f"{names} {sign} में")
        for index, first in enumerate(rows):
            for second in rows[index + 1 :]:
                for item in match_placement(
                    PlacementQuery(planet=first.id, partner=second.id, sign_index=sign_index),
                ):
                    sources.append(
                        ReadingSource(
                            book=item.book,
                            page=item.page,
                            language=item.language,
                            match=item.match,
                            text=item.text,
                        )
                    )
    if not pairs:
        return None
    text = (
        "ये ग्रह एक ही राशि में हैं: " + "; ".join(pairs) + "।"
        if language == "hi"
        else "These grahas share a sign: " + "; ".join(pairs) + "."
    )
    return ReadingLine(
        id="conjunctions",
        title="Shared signs" if language == "en" else "एक राशि के ग्रह",
        text=text,
        method=[
            "A shared sign is taken from the D1 sign already stored on the planetary table.",
            "A cited passage must name both grahas.",
        ],
        factors=[ReadingFactor(label="Pairs", value="; ".join(pairs))],
        sources=sources[:4],
    )
