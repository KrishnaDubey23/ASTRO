"""Life, year and day readings must follow the Phaladeepika rules and differ by birth."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from app.knowledge.chunk import Passage
from app.knowledge.store import clear_index_cache, save_index
from app.models.schemas import CalculationInput
from app.reading.build import build_reading
from app.services.kundli_service import compute_chart
from app.timing.gochara import house_from_moon, is_auspicious, transit_mark
from app.timing.vimshottari import (
    ORDER,
    antardashas,
    balance_years,
    format_years,
    full_mahadashas,
    lord_of_nakshatra,
)


@pytest.fixture(autouse=True)
def _without_book_index(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("KNOWLEDGE_DIR", str(tmp_path))
    clear_index_cache()
    yield
    clear_index_cache()


def _birth(**overrides: object) -> CalculationInput:
    payload = {
        "date_of_birth": "1990-08-15",
        "time_of_birth": "06:30:00",
        "birth_location": "New Delhi",
        "latitude": 28.6139,
        "longitude": 77.2090,
        "timezone": "Asia/Kolkata",
        "ayanamsha": "lahiri",
        "node_type": "true",
        "house_system": "whole_sign",
        "time_precision": "minute",
    }
    payload.update(overrides)
    return CalculationInput.model_validate(payload)


def test_nakshatra_lords_follow_the_krittika_table() -> None:
    assert lord_of_nakshatra(0) == "ketu"  # Ashwini
    assert lord_of_nakshatra(1) == "venus"  # Bharani
    assert lord_of_nakshatra(2) == "sun"  # Krittika
    assert lord_of_nakshatra(3) == "moon"  # Rohini
    assert lord_of_nakshatra(7) == "saturn"  # Pushya
    assert lord_of_nakshatra(9) == "ketu"  # Magha


def test_pushya_balance_matches_the_phaladeepika_longitude_example() -> None:
    # Cancer 13°12' is the worked example on Phaladeepika page 176.
    moon = 90 + 13 + 12 / 60
    lord, elapsed, remaining = balance_years(moon)
    assert lord == "saturn"
    assert format_years(elapsed) == "14y 0m 22d"
    assert format_years(remaining) == "4y 11m 8d"


def test_antardasha_order_and_length_follow_chapter_21() -> None:
    birth = datetime(1990, 8, 15, 1, 0, tzinfo=timezone.utc)
    # Punarvasu begins at 80° and is ruled by Jupiter.
    spans = full_mahadashas(birth, 80.0)
    jupiter = next(span for span in spans if span.lord == "jupiter" and span.start <= birth < span.end)
    pieces = antardashas(jupiter)
    assert [piece.lord for piece in pieces] == [
        "jupiter",
        "saturn",
        "mercury",
        "ketu",
        "venus",
        "sun",
        "moon",
        "mars",
        "rahu",
    ]
    # Bharani begins after Ashwini and is ruled by Venus.
    venus = next(span for span in full_mahadashas(birth, 14.0) if span.lord == "venus")
    venus_pieces = antardashas(venus)
    assert [piece.lord for piece in venus_pieces][:3] == ["venus", "sun", "moon"]
    sun_in_venus = next(piece for piece in venus_pieces if piece.lord == "sun")
    assert abs(sun_in_venus.years - 1.0) < 0.01
    assert ORDER[0] == "sun"


def test_favourable_transit_houses_match_chapter_26() -> None:
    assert is_auspicious("sun", 3) and not is_auspicious("sun", 1)
    assert is_auspicious("jupiter", 5) and not is_auspicious("jupiter", 1)
    assert is_auspicious("saturn", 11) and not is_auspicious("saturn", 8)
    houses = {key: 1 for key in ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu")}
    houses["sun"] = 11
    houses["mars"] = 5  # Vedha of Sun in the 11th
    assert transit_mark("sun", 11, houses) == "obstructed"
    houses["mars"] = 2
    houses["saturn"] = 5
    assert transit_mark("sun", 11, houses) == "auspicious"
    assert house_from_moon(1, 1) == 1
    assert house_from_moon(3, 1) == 3


def test_life_year_and_day_lines_cite_phaladeepika_and_differ_by_birth() -> None:
    as_of = datetime(2026, 12, 22, 6, 30, tzinfo=timezone.utc)
    first = compute_chart(_birth())
    second = compute_chart(_birth(time_of_birth="18:30:00"))
    first.reading = build_reading(first, as_of=as_of)
    second.reading = build_reading(second, as_of=as_of)
    assert first.reading is not None and second.reading is not None
    ids = [line.id for line in first.reading.lines]
    assert ids.index("life") == ids.index("moon") + 1
    assert ids.index("year") == ids.index("life") + 1
    assert ids.index("day") == ids.index("year") + 1

    life = next(line for line in first.reading.lines if line.id == "life")
    year = next(line for line in first.reading.lines if line.id == "year")
    day = next(line for line in first.reading.lines if line.id == "day")
    moon = next(row for row in first.planets if row.id == "moon")
    lord, _elapsed, remaining = balance_years(moon.longitude)
    assert moon.nakshatra in life.text
    assert lord.title() in life.text
    assert format_years(remaining) in life.text
    assert "Phaladeepika" in life.text
    assert {source.page for source in life.sources} >= {174, 176}
    assert all(source.book == "Phaladeepika" for source in life.sources)
    assert "mahadasha" in year.text
    assert "antardasha" in year.text
    assert {source.page for source in year.sources} >= {176, 196, 246, 250, 251}
    assert moon.sign in day.text
    assert "natal Moon" in day.text
    assert {source.page for source in day.sources} >= {246, 247, 248}

    other_life = next(line for line in second.reading.lines if line.id == "life")
    other_year = next(line for line in second.reading.lines if line.id == "year")
    other_day = next(line for line in second.reading.lines if line.id == "day")
    other_moon = next(row for row in second.planets if row.id == "moon")
    assert first.reading.summary != second.reading.summary
    if moon.nakshatra != other_moon.nakshatra or abs(moon.longitude - other_moon.longitude) > 0.01:
        assert life.text != other_life.text
    if moon.sign != other_moon.sign:
        assert day.text != other_day.text
    assert year.text != other_year.text or life.text != other_life.text


def test_hindi_timing_lines_use_hindi_names() -> None:
    chart = compute_chart(_birth(), language="hi")
    chart.reading = build_reading(chart, language="hi", as_of=datetime(2026, 12, 22, tzinfo=timezone.utc))
    assert chart.reading is not None
    life = next(line for line in chart.reading.lines if line.id == "life")
    day = next(line for line in chart.reading.lines if line.id == "day")
    assert life.title == "जीवन काल"
    assert "फलदीपिका" in life.text
    assert day.title == "यह दिन"
    assert "जन्म चंद्र" in day.text
    year = next(line for line in chart.reading.lines if line.id == "year")
    assert "exalted" not in year.text
    assert "उच्च" in year.text


def test_life_line_attaches_the_phaladeepika_page_when_the_index_has_it(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("KNOWLEDGE_DIR", str(tmp_path))
    save_index(
        [
            Passage(
                id="phaladeepika:174:1",
                book_id="phaladeepika",
                book="Phaladeepika",
                page=174,
                language="en",
                text="Count the stars from Krittika in groups of nine. The span of their dasa periods are 6, 10, 7, 18, 16, 19, 17, 7 and 20 years.",
                planets=("sun",),
                signs=(),
                houses=(),
                nakshatras=(),
                dignities=(),
                heading=True,
            )
        ],
        {"books": [{"title": "Phaladeepika", "passages": 1}], "built_at": "test"},
    )
    chart = compute_chart(_birth())
    chart.reading = build_reading(chart, as_of=datetime(2026, 12, 22, tzinfo=timezone.utc))
    assert chart.reading is not None
    life = next(line for line in chart.reading.lines if line.id == "life")
    cited = next(source for source in life.sources if source.page == 174)
    assert "Krittika" in cited.text
    clear_index_cache()
