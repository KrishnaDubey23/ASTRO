"""Book passages attach only when they name the calculated placement."""

from __future__ import annotations

import json

from app.knowledge.chunk import passages_from_page
from app.knowledge.retrieve import PlacementQuery, match_placement
from app.knowledge.store import clear_index_cache, save_index
from app.models.schemas import CalculationInput
from app.services.kundli_service import compute_chart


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


def test_passage_tags_keep_planet_and_sign_together() -> None:
    passages = passages_from_page(
        "sample",
        "Sample",
        12,
        "JUPITER IN CANCER: If Jupiter occupies Cancer, the native is learned and honoured.",
    )
    assert passages
    assert "jupiter" in passages[0].planets
    assert 3 in passages[0].signs
    assert passages[0].heading is True
    assert "jupiter|sign:3" in passages[0].placements


def test_retrieval_requires_the_same_planet_and_sign(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("KNOWLEDGE_DIR", str(tmp_path))
    passages = passages_from_page(
        "sample",
        "Sample",
        4,
        "JUPITER IN CANCER: If Jupiter occupies Cancer, the native is learned and honoured by others.",
    )
    passages += passages_from_page(
        "other",
        "Other",
        8,
        "SATURN IN ARIES: If Saturn occupies Aries, the native meets delay and hard labour in youth.",
    )
    save_index(passages, {"built_at": "test", "books": [{"title": "Sample", "passages": 1}, {"title": "Other", "passages": 1}]})
    matched = match_placement(PlacementQuery(planet="jupiter", sign_index=3, house=1))
    assert matched
    assert matched[0].book == "Sample"
    assert "Jupiter" in matched[0].text
    missed = match_placement(PlacementQuery(planet="jupiter", sign_index=0, house=1))
    assert missed == []
    other_planet = match_placement(PlacementQuery(planet="moon", sign_index=3, house=1))
    assert other_planet == []
    clear_index_cache()


def test_reading_attaches_a_matching_passage_and_can_switch_to_hindi(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("KNOWLEDGE_DIR", str(tmp_path))
    chart = compute_chart(_birth())
    moon = next(row for row in chart.planets if row.id == "moon")
    passage = (
        f"MOON IN {moon.sign.upper()}: If the Moon occupies {moon.sign}, the native is steady in habit "
        f"and attentive to the matters of house {moon.house}."
    )
    passages = passages_from_page("sample", "Sample", 9, passage)
    save_index(passages, {"built_at": "test", "books": [{"title": "Sample", "passages": len(passages)}]})
    english = compute_chart(_birth())
    assert english.reading is not None
    moon_line = next(line for line in english.reading.lines if line.id == "moon")
    assert moon.sign in moon_line.text
    assert moon_line.sources
    assert moon_line.sources[0].book == "Sample"
    hindi = compute_chart(_birth(), language="hi")
    assert hindi.reading is not None
    assert hindi.reading.language == "hi"
    hindi_moon = next(line for line in hindi.reading.lines if line.id == "moon")
    assert "चंद्र" in hindi_moon.title
    assert "भाव" in hindi_moon.text
    withheld = next(line for line in hindi.reading.lines if line.id == "d13")
    assert "रोकी" in withheld.text
    clear_index_cache()


def test_saved_index_round_trip(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("KNOWLEDGE_DIR", str(tmp_path))
    passages = passages_from_page(
        "sample",
        "Sample",
        2,
        "The Sun in the 10th house gives authority, public work and a visible office.",
    )
    save_index(passages, {"built_at": "test", "books": [{"title": "Sample", "passages": 1}]})
    stored = (tmp_path / "passages.jsonl").read_text(encoding="utf-8").strip()
    payload = json.loads(stored)
    assert payload["planets"] == ["sun"]
    assert payload["houses"] == [10]
    clear_index_cache()
