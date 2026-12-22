"""Classical yogas must record conditions, status, division and source."""

from __future__ import annotations

import pytest

from app.knowledge.store import clear_index_cache
from app.models.schemas import CalculationInput
from app.reading.tables import DEBILITATION, EXALTATION, OWN_SIGNS
from app.services.kundli_service import compute_chart
from app.yogas.build import build_yogas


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


def test_defined_yogas_carry_conditions_and_a_source() -> None:
    chart = compute_chart(_birth())
    assert chart.yogas is not None
    families = {item.family for item in chart.yogas.yogas}
    assert {
        "pancha_mahapurusha",
        "gaja_kesari",
        "budha_aditya",
        "dhana",
        "raja",
        "viparita",
        "neecha_bhanga",
        "parivartana",
        "kemadruma",
    } <= families
    for item in chart.yogas.yogas:
        assert item.conditions
        assert item.source.book
        assert item.source.page > 0
        assert item.source.reference
        assert item.division in {1, 9}
        assert item.status in {"formed", "weakened", "cancelled", "modified", "absent"}
        if item.status == "absent":
            assert item.fulfilled is False
        if item.status == "formed":
            assert item.fulfilled is True


def test_mahapurusha_follows_own_sign_or_exaltation_in_a_kendra() -> None:
    chart = compute_chart(_birth())
    assert chart.yogas is not None
    by_id = {row.id: row for row in chart.planets}
    names = {"ruchaka": "mars", "bhadra": "mercury", "hamsa": "jupiter", "malavya": "venus", "sasa": "saturn"}
    moon = by_id["moon"]
    for yoga_id, planet in names.items():
        yoga = next(item for item in chart.yogas.yogas if item.id == yoga_id)
        row = by_id[planet]
        dignity_ok = row.sign_index in OWN_SIGNS[planet] or row.sign_index == EXALTATION[planet]
        kendra = row.whole_sign_house in {1, 4, 7, 10} or (((row.sign_index - moon.sign_index) % 12) + 1) in {1, 4, 7, 10}
        assert yoga.fulfilled is (dignity_ok and kendra)
        assert yoga.source.page == 55


def test_gaja_kesari_and_kemadruma_follow_the_named_conditions() -> None:
    chart = compute_chart(_birth())
    assert chart.yogas is not None
    gaja = next(item for item in chart.yogas.yogas if item.id == "gaja_kesari")
    assert {item.key for item in gaja.conditions} == {
        "jupiter_kendra",
        "benefic_link",
        "not_debilitated",
        "not_combust",
        "not_enemy_sign",
    }
    assert gaja.fulfilled is all(item.met for item in gaja.conditions)
    kemadruma = next(item for item in chart.yogas.yogas if item.id == "kemadruma")
    assert kemadruma.source.page == 385
    if kemadruma.status == "formed":
        assert all(item.met for item in kemadruma.conditions)


def test_neecha_bhanga_notes_d9_and_debilitated_grahas() -> None:
    chart = compute_chart(_birth())
    assert chart.yogas is not None
    yoga = next(item for item in chart.yogas.yogas if item.id == "neecha_bhanga")
    assert yoga.division == 9
    debilitated = [
        row.id
        for row in chart.planets
        if row.id in DEBILITATION and row.sign_index == DEBILITATION[row.id]
    ]
    detail = next(item.detail for item in yoga.conditions if item.key == "a_planet_is_debilitated")
    if debilitated:
        assert all(key in detail for key in debilitated)
    else:
        assert "no graha is debilitated" in detail
    rebuilt = build_yogas(chart)
    assert rebuilt.yogas[0].id == "ruchaka"


def test_stored_chart_rebuilds_yogas(tmp_path, monkeypatch) -> None:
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
    assert body["yogas"]["yogas"]
    assert any(item["id"] == "gaja_kesari" for item in body["yogas"]["yogas"])
