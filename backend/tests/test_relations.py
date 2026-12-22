"""Planetary links must follow the Parashari sign rules."""

from __future__ import annotations

import pytest

from app.knowledge.store import clear_index_cache
from app.models.schemas import CalculationInput
from app.relations.build import build_relations
from app.relations.tables import natural_relation
from app.services.kundli_service import compute_chart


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


def test_natural_friendship_is_directional() -> None:
    assert natural_relation("moon", "mercury") == "friend"
    assert natural_relation("mercury", "moon") == "enemy"
    assert natural_relation("sun", "saturn") == "enemy"
    assert natural_relation("rahu", "venus") is None


def test_aspects_conjunctions_and_dispositors_follow_the_signs() -> None:
    chart = compute_chart(_birth())
    assert chart.relations is not None
    by_id = {row.id: row for row in chart.planets}
    relations = {item.planet: item for item in chart.relations.grahas}
    assert set(relations) == {"sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu"}

    mars = relations["mars"]
    mars_sign = by_id["mars"].sign_index
    expected_targets = {
        ((mars_sign + house - 1) % 12)
        for house in (4, 7, 8)
    }
    aspected_signs = {by_id[hit.target].sign_index for hit in mars.aspects}
    assert aspected_signs <= expected_targets
    assert all(hit.house_from in {4, 7, 8} for hit in mars.aspects)
    assert all(hit.kind == "special" for hit in mars.aspects if hit.house_from in {4, 8})

    jupiter = relations["jupiter"]
    assert all(hit.house_from in {5, 7, 9} for hit in jupiter.aspects)
    saturn = relations["saturn"]
    assert all(hit.house_from in {3, 7, 10} for hit in saturn.aspects)
    sun = relations["sun"]
    assert all(hit.house_from == 7 for hit in sun.aspects)

    for key, item in relations.items():
        partners = [other for other, row in by_id.items() if other != key and other in relations and row.sign_index == by_id[key].sign_index]
        assert item.conjunct == partners
        assert item.dispositor_chain[0] == key
        for other in item.mutual_aspects:
            assert key in relations[other].mutual_aspects
            assert other in item.aspected_by

    rebuilt = build_relations(chart)
    assert rebuilt.grahas[0].planet == "sun"


def test_functional_status_follows_the_lagna() -> None:
    chart = compute_chart(_birth())
    assert chart.relations is not None
    lagna = chart.ascendant.sign_index
    for item in chart.relations.grahas:
        expected = [
            house
            for house in range(1, 13)
            if ["mars", "venus", "mercury", "moon", "sun", "mercury", "venus", "mars", "jupiter", "saturn", "saturn", "jupiter"][
                (lagna + house - 1) % 12
            ]
            == item.planet
        ]
        assert item.houses_owned == expected
    lagna_lord = next(item for item in chart.relations.grahas if 1 in item.houses_owned)
    assert lagna_lord.functional in {"benefic", "yogakaraka"}


def test_stored_chart_rebuilds_relationships(tmp_path, monkeypatch) -> None:
    from fastapi.testclient import TestClient

    from app.main import app

    monkeypatch.setenv("CHART_STORE_DIR", str(tmp_path / "charts"))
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
    stored = client.get(f"/api/kundli/{chart_id}")
    assert stored.status_code == 200
    body = stored.json()
    assert body["relations"]["grahas"]
    assert "seventh" in body["relations"]["rule"] or "7th" in body["relations"]["rule"]
    career = next(item for item in body["reading"]["predictions"] if item["id"] == "career")
    assert "disposed by" in career["text"]
