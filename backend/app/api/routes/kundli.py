"""Generate a kundli and read a stored one back."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from app.models.schemas import CalculationInput, GenerateRequest, KundliResponse
from app.services.chart_store import ChartStore
from app.houses import build_houses
from app.reading import build_reading
from app.relations import build_relations
from app.yogas import build_yogas
from app.services.kundli_service import attach_name, compute_chart

router = APIRouter()


@router.post("/kundli/generate", response_model=KundliResponse)
def generate_kundli(request: GenerateRequest) -> KundliResponse:
    calculation = CalculationInput(
        date_of_birth=request.date_of_birth,
        time_of_birth=request.time_of_birth,
        birth_location=request.birth_location,
        latitude=request.latitude,
        longitude=request.longitude,
        timezone=request.timezone,
        ayanamsha=request.ayanamsha,
        node_type=request.node_type,
        house_system=request.house_system,
        time_precision=request.time_precision,
    )
    chart = attach_name(compute_chart(calculation, language=request.language), request.name)
    ChartStore().save(chart.chart_id, chart.model_dump(mode="json"))
    return chart


@router.get("/kundli/{chart_id}", response_model=KundliResponse)
def read_kundli(chart_id: str, language: str | None = Query(default=None)) -> KundliResponse:
    try:
        stored = ChartStore().get(chart_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Chart id is not valid.") from exc
    if stored is None:
        raise HTTPException(status_code=404, detail="No stored chart has this id.")
    chart = KundliResponse.model_validate(stored)
    chosen = language if language in {"en", "hi"} else chart.calculation.language
    chart.calculation.language = chosen
    if chart.relations is None:
        chart.relations = build_relations(chart)
    if chart.houses is None:
        chart.houses = build_houses(chart)
    if chart.yogas is None:
        chart.yogas = build_yogas(chart)
    chart.reading = build_reading(chart, language=chosen)
    return chart
