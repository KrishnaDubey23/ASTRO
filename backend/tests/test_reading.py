"""Readings must follow calculated placements and must not invent withheld charts."""

from __future__ import annotations

import pytest

from app.knowledge.store import clear_index_cache
from app.reading.tables import dignity
from app.services.kundli_service import compute_chart
from app.models.schemas import CalculationInput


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


def test_dignity_uses_the_standard_exaltation_and_own_signs() -> None:
    assert dignity("sun", 0) == "exalted"
    assert dignity("sun", 6) == "debilitated"
    assert dignity("sun", 4) == "own sign"
    assert dignity("mars", 7) == "own sign"
    assert dignity("rahu", 1) is None


def test_reading_lists_every_catalog_book() -> None:
    from app.knowledge.catalog import BOOKS

    chart = compute_chart(_birth())
    assert chart.reading is not None
    assert [item.book for item in chart.reading.book_readings] == [book.short_title for book in BOOKS]
    assert len(chart.reading.book_readings) == 23


def test_reading_uses_lagna_moon_and_house_and_withholds_unverified_charts() -> None:
    chart = compute_chart(_birth())
    assert chart.reading is not None
    moon = next(row for row in chart.planets if row.id == "moon")
    assert chart.ascendant.sign in chart.reading.summary
    assert moon.sign in chart.reading.summary
    assert moon.nakshatra in chart.reading.summary
    moon_line = next(line for line in chart.reading.lines if line.id == "moon")
    assert moon.sign in moon_line.text
    assert f"house {moon.house}" in moon_line.text
    assert moon.nakshatra in moon_line.text
    withheld = next(line for line in chart.reading.lines if line.id == "d13")
    assert "withheld" in withheld.text
    assert 13 in chart.reading.withheld_divisions
    d9 = next(line for line in chart.reading.lines if line.id == "d9")
    navamsha = next(item for item in chart.divisional_charts if item.division == 9)
    assert navamsha.lagna_sign is not None
    assert navamsha.lagna_sign in d9.text


def test_predictions_read_this_chart_and_differ_by_birth() -> None:
    from datetime import datetime, timezone

    moment = datetime(2026, 12, 22, tzinfo=timezone.utc)
    chart = compute_chart(_birth())
    assert chart.reading is not None
    cards = {item.id: item for item in chart.reading.predictions}
    moon = next(row for row in chart.planets if row.id == "moon")
    assert {"nature", "period", "year", "today", "career", "marriage", "wealth"} <= set(cards)
    assert moon.sign in cards["nature"].text
    assert moon.nakshatra in cards["nature"].text
    assert "D13" not in cards["career"].text
    assert "withheld" not in cards["marriage"].text
    other = compute_chart(_birth(time_of_birth="18:30:00"))
    assert other.reading is not None
    other_nature = next(item for item in other.reading.predictions if item.id == "nature")
    other_period = next(item for item in other.reading.predictions if item.id == "period")
    first_period = cards["period"]
    rebuilt = compute_chart(_birth())
    from app.reading.build import build_reading

    dated = build_reading(rebuilt, as_of=moment)
    dated_period = next(item for item in dated.predictions if item.id == "period")
    assert dated_period.text
    assert other_nature.text != cards["nature"].text or other_period.text != first_period.text


def test_hindi_predictions_use_hindi_chart_words() -> None:
    chart = compute_chart(_birth(), language="hi")
    assert chart.reading is not None
    nature = next(item for item in chart.reading.predictions if item.id == "nature")
    assert "चंद्र" in nature.text
    assert "वृषभ" in nature.text


def test_same_moon_sign_is_not_treated_as_the_same_reading() -> None:
    first = compute_chart(_birth())
    second = compute_chart(_birth(time_of_birth="18:30:00"))
    assert first.reading is not None and second.reading is not None
    first_moon = next(row for row in first.planets if row.id == "moon")
    second_moon = next(row for row in second.planets if row.id == "moon")
    if first_moon.sign == second_moon.sign:
        assert first.ascendant.sign != second.ascendant.sign or first_moon.house != second_moon.house
        assert first.reading.summary != second.reading.summary
    else:
        assert first.reading.summary != second.reading.summary
