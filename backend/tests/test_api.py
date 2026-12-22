"""API validation, storage, and the separation between name and astronomy."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.knowledge.store import clear_index_cache
from app.main import app
from app.models.schemas import CalculationInput


@pytest.fixture(autouse=True)
def _without_book_index(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("KNOWLEDGE_DIR", str(tmp_path / "knowledge"))
    clear_index_cache()
    yield
    clear_index_cache()

DELHI = {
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
}


def test_health() -> None:
    response = TestClient(app).get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["ephemeris_backend"] in {"moshier", "swiss"}
    assert body["swiss_ephemeris_version"]


def test_name_is_not_a_calculation_input() -> None:
    assert "name" not in CalculationInput.model_fields


def test_generate_is_reproducible_and_stores_every_division(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("CHART_STORE_DIR", str(tmp_path))
    client = TestClient(app)
    first = client.post("/api/kundli/generate", json=DELHI)
    second = client.post("/api/kundli/generate", json={**DELHI, "name": "Someone Else"})
    assert first.status_code == 200, first.text
    assert second.status_code == 200, second.text
    chart = first.json()
    other = second.json()

    assert chart["birth"]["name"] == "Asha Rao"
    assert other["birth"]["name"] == "Someone Else"
    assert [row["longitude"] for row in chart["planets"]] == [row["longitude"] for row in other["planets"]]
    assert chart["ascendant"]["longitude"] == other["ascendant"]["longitude"]
    assert chart["calculation"]["zodiac"] == "sidereal"
    assert chart["calculation"]["ayanamsha_key"] == "lahiri"
    assert len(chart["divisional_charts"]) == 60
    assert any("two minutes" in warning for warning in chart["warnings"])
    assert any("withheld" in warning for warning in chart["warnings"])

    d1 = next(item for item in chart["divisional_charts"] if item["division"] == 1)
    assert d1["positions_calculated"] is True
    assert d1["lagna_sign"] == chart["ascendant"]["sign"]
    for row in chart["planets"]:
        body = next(item for item in d1["bodies"] if item["id"] == row["id"])
        assert body["sign"] == row["sign"]
        assert body["house"] == row["whole_sign_house"]

    stored = client.get(f"/api/kundli/{chart['chart_id']}")
    assert stored.status_code == 200
    assert stored.json()["chart_id"] == chart["chart_id"]

    navamsha = client.get(f"/api/kundli/{chart['chart_id']}/divisional/9")
    assert navamsha.status_code == 200
    assert navamsha.json()["name"] == "Navamsha"
    assert navamsha.json()["positions_calculated"] is True
    assert len(navamsha.json()["bodies"]) == 13

    withheld = client.get(f"/api/kundli/{chart['chart_id']}/divisional/13")
    assert withheld.status_code == 200
    assert withheld.json()["positions_calculated"] is False
    assert withheld.json()["bodies"] is None

    missing = client.get("/api/kundli/00000000-0000-0000-0000-000000000000")
    assert missing.status_code == 404
    assert client.get(f"/api/kundli/{chart['chart_id']}/divisional/61").status_code == 422


def test_missing_birth_details_are_rejected() -> None:
    response = TestClient(app).post("/api/kundli/generate", json={"name": "Asha Rao"})
    assert response.status_code == 422


def test_impossible_dates_and_mismatched_timezones_are_rejected(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("CHART_STORE_DIR", str(tmp_path))
    client = TestClient(app)
    impossible = {**DELHI, "date_of_birth": "1990-02-31"}
    assert client.post("/api/kundli/generate", json=impossible).status_code == 422

    mismatch = {**DELHI, "timezone": "America/New_York"}
    rejected = client.post("/api/kundli/generate", json=mismatch)
    assert rejected.status_code == 422
    assert rejected.json()["code"] == "timezone_mismatch"
    assert "Asia/Kolkata" in rejected.json()["detail"]

    ambiguous = {
        **DELHI,
        "date_of_birth": "2020-11-01",
        "time_of_birth": "01:30:00",
        "birth_location": "Philadelphia, United States",
        "latitude": 39.9526,
        "longitude": -75.1652,
        "timezone": "America/New_York",
    }
    ambiguous_response = client.post("/api/kundli/generate", json=ambiguous)
    assert ambiguous_response.status_code == 422
    assert ambiguous_response.json()["code"] == "ambiguous_time"

    skipped = {**ambiguous, "date_of_birth": "2020-03-08", "time_of_birth": "02:30:00"}
    skipped_response = client.post("/api/kundli/generate", json=skipped)
    assert skipped_response.status_code == 422
    assert skipped_response.json()["code"] == "nonexistent_time"


def test_location_search_keeps_every_match_and_reports_a_missing_timezone(monkeypatch) -> None:
    class FakeResponse:
        def raise_for_status(self) -> None:
            return None

        def json(self) -> list[dict]:
            return [
                {"lat": "28.6139", "lon": "77.2090", "display_name": "Delhi, India"},
                {"lat": "28.7041", "lon": "77.1025", "display_name": "Delhi Cantonment, India"},
            ]

    class FakeClient:
        def __init__(self, *args, **kwargs) -> None:
            del args, kwargs

        async def __aenter__(self) -> "FakeClient":
            return self

        async def __aexit__(self, *args) -> None:
            del args

        async def get(self, *args, **kwargs) -> FakeResponse:
            del args, kwargs
            return FakeResponse()

    monkeypatch.setattr("app.services.geocoding.httpx.AsyncClient", FakeClient)
    zones = iter(["Asia/Kolkata", None])
    monkeypatch.setattr("app.services.geocoding.lookup_timezone", lambda latitude, longitude: next(zones))

    response = TestClient(app).get("/api/locations/search", params={"q": "Delhi", "country": "India"})
    assert response.status_code == 200
    matches = response.json()["matches"]
    assert len(matches) == 2
    assert matches[0]["selectable"] is True
    assert matches[0]["timezone"] == "Asia/Kolkata"
    assert matches[1]["selectable"] is False
    assert matches[1]["timezone"] is None


def test_location_search_does_not_invent_a_place_when_the_geocoder_is_down(monkeypatch) -> None:
    import httpx

    class FakeClient:
        def __init__(self, *args, **kwargs) -> None:
            del args, kwargs

        async def __aenter__(self) -> "FakeClient":
            return self

        async def __aexit__(self, *args) -> None:
            del args

        async def get(self, *args, **kwargs) -> None:
            del args, kwargs
            raise httpx.ConnectError("offline")

    monkeypatch.setattr("app.services.geocoding.httpx.AsyncClient", FakeClient)
    response = TestClient(app).get("/api/locations/search", params={"q": "Delhi", "country": "India"})
    assert response.status_code == 502
    assert response.json()["code"] == "geocoder_unavailable"
