"""Chart questions stay tied to this chart, the glossary, and matching book pages."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from app.chat.answer import answer_chart
from app.knowledge.chunk import Passage
from app.knowledge.store import clear_index_cache, save_index
from app.main import app
from app.models.schemas import CalculationInput
from app.services.kundli_service import compute_chart


@pytest.fixture(autouse=True)
def _without_book_index(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("KNOWLEDGE_DIR", str(tmp_path / "knowledge"))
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


def test_life_question_uses_this_moon_nakshatra() -> None:
    chart = compute_chart(_birth())
    moon = next(row for row in chart.planets if row.id == "moon")
    reply = answer_chart(chart, "What is my life dasha?", as_of=datetime(2026, 12, 22, tzinfo=timezone.utc))
    assert reply.grounded
    assert moon.nakshatra in reply.answer
    assert "Phaladeepika" in reply.answer
    assert "From this chart" not in reply.answer
    assert "The life periods start from" not in reply.answer
    other = compute_chart(_birth(time_of_birth="18:30:00"))
    other_moon = next(row for row in other.planets if row.id == "moon")
    other_reply = answer_chart(other, "What is my life dasha?", as_of=datetime(2026, 12, 22, tzinfo=timezone.utc))
    if moon.nakshatra != other_moon.nakshatra:
        assert reply.answer != other_reply.answer


def test_moon_question_uses_the_calculated_sign() -> None:
    chart = compute_chart(_birth())
    moon = next(row for row in chart.planets if row.id == "moon")
    reply = answer_chart(chart, "What does my Moon mean?")
    assert moon.sign in reply.answer
    assert moon.nakshatra in reply.answer
    assert reply.answer.startswith("In this chart")
    assert "It is read for" not in reply.answer
    assert moon.degree_dms not in reply.answer


def test_term_question_explains_nakshatra_and_applies_this_chart() -> None:
    chart = compute_chart(_birth())
    moon = next(row for row in chart.planets if row.id == "moon")
    reply = answer_chart(chart, "What is a nakshatra?")
    assert "13°20'" in reply.answer
    assert moon.nakshatra in reply.answer


def test_unknown_question_does_not_invent_a_reading() -> None:
    chart = compute_chart(_birth())
    reply = answer_chart(chart, "What is the capital of France?")
    assert reply.grounded is False
    assert "cannot tie" in reply.answer


def test_hindi_question_uses_hindi_chart_words() -> None:
    chart = compute_chart(_birth(), language="hi")
    reply = answer_chart(chart, "मेरा चंद्र क्या बताता है?", language="hi")
    assert "चंद्र" in reply.answer
    assert "वृषभ" in reply.answer


def test_ask_endpoint_returns_a_book_passage_when_the_index_has_one(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("CHART_STORE_DIR", str(tmp_path / "charts"))
    monkeypatch.setenv("KNOWLEDGE_DIR", str(tmp_path / "knowledge"))
    save_index(
        [
            Passage(
                id="sample:9:1",
                book_id="sample",
                book="Sample",
                page=9,
                language="en",
                text="MOON IN TAURUS: If the Moon occupies Taurus, the native is steady in habit.",
                planets=("moon",),
                signs=(1,),
                houses=(),
                nakshatras=(),
                dignities=(),
                heading=True,
                placements=("moon|sign:1",),
            )
        ],
        {"books": [{"title": "Sample", "passages": 1}], "built_at": "test"},
    )
    client = TestClient(app)
    created = client.post(
        "/api/kundli/generate",
        json={
            "name": "Asha Rao",
            "date_of_birth": "1990-08-15",
            "time_of_birth": "06:30:00",
            "birth_location": "New Delhi, India",
            "latitude": 28.6139,
            "longitude": 77.2090,
            "timezone": "Asia/Kolkata",
            "ayanamsha": "lahiri",
            "node_type": "true",
            "house_system": "whole_sign",
            "time_precision": "minute",
        },
    )
    assert created.status_code == 200, created.text
    chart_id = created.json()["chart_id"]
    reply = client.post(f"/api/kundli/{chart_id}/ask", json={"question": "What does my Moon mean?", "language": "en"})
    assert reply.status_code == 200, reply.text
    body = reply.json()
    assert "Taurus" in body["answer"]
    assert "In this chart" in body["answer"]
    assert "From this chart" not in body["answer"]
    assert any(source["book"] == "Sample" and source["page"] == 9 for source in body["sources"])
    clear_index_cache()
