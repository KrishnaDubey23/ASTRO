"""Read one stored divisional chart. This does not recalculate it."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.models.schemas import DivisionalChart
from app.services.chart_store import ChartStore

router = APIRouter()


@router.get("/kundli/{chart_id}/divisional/{division_number}", response_model=DivisionalChart)
def read_divisional_chart(chart_id: str, division_number: int) -> DivisionalChart:
    if division_number < 1 or division_number > 60:
        raise HTTPException(status_code=422, detail="Division number must be from 1 to 60.")
    try:
        stored = ChartStore().get(chart_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Chart id is not valid.") from exc
    if stored is None:
        raise HTTPException(status_code=404, detail="No stored chart has this id.")
    for chart in stored["divisional_charts"]:
        if chart["division"] == division_number:
            return DivisionalChart.model_validate(chart)
    raise HTTPException(status_code=404, detail=f"D{division_number} is not in the stored chart.")
