"""House relationships must follow the whole-sign lagna and Parashari aspects."""

from __future__ import annotations

import pytest

from app.houses.build import build_houses
from app.knowledge.store import clear_index_cache
from app.models.schemas import CalculationInput
from app.reading.tables import SIGN_LORDS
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


def test_each_house_names_lord_occupants_aspects_and_lord_placement() -> None:
    chart = compute_chart(_birth())
    assert chart.houses is not None
    assert len(chart.houses.houses) == 12
    by_id = {row.id: row for row in chart.planets}
    lagna = chart.ascendant.sign_index
    for row in chart.houses.houses:
        sign_index = (lagna + row.house - 1) % 12
        assert row.sign_index == sign_index
        assert row.lord == SIGN_LORDS[sign_index]
        expected = [
            key
            for key in ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu")
            if by_id[key].sign_index == sign_index
        ]
        assert row.occupants == expected
        lord = by_id[row.lord]
        assert row.lord_house == lord.whole_sign_house
        assert row.lord_sign == lord.sign
        for hit in row.aspected_by:
            distance = ((sign_index - by_id[hit.planet].sign_index) % 12) + 1
            assert distance == hit.house_from
            assert distance != 1


def test_named_house_pairs_are_checked() -> None:
    chart = compute_chart(_birth())
    assert chart.houses is not None
    pairs = {tuple(item.houses) for item in chart.houses.combinations}
    rebuilt = build_houses(chart)
    assert len(rebuilt.houses) == 12
    fifth = next(item for item in chart.houses.houses if item.house == 5)
    ninth = next(item for item in chart.houses.houses if item.house == 9)
    tenth = next(item for item in chart.houses.houses if item.house == 10)
    second = next(item for item in chart.houses.houses if item.house == 2)
    eleventh = next(item for item in chart.houses.houses if item.house == 11)
    for left, right in ((fifth, ninth), (ninth, tenth), (second, eleventh)):
        linked = any(
            tuple(item.houses) in {(left.house, right.house), (right.house, left.house)}
            for item in left.combinations
        )
        if linked:
            assert (left.house, right.house) in pairs or (right.house, left.house) in pairs


def test_stored_chart_rebuilds_houses(tmp_path, monkeypatch) -> None:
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
    stored = client.get(f"/api/kundli/{created.json()['chart_id']}")
    assert stored.status_code == 200
    body = stored.json()
    assert len(body["houses"]["houses"]) == 12
    career = next(item for item in body["reading"]["predictions"] if item["id"] == "career")
    assert "occupies house" in career["text"]
